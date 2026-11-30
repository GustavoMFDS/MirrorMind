"""Bounded chronological multiscale structural residual learning."""

from dataclasses import dataclass
from math import fsum, isfinite

from mirrormind.domains.retail.census_joint_pool import JointLaw, Weights
from mirrormind.domains.retail.census_modular import History, State
from mirrormind.domains.retail.census_structural_residual import (
    STATES,
    StructuralResidual,
    fit_structural_residual,
)

WINDOWS = (12, 24, 48, 96)
MAX_STATES = 144
UNIFORM = (0.25,) * 4


@dataclass(frozen=True, slots=True)
class StructuralIssuance:
    target_index: int
    windows: tuple[StructuralResidual, ...]
    weights: Weights
    pmf: JointLaw
    observed: State | None


@dataclass(frozen=True, slots=True)
class StructuralMultiscale:
    dictionary: str
    strategy: str
    steps: tuple[StructuralIssuance, ...]
    scope: str = "synthetic_structural_multiscale_only"
    forecast_eligible: bool = False
    causal_identification: bool = False
    action_authorized: bool = False


def _window_fits(history: History, dictionary: str) -> tuple[StructuralResidual, ...]:
    # Equal available suffix lengths are exactly the same model, not independent fits.
    cached: dict[int, StructuralResidual] = {}
    fits = []
    for window in WINDOWS:
        size = min(len(history), window + 1)
        if size not in cached:
            cached[size] = fit_structural_residual(history[-size:], dictionary=dictionary)
        fits.append(cached[size])
    return tuple(fits)


def _check_weights(weights: Weights) -> None:
    if len(weights) != 4 or any(not isfinite(w) or w <= 0 for w in weights):
        raise ArithmeticError("invalid positive multiscale weights")
    if abs(fsum(weights) - 1) > 1e-12:
        raise ArithmeticError("multiscale weights do not normalize")


def run_structural_multiscale(
    history: History, *, dictionary: str, strategy: str
) -> StructuralMultiscale:
    """Issue then observe on a bounded prefix, with a final unscored prediction."""
    if type(dictionary) is not str or dictionary not in ("parity", "expanded"):
        raise ValueError("explicit parity or expanded dictionary required")
    if type(strategy) is not str or strategy not in ("equal", "fixed_share"):
        raise ValueError("explicit equal or fixed_share strategy required")
    if type(history) is not tuple or not 1 <= len(history) <= MAX_STATES or any(
        type(s) is not tuple or len(s) != 3
        or any(type(v) is not int or v not in (-1, 1) for v in s)
        for s in history
    ):
        raise ValueError("one to 144 observed three-axis binary states required")
    weights: Weights = UNIFORM
    steps = []
    for t in range(1, len(history) + 1):
        fits = _window_fits(history[:t], dictionary)
        laws = tuple(tuple(float(p) for _, p in fit.pmf) for fit in fits)
        pmf = tuple((s, fsum(w * law[i] for w, law in zip(weights, laws, strict=True)))
                    for i, s in enumerate(STATES))
        _check_weights(weights)
        if any(not isfinite(p) or p <= 0 for _, p in pmf) or (
            abs(fsum(p for _, p in pmf) - 1) > 1e-12
        ):
            raise ArithmeticError("multiscale predictive support or mass mismatch")
        target = history[t] if t < len(history) else None
        steps.append(StructuralIssuance(t, fits, weights, pmf, target))
        if target is not None and strategy == "fixed_share":
            i = STATES.index(target)
            weighted = tuple(w * law[i] for w, law in zip(weights, laws, strict=True))
            total = fsum(weighted)
            if total <= 0:
                raise ArithmeticError("multiscale target has no likelihood")
            weights = tuple((15 / 16) * w / total + 1 / 64 for w in weighted)
    return StructuralMultiscale(dictionary, strategy, tuple(steps))
