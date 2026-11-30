"""Exact bounded synthetic lag-context posterior (P6-B/C)."""

from dataclasses import dataclass
from fractions import Fraction
from itertools import combinations
from math import comb, lcm, prod

from mirrormind.core.binary_types import PMF, History, State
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


def _feature_masks(rows: tuple[tuple[int, ...], ...]) -> tuple[int, ...]:
    return tuple(sum(row[k] << j for j, row in enumerate(rows)) for k in range(12))


def _context_masks(
    masks: tuple[int, ...], n: int, parents: ParentSet
) -> tuple[int, ...]:
    # Split an observed-row bitset in canonical binary-context order.
    contexts: tuple[int, ...] = ((1 << n) - 1,)
    for parent in parents:
        mask = masks[parent]
        contexts = tuple(part for old in contexts for part in (old & ~mask, old & mask))
    return contexts


def _prior_denominator(k: int, dictionary: str) -> int:
    return (2 if k == 0 else 4 if k == 1 or dictionary == "pair" else 8) * comb(12, k)


def _fit_axis(
    contexts: tuple[tuple[int, ...], ...],
    here: tuple[int, ...],
    target: int,
    parents: tuple[ParentSet, ...],
    dictionary: str,
) -> tuple[Fraction, Posterior]:
    denominators = []
    predictions = []
    for h, masks, index in zip(parents, contexts, here, strict=True):
        counts = tuple(((m & ~target).bit_count(), (m & target).bit_count()) for m in masks)
        # Beta(1,1) integrated likelihood for each ordered binary context.
        den = _prior_denominator(len(h), dictionary) * prod(
            (a + b + 1) * comb(a + b, a) for a, b in counts
        )
        denominators.append(den)
        a, b = counts[index]
        predictions.append(Fraction(b + 1, a + b + 2))
    common = lcm(*denominators)
    weights = tuple(common // d for d in denominators)
    total = sum(weights)
    posterior = tuple(Fraction(w, total) for w in weights)
    mean = sum((w * p for w, p in zip(weights, predictions, strict=True)), Fraction()) / total
    if not 0 < mean < 1 or sum(posterior) != 1:
        raise ArithmeticError("invalid exact temporal context posterior")
    return mean, posterior


@dataclass(frozen=True, slots=True)
class _Prepared:
    n: int
    contexts: tuple[tuple[int, ...], ...]
    here: tuple[int, ...]
    targets: tuple[int, ...]


def _prepare_masks(
    rows: tuple[tuple[int, ...], ...],
    current: tuple[int, ...],
    target_rows: tuple[State, ...],
    parents: tuple[ParentSet, ...],
) -> _Prepared:
    masks = _feature_masks(rows)
    return _Prepared(
        len(rows),
        tuple(_context_masks(masks, len(rows), h) for h in parents),
        tuple(_context(current, h) for h in parents),
        tuple(sum(int(s[a] == 1) << j for j, s in enumerate(target_rows))
              for a in range(3)),
    )


def _prepare_history(history: History, parents: tuple[ParentSet, ...]) -> _Prepared:
    return _prepare_masks(
        tuple(_features(history, t) for t in range(WARMUP, len(history))),
        _features(history, len(history)), history[WARMUP:], parents,
    )


def fit_temporal_context(history: History, *, dictionary: str) -> TemporalContext:
    """Fit on targets 5..len(history)-1; issue only the next unobserved law."""
    _validate(history, dictionary)
    parents = PAIR if dictionary == "pair" else TRIPLE
    return _fit_prepared_context(_prepare_history(history, parents), dictionary)


def _fit_prepared_context(prepared: _Prepared, dictionary: str) -> TemporalContext:
    parents = PAIR if dictionary == "pair" else TRIPLE
    count = len(parents)
    fits = tuple(_fit_axis(prepared.contexts[:count], prepared.here[:count],
                           target, parents, dictionary) for target in prepared.targets)
    means = tuple(x[0] for x in fits)
    pmf = tuple((s, prod((p if v == 1 else 1 - p
                         for v, p in zip(s, means, strict=True)), start=Fraction(1))) for s in STATES)
    if sum(p for _, p in pmf) != 1 or min(p for _, p in pmf) <= 0:
        raise ArithmeticError("invalid exact temporal context predictive law")
    return TemporalContext(pmf, parents, tuple(x[1] for x in fits),
                           prepared.n, dictionary)
