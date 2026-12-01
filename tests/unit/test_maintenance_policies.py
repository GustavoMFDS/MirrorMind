"""Paired accounting and boundary regressions without opening experimental outcomes."""
from datetime import timedelta

import pytest

from mirrormind.domains.maintenance import policies
from mirrormind.domains.maintenance.contracts import EPOCH, DailyRecord
from mirrormind.domains.maintenance.policies import (
    InitialAsset,
    compare_policies,
    simulate_pair,
    simulation_innovation,
)
from mirrormind.domains.maintenance.risk import HazardFit

LOW = HazardFit((100, 100, 100), (0, 0, 0))
HIGH = HazardFit((100, 100, 100), (30, 30, 30))
EMPTY = HazardFit((0, 0, 0), (0, 0, 0))


def test_maintenance_policy_hash_vector() -> None:
    assert simulation_innovation("fixed", 0, 0, 126) == 13364808479620980714
    assert simulation_innovation("fixed", 0, 0, 126) != simulation_innovation("fixed", 1, 0, 126)


def test_maintenance_policies_share_innovations_without_sharing_state(monkeypatch: pytest.MonkeyPatch) -> None:
    calls: list[tuple[str, int, int, int]] = []

    def draw(kind: str, replication: int, asset_index: int, day: int) -> int:
        calls.append((kind, replication, asset_index, day))
        return 2**64 - 1

    monkeypatch.setattr(policies, "simulation_innovation", draw)
    assets = (InitialAsset(0, 1), InitialAsset(1, 2))
    run = simulate_pair("fixed", assets, LOW, 0, days=3)
    assert calls[:6] == calls[6:12] == calls[12:18]
    assert run.corrective_only == run.age_scheduled == run.risk_threshold
    assert run.corrective_only.operating_days == 6
    assert assets == (InitialAsset(0, 1), InitialAsset(1, 2))
    assert run == simulate_pair("fixed", assets, LOW, 0, days=3)


def test_maintenance_failure_at_horizon_not_charged_as_repair(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(policies, "simulation_innovation", lambda *args: 0)
    one = simulate_pair("fixed", (InitialAsset(0, 0),), LOW, 0, days=1).corrective_only
    assert (one.failures, one.pending_repairs, one.corrective_days, one.cost_units) == (1, 1, 0, 0)
    two = simulate_pair("fixed", (InitialAsset(0, 0),), LOW, 0, days=2).corrective_only
    assert (two.failures, two.pending_repairs, two.corrective_days, two.cost_units) == (1, 0, 1, 64)
    assert two.availability == 0.5
    assert two.unplanned_downtime_hours == 24


def test_maintenance_preventive_guard_and_independent_reset(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(policies, "simulation_innovation", lambda *args: 2**64 - 1)
    run = simulate_pair("fixed", (InitialAsset(0, 60),), HIGH, 0, days=3)
    assert run.corrective_only.operating_days == 3
    assert run.age_scheduled.planned_days == 1
    assert run.risk_threshold.planned_days == 2
    assert run.risk_threshold.operating_days == 1
    assert run.age_scheduled.cost_units == 34
    assert run.cost_deltas == (34, 68)


def test_maintenance_repair_priority_over_risk_policy(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(policies, "simulation_innovation", lambda *args: 0)
    run = simulate_pair("fixed", (InitialAsset(0, 0),), HIGH, 0, days=2)
    assert run.risk_threshold.failures == 1
    assert run.risk_threshold.corrective_days == 1
    assert run.risk_threshold.planned_days == 0


def test_maintenance_risk_abstention_falls_back(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(policies, "simulation_innovation", lambda *args: 2**64 - 1)
    run = simulate_pair("misspecified", (InitialAsset(0, 60),), EMPTY, 0, days=2)
    assert run.risk_threshold.risk_abstentions == 2
    assert run.risk_threshold.planned_days == 0
    assert run.risk_threshold.operating_days == run.corrective_only.operating_days == 2


def test_maintenance_empty_selection_abstains() -> None:
    result = compare_policies("fixed", ())
    assert result.abstained and not result.runs
    assert result.excluded_missing_or_late == 64


def test_maintenance_selection_is_as_of_and_fit_frozen(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(policies, "simulation_innovation", lambda *args: 2**64 - 1)
    boundary = EPOCH + timedelta(days=126)

    def row(asset: int, *, delay: int = 0, failure: bool = False) -> DailyRecord:
        return DailyRecord(asset_index=asset, day_index=125, start_age_days=10, end_age_days=11,
                           operating=True, failure=failure, repair_due_start=False, repair_due_next=failure,
                           observed_at=boundary, available_at=boundary + timedelta(days=delay))

    prefix = (row(0), row(1, delay=1), row(2, failure=True))
    future = DailyRecord(asset_index=0, day_index=126, start_age_days=11, end_age_days=12,
                         operating=True, failure=True, repair_due_start=False, repair_due_next=True,
                         observed_at=boundary + timedelta(days=1), available_at=boundary + timedelta(days=1))
    result = compare_policies("fixed", prefix)
    assert result == compare_policies("fixed", (*prefix, future))
    assert result.selected == (InitialAsset(0, 11),)
    assert (result.excluded_missing_or_late, result.excluded_repair_due) == (62, 1)
    assert result.fit == HazardFit((2, 0, 0), (1, 0, 0))
    assert len(result.runs) == 32
    assert all(r.risk_threshold.risk_abstentions == 28 for r in result.runs)


@pytest.mark.parametrize("days", [0, 29, True])
def test_maintenance_simulator_rejects_bad_horizon(days: int) -> None:
    with pytest.raises(ValueError):
        simulate_pair("fixed", (InitialAsset(0, 0),), LOW, 0, days=days)


def test_maintenance_simulator_rejects_duplicate_assets() -> None:
    with pytest.raises(ValueError):
        simulate_pair("fixed", (InitialAsset(0, 0), InitialAsset(0, 0)), LOW, 0)
