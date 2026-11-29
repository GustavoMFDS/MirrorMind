"""Opt-in chronological synthetic dictionary and hazard pooling (P5-F)."""

from dataclasses import dataclass
from fractions import Fraction
from itertools import pairwise
from math import fsum, isfinite, prod

from mirrormind.domains.retail.census_joint_pool import JointLaw, Weights
from mirrormind.domains.retail.census_modular import History, State
from mirrormind.domains.retail.census_structural_multiscale import (
    MAX_STATES,
    WINDOWS,
    run_structural_multiscale,
)
from mirrormind.domains.retail.census_structural_residual import STATES

EXPERT_NAMES = ("parity", "expanded", "generic")
METHOD_NAMES = EXPERT_NAMES + ("equal", "cumulative", "fixed_share", "adaptive_hazard")
HAZARDS = (0.0, 1 / 64, 1 / 16, 1 / 4)
SHARE = 1 / 16


@dataclass(frozen=True, slots=True)
class DictionaryIssuance:
    target_index: int
    laws: tuple[JointLaw, ...]
    generic_weights: Weights
    cumulative_weights: Weights
    fixed_share_weights: Weights
    hazard_family_priors: tuple[Weights, ...]
    hazard_weights: Weights
    observed: State | None


@dataclass(frozen=True, slots=True)
class DictionarySequence:
    steps: tuple[DictionaryIssuance, ...]
    expert_names: tuple[str, ...] = EXPERT_NAMES
    method_names: tuple[str, ...] = METHOD_NAMES
    hazards: tuple[float, ...] = HAZARDS
    scope: str = "synthetic_dictionary_pool_only"
    forecast_eligible: bool = False
    causal_identification: bool = False
    action_authorized: bool = False


def _uniform(n: int) -> Weights:
    return (1 / n,) * n


def _check(values: Weights) -> None:
    if not values or any(not isfinite(x) or x <= 0 for x in values):
        raise ArithmeticError("invalid dictionary probability support")
    if abs(fsum(values) - 1) > 1e-12:
        raise ArithmeticError("dictionary probability mass mismatch")


def _mix(weights: Weights, laws: tuple[Weights, ...]) -> Weights:
    _check(weights)
    if len(weights) != len(laws):
        raise ArithmeticError("dictionary weight count mismatch")
    for law in laws:
        _check(law)
    result = tuple(
        fsum(w * p for w, p in zip(weights, row, strict=True))
        for row in zip(*laws, strict=True)
    )
    _check(result)
    return result


def _update(weights: Weights, likelihoods: Weights, share: float = 0.0) -> Weights:
    weighted = tuple(w * p for w, p in zip(weights, likelihoods, strict=True))
    total = fsum(weighted)
    if total <= 0 or any(v <= 0 or not isfinite(v) for v in weighted):
        raise ArithmeticError("dictionary likelihood lost positive support")
    result = tuple((1 - share) * v / total + share / len(weights) for v in weighted)
    _check(result)
    return result


def _generic_laws(history: History) -> tuple[Weights, ...]:
    joint = []
    factorized = []
    current = history[-1]
    for window in WINDOWS:
        targets = tuple(y for x, y in pairwise(history[-window - 1:]) if x == current)
        n = len(targets)
        joint.append(tuple(float(Fraction(8 * targets.count(s) + 1, 8 * (n + 1)))
                           for s in STATES))
        positive = tuple(Fraction(1 + sum(y[a] == 1 for y in targets), n + 2)
                         for a in range(3))
        factorized.append(tuple(float(prod(p if v == 1 else 1 - p
                                           for p, v in zip(positive, s, strict=True)))
                                for s in STATES))
    return tuple(joint + factorized)


def run_dictionary_pool(history: History) -> DictionarySequence:
    """Recompute a bounded sequence, including a final unscored prediction."""
    if type(history) is not tuple or not 1 <= len(history) <= MAX_STATES or any(
        type(s) is not tuple or len(s) != 3
        or any(type(v) is not int or v not in (-1, 1) for v in s)
        for s in history
    ):
        raise ValueError("one to 144 observed three-axis binary states required")

    parity = run_structural_multiscale(history, dictionary="parity", strategy="fixed_share")
    expanded = run_structural_multiscale(history, dictionary="expanded", strategy="fixed_share")
    generic_weights = _uniform(8)
    cumulative = fixed = _uniform(3)
    family_post = (_uniform(3),) * len(HAZARDS)
    hazard_weights = _uniform(len(HAZARDS))
    steps = []
    for t, (p, e) in enumerate(zip(parity.steps, expanded.steps, strict=True), 1):
        generic = _generic_laws(history[:t])
        experts = (tuple(v for _, v in p.pmf), tuple(v for _, v in e.pmf),
                   _mix(generic_weights, generic))
        priors = tuple(tuple((1 - h) * v + h / 3 for v in row)
                       for h, row in zip(HAZARDS, family_post, strict=True))
        conditional = tuple(_mix(row, experts) for row in priors)
        laws = experts + (
            _mix(_uniform(3), experts), _mix(cumulative, experts),
            _mix(fixed, experts), _mix(hazard_weights, conditional),
        )
        target = history[t] if t < len(history) else None
        steps.append(DictionaryIssuance(
            t, tuple(tuple(zip(STATES, law, strict=True)) for law in laws),
            generic_weights, cumulative, fixed, priors, hazard_weights, target,
        ))
        if target is not None:
            i = STATES.index(target)
            likelihoods = tuple(row[i] for row in experts)
            generic_weights = _update(generic_weights, tuple(row[i] for row in generic), SHARE)
            cumulative = _update(cumulative, likelihoods)
            fixed = _update(fixed, likelihoods, SHARE)
            family_post = tuple(_update(row, likelihoods) for row in priors)
            hazard_weights = _update(hazard_weights, tuple(row[i] for row in conditional))
    return DictionarySequence(tuple(steps))
