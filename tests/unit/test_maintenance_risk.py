"""Arithmetic and temporal mutation regressions with hand-authored inputs."""
from datetime import timedelta
from math import prod

import pytest

from mirrormind.domains.maintenance.contracts import EPOCH, DailyRecord
from mirrormind.domains.maintenance.metrics import diagnostics
from mirrormind.domains.maintenance.risk import (
    HazardFit,
    RiskEstimate,
    fit_hazard,
    forecast_asset,
    risk_for_age,
)


def test_maintenance_hazard_risk_matches_survival_product() -> None:
    fit = HazardFit((100, 100, 100), (1, 5, 9))
    assert fit.pooled_hazard == 16 / 302
    result = risk_for_age(fit, 28)
    expected = 1 - prod([1 - fit.band_hazard(0)] * 2 + [1 - fit.band_hazard(1)] * 5)
    assert result.risk == pytest.approx(expected)
    assert result.pooled_risk == pytest.approx(1 - (1 - 16 / 302) ** 7)
    assert result.reason is None


def test_maintenance_exposure_minimums_and_baseline_only() -> None:
    assert risk_for_age(HazardFit((99, 0, 0), (0, 0, 0)), 0).reason == "global_exposure_insufficient"
    result = risk_for_age(HazardFit((100, 29, 0), (1, 0, 0)), 28)
    assert result.risk is None and result.pooled_risk is not None
    assert result.reason == "required_band_exposure_insufficient"
    assert risk_for_age(HazardFit((100, 30, 0), (1, 0, 0)), 28).risk is not None


def row(day: int, *, delay: int = 0, failure: bool = False) -> DailyRecord:
    boundary = EPOCH + timedelta(days=day + 1)
    return DailyRecord(asset_index=0, day_index=day, start_age_days=day, end_age_days=day + 1,
                       operating=True, failure=failure, repair_due_start=False, repair_due_next=failure,
                       observed_at=boundary, available_at=boundary + timedelta(days=delay))


def test_maintenance_fit_filters_both_clocks_before_counting() -> None:
    records = (row(0), row(1, delay=2), row(2, failure=True))
    assert fit_hazard(records, 2) == HazardFit((1, 0, 0), (0, 0, 0))
    assert fit_hazard(records, 2) == fit_hazard((row(0), row(1, delay=2), row(2)), 2)
    assert forecast_asset(records, 0, 2).reason == "origin_record_missing_or_late"
    assert forecast_asset(records, 0, 1).reason == "global_exposure_insufficient"


def test_maintenance_matched_scores_and_denominators() -> None:
    pairs = ((RiskEstimate(.1, .2, None), 1), (RiskEstimate(.4, .3, None), 0),
             (RiskEstimate(.5, .2, None), None),
             (RiskEstimate(None, .1, "required_band_exposure_insufficient"), 1))
    result = diagnostics(pairs)
    assert (result.total_pairs, result.eligible, result.known_labels, result.unknown_labels, result.scored_pairs, result.baseline_only_eligible) == (4, 3, 3, 1, 2, 1)
    assert result.candidate.brier == pytest.approx((.9**2 + .4**2) / 2)
    assert result.pooled.brier == pytest.approx((.8**2 + .3**2) / 2)
    assert sum(b.count for b in result.candidate.reliability) == 2
    assert result.candidate.reliability[2].count == 1
    assert result.candidate.reliability[4].count == 1


def test_maintenance_empty_scores_and_log_loss_endpoints() -> None:
    empty = diagnostics(())
    assert empty.candidate.brier is None and empty.pooled.log_loss is None
    assert all(b.mean_risk is None for b in empty.candidate.reliability)
    result = diagnostics(((RiskEstimate(0., 1., None), 1),))
    assert result.candidate.brier == 1
    assert result.candidate.log_loss == pytest.approx(27.6310211159)
    assert result.pooled.reliability[-1].count == 1


@pytest.mark.parametrize("risk", [float("nan"), float("inf"), -0.1, 1.1, True])
def test_maintenance_rejects_invalid_probabilities(risk: float) -> None:
    with pytest.raises(ValueError):
        diagnostics(((RiskEstimate(risk, .2, None), 0),))
