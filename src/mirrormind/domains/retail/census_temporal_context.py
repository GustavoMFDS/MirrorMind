"""Exact bounded synthetic lag-context posterior (P6-B/C)."""

from dataclasses import dataclass
from fractions import Fraction
from itertools import combinations
from math import comb, lcm, prod

from mirrormind.domains.retail.census_modular import PMF, History, State
from mirrormind.domains.retail.census_structural_residual import STATES

PREDICTORS = tuple((lag, axis) for lag in range(1, 5) for axis in range(3))
WARMUP = 5
MAX_TARGETS = 96
ParentSet = tuple[int, ...]
Posterior = tuple[Fraction, ...]
PAIR = tuple(h for k in range(3) for h in combinations(range(12), k))
TRIPLE = tuple(h for k in range(4) for h in combinations(range(12), k))


@dataclass(frozen=True, slots=True)
class TemporalContext:
    """Exact predictive law and parent posterior for an observed synthetic prefix."""

    pmf: PMF
    parents: tuple[ParentSet, ...]
    posterior: tuple[Posterior, ...]
    targets: int
    dictionary: str
    scope: str = "synthetic_temporal_context_only"
    forecast_eligible: bool = False
    causal_identification: bool = False
    action_authorized: bool = False


def _validate(history: History, dictionary: str) -> None:
    if type(dictionary) is not str or dictionary not in ("pair", "triple"):
        raise ValueError("explicit pair or triple dictionary required")
    if type(history) is not tuple or not WARMUP <= len(history) <= WARMUP + MAX_TARGETS or any(
        type(s) is not tuple or len(s) != 3
        or any(type(v) is not int or v not in (-1, 1) for v in s)
        for s in history
    ):
        raise ValueError("five to 101 observed three-axis binary states required")


def _features(history: History, t: int) -> tuple[int, ...]:
    return tuple(int(history[t - lag][axis] == 1) for lag, axis in PREDICTORS)


def _context(features: tuple[int, ...], parents: ParentSet) -> int:
    return sum(features[k] << (len(parents) - j - 1) for j, k in enumerate(parents))


def _prior_denominator(k: int, dictionary: str) -> int:
    return (2 if k == 0 else 4 if k == 1 or dictionary == "pair" else 8) * comb(12, k)


def _fit_axis(
    rows: tuple[tuple[tuple[int, ...], State], ...],
    current: tuple[int, ...],
    parents: tuple[ParentSet, ...],
    dictionary: str,
    axis: int,
) -> tuple[Fraction, Posterior]:
    denominators = []
    predictions = []
    for h in parents:
        counts = [[0, 0] for _ in range(1 << len(h))]
        for features, target in rows:
            counts[_context(features, h)][int(target[axis] == 1)] += 1
        # Beta(1,1) integrated likelihood for each ordered binary context.
        den = _prior_denominator(len(h), dictionary) * prod(
            (a + b + 1) * comb(a + b, a) for a, b in counts
        )
        denominators.append(den)
        a, b = counts[_context(current, h)]
        predictions.append(Fraction(b + 1, a + b + 2))
    common = lcm(*denominators)
    weights = tuple(common // d for d in denominators)
    total = sum(weights)
    posterior = tuple(Fraction(w, total) for w in weights)
    mean = sum((w * p for w, p in zip(weights, predictions, strict=True)), Fraction()) / total
    if not 0 < mean < 1 or sum(posterior) != 1:
        raise ArithmeticError("invalid exact temporal context posterior")
    return mean, posterior


def fit_temporal_context(history: History, *, dictionary: str) -> TemporalContext:
    """Fit on targets 5..len(history)-1; issue only the next unobserved law."""
    _validate(history, dictionary)
    parents = PAIR if dictionary == "pair" else TRIPLE
    rows = tuple((_features(history, t), history[t]) for t in range(WARMUP, len(history)))
    current = _features(history, len(history))
    fits = tuple(_fit_axis(rows, current, parents, dictionary, a) for a in range(3))
    means = tuple(x[0] for x in fits)
    pmf = tuple((s, prod((p if v == 1 else 1 - p
                         for v, p in zip(s, means, strict=True)), start=Fraction(1))) for s in STATES)
    if sum(p for _, p in pmf) != 1 or min(p for _, p in pmf) <= 0:
        raise ArithmeticError("invalid exact temporal context predictive law")
    return TemporalContext(pmf, parents, tuple(x[1] for x in fits),
                           len(rows), dictionary)
