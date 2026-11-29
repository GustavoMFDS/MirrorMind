"""Experimental bounded one-step convex pool of complete joint predictions."""

from __future__ import annotations

from dataclasses import dataclass
from itertools import product
from math import fsum, isfinite
from typing import Literal

from mirrormind.domains.retail.census_modular import State

Strategy = Literal["equal", "cumulative", "fixed_share"]
JointLaw = tuple[tuple[State, float], ...]
Weights = tuple[float, ...]
EXPERT_COUNT = 4
MAX_UPDATES = 48
TOLERANCE = 1e-12
UNIFORM = (0.25,) * EXPERT_COUNT


def _probability(value: float) -> bool:
    return type(value) is float and isfinite(value) and 0.0 < value <= 1.0


def _normalized(values: Weights) -> bool:
    return all(_probability(v) for v in values) and abs(fsum(values) - 1.0) <= TOLERANCE


def _state_valid(value: State, dimension: int) -> bool:
    return (
        type(value) is tuple
        and len(value) == dimension
        and all(type(x) is int and x in (-1, 1) for x in value)
    )


@dataclass(frozen=True, slots=True)
class JointPoolState:
    strategy: Strategy
    weights: Weights = UNIFORM
    updates: int = 0

    def __post_init__(self) -> None:
        _validate_state(self)


def _validate_state(state: JointPoolState) -> None:
    if (
        type(state) is not JointPoolState
        or state.strategy not in ("equal", "cumulative", "fixed_share")
        or type(state.weights) is not tuple
        or len(state.weights) != EXPERT_COUNT
        or not _normalized(state.weights)
        or type(state.updates) is not int
        or not 0 <= state.updates <= MAX_UPDATES
        or ((state.strategy == "equal" or state.updates == 0) and state.weights != UNIFORM)
    ):
        raise ValueError("invalid bounded joint pool state")


def _validate_laws(laws: tuple[JointLaw, ...]) -> int:
    if type(laws) is not tuple or len(laws) != EXPERT_COUNT:
        raise ValueError("four complete joint laws required")
    if type(laws[0]) is not tuple or len(laws[0]) not in (4, 8, 16, 32, 64):
        raise ValueError("two to six binary axes required")
    dimension = len(laws[0]).bit_length() - 1
    expected = tuple(product((-1, 1), repeat=dimension))
    for law in laws:
        if type(law) is not tuple or len(law) != len(expected):
            raise ValueError("matching complete joint laws required")
        for row, state in zip(law, expected, strict=True):
            if (
                type(row) is not tuple
                or len(row) != 2
                or not _state_valid(row[0], dimension)
                or row[0] != state
                or not _probability(row[1])
            ):
                raise ValueError("canonical states and positive finite probabilities required")
        if not _normalized(tuple(v for _, v in law)):
            raise ValueError("joint law must normalize")
    return dimension


@dataclass(frozen=True, slots=True)
class JointIssuance:
    state: JointPoolState
    laws: tuple[JointLaw, ...]
    pmf: JointLaw
    scope: str = "experimental_conditional_joint_pool_only"
    forecast_eligible: bool = False
    causal_identification: bool = False
    action_authorized: bool = False


def issue_joint_pool(state: JointPoolState, laws: tuple[JointLaw, ...]) -> JointIssuance:
    """Pool complete expert laws before observing the next target."""
    _validate_state(state)
    _validate_laws(laws)
    rows = tuple(
        (
            rows[0][0],
            fsum(w * row[1] for w, row in zip(state.weights, rows, strict=True)),
        )
        for rows in zip(*laws, strict=True)
    )
    if not _normalized(tuple(v for _, v in rows)):
        raise ValueError("numerical pool lost normalization or support")
    return JointIssuance(state, laws, rows)


def observe_joint_pool(issuance: JointIssuance, target: State) -> JointPoolState:
    """Return the next weights; the caller owns chronology and observation identity."""
    if type(issuance) is not JointIssuance:
        raise ValueError("joint issuance required")
    verified = issue_joint_pool(issuance.state, issuance.laws)
    if issuance != verified:
        raise ValueError("inconsistent joint issuance")
    state = issuance.state
    if state.updates >= MAX_UPDATES:
        raise ValueError("joint update budget exhausted")
    if not _state_valid(target, len(verified.pmf[0][0])):
        raise ValueError("complete binary target required")
    if state.strategy == "equal":
        return JointPoolState(state.strategy, UNIFORM, state.updates + 1)
    likelihoods = tuple(dict(law)[target] for law in verified.laws)
    weighted = tuple(w * p for w, p in zip(state.weights, likelihoods, strict=True))
    if any(not _probability(v) for v in weighted):
        raise ValueError("numerical likelihood lost support")
    total = fsum(weighted)
    posterior = tuple(v / total for v in weighted)
    if not _normalized(posterior):
        raise ValueError("numerical posterior lost normalization or support")
    if state.strategy == "fixed_share":
        posterior = tuple(0.875 * v + 0.125 / EXPERT_COUNT for v in posterior)
    return JointPoolState(state.strategy, posterior, state.updates + 1)
