"""Adversarial regressions for the offline ALT-02 journal contract."""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
from pathlib import Path
from threading import Barrier, Thread

import pytest

from scripts import prepare_b06_alt02_journal as j
from scripts.prepare_b06_direct_cursor import _canonical

GENERATION = "b" * 64
SOURCE = "c" * 64
POLICY = "d" * 64
EVIDENCE = "e" * 64


def _identity():
    from scripts.prepare_b06_alt02_contracts import Identity
    return Identity("windows", GENERATION, "f" * 64, "9" * 64)


IDENTITY_OBJECT = _identity()
IDENTITY_DIGEST = j._identity_digest(IDENTITY_OBJECT)
GENERATION_DIGEST = j._generation_digest(IDENTITY_OBJECT)


def make(tmp_path):
    path = tmp_path / "journal"
    writer = j.Journal(path, IDENTITY_OBJECT, SOURCE, POLICY, 10, 0, 1000, 10)
    return path, writer


def trace(cycle=1, *, started=0, now=250, evidence=EVIDENCE,
          event_count=1, identity=IDENTITY_DIGEST, generation=GENERATION_DIGEST,
          source=SOURCE, policy=POLICY):
    return j.CycleTrace(
        cycle=cycle, identity_digest=identity, generation_digest=generation,
        source_digest=source, policy_digest=policy, started_ns=started,
        deadline_ns=started + 300, now_ns=now, evidence_digest=evidence,
        evidence_event_count=event_count,
    )


def append_cycle(writer, cycle, before, after):
    item = trace(cycle, started=(cycle - 1) * 1000,
                 now=(cycle - 1) * 1000 + 250)
    writer.append("intent", before, before, item)
    writer.append("accept", before, after, item)


def test_thirty_cycles_are_bounded_and_read_only(tmp_path):
    path, writer = make(tmp_path)
    for i in range(30):
        append_cycle(writer, i + 1, 10 + i, 11 + i)
    before = {p.name: p.read_bytes() for p in path.iterdir()}
    result = j.inspect(path, writer.header_digest, writer.last_acknowledged_anchor)
    assert result["accepted"] == 30 and result["cursor"] == 40
    assert result["supplied_anchor_match"] is True
    assert result["physical_persistence_confirmed"] is False
    assert not result["resume_authorized"]
    assert before == {p.name: p.read_bytes() for p in path.iterdir()}


def test_pending_and_exclusive_writer(tmp_path):
    path, writer = make(tmp_path)
    item = trace()
    writer.append("intent", 10, 10, item)
    state = j.inspect(path, writer.header_digest, writer.last_acknowledged_anchor)
    assert state["pending"] and state["supplied_anchor_match"]
    with pytest.raises(FileExistsError):
        j.Journal(path, IDENTITY_OBJECT, SOURCE, POLICY, 10, 0, 1000, 10)


def test_refusal_terminal_and_does_not_advance_cursor(tmp_path):
    path, writer = make(tmp_path)
    item = trace()
    writer.append("intent", 10, 10, item)
    writer.append("refuse", 10, 10, item, "acquisition_refused")
    result = j.inspect(path, writer.header_digest, writer.last_acknowledged_anchor)
    assert result["refused"] and result["cursor"] == 10
    with pytest.raises(ValueError):
        writer.append("intent", 10, 10, trace(cycle=2, started=1000, now=1250))


@pytest.mark.parametrize("mode", ["tamper", "gap", "extra"])
def test_inventory_or_chain_refusal(tmp_path, mode):
    path, writer = make(tmp_path)
    append_cycle(writer, 1, 10, 11)
    if mode == "tamper":
        (path / "0001.json").write_bytes(b"{}")
    elif mode == "gap":
        (path / "0001.json").unlink()
    else:
        (path / "extra").touch()
    with pytest.raises(ValueError):
        j.inspect(path, writer.header_digest)


def test_header_identity_pin_and_no_anchor_disclosure(tmp_path):
    path, writer = make(tmp_path)
    with pytest.raises(ValueError):
        j.inspect(path, "f" * 64)
    assert j.inspect(path, writer.header_digest)["rollback_detection"] == (
        "unavailable_no_external_anchor"
    )


def test_tail_substitution_is_detected_by_supplied_anchor(tmp_path):
    path, writer = make(tmp_path)
    append_cycle(writer, 1, 10, 11)
    expected = writer.last_acknowledged_anchor
    intent_path = path / "0001.json"
    intent = json.loads(intent_path.read_bytes())
    intent["evidence_digest"] = "7" * 64
    intent["decision_digest"] = j._decision_digest(intent)
    intent_path.write_bytes(_canonical(intent))
    target = path / "0002.json"
    row = json.loads(target.read_bytes())
    row["evidence_digest"] = "7" * 64
    row["previous"] = j._hash(intent)
    row["decision_digest"] = j._decision_digest(row)
    target.write_bytes(_canonical(row))
    structural = j.inspect(path, writer.header_digest)
    compared = j.inspect(path, writer.header_digest, expected)
    assert structural["structural_integrity"]
    assert structural["rollback_detection"] == "unavailable_no_external_anchor"
    assert compared["supplied_anchor_match"] is False
    assert compared["rollback_detection"] == "mismatch_supplied_anchor"


def test_cursor_delta_must_match_bound_evidence_event_count(tmp_path):
    path, writer = make(tmp_path)
    item = trace(event_count=1)
    writer.append("intent", 10, 10, item)
    inconsistent = j.CycleTrace(**{**item.__dict__, "evidence_event_count": 0})
    with pytest.raises(ValueError, match="invalid journal transition"):
        writer.append("accept", 10, 11, inconsistent)
    assert writer.poisoned
    assert j.inspect(path, writer.header_digest)["pending"]


def test_truncated_history_is_detected_by_count_and_tail(tmp_path):
    path, writer = make(tmp_path)
    append_cycle(writer, 1, 10, 11)
    append_cycle(writer, 2, 11, 12)
    expected = writer.last_acknowledged_anchor
    (path / "0003.json").unlink()
    (path / "0004.json").unlink()
    result = j.inspect(path, writer.header_digest, expected)
    assert result["structural_integrity"] and result["accepted"] == 1
    assert result["supplied_anchor_match"] is False


def test_directory_replacement_is_detected_by_embedded_identity(tmp_path):
    path, writer = make(tmp_path)
    expected = writer.last_acknowledged_anchor
    moved = tmp_path / "moved"
    path.rename(moved)
    shutil.copytree(moved, path)
    with pytest.raises(ValueError, match="directory identity"):
        j.inspect(path, writer.header_digest, expected)


def test_generation_drift_is_rejected_before_persisting_an_intent(tmp_path):
    path, writer = make(tmp_path)
    with pytest.raises(ValueError, match="trace context"):
        writer.append("intent", 10, 10, trace(generation="8" * 64))
    assert writer.poisoned
    assert j.inspect(path, writer.header_digest)["count"] == 0


def test_cycle_clock_cannot_regress(tmp_path):
    path, writer = make(tmp_path)
    append_cycle(writer, 1, 10, 11)
    with pytest.raises(ValueError, match="invalid journal transition"):
        writer.append("intent", 11, 11, trace(cycle=2, started=200, now=240))
    assert j.inspect(path, writer.header_digest)["accepted"] == 1


def test_first_cycle_journal_clock_matches_integrated_session(tmp_path):
    from dataclasses import replace

    from tests.unit.test_b06_alt02_contracts import acquisition

    offset = j.c.MAX_WINDOW_NS
    record = acquisition()
    shifted = replace(
        record,
        before=replace(record.before, started_ns=offset + 100, finished_ns=offset + 110),
        resources=replace(record.resources, sampled_ns=offset + 150),
        enforcement=replace(record.enforcement, sampled_ns=offset + 160),
        cleanup=replace(record.cleanup, finished_ns=offset + 170),
        custody=replace(record.custody, sampled_ns=offset + 180),
        after=replace(record.after, started_ns=offset + 230, finished_ns=offset + 240),
    )
    raw_path = tmp_path / "raw"
    writer = j.Journal(raw_path, IDENTITY_OBJECT, SOURCE, POLICY, 10, 0, 1000, 10)
    with pytest.raises(ValueError, match="invalid journal transition"):
        writer.append("intent", 10, 10, trace(started=offset, now=offset + 250))
    assert writer.poisoned
    assert not (raw_path / "0001.json").exists()

    session = durable(tmp_path)
    with pytest.raises(ValueError, match="acquisition refused"):
        session.reconcile(shifted, offset, offset + 300, offset + 250)

    status = session.status
    assert status["accepted"] == 0
    assert status["refused"] is False
    assert status["stopped"] is True
    assert not (tmp_path / "durable" / "0001.json").exists()


def test_acknowledged_state_nested_values_are_detached_from_writer(tmp_path):
    path, writer = make(tmp_path)
    item = trace()
    writer.append("intent", 10, 10, item)

    exposed = writer.acknowledged_state
    assert exposed["pending_trace"]["started_ns"] == 0
    exposed["pending_trace"]["started_ns"] = 1

    assert writer.acknowledged_state["pending_trace"]["started_ns"] == 0
    writer.append("accept", 10, 11, item)
    assert j.inspect(path, writer.header_digest)["accepted"] == 1


def test_competing_threads_cannot_create_two_intents(tmp_path):
    path, writer = make(tmp_path)
    barrier = Barrier(3)
    outcomes = []

    def append_intent():
        barrier.wait(timeout=5)
        try:
            writer.append("intent", 10, 10, trace())
            outcomes.append("accepted")
        except ValueError:
            outcomes.append("rejected")

    threads = [Thread(target=append_intent), Thread(target=append_intent)]
    for thread in threads:
        thread.start()
    barrier.wait(timeout=5)
    for thread in threads:
        thread.join(timeout=10)
    assert all(not thread.is_alive() for thread in threads)
    assert sorted(outcomes) == ["accepted", "rejected"]
    assert writer.poisoned
    assert j.inspect(path, writer.header_digest)["pending"]


def test_competing_processes_have_one_exclusive_journal_creator(tmp_path):
    path = tmp_path / "race"
    program = (
        "import sys\n"
        "from pathlib import Path\n"
        "from scripts.prepare_b06_alt02_journal import Journal\n"
        "from scripts.prepare_b06_alt02_contracts import Identity\n"
        f"i=Identity('windows','{GENERATION}','{'f'*64}','{'9'*64}')\n"
        f"try:\n Journal(Path(sys.argv[1]),i,'{SOURCE}','{POLICY}',10,0,1000,10)\n"
        "except FileExistsError:\n sys.exit(17)\n"
        "sys.exit(0)\n"
    )
    processes = [
        subprocess.Popen([sys.executable, "-c", program, str(path)],
                         stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        for _ in range(2)
    ]
    results = [process.communicate(timeout=15) for process in processes]
    assert sorted(process.returncode for process in processes) == [0, 17], results


def test_inventory_limit_rejects_more_than_header_plus_two_phases(tmp_path):
    path = tmp_path / "oversized"
    path.mkdir()
    for index in range(1 + 2 * j.MAX_CYCLES + 1):
        (path / f"{index:04d}.json").touch()
    with pytest.raises(ValueError, match="inventory bound"):
        j.inspect(path, "a" * 64)


def test_record_size_limit_rejects_oversized_member(tmp_path):
    path, writer = make(tmp_path)
    (path / "0001.json").write_bytes(b"x" * (j.MAX_RECORD + 1))
    with pytest.raises(ValueError, match="size bound"):
        j.inspect(path, writer.header_digest)


def test_failed_write_poisons_writer_and_preserves_pending(tmp_path, monkeypatch):
    path, writer = make(tmp_path)
    item = trace()
    writer.append("intent", 10, 10, item)

    def fail(*args):
        raise OSError("fixture write failure")

    monkeypatch.setattr(j, "_write", fail)
    with pytest.raises(OSError):
        writer.append("accept", 10, 11, item)
    assert j.inspect(path, writer.header_digest)["pending"]
    assert writer.poisoned
    with pytest.raises(ValueError, match="poisoned"):
        writer.append("accept", 10, 11, item)


def test_short_write_leaves_structurally_invalid_journal(tmp_path, monkeypatch):
    original_open = Path.open

    class ShortWrite:
        def __init__(self, stream):
            self.stream = stream

        def __enter__(self):
            return self

        def __exit__(self, exc_type, exc, tb):
            return self.stream.__exit__(exc_type, exc, tb)

        def write(self, data):
            return self.stream.write(data[:1])

        def flush(self):
            return self.stream.flush()

        def fileno(self):
            return self.stream.fileno()

    def partial_open(path, *args, **kwargs):
        stream = original_open(path, *args, **kwargs)
        return ShortWrite(stream) if path.name == "0002.json" else stream

    path, writer = make(tmp_path)
    item = trace()
    writer.append("intent", 10, 10, item)
    monkeypatch.setattr(Path, "open", partial_open)
    with pytest.raises(OSError, match="short"):
        writer.append("accept", 10, 11, item)
    monkeypatch.setattr(Path, "open", original_open)
    assert writer.poisoned
    with pytest.raises(ValueError):
        j.inspect(path, writer.header_digest)


def test_flush_failure_is_uncertain_and_poisoned(tmp_path, monkeypatch):
    original_open = Path.open

    class FlushFailure:
        def __init__(self, stream):
            self.stream = stream

        def __enter__(self):
            return self

        def __exit__(self, exc_type, exc, tb):
            return self.stream.__exit__(exc_type, exc, tb)

        def write(self, data):
            return self.stream.write(data)

        def flush(self):
            raise OSError("fixture flush failure")

        def fileno(self):
            return self.stream.fileno()

    def failing_open(path, *args, **kwargs):
        stream = original_open(path, *args, **kwargs)
        return FlushFailure(stream) if path.name == "0002.json" else stream

    path, writer = make(tmp_path)
    item = trace()
    writer.append("intent", 10, 10, item)
    monkeypatch.setattr(Path, "open", failing_open)
    with pytest.raises(OSError, match="flush"):
        writer.append("accept", 10, 11, item)
    monkeypatch.setattr(Path, "open", original_open)
    assert writer.poisoned
    assert writer.failure_phase == "accept"
    assert not j.inspect(path, writer.header_digest).get("resume_authorized", True)


def test_fsync_failure_after_complete_write_is_not_acknowledged(tmp_path, monkeypatch):
    from scripts import prepare_b06_direct_cursor as cursor

    path, writer = make(tmp_path)
    item = trace()
    writer.append("intent", 10, 10, item)
    expected = writer.last_acknowledged_anchor

    def fail_fsync(_fd):
        raise OSError("fixture fsync failure")

    monkeypatch.setattr(cursor.os, "fsync", fail_fsync)
    with pytest.raises(OSError, match="fsync"):
        writer.append("accept", 10, 11, item)
    assert writer.poisoned
    inspected = j.inspect(path, writer.header_digest, expected)
    assert inspected["accepted"] == 1
    assert inspected["supplied_anchor_match"] is False
    assert inspected["physical_persistence_confirmed"] is False


def test_real_subprocess_cannot_open_second_writer(tmp_path):
    path, _ = make(tmp_path)
    program = (
        "import sys\n"
        "from pathlib import Path\n"
        "from scripts.prepare_b06_alt02_journal import Journal\n"
        "from scripts.prepare_b06_alt02_contracts import Identity\n"
        f"i=Identity('windows','{GENERATION}','{'f'*64}','{'9'*64}')\n"
        f"try:\n Journal(Path(sys.argv[1]),i,'{SOURCE}','{POLICY}',10,0,1000,10)\n"
        "except FileExistsError:\n sys.exit(17)\n"
        "sys.exit(0)\n"
    )
    result = subprocess.run([sys.executable, "-c", program, str(path)],
                            check=False, timeout=15, capture_output=True, text=True)
    assert result.returncode == 17, result.stderr


def test_abrupt_subprocess_exit_leaves_read_only_pending_state(tmp_path):
    path = tmp_path / "abrupt"
    program = (
        "import os,sys\n"
        "from pathlib import Path\n"
        "from scripts.prepare_b06_alt02_journal import Journal,CycleTrace,_identity_digest,_generation_digest\n"
        "from scripts.prepare_b06_alt02_contracts import Identity\n"
        f"i=Identity('windows','{GENERATION}','{'f'*64}','{'9'*64}')\n"
        f"w=Journal(Path(sys.argv[1]),i,'{SOURCE}','{POLICY}',10,0,1000,10)\n"
        f"t=CycleTrace(1,_identity_digest(i),_generation_digest(i),'{SOURCE}','{POLICY}',0,300,250,'{EVIDENCE}',1)\n"
        "w.append('intent',10,10,t)\n"
        "os._exit(73)\n"
    )
    result = subprocess.run([sys.executable, "-c", program, str(path)],
                            check=False, timeout=15, capture_output=True, text=True)
    assert result.returncode == 73, result.stderr
    header = json.loads((path / "0000.json").read_bytes())
    result = j.inspect(path, j._hash(header))
    assert result["pending"] and result["accepted"] == 0
    assert not result["resume_authorized"]


def test_evidence_digest_is_deterministic_and_minimizes_storage():
    from dataclasses import replace

    from tests.unit.test_b06_alt02_contracts import acquisition

    record = acquisition()
    first = j.normalized_evidence_digest(record)
    second = j.normalized_evidence_digest(acquisition())
    assert first == second
    changed = replace(record, resources=replace(record.resources, used_bytes=9))
    assert j.normalized_evidence_digest(changed) != first
    encoded = _canonical(j.normalized_evidence(record))
    assert len(encoded) <= j.MAX_NORMALIZED_EVIDENCE
    assert b"private" not in encoded and b"customer" not in encoded


def durable(tmp_path):
    from tests.unit.test_b06_alt02_contracts import fixture

    identity, _ = fixture()
    return j.DurableSession(tmp_path / "durable", identity, "d" * 64, "d" * 64,
                           10, 0, 1000, 10)


def test_integrated_thirty_cycles_bind_evidence_and_acknowledged_cursor(tmp_path):
    from tests.unit.test_b06_alt02_contracts import shifted_acquisition

    session = durable(tmp_path)
    for i in range(30):
        session.reconcile(shifted_acquisition(i), i * 1000, i * 1000 + 300,
                          i * 1000 + 250)
    status = session.status
    assert status["accepted"] == 30 and status["cursor"] == 40
    assert status["persistence_outcome"] == (
        "structurally_reconciled_unconfirmed_physical_persistence"
    )
    assert status["structural_accepted"] == 30
    assert status["physical_persistence_confirmed"] is False
    assert not status["resume_authorized"] and not status["safe_complete"]


def test_integrated_acceptance_trace_binds_evidence_and_time_context(tmp_path):
    from tests.unit.test_b06_alt02_contracts import acquisition

    record = acquisition()
    session = durable(tmp_path)
    session.reconcile(record, 0, 300, 250)

    journal_path = tmp_path / "durable"
    intent = json.loads((journal_path / "0001.json").read_bytes())
    accepted = json.loads((journal_path / "0002.json").read_bytes())
    evidence_digest = j.normalized_evidence_digest(record)
    for row in (intent, accepted):
        assert row["cycle"] == 1
        assert row["identity_digest"] == j._identity_digest(record.initial_identity)
        assert row["generation_digest"] == j._generation_digest(record.initial_identity)
        assert row["source_digest"] == record.before.source
        assert row["policy_digest"] == "d" * 64
        assert (row["started_ns"], row["deadline_ns"], row["now_ns"]) == (0, 300, 250)
        assert row["evidence_digest"] == evidence_digest
        assert row["evidence_event_count"] == len(record.before.events) == 1
        assert row["decision_digest"] == j._decision_digest(row)
    assert intent["phase"] == "intent"
    assert accepted["phase"] == "accept"
    assert (accepted["cursor_before"], accepted["cursor_after"]) == (10, 11)
    assert accepted["cursor_after"] - accepted["cursor_before"] == accepted[
        "evidence_event_count"
    ]
    assert accepted["previous"] == j._hash(intent)


def test_status_distinguishes_failed_inspection_from_missing_external_anchor(tmp_path):
    from tests.unit.test_b06_alt02_contracts import acquisition

    session = durable(tmp_path)
    session.reconcile(acquisition(), 0, 300, 250)
    (tmp_path / "durable" / "0002.json").write_bytes(b"{")

    status = session.status
    assert status["structural_integrity"] is False
    assert status["supplied_anchor_match"] is None
    assert status["rollback_detection"] == "unavailable_structural_inspection_failed"
    assert status["persistence_outcome"] == "uncertain"
    assert status["physical_persistence_confirmed"] is False
    assert status["safe_complete"] is False and status["resume_authorized"] is False


def test_integrated_refusal_is_terminal_and_not_an_acceptance(tmp_path):
    from dataclasses import replace

    from tests.unit.test_b06_alt02_contracts import acquisition

    session = durable(tmp_path)
    record = acquisition()
    with pytest.raises(ValueError):
        session.reconcile(replace(record, custody=replace(record.custody, ambiguous=True)),
                          0, 300, 250)
    status = session.status
    assert status["refused"] and status["stopped"]
    assert status["accepted"] == 0 and status["cursor"] == 10
    assert status["persistence_outcome"] == "acknowledged_refusal"
    with pytest.raises(ValueError):
        session.reconcile(record, 0, 300, 250)


def test_integrated_fsync_failure_keeps_unacknowledged_outcome_uncertain(
        tmp_path, monkeypatch):
    from scripts import prepare_b06_direct_cursor as cursor
    from tests.unit.test_b06_alt02_contracts import acquisition

    session = durable(tmp_path)
    original_write = j._write

    def fail_accept_fsync(path, row):
        if row.get("phase") == "accept":
            with monkeypatch.context() as patch:
                patch.setattr(cursor.os, "fsync",
                              lambda _fd: (_ for _ in ()).throw(OSError("fixture fsync failure")))
                return original_write(path, row)
        return original_write(path, row)

    monkeypatch.setattr(j, "_write", fail_accept_fsync)
    with pytest.raises(OSError, match="fsync"):
        session.reconcile(acquisition(), 0, 300, 250)
    status = session.status
    assert status["stopped"] and status["writer_poisoned"]
    assert status["persistence_outcome"] == "uncertain"
    assert status["accepted"] == 0 and status["structural_accepted"] == 1
    assert status["supplied_anchor_match"] is False
    assert status["physical_persistence_confirmed"] is False
    assert not status["safe_complete"] and not status["resume_authorized"]


def test_integrated_flush_failure_is_uncertain_and_poisoned(tmp_path, monkeypatch):
    from tests.unit.test_b06_alt02_contracts import acquisition

    original_open = Path.open

    class FlushFailure:
        def __init__(self, stream):
            self.stream = stream

        def __enter__(self):
            return self

        def __exit__(self, exc_type, exc, traceback):
            return self.stream.__exit__(exc_type, exc, traceback)

        def write(self, data):
            return self.stream.write(data)

        def flush(self):
            raise OSError("fixture flush failure")

        def fileno(self):
            return self.stream.fileno()

    def failing_open(path, *args, **kwargs):
        stream = original_open(path, *args, **kwargs)
        return FlushFailure(stream) if path.name == "0002.json" else stream

    session = durable(tmp_path)
    with monkeypatch.context() as patch:
        patch.setattr(Path, "open", failing_open)
        with pytest.raises(OSError, match="flush"):
            session.reconcile(acquisition(), 0, 300, 250)

    status = session.status
    assert status["stopped"] and status["writer_poisoned"]
    assert status["failure_phase"] == "accept"
    assert status["persistence_outcome"] == "uncertain"
    assert status["accepted"] == 0 and status["pending"] is True
    assert status["physical_persistence_confirmed"] is False
    assert not status["safe_complete"] and not status["resume_authorized"]


def test_integrated_write_failure_before_effect_leaves_pending(tmp_path, monkeypatch):
    from tests.unit.test_b06_alt02_contracts import acquisition

    session = durable(tmp_path)
    original = j._write

    def fail_completion(path, row):
        if row.get("phase") == "accept":
            raise OSError("fixture completion write failure")
        original(path, row)

    monkeypatch.setattr(j, "_write", fail_completion)
    with pytest.raises(OSError):
        session.reconcile(acquisition(), 0, 300, 250)
    status = session.status
    assert status["pending"] and status["stopped"]
    assert status["persistence_outcome"] == "uncertain"
    assert status["accepted"] == 0 and status["structural_accepted"] == 0


def test_directory_replacement_prevents_future_appends(tmp_path):
    path, writer = make(tmp_path)
    moved = tmp_path / "moved"
    path.rename(moved)
    shutil.copytree(moved, path)
    with pytest.raises(ValueError):
        writer.append("intent", 10, 10, trace())
