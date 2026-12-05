"""Durable profile diagnostics with synthetic acquisition only."""
import json
import subprocess
import sys
from pathlib import Path

import pytest
from test_b06_direct_cursor import GEN, METRICS, cycle, inspect, journal
from test_b06_direct_hcs import CURSOR, VM, event, raw
from test_b06_direct_image import plan
from test_b06_direct_profile_audit import _measure, _timings

from scripts import prepare_b06_direct_cursor as cur
from scripts import prepare_b06_direct_image as direct
from scripts import prepare_b06_direct_profile_journal as diag
from scripts import prepare_b06_direct_supervisor as sup


def _session(tmp_path, monkeypatch):
    j = journal(tmp_path)
    s = diag.DurableProfileSession(cycle(j))
    ticks = iter(range(0, 200_000, 500))
    monkeypatch.setattr(sup, "_profile_clock", lambda: next(ticks))
    return j, s


def _inspect(s):
    return diag.inspect(s.path, s.cursor_header, direct._hash(s.header))


def test_30_attempts_reconciled_with_cursor(tmp_path, monkeypatch):
    j, s = _session(tmp_path, monkeypatch)
    for i in range(30):
        def collect(*_):
            assert _inspect(s)["pending"]
            assert inspect(j)["pending"]
            return raw()
        result = s.run(collect, _measure, clock=lambda i=i: i+1)
        assert result["persisted_records"] == 2*(i+1)
        assert _inspect(s)["cursor_accepted"] == i+1
    state = _inspect(s)
    assert state["records"] == 60 and not state["pending"] and state["terminal"]
    assert state["summary"]["cycles"] == 30
    assert state["summary"]["finish_gap_ns"]["count"] == 29
    assert not state["resume_authorized"] and not state["execution_authorized"]
    assert s.stopped and len(list(s.path.iterdir())) == 61
    with pytest.raises(ValueError, match="stopped"):
        s.run(lambda *_: pytest.fail("collect"), _measure)


def test_refusal_before_measure_preserved(tmp_path, monkeypatch):
    j, s = _session(tmp_path, monkeypatch)
    data = raw([event(11135, VM, request="Remove",
                      resource="VirtualMachine/Devices/Scsi/0/Attachments/3")])
    with pytest.raises(ValueError):
        s.run(lambda *_: data, lambda *_: pytest.fail("measure"), clock=lambda: 1)
    state = _inspect(s)
    assert state["terminal"] and state["cursor_terminal"] and not state["pending"]
    assert state["cursor_accepted"] == 0 and state["summary"] is None
    assert state["completed"][0]["input"]["metric_ns"] is None
    assert inspect(j)["terminal"]


def test_partial_trace_preserved_without_exception_payload(tmp_path, monkeypatch):
    j, s = _session(tmp_path, monkeypatch)
    def measure(_, timings):
        timings.extend(_timings()[:4])
        timings[-1]["returned"] = False
        raise OSError("private payload")
    with pytest.raises(ValueError):
        s.run(lambda *_: raw(), measure, clock=lambda: 1)
    state = _inspect(s)
    assert state["terminal"] and inspect(j)["terminal"]
    assert len(state["completed"][0]["input"]["timings"]) == 4
    assert "private payload" not in (s.path / "0002.json").read_text()


def test_audit_failure_preserves_cursor_acceptance(tmp_path, monkeypatch):
    j, s = _session(tmp_path, monkeypatch)
    def measure(_, timings):
        timings.append({"stage": "private payload"})
        return METRICS
    s.run(lambda *_: raw(), measure, clock=lambda: 1)
    state = _inspect(s)
    assert s.stopped and state["terminal"] and state["cursor_accepted"] == 1
    assert state["completed"] == [{"reported_accepted": True, "audit": "REFUSED", "input": None}]
    assert state["summary"] is None and inspect(j)["accepted"] == 1
    assert "private payload" not in (s.path / "0002.json").read_text()


@pytest.mark.parametrize("phase", ["intent", "complete"])
def test_write_failure_stops_without_rewriting_cursor(tmp_path, monkeypatch, phase):
    j, s = _session(tmp_path, monkeypatch)
    original = diag._write
    def fail(path, row):
        if row.get("phase") == phase:
            raise OSError("fixture write failure")
        return original(path, row)
    monkeypatch.setattr(diag, "_write", fail)
    calls = []
    with pytest.raises(OSError):
        s.run(lambda *_: calls.append("collect") or raw(), _measure, clock=lambda: 1)
    state = _inspect(s)
    assert s.stopped
    assert state["pending"] == (phase == "complete")
    assert state["cursor_accepted"] == (phase == "complete")
    assert len(calls) == (2 if phase == "complete" else 0)
    assert inspect(j)["accepted"] == state["cursor_accepted"]
    with pytest.raises(ValueError, match="stopped"):
        s.run(lambda *_: pytest.fail("collect"), _measure)


def test_cursor_write_failure_leaves_diagnostic_pending(tmp_path, monkeypatch):
    j, s = _session(tmp_path, monkeypatch)
    original = cur._write
    def fail(path, row):
        if row.get("phase") == "accept":
            raise OSError("fixture")
        return original(path, row)
    monkeypatch.setattr(cur, "_write", fail)
    with pytest.raises(ValueError, match="cursor writer uncertain"):
        s.run(lambda *_: raw(), _measure, clock=lambda: 1)
    state = _inspect(s)
    assert state["pending"] and state["cursor_pending"]
    assert state["cursor_count"] == 1 and not state["completed"]
    assert s.stopped and j.poisoned


@pytest.mark.parametrize("mutation", ["extra", "partial", "digest", "cursor"])
def test_tampering_refused_before_new_dispatch(tmp_path, monkeypatch, mutation):
    j, s = _session(tmp_path, monkeypatch)
    s.run(lambda *_: raw(), _measure, clock=lambda: 1)
    p = s.path / "0002.json"
    if mutation == "extra":
        (s.path / "unexpected").write_bytes(b"x")
    elif mutation == "partial":
        p.write_bytes(b'{"phase":')
    elif mutation == "digest":
        row = json.loads(p.read_bytes())
        row["cursor_digest"] = "0"*64
        p.write_bytes(cur._canonical(row))
    else:
        p = j.path / "0002.json"
        row = json.loads(p.read_bytes())
        row["evidence"] = "0"*64
        p.write_bytes(cur._canonical(row))
    with pytest.raises(ValueError):
        _inspect(s)
    with pytest.raises(ValueError):
        s.run(lambda *_: pytest.fail("collect"), _measure, clock=lambda: 2)
    assert s.stopped


def test_external_cursor_advance_refused(tmp_path, monkeypatch):
    j = journal(tmp_path)
    c = cycle(j)
    s = diag.DurableProfileSession(c)
    sup.run_cycle(c, lambda *_: raw(), lambda _: METRICS, clock=lambda: 1)
    with pytest.raises(ValueError, match="outside diagnostic intent"):
        _inspect(s)
    with pytest.raises(ValueError, match="outside diagnostic intent"):
        s.run(lambda *_: pytest.fail("collect"), _measure, clock=lambda: 2)
    assert s.stopped


def test_exclusive_directory_and_header_pin(tmp_path, monkeypatch):
    _, s = _session(tmp_path, monkeypatch)
    with pytest.raises(FileExistsError):
        diag.DurableProfileSession(s.profile._cycle)
    with pytest.raises(ValueError, match="pin"):
        diag.inspect(s.path, s.cursor_header, "0"*64)


@pytest.mark.parametrize("where", ["during_metric", "after_cursor_accept"])
def test_abrupt_process_exit_leaves_pending(tmp_path, where):
    source = """
import os, sys
from pathlib import Path
sys.path.insert(0, str(Path.cwd()/'tests'/'unit'))
from test_b06_direct_cursor import journal,cycle
from test_b06_direct_hcs import raw
from test_b06_direct_profile_audit import _measure
from scripts import prepare_b06_direct_profile_journal as d
from scripts import prepare_b06_direct_supervisor as s
j=journal(Path(sys.argv[1]))
p=d.DurableProfileSession(cycle(j))
ticks=iter(range(0,20000,500))
s._profile_clock=lambda: next(ticks)
if sys.argv[2]=='after_cursor_accept':
    p._complete=lambda: os._exit(73)
    p.run(lambda *_: raw(), _measure, clock=lambda: 1)
else:
    p.run(lambda *_: raw(), lambda *_: os._exit(73), clock=lambda: 1)
"""
    child = subprocess.run([sys.executable, "-c", source, str(tmp_path), where],
                           cwd=Path.cwd(), capture_output=True, timeout=15, check=False)
    assert child.returncode == 73, child.stderr
    p = plan()
    header = cur._header(p, GEN, CURSOR, VM, 0, False)
    state = diag.inspect(tmp_path / f"b06-profile-{p.session}", header,
                         direct._hash(diag._header(header)))
    assert state["pending"] and state["records"] == 1 and not state["completed"]
    assert state["cursor_accepted"] == (where == "after_cursor_accept")
    assert state["cursor_pending"] == (where == "during_metric")
    assert not state["resume_authorized"]


def test_partial_completion_write_refuses_read_only_recovery(tmp_path, monkeypatch):
    j, s = _session(tmp_path, monkeypatch)
    original = diag._write

    def partial(path, row):
        if row.get("phase") == "complete":
            with path.open("xb") as stream:
                stream.write(b'{"phase":"complete"')
            raise OSError("fixture torn record")
        return original(path, row)

    monkeypatch.setattr(diag, "_write", partial)
    with pytest.raises(OSError):
        s.run(lambda *_: raw(), _measure, clock=lambda: 1)
    assert s.stopped and inspect(j)["accepted"] == 1
    with pytest.raises(ValueError):
        _inspect(s)
    assert (s.path / "0002.json").read_bytes() == b'{"phase":"complete"'


def test_outcome_substitution_refused_even_with_valid_cursor_digest(tmp_path, monkeypatch):
    _, s = _session(tmp_path, monkeypatch)
    s.run(lambda *_: raw(), _measure, clock=lambda: 1)
    p = s.path / "0002.json"
    row = json.loads(p.read_bytes())
    row["payload"] = {"reported_accepted": False, "audit": "REFUSED", "input": None}
    p.write_bytes(cur._canonical(row))
    with pytest.raises(ValueError, match="disagrees"):
        _inspect(s)


def test_retains_accepted_prefix_when_next_completion_fails(tmp_path, monkeypatch):
    j, s = _session(tmp_path, monkeypatch)
    s.run(lambda *_: raw(), _measure, clock=lambda: 1)
    original = diag._write

    def fail(path, row):
        if row.get("phase") == "complete":
            raise OSError("fixture")
        return original(path, row)

    monkeypatch.setattr(diag, "_write", fail)
    with pytest.raises(OSError):
        s.run(lambda *_: raw(), _measure, clock=lambda: 2)
    state = _inspect(s)
    assert state["pending"] and state["cursor_accepted"] == 2
    assert state["summary"]["cycles"] == 1 and len(state["completed"]) == 1
    assert inspect(j)["accepted"] == 2


def test_record_size_bound(tmp_path):
    path = tmp_path / "record.json"
    with pytest.raises(ValueError, match="bound"):
        diag._write(path, {"large": "x"*diag.MAX_RECORD})
    assert not path.exists()


@pytest.mark.parametrize("phase", ["empty", "pending", "accept", "refuse"])
def test_validated_snapshot_matches_legacy_state(tmp_path, phase):
    j = journal(tmp_path)
    if phase != "empty":
        j.append("intent", 1, CURSOR)
    if phase in ("accept", "refuse"):
        j.append(phase, 2, CURSOR, "a"*64)
    expected = [j.header] + [json.loads((j.path / f"{n:04d}.json").read_bytes())
                              for n in range(1, j.count+1)]
    state, count, rows = cur._read_snapshot(j.path, j.header, retain_rows=True)
    assert (state, count) == cur._read(j.path, j.header) == (j.state, j.count)
    assert rows == expected
    assert cur._read_snapshot(j.path, j.header) == (state, count, None)
    assert diag._cursor_rows(j.path, j.header) == (expected, state)


def test_two_independent_full_snapshots_no_third_traversal(tmp_path, monkeypatch):
    j = journal(tmp_path)
    j.append("intent", 1, CURSOR)
    j.append("accept", 2, CURSOR, "a"*64)
    original = cur._read_regular
    calls = []

    def counted(path, limit):
        calls.append(path.name)
        return original(path, limit)

    monkeypatch.setattr(cur, "_read_regular", counted)
    monkeypatch.setattr(diag, "_load", lambda *_: pytest.fail("third traversal"))
    rows, state = diag._cursor_rows(j.path, j.header)
    assert len(rows) == 3 and state == j.state
    assert calls == ["0000.json", "0001.json", "0002.json"]*2


@pytest.mark.parametrize("mutation", ["valid_changed_evidence", "append", "noncanonical", "missing", "oversize"])
def test_cursor_change_between_snapshots_refused(tmp_path, monkeypatch, mutation):
    j = journal(tmp_path)
    j.append("intent", 1, CURSOR)
    j.append("accept", 2, CURSOR, "a"*64)
    original = cur._read_snapshot
    calls = []

    def changed(path, header, **kwargs):
        result = original(path, header, **kwargs)
        calls.append(1)
        if len(calls) == 1:
            target = path / "0002.json"
            if mutation == "valid_changed_evidence":
                row = json.loads(target.read_bytes())
                row["evidence"] = "b"*64
                target.write_bytes(cur._canonical(row))
            elif mutation == "append":
                row = {"phase": "intent", "at": 3, "cursor": j.header["cursor"],
                       "evidence": None, "previous": j.state["last_digest"]}
                (path / "0003.json").write_bytes(cur._canonical(row))
            elif mutation == "noncanonical":
                target.write_bytes(target.read_bytes()+b" ")
            elif mutation == "missing":
                target.unlink()
            else:
                target.write_bytes(b"x"*(cur.MAX_RECORD+1))
        return result

    monkeypatch.setattr(cur, "_read_snapshot", changed)
    with pytest.raises(ValueError):
        diag._cursor_rows(j.path, j.header)
