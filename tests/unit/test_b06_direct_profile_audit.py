"""Synthetic timing diagnostics: no live Docker, WSL, or host query."""
import pytest
from test_b06_direct_cursor import METRICS, cycle, inspect, journal
from test_b06_direct_hcs import VM, event, raw

from scripts import prepare_b06_direct_profile_audit as audit
from scripts import prepare_b06_direct_supervisor as sup


def _timings():
    return [{"stage": stage, "elapsed_ns": pos+1, "returned": True}
            for pos, (stage, _) in enumerate(audit.INVENTORY)]


def _row():
    return {"timings": _timings(), "metric_ns": 500, "cycle_ns": 700,
            "finish_gap_ns": None, "accepted": True}


@pytest.mark.parametrize("mutation", [
    lambda r: r["timings"].pop(),
    lambda r: r["timings"].append(r["timings"][0]),
    lambda r: r["timings"][0].update(stage="guest"),
    lambda r: r["timings"][0].update(elapsed_ns=True),
    lambda r: r["timings"][0].update(elapsed_ns=-1),
    lambda r: r["timings"][0].update(returned=False),
    lambda r: r["timings"][-1].update(returned=False),
    lambda r: r["timings"][0].update(extra="payload"),
    lambda r: r.update(metric_ns=1),
    lambda r: r.update(metric_ns=None),
    lambda r: r.update(metric_ns=701),
    lambda r: r.update(cycle_ns=3_000_000_001),
    lambda r: r.update(finish_gap_ns=3_000_000_001),
])
def test_invalid_trace_refused(mutation):
    row = _row()
    mutation(row)
    with pytest.raises(ValueError):
        audit.audit_trace(**row)


def test_partial_and_absent_metrics():
    absent = audit.audit_trace([], None, 10, None, accepted=False)
    assert absent["metric_ns"] is None and absent["outside_metric_ns"] is None
    partial = _timings()[:4]
    partial[-1]["returned"] = False
    result = audit.audit_trace(partial, 100, 200, None, accepted=False)
    assert not result["trace_complete"] and not result["all_returned"]
    assert result["unmeasured_metric_ns"] == 90


def test_aggregate_30_complete_traces():
    rows = [_row() for _ in range(30)]
    for i, row in enumerate(rows[1:], 1):
        row["finish_gap_ns"] = 700+i
        row["timings"][0]["elapsed_ns"] = i+1
    result = audit.aggregate(rows)
    assert result["cycles"] == 30 and len(result["stages"]) == 26
    assert result["stages"][0]["p95_ns"] == 29
    assert result["stages"][0]["max_ns"] == 30
    assert result["finish_gap_ns"]["count"] == 29
    assert result["stages"][0]["stage"] == result["stages"][2]["stage"]
    assert result["stages"][0]["position"] != result["stages"][2]["position"]
    assert not result["operational_release"]
    assert audit.aggregate(rows[:1])["finish_gap_ns"] is None


@pytest.mark.parametrize("kind", ["empty", "too_many", "refusal", "first_gap", "later_gap"])
def test_aggregate_inventory_refused(kind):
    rows = [_row(), _row() | {"finish_gap_ns": 701}]
    if kind == "empty":
        rows = []
    elif kind == "too_many":
        rows = rows*16
    elif kind == "refusal":
        rows[1]["accepted"] = False
    elif kind == "first_gap":
        rows[0]["finish_gap_ns"] = 700
    else:
        rows[1]["finish_gap_ns"] = None
    with pytest.raises(ValueError):
        audit.aggregate(rows)


def _session(tmp_path, monkeypatch):
    j = journal(tmp_path)
    c = cycle(j)
    session = sup.ProfileSession(c)
    ticks = iter(range(0, 200_000, 500))
    monkeypatch.setattr(sup, "_profile_clock", lambda: next(ticks))
    return j, session


def _measure(deadline, timings):
    assert deadline > 0 and not timings
    timings.extend(_timings())
    return METRICS


def test_session_preserves_journal_and_caps_attempts(tmp_path, monkeypatch):
    j, session = _session(tmp_path, monkeypatch)
    now = [1]
    for i in range(30):
        now[0] += 100
        result = session.run(lambda *_: raw(), _measure, clock=lambda: now[0])
        assert result["persisted_records"] == 2*(i+1)
        assert not result["execution_authorized"]
    assert inspect(j)["accepted"] == 30
    assert session.stopped and session.aggregate()["audited_successes"] == 30
    assert session.records[0]["trace"]["finish_gap_ns"] is None
    assert session.records[1]["trace"]["finish_gap_ns"] == 2000
    snapshot = session.records
    snapshot[0]["trace"]["stages"].clear()
    assert len(session.records[0]["trace"]["stages"]) == 26
    with pytest.raises(ValueError, match="stopped"):
        session.run(lambda *_: pytest.fail("collect"), _measure)


def test_session_refusal_before_metric(tmp_path, monkeypatch):
    j, session = _session(tmp_path, monkeypatch)
    data = raw([event(11135, VM, request="Remove",
                      resource="VirtualMachine/Devices/Scsi/0/Attachments/3")])
    with pytest.raises(ValueError):
        session.run(lambda *_: data, lambda *_: pytest.fail("metric dispatch"), clock=lambda: 1)
    assert session.stopped and inspect(j)["terminal"]
    row = session.records[0]
    assert row["audit"] == "PASS" and not row["reported_accepted"]
    assert row["trace"]["metric_ns"] is None and not row["trace"]["stages"]
    assert session.aggregate()["summary"] is None


def test_session_partial_exception_preserved(tmp_path, monkeypatch):
    j, session = _session(tmp_path, monkeypatch)
    def measure(_, timings):
        timings.extend(_timings()[:4])
        timings[-1]["returned"] = False
        raise OSError("secret fixture")
    with pytest.raises(ValueError):
        session.run(lambda *_: raw(), measure, clock=lambda: 1)
    assert session.stopped and inspect(j)["terminal"]
    assert len(session.records[0]["trace"]["stages"]) == 4
    assert not session.records[0]["trace"]["all_returned"]
    assert "secret fixture" not in str(session.records)


def test_session_invalid_trace_preserves_acceptance_and_stops(tmp_path, monkeypatch):
    j, session = _session(tmp_path, monkeypatch)
    def measure(_, timings):
        timings.append({"stage": "untrusted payload"})
        return METRICS
    result = session.run(lambda *_: raw(), measure, clock=lambda: 1)
    assert result["persisted_records"] == 2 and inspect(j)["accepted"] == 1
    assert session.records == [{"reported_accepted": True, "audit": "REFUSED", "journal_records": 2}]
    assert session.stopped and session.aggregate()["summary"] is None
    with pytest.raises(ValueError, match="stopped"):
        session.run(lambda *_: pytest.fail("collect"), _measure)


def test_session_late_metric_preserves_refusal(tmp_path, monkeypatch):
    j, session = _session(tmp_path, monkeypatch)
    now = [1]
    def measure(_, timings):
        timings.extend(_timings())
        now[0] = 3_000_000_002
        return METRICS
    with pytest.raises(ValueError):
        session.run(lambda *_: raw(), measure, clock=lambda: now[0])
    assert session.stopped and inspect(j)["terminal"]
    assert not session.records[0]["reported_accepted"]
    assert session.records[0]["trace"]["trace_complete"]


def test_session_keeps_audited_prefix_after_refusal(tmp_path, monkeypatch):
    j, session = _session(tmp_path, monkeypatch)
    session.run(lambda *_: raw(), _measure, clock=lambda: 1)
    with pytest.raises(ValueError):
        session.run(lambda *_: raw(), lambda *_: None, clock=lambda: 2)
    summary = session.aggregate()
    assert inspect(j)["accepted"] == 1 and inspect(j)["terminal"]
    assert summary["attempts"] == 2 and summary["audited_successes"] == 1
    assert summary["stopped"] and summary["summary"]["cycles"] == 1


def test_session_refuses_external_journal_progress(tmp_path, monkeypatch):
    j = journal(tmp_path)
    c = cycle(j)
    session = sup.ProfileSession(c)
    sup.run_cycle(c, lambda *_: raw(), lambda _: METRICS, clock=lambda: 1)
    monkeypatch.setattr(sup, "_profile_clock", lambda: pytest.fail("clock read"))
    with pytest.raises(ValueError, match="journal count changed"):
        session.run(lambda *_: pytest.fail("collect"), _measure)
    assert session.stopped and not session.records
    assert inspect(j)["accepted"] == 1


def test_session_late_diagnostic_does_not_rewrite_journal(tmp_path, monkeypatch):
    j = journal(tmp_path)
    session = sup.ProfileSession(cycle(j))
    ticks = iter((0, 100, 600, 3_000_000_001))
    monkeypatch.setattr(sup, "_profile_clock", lambda: next(ticks))
    result = session.run(lambda *_: raw(), _measure, clock=lambda: 1)
    assert result["persisted_records"] == 2 and inspect(j)["accepted"] == 1
    assert session.stopped and session.records[0]["audit"] == "REFUSED"
    assert session.aggregate()["audited_successes"] == 0
