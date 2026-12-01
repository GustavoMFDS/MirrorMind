"""Workflow composition with controlled fixtures, without opening experiment labels."""
import json
from datetime import timedelta

import pytest
from pydantic import ValidationError

from mirrormind.domains.maintenance import policies, workflow
from mirrormind.domains.maintenance.contracts import EPOCH, DailyRecord
from mirrormind.domains.maintenance.report_contract import MaintenanceReport
from mirrormind.domains.maintenance.temporal import (
    CALIBRATION_ORIGINS,
    TEST_ORIGINS,
    origin_state,
    origin_states,
    target_label,
    target_labels,
)
from mirrormind.domains.maintenance.trace import canonical_digest


def fixture() -> tuple[DailyRecord, ...]:
    rows = []
    for asset in range(3):
        for day in range(182):
            boundary = EPOCH + timedelta(days=day + 1)
            rows.append(DailyRecord(asset_index=asset, day_index=day, start_age_days=asset + day,
                                    end_age_days=asset + day + 1, operating=True, failure=False,
                                    repair_due_start=False, repair_due_next=False, observed_at=boundary,
                                    available_at=boundary + timedelta(days=day % 3)))
    return tuple(rows)


def test_maintenance_batch_temporal_matches_single_asset() -> None:
    rows = fixture()
    for origin in (84, 91, 126, 175):
        states = origin_states(rows, origin)
        labels = target_labels(rows, origin)
        for asset in (0, 1, 2, 63):
            assert states[asset] == origin_state(rows, asset, origin)
            assert labels[asset] == target_label(rows, asset, origin)


def test_maintenance_phase_counts_all_frozen_pairs() -> None:
    rows = fixture()
    for origins, count in ((CALIBRATION_ORIGINS, 384), (TEST_ORIGINS, 512)):
        result = workflow.evaluate_phase(rows, origins)
        d = result["diagnostics"]
        assert d["total_pairs"] == count
        assert d["eligible"] + sum(n for _, n in d["abstentions"]) == count
        assert d["known_labels"] + d["unknown_labels"] == count
        assert d["scored_pairs"] <= min(d["eligible"], d["known_labels"])
        assert sum(b["count"] for b in d["candidate"]["reliability"]) == d["scored_pairs"]
        assert sum(b["count"] for b in d["pooled"]["reliability"]) == d["scored_pairs"]


def test_maintenance_forecasts_made_before_labels(monkeypatch: pytest.MonkeyPatch) -> None:
    calls = []
    original_fit, original_labels = workflow.fit_hazard, workflow.target_labels

    def fit(rows: tuple[DailyRecord, ...], origin: int):
        calls.append(("fit", origin))
        return original_fit(rows, origin)

    def labels(rows: tuple[DailyRecord, ...], origin: int):
        calls.append(("label", origin))
        return original_labels(rows, origin)

    monkeypatch.setattr(workflow, "fit_hazard", fit)
    monkeypatch.setattr(workflow, "target_labels", labels)
    workflow.evaluate_phase(fixture(), CALIBRATION_ORIGINS)
    assert calls == [("fit", o) for o in CALIBRATION_ORIGINS] + [("label", o) for o in CALIBRATION_ORIGINS]


def test_maintenance_workflow_rejects_nonfrozen_origins() -> None:
    with pytest.raises(ValueError, match="frozen"):
        workflow.evaluate_phase((), (1,))


def test_maintenance_report_replay_and_authority(monkeypatch: pytest.MonkeyPatch) -> None:
    # Hand-authored fixture replaces the actual generator only inside this test.
    rows = fixture()
    monkeypatch.setattr(workflow, "generate_history", lambda kind: rows)
    monkeypatch.setattr(workflow, "validate_history", lambda *args, **kwargs: None)
    monkeypatch.setattr(policies, "simulation_innovation", lambda *args: 2**64 - 1)
    first = workflow.report_bytes()
    assert first == workflow.report_bytes()
    report = json.loads(first)
    digest = report.pop("report_sha256")
    assert digest == canonical_digest(report)
    assert report["action_authorized"] is report["writes_performed"] is report["worldkernel_invoked"] is False
    assert report["human_review"] == "pending"
    assert [s["kind"] for s in report["studies"]] == ["fixed", "misspecified"]
    assert all("records" not in study for study in report["studies"])


def test_maintenance_report_contract_rejects_mutated_accounting(monkeypatch: pytest.MonkeyPatch) -> None:
    rows = fixture()
    monkeypatch.setattr(workflow, "generate_history", lambda kind: rows)
    monkeypatch.setattr(workflow, "validate_history", lambda *args, **kwargs: None)
    monkeypatch.setattr(policies, "simulation_innovation", lambda *args: 2**64 - 1)
    data = workflow.report_bytes()
    validated = MaintenanceReport.model_validate_json(data)
    assert validated.human_review == "pending"
    with pytest.raises(ValidationError):
        validated.human_review = "approved"
    for field, value in (("action_authorized", True), ("unexpected", 1), ("protocol_sha256", "0" * 64)):
        mutated = json.loads(data)
        mutated[field] = value
        mutated["report_sha256"] = canonical_digest({k: v for k, v in mutated.items() if k != "report_sha256"})
        with pytest.raises(ValidationError):
            MaintenanceReport.model_validate_json(json.dumps(mutated))
    mutated = json.loads(data)
    phase = mutated["studies"][0]["test_prequential"]["diagnostics"]
    phase["scored_pairs"] = 513
    mutated["report_sha256"] = canonical_digest({k: v for k, v in mutated.items() if k != "report_sha256"})
    with pytest.raises(ValidationError, match="denominator"):
        MaintenanceReport.model_validate_json(json.dumps(mutated))
