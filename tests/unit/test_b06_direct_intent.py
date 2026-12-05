"""Durable fixture-only direct operation intent and interrupted-process evidence."""
import sqlite3
import subprocess
import sys

import pytest
from test_b06_direct_controller import (
    CID,
    IDENTITY,
    TICK,
    advance,
    preflight,
    sample,
)
from test_b06_direct_controller import (
    bundle as controller_bundle,
)
from test_b06_direct_image import plan

from scripts import prepare_b06_direct_intent as intent

bundle = controller_bundle

CLIENT = "1" * 64
EPOCH = "2" * 64
RECEIPT = "3" * 64


def open_journal(path, p=None):
    return intent.IntentJournal(path, p or plan(), IDENTITY, 0, CLIENT, EPOCH)


def inspect(path, p=None, epoch=EPOCH):
    return intent.inspect_journal(path, p or plan(), IDENTITY, 0, CLIENT, epoch)


def test_intent_persisted_before_completion_and_no_resume(tmp_path):
    path = tmp_path / "intent.db"
    journal = open_journal(path)
    journal.append("review", "intent", TICK, None, None)
    assert inspect(path)["uncertain_operation"] == "review"
    journal.append("review", "complete", 2*TICK, None, None, RECEIPT)
    journal.append("create", "intent", 3*TICK, None, None)
    journal.close()
    result = inspect(path)
    assert result["completed"] == ["review"] and result["uncertain_operation"] == "create"
    assert result["container"] is None and not result["resume_authorized"]
    with pytest.raises(FileExistsError):
        open_journal(path)


def test_identity_and_sequence_refused_without_extra_event(tmp_path):
    path = tmp_path / "intent.db"
    j = open_journal(path)
    with pytest.raises(ValueError):
        j.append("create", "intent", TICK, None, None)
    j.append("review", "intent", TICK, None, None)
    for step, phase, tick, cid, receipt in [
        ("review", "intent", TICK, None, None),
        ("review", "complete", TICK-1, None, RECEIPT),
        ("review", "complete", TICK, CID, RECEIPT),
        ("review", "complete", 300*10**9, None, RECEIPT),
    ]:
        with pytest.raises(ValueError):
            j.append(step, phase, tick, cid, None, receipt)
    j.close()
    assert inspect(path)["records"] == 1
    with pytest.raises(ValueError, match="binding"):
        inspect(path, epoch="9"*64)


def test_corrupt_record_and_sidecar_refused(tmp_path):
    path = tmp_path / "intent.db"
    j = open_journal(path)
    j.append("review", "intent", TICK, None, None)
    j.close()
    sidecar = path.with_name(path.name + "-journal")
    sidecar.write_bytes(b"uncertain")
    with pytest.raises(ValueError, match="sidecar"):
        inspect(path)
    sidecar.unlink()
    with sqlite3.connect(path) as db:
        db.execute("UPDATE events SET digest=?", ("9"*64,))
    with pytest.raises(ValueError, match="digest"):
        inspect(path)


def test_process_exit_after_committed_intent(tmp_path):
    path = tmp_path / "crashed.db"
    code = """import os, sys
from pathlib import Path
from scripts.prepare_b06_direct_intent import IntentJournal
from scripts.prepare_b06_direct_image import make_plan
from scripts.prepare_b06_direct_monitor import StorageIdentity
j = IntentJournal(Path(sys.argv[1]), make_plan('a'*40, 'b'*32),
                  StorageIdentity('d'*64, 'e'*64, 'f'*64), 0, '1'*64, '2'*64)
j.append('review', 'intent', 100000000, None, None)
j.append('review', 'complete', 200000000, None, None, '3'*64)
j.append('create', 'intent', 300000000, None, None)
os._exit(73)
"""
    result = subprocess.run([sys.executable, "-c", code, str(path)], timeout=15, check=False)
    assert result.returncode == 73
    state = inspect(path)
    assert state["uncertain_operation"] == "create" and state["container"] is None
    assert state["records"] == 3 and not state["actual_ownership_verified"]


@pytest.mark.parametrize('bundle', ['durable'], indirect=True)
def test_controller_persists_fixture_steps_and_retains_invalid_create(bundle, tmp_path):
    old, e, _ = bundle
    path = tmp_path / "integrated.db"
    old.begin("review", TICK, preflight=preflight(TICK))
    assert inspect(path, old.plan)["pending"] == "review"
    old.finish("review", e["review"], 2*TICK)
    old.begin("create", 3*TICK, preflight=preflight(3*TICK))
    with pytest.raises(ValueError):
        old.finish("create", e["create"], 4*TICK, sample=None)
    state = inspect(path, old.plan)
    assert state["uncertain_operation"] == "create" and state["container"] is None
    assert old.status()["terminal_failure"] == "create"
    assert not old.status()["execution_authorized"]


def test_journal_failure_stops_controller_before_return(bundle, tmp_path):
    old, _, _ = bundle
    path = tmp_path / "closed.db"
    j = open_journal(path, old.plan)
    old.journal = j
    j.close()
    with pytest.raises(ValueError, match="terminal refusal"):
        old.begin("review", TICK, preflight=preflight(TICK))
    assert old.status()["terminal_failure"] == "review"
    assert inspect(path, old.plan)["records"] == 0


@pytest.mark.parametrize('bundle', ['durable'], indirect=True)
def test_successful_controller_creation_binds_exact_id(bundle, tmp_path):
    old, e, _ = bundle
    path = tmp_path / "integrated.db"
    old.begin("review", TICK, preflight=preflight(TICK))
    old.finish("review", e["review"], 2*TICK)
    old.begin("create", 3*TICK, preflight=preflight(3*TICK))
    old.finish("create", e["create"], 4*TICK, sample=sample(4*TICK, "create", 0))
    state = inspect(path, old.plan)
    assert state["container"] == CID and state["completed"] == ["review", "create"]
    assert state["operator_reconciliation_required"] and not state["execution_authorized"]


@pytest.mark.parametrize("bundle", ["durable"], indirect=True)
def test_failed_completion_never_claims_new_container(bundle, tmp_path, monkeypatch):
    c, e, _ = bundle
    c.begin("review", TICK, preflight=preflight(TICK))
    c.finish("review", e["review"], 2*TICK)
    c.begin("create", 3*TICK, preflight=preflight(3*TICK))
    def fail(*args):
        raise sqlite3.OperationalError("fixture persistence failure")
    monkeypatch.setattr(c.journal, "append", fail)
    with pytest.raises(ValueError, match="terminal refusal"):
        c.finish("create", e["create"], 4*TICK, sample=sample(4*TICK, "create", 0))
    assert c.interrupted.container_id is None
    assert c.status()["completed"] == ["review"]
    state = inspect(tmp_path / "integrated.db", c.plan)
    assert state["uncertain_operation"] == "create" and state["container"] is None

@pytest.mark.parametrize("bundle", ["durable"], indirect=True)
def test_all_nine_operations_persist_without_authorization(bundle, tmp_path):
    c, e, a = bundle
    advance(bundle, "export")
    c.begin("export", 17*TICK)
    c.finish("export", e["export"], 18*TICK, sample=sample(18*TICK, "export", e["export"]["bytes"]),
             artifacts=a["export"])
    state = inspect(tmp_path / "integrated.db", c.plan)
    assert state["completed"] == c.status()["completed"]
    assert len(state["completed"]) == 9 and state["records"] == 18
    assert state["pending"] is None and state["image"] == e["commit"]["image_id"]
    assert state["operator_reconciliation_required"] and not state["resume_authorized"]


def test_journal_refuses_rebinding_and_existing_sidecar(tmp_path):
    path = tmp_path / "intent.db"
    sidecar = path.with_name(path.name + "-journal")
    sidecar.write_bytes(b"uncertain")
    with pytest.raises(ValueError, match="sidecar"):
        open_journal(path)
    assert not path.exists()
    sidecar.unlink()
    j = open_journal(path)
    j.bind(plan(), IDENTITY, 0)
    with pytest.raises(ValueError, match="bound"):
        j.bind(plan(), IDENTITY, 0)
    j.close()
