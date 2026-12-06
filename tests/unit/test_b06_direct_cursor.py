"""Cursor persistence and integrated acquisition without live Docker."""
import json
from dataclasses import replace

import pytest
from test_b06_direct_generation import BASE, G
from test_b06_direct_hcs import CURSOR, VM, event, raw
from test_b06_direct_image import plan

from scripts import prepare_b06_direct_cursor as cur
from scripts import prepare_b06_direct_image as direct

GEN = replace(BASE, vm=direct._hash(VM))
METRICS = cur.Metrics(GEN, 30*G, 31*G, 100*G)


def journal(tmp_path):
    p = plan()
    return cur.CursorJournal(tmp_path / f"b06-cursor-{p.session}", p, GEN, CURSOR, VM, 0,
                             shared_host_volume=False)


def cycle(j):
    return cur.ObservationCycle(j, plan(), GEN, CURSOR, VM, 0, shared_host_volume=False)


def inspect(j):
    return cur.inspect(j.path, j.header, direct._hash(j.header))


def clock(*values):
    return iter(values).__next__


def test_accept_is_persisted_before_return(tmp_path):
    j = journal(tmp_path)
    c = cycle(j)

    def acquire(cursor):
        assert cursor == CURSOR and inspect(j)["pending"]
        return raw([event(11135)]), METRICS

    result = c.run(acquire, clock(1, 2))
    assert result["cursor"] == 11135 and result["persisted_records"] == 2
    assert not result["operational_sample"] and not result["execution_authorized"]
    assert inspect(j)["accepted"] == 1 and not inspect(j)["resume_authorized"]


@pytest.mark.parametrize("failure", ["detach", "missing", "timeout", "stale", "anchor"])
def test_refusal_is_persisted_and_sticky(tmp_path, failure):
    j = journal(tmp_path)
    c = cycle(j)

    def acquire(_):
        if failure == "timeout":
            raise TimeoutError()
        if failure == "missing":
            return raw(), replace(METRICS, generation=None)
        if failure == "anchor":
            return raw() | {"anchor": event(11134, sha256="b"*64)}, METRICS
        if failure == "detach":
            return raw([event(11135, VM, request="Remove",
                              resource="VirtualMachine/Devices/Scsi/0/Attachments/3")]), METRICS
        return raw(), METRICS

    with pytest.raises(ValueError):
        c.run(acquire, clock(1, 4_000_000_000 if failure == "stale" else 2))
    status = inspect(j)
    assert status["terminal"] and not status["pending"] and status["accepted"] == 0
    assert status["cursor"]["record"] == CURSOR.record
    with pytest.raises(ValueError, match="terminal"):
        c.run(lambda _: pytest.fail("must not acquire again"), clock(3, 4))


def test_interrupted_intent_never_resumes(tmp_path):
    j = journal(tmp_path)
    j.append("intent", 1, CURSOR)
    assert inspect(j)["pending"] and not inspect(j)["resume_authorized"]
    with pytest.raises(ValueError, match="fresh"):
        cycle(j)
    with pytest.raises(FileExistsError):
        journal(tmp_path)


def test_record_tampering_refused_before_acquisition(tmp_path):
    j = journal(tmp_path)
    c = cycle(j)
    (j.path / "0000.json").write_bytes(b"{}")
    with pytest.raises(ValueError, match="header"):
        c.run(lambda _: pytest.fail("must not acquire"), clock(1))
    assert j.poisoned


def test_partial_record_refused(tmp_path):
    j = journal(tmp_path)
    j.append("intent", 1, CURSOR)
    (j.path / "0002.json").write_bytes(b'{"phase":')
    with pytest.raises(ValueError):
        inspect(j)


def test_accept_write_failure_keeps_pending(tmp_path, monkeypatch):
    j = journal(tmp_path)
    c = cycle(j)
    original = cur._write

    def fail(path, value):
        if value.get("phase") == "accept":
            raise OSError("fixture")
        return original(path, value)

    monkeypatch.setattr(cur, "_write", fail)
    with pytest.raises(OSError):
        c.run(lambda _: (raw(), METRICS), clock(1, 2))
    assert inspect(j)["pending"] and j.poisoned
    assert c.cursor == CURSOR
    with pytest.raises(ValueError, match="terminal"):
        c.run(lambda _: pytest.fail("must not retry"), clock(3))


def test_cursor_record_substitution_rejected(tmp_path):
    j = journal(tmp_path)
    j.append("intent", 1, CURSOR)
    p = j.path / "0001.json"
    row = json.loads(p.read_bytes())
    row["cursor"]["sha256"] = "b"*64
    p.write_bytes(cur._canonical(row))
    with pytest.raises(ValueError, match="intent"):
        inspect(j)


def test_writer_cannot_be_bound_twice(tmp_path):
    j = journal(tmp_path)
    cycle(j)
    with pytest.raises(ValueError, match="already bound"):
        cycle(j)

def test_two_successive_windows_use_persisted_tail(tmp_path):
    j = journal(tmp_path)
    c = cycle(j)
    first = event(11135, sha256="c"*64)
    c.run(lambda _: (raw([first]), METRICS), clock(1, 2))

    def acquire(cursor):
        assert cursor.record == 11135 and cursor.sha256 == "c"*64
        assert inspect(j)["cursor"]["sha256"] == "c"*64
        next_row = event(11136, sha256="d"*64)
        return raw([next_row]) | {"anchor": first}, METRICS

    result = c.run(acquire, clock(3, 4))
    assert result["cursor"] == 11136 and inspect(j)["accepted"] == 2


def test_abrupt_child_exit_retains_pending(tmp_path):
    import subprocess
    import sys
    from pathlib import Path

    p = plan()
    target = tmp_path / f"b06-cursor-{p.session}"
    source = (
        "import os,sys; from pathlib import Path; "
        "sys.path.insert(0, str(Path.cwd()/'tests'/'unit')); "
        "from test_b06_direct_cursor import journal,cycle,clock; "
        "j=journal(Path(sys.argv[1])); c=cycle(j); "
        "c.run(lambda _: os._exit(73), clock(1))"
    )
    run = subprocess.run([sys.executable, "-c", source, str(tmp_path)], cwd=Path.cwd(),
                         capture_output=True, timeout=15, check=False)
    assert run.returncode == 73, run.stderr
    header = cur._header(p, GEN, CURSOR, VM, 0, False)
    result = cur.inspect(target, header, direct._hash(header))
    assert result["pending"] and result["records"] == 1 and not result["resume_authorized"]


def test_refusal_write_failure_never_returns_success(tmp_path, monkeypatch):
    j = journal(tmp_path)
    c = cycle(j)
    original = cur._write

    def fail(path, value):
        if value.get("phase") == "refuse":
            raise OSError("fixture")
        return original(path, value)

    monkeypatch.setattr(cur, "_write", fail)
    with pytest.raises(OSError):
        c.run(lambda _: (raw(), replace(METRICS, generation=None)), clock(1, 2))
    assert inspect(j)["pending"] and j.poisoned
    assert c.fence.failure


def bound_journal(tmp_path, pin):
    p = plan()
    return cur.CursorJournal(tmp_path / f"b06-cursor-{p.session}", p, GEN, CURSOR, VM, 0,
                             shared_host_volume=False, endpoint_digest=pin)


def test_endpoint_pin_persisted_and_evidence_bound(tmp_path):
    pin = "a"*64
    j = bound_journal(tmp_path, pin)
    assert j.header["schema"] == 2 and j.header["endpoint_digest"] == pin
    c = cur.ObservationCycle(j, plan(), GEN, CURSOR, VM, 0, shared_host_volume=False,
                             endpoint_digest=pin)
    result = c.run(lambda _: (raw(), replace(METRICS, endpoint_digest=pin)), clock(1, 2))
    assert result["persisted_records"] == 2 and inspect(j)["accepted"] == 1


@pytest.mark.parametrize("pin,observed", [("a"*64, None), ("a"*64, "b"*64), (None, "a"*64)])
def test_endpoint_evidence_mismatch_terminal(tmp_path, pin, observed):
    j = bound_journal(tmp_path, pin)
    c = cur.ObservationCycle(j, plan(), GEN, CURSOR, VM, 0, shared_host_volume=False,
                             endpoint_digest=pin)
    with pytest.raises(ValueError):
        c.run(lambda _: (raw(), replace(METRICS, endpoint_digest=observed)), clock(1, 2))
    assert inspect(j)["terminal"] and not inspect(j)["accepted"]


def test_endpoint_pin_substitution_refused(tmp_path):
    j = bound_journal(tmp_path, "a"*64)
    with pytest.raises(ValueError, match="fresh"):
        cur.ObservationCycle(j, plan(), GEN, CURSOR, VM, 0, shared_host_volume=False,
                             endpoint_digest="b"*64)


def test_legacy_header_shape_preserved(tmp_path):
    j = journal(tmp_path)
    assert j.header["schema"] == 1 and "endpoint_digest" not in j.header
    assert not inspect(j)["resume_authorized"]
