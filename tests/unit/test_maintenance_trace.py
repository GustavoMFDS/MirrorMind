"""Local provenance regressions with controlled fictional observations."""
from datetime import timedelta

import pytest
from pydantic import ValidationError

from mirrormind.core.decision_trace import DecisionTraceV2
from mirrormind.domains.maintenance import policies
from mirrormind.domains.maintenance.contracts import EPOCH, DailyRecord
from mirrormind.domains.maintenance.trace import ENGINE, canonical_digest, trace_policy_study


def fixture() -> tuple[DailyRecord, ...]:
    rows = []
    for asset in range(3):
        for day in range(126):
            boundary = EPOCH + timedelta(days=day + 1)
            rows.append(DailyRecord(asset_index=asset, day_index=day, start_age_days=asset + day,
                                    end_age_days=asset + day + 1, operating=True, failure=False,
                                    repair_due_start=False, repair_due_next=False, observed_at=boundary,
                                    available_at=boundary))
    return tuple(rows)


def test_maintenance_trace_identifies_selected_simulator(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(policies, "simulation_innovation", lambda *args: 2**64 - 1)
    trace, report = trace_policy_study("fixed", fixture())
    assert len(trace.outcomes) == 3 and len(trace.forecasts) == 3
    assert len(trace.execution_evidence) == 1
    execution = trace.execution_evidence[0]
    assert execution.engine_contract_ref == ENGINE
    assert execution.role == "selected_output"
    assert execution.result_sha256 == report["comparison_sha256"] == canonical_digest(report["comparison"])
    assert all(o.execution_evidence_refs == (execution.execution_id,) for o in trace.outcomes)
    assert trace.human_review.status == "pending"
    assert report["action_authorized"] is report["writes_performed"] is report["worldkernel_invoked"] is False
    assert DecisionTraceV2.model_validate_json(trace.model_dump_json()).result_sha256 == trace.result_sha256


def test_maintenance_trace_replays_and_excludes_future(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(policies, "simulation_innovation", lambda *args: 2**64 - 1)
    rows = fixture()
    boundary = EPOCH + timedelta(days=127)
    future = DailyRecord(asset_index=0, day_index=126, start_age_days=126, end_age_days=127,
                         operating=True, failure=True, repair_due_start=False, repair_due_next=True,
                         observed_at=boundary, available_at=boundary)
    a, ra = trace_policy_study("fixed", rows)
    b, rb = trace_policy_study("fixed", (*rows, future))
    assert a.result_sha256 == b.result_sha256 and ra == rb
    assert a.model_dump_json() == b.model_dump_json()
    assert all(e.available_at <= a.cutoff_at for e in a.evidence)


def test_maintenance_trace_abstains_without_fake_forecast() -> None:
    trace, report = trace_policy_study("fixed", ())
    assert not trace.forecasts and not trace.outcomes and not trace.execution_evidence
    assert report["comparison"]["abstained"]
    assert trace.human_review.status == "pending"


def test_maintenance_trace_keeps_fallback_when_forecasts_unavailable(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(policies, "simulation_innovation", lambda *args: 2**64 - 1)
    row = fixture()[125]
    trace, report = trace_policy_study("fixed", (row,))
    assert not trace.forecasts and not trace.outcomes and not trace.execution_evidence
    assert report["trace_outcomes_omitted"]
    assert len(report["comparison"]["runs"]) == 32
    assert any(g.gap_id == "gap-risk-abstention" for g in trace.missing_evidence)


def test_maintenance_trace_rejects_forged_execution_link(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(policies, "simulation_innovation", lambda *args: 2**64 - 1)
    trace, _ = trace_policy_study("fixed", fixture())
    data = trace.model_dump(mode="json")
    data["outcomes"][0]["execution_evidence_refs"] = ["missing"]
    with pytest.raises(ValidationError, match="unknown execution"):
        DecisionTraceV2.model_validate(data)
