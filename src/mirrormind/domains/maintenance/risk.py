"""Frozen synthetic first-failure estimator; no learned hyperparameters."""
from __future__ import annotations

from dataclasses import dataclass
from math import prod
from typing import Literal

from mirrormind.domains.maintenance.contracts import ASSETS, DAYS, MAX_AGE, DailyRecord
from mirrormind.domains.maintenance.temporal import as_of_records, origin_state

RiskReason = Literal["origin_record_missing_or_late", "repair_due", "global_exposure_insufficient", "required_band_exposure_insufficient"]


def age_band(exposure_day: int) -> int:
    if type(exposure_day) is not int or not 1 <= exposure_day <= MAX_AGE:
        raise ValueError("invalid exposure day")
    return 0 if exposure_day <= 30 else 1 if exposure_day <= 60 else 2


@dataclass(frozen=True, slots=True)
class HazardFit:
    exposures: tuple[int, int, int]
    failures: tuple[int, int, int]

    def __post_init__(self) -> None:
        if not isinstance(self.exposures, tuple) or not isinstance(self.failures, tuple) or len(self.exposures) != 3 or len(self.failures) != 3:
            raise ValueError("three immutable bands required")
        for e, f in zip(self.exposures, self.failures, strict=True):
            if type(e) is not int or type(f) is not int or not 0 <= f <= e:
                raise ValueError("invalid exposure/failure counts")
        if sum(self.exposures) > ASSETS * DAYS:
            raise ValueError("exposure budget exceeded")

    @property
    def pooled_hazard(self) -> float:
        return (sum(self.failures) + 1) / (sum(self.exposures) + 2)

    def band_hazard(self, band: int) -> float:
        if type(band) is not int or not 0 <= band < 3:
            raise ValueError("invalid age band")
        return (self.failures[band] + 30 * self.pooled_hazard) / (self.exposures[band] + 30)


@dataclass(frozen=True, slots=True)
class RiskEstimate:
    risk: float | None
    pooled_risk: float | None
    reason: RiskReason | None


def fit_hazard(records: tuple[DailyRecord, ...], origin_day: int) -> HazardFit:
    """Re-fit solely from the observed and available prefix at this origin."""
    exposures = [0, 0, 0]
    failures = [0, 0, 0]
    for row in as_of_records(records, origin_day):
        if row.operating:
            b = age_band(row.start_age_days + 1)
            exposures[b] += 1
            failures[b] += int(row.failure)
    return HazardFit((exposures[0], exposures[1], exposures[2]), (failures[0], failures[1], failures[2]))


def risk_for_age(fit: HazardFit, age_days: int) -> RiskEstimate:
    """Seven-day point risk conditional on continuous exposure; no interval claim."""
    if type(age_days) is not int or not 0 <= age_days <= MAX_AGE - 7:
        raise ValueError("invalid forecast age")
    if sum(fit.exposures) < 100:
        return RiskEstimate(None, None, "global_exposure_insufficient")
    pooled = 1 - (1 - fit.pooled_hazard) ** 7
    bands = tuple(age_band(age_days + day) for day in range(1, 8))
    if any(fit.exposures[b] < 30 for b in bands):
        return RiskEstimate(None, pooled, "required_band_exposure_insufficient")
    risk = 1 - prod(1 - fit.band_hazard(b) for b in bands)
    return RiskEstimate(risk, pooled, None)


def forecast_asset(records: tuple[DailyRecord, ...], asset_index: int, origin_day: int) -> RiskEstimate:
    """Convenience single-asset forecast, with fit and state at the same cutoff."""
    state = origin_state(records, asset_index, origin_day)
    if state.reason is not None:
        return RiskEstimate(None, None, state.reason)
    assert state.age_days is not None
    return risk_for_age(fit_hazard(records, origin_day), state.age_days)
