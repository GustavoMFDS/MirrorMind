"""Opt-in bounded chronological P6 temporal model pool."""

from dataclasses import dataclass
from math import fsum, isfinite

from mirrormind.core.binary_types import History, State
from mirrormind.domains.retail.census_joint_pool import JointLaw, Weights
from mirrormind.domains.retail.census_structural_residual import STATES
from mirrormind.domains.retail.census_temporal_context import (
    TRIPLE,
    WARMUP,
    _context,
    _context_masks,
    _features,
    _fit_prepared_context,
    _Prepared,
)
from mirrormind.domains.retail.census_temporal_functions import _predict_prepared_functions

WINDOWS = (24, 48, 96)
MAX_STATES = 144
EXPERT_NAMES = ("pair_context", "structured_triple", "triple_context")
METHOD_NAMES = EXPERT_NAMES + ("fixed_share",)
UNIFORM = (1 / 3,) * 3


@dataclass(frozen=True, slots=True)
class TemporalIssuance:
    target_index: int
    window_laws: tuple[tuple[JointLaw, ...], ...]
    window_weights: tuple[Weights, ...]
    pool_weights: Weights
    laws: tuple[JointLaw, ...]
    observed: State | None


@dataclass(frozen=True, slots=True)
class TemporalSequence:
    steps: tuple[TemporalIssuance, ...]
    windows: tuple[int, ...] = WINDOWS
    expert_names: tuple[str, ...] = EXPERT_NAMES
    method_names: tuple[str, ...] = METHOD_NAMES
    scope: str = "synthetic_temporal_pool_only"
    forecast_eligible: bool = False
    causal_identification: bool = False
    action_authorized: bool = False


def _check(values: Weights) -> None:
    if not values or any(not isfinite(v) or v <= 0 for v in values):
        raise ArithmeticError("invalid temporal probability support")
    if abs(fsum(values) - 1) > 1e-12:
        raise ArithmeticError("temporal probability mass mismatch")


def _mix(weights: Weights, laws: tuple[Weights, ...]) -> Weights:
    _check(weights)
    if len(weights) != len(laws):
        raise ArithmeticError("temporal weight count mismatch")
    for law in laws:
        _check(law)
    result = tuple(fsum(w*p for w, p in zip(weights, row, strict=True))
                   for row in zip(*laws, strict=True))
    _check(result)
    return result


def _share(weights: Weights, likelihoods: Weights) -> Weights:
    weighted = tuple(w*p for w, p in zip(weights, likelihoods, strict=True))
    total = fsum(weighted)
    if total <= 0 or any(not isfinite(v) or v <= 0 for v in weighted):
        raise ArithmeticError("invalid temporal likelihood")
    result = tuple((15/16)*v/total + 1/48 for v in weighted)
    _check(result)
    return result


@dataclass(frozen=True, slots=True)
class _RollingRows:
    # Low bit is oldest retained training row; never retain more than 96.
    n: int = 0
    masks: tuple[int, ...] = (0,) * 12
    targets: tuple[int, ...] = (0,) * 3

    def observe(self, current: tuple[int, ...], observed: State) -> "_RollingRows":
        cap = WINDOWS[-1]
        drop = int(self.n == cap)
        index = self.n - drop
        return _RollingRows(
            min(self.n + 1, cap),
            tuple((m >> drop) | (v << index)
                  for m, v in zip(self.masks, current, strict=True)),
            tuple((m >> drop) | (int(v == 1) << index)
                  for m, v in zip(self.targets, observed, strict=True)),
        )


def _prepare_window(rows: _RollingRows, n: int, here: tuple[int, ...]) -> _Prepared:
    if not 0 <= n <= rows.n:
        raise ArithmeticError("invalid rolling window size")
    drop = rows.n - n
    masks = tuple(m >> drop for m in rows.masks)
    return _Prepared(
        n,
        tuple(_context_masks(masks, n, h) for h in TRIPLE),
        here,
        tuple(m >> drop for m in rows.targets),
    )


def _window_laws(rows: _RollingRows, current: tuple[int, ...]) -> tuple[tuple[Weights, ...], ...]:
    cache: dict[int, tuple[Weights, ...]] = {}
    windows = []
    here = tuple(_context(current, h) for h in TRIPLE)
    for w in WINDOWS:
        n = min(rows.n, w)
        if n not in cache:
            prepared = _prepare_window(rows, n, here)
            laws = (
                _fit_prepared_context(prepared, dictionary="pair").pmf,
                _predict_prepared_functions(prepared, dictionary="triple"),
                _fit_prepared_context(prepared, dictionary="triple").pmf,
            )
            cache[n] = tuple(tuple(float(v) for _, v in law) for law in laws)
        windows.append(cache[n])
    return tuple(zip(*windows, strict=True))


def run_temporal_pool(history: History) -> TemporalSequence:
    """Issue from observed prefixes only; include a final unscored law."""
    if type(history) is not tuple or not WARMUP <= len(history) <= MAX_STATES or any(
        type(s) is not tuple or len(s) != 3
        or any(type(v) is not int or v not in (-1, 1) for v in s)
        for s in history
    ):
        raise ValueError("five to 144 observed three-axis binary states required")
    weights: tuple[Weights, ...] = (UNIFORM,) * 3
    pool: Weights = UNIFORM
    steps = []
    rows = _RollingRows()
    for t in range(WARMUP, len(history) + 1):
        current = _features(history, t)
        windows = _window_laws(rows, current)
        experts = tuple(_mix(w, laws) for w, laws in zip(weights, windows, strict=True))
        laws = experts + (_mix(pool, experts),)
        observed = history[t] if t < len(history) else None
        steps.append(TemporalIssuance(
            t,
            tuple(tuple(tuple(zip(STATES, law, strict=True)) for law in group)
                  for group in windows),
            weights, pool,
            tuple(tuple(zip(STATES, law, strict=True)) for law in laws),
            observed,
        ))
        if observed is not None:
            y = STATES.index(observed)
            weights = tuple(_share(w, tuple(law[y] for law in group))
                            for w, group in zip(weights, windows, strict=True))
            pool = _share(pool, tuple(law[y] for law in experts))
            rows = rows.observe(current, observed)
    return TemporalSequence(tuple(steps))
