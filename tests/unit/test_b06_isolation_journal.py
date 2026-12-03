"""Fictional SQLite journal only. No firewall, network, or privileged process."""
import sqlite3
import subprocess
import sys
from pathlib import Path

import pytest

from scripts import prepare_b06_builder_isolation as iso
from scripts.prepare_b06_isolation_journal import Journal

EPOCH = "e" * 64
IDENTITY = "f" * 64


def candidate():
    return iso.plan(iso.Inventory(iso._BACKEND, "b" * 64, iso._WSL, ("docker-desktop",), 0,
                                  (), (), "c" * 64, True, True, False, True, True), "a" * 32)


def observe(j, **kwargs):
    return j.review(**{"epoch": EPOCH, "now_ms": 1002, "controller_connected": False,
                       "observed": {}, "baseline_matches": True, **kwargs})


def test_reopen_unconfirmed_intent_never_grants_ownership(tmp_path):
    p = candidate(); path = tmp_path / "journal.db"; name = p.rules[0].name
    j = Journal(path, p, EPOCH, 1000, create=True)
    j.append(name, "intent", None, 1001); j.close()
    j = Journal(path, p, EPOCH, 1000)
    try:
        for obs in ({}, {name: IDENTITY}):
            r = observe(j, observed=obs)
            assert r["ambiguous_names"] == [name] and r["candidate_exact_owned_removals"] == []
            assert r["recovery_required"] and not r["execution_authorized"]
    finally:
        j.close()


def test_confirmed_identity_and_partial_removal_reopen(tmp_path):
    p = candidate(); path = tmp_path / "journal.db"; name = p.rules[0].name
    j = Journal(path, p, EPOCH, 1000, create=True)
    j.append(name, "intent", None, 1001); j.append(name, "confirmed", IDENTITY, 1002)
    assert observe(j, observed={name: IDENTITY})["candidate_exact_owned_removals"] == [name]
    j.append(name, "remove_intent", IDENTITY, 1003); j.close()
    j = Journal(path, p, EPOCH, 1000)
    try:
        assert observe(j, now_ms=1004, observed={name: IDENTITY})["candidate_exact_owned_removals"] == [name]
        assert observe(j, now_ms=1004)["ambiguous_names"] == [name]
        j.append(name, "removed", IDENTITY, 1004)
        assert not observe(j, now_ms=1004, controller_connected=True)["recovery_required"]
        assert not observe(j, now_ms=1004)["restoration_verified"]
    finally:
        j.close()


@pytest.mark.parametrize("change", [{"epoch": "d" * 64}, {"now_ms": 999}, {"now_ms": 601000}])
def test_clock_uncertainty_or_expiry_requires_recovery(tmp_path, change):
    p = candidate(); j = Journal(tmp_path / "journal.db", p, EPOCH, 1000, create=True)
    try:
        r = observe(j, controller_connected=True, **change)
        assert r["deadline_or_clock_uncertain"] and r["recovery_required"]
        assert not r["actual_watchdog_implemented"]
    finally:
        j.close()


def test_mismatched_identity_or_baseline_never_proposes_removal(tmp_path):
    p = candidate(); j = Journal(tmp_path / "journal.db", p, EPOCH, 1000, create=True); name = p.rules[0].name
    try:
        j.append(name, "intent", None, 1001); j.append(name, "confirmed", IDENTITY, 1002)
        for obs in ({name: "d" * 64}, {}):
            assert observe(j, observed=obs)["candidate_exact_owned_removals"] == []
        assert observe(j, observed={name: IDENTITY}, baseline_matches=False)["candidate_exact_owned_removals"] == []
        with pytest.raises(ValueError, match="outside scoped"):
            observe(j, observed={"foreign": IDENTITY})
    finally:
        j.close()


def test_invalid_transitions_deadline_and_binding_fail_closed(tmp_path):
    p = candidate(); path = tmp_path / "journal.db"; name = p.rules[0].name
    j = Journal(path, p, EPOCH, 1000, create=True)
    try:
        for phase, identity, at in (("confirmed", IDENTITY, 1001), ("intent", IDENTITY, 1001), ("intent", None, 601000)):
            with pytest.raises(ValueError):
                j.append(name, phase, identity, at)
        assert j.db.execute("SELECT COUNT(*) FROM events").fetchone() == (0,)
        j.append(name, "intent", None, 1001)
        with pytest.raises(ValueError):
            j.append(name, "confirmed", IDENTITY, 601000)
        assert j.db.execute("SELECT COUNT(*) FROM events").fetchone() == (1,)
    finally:
        j.close()
    with pytest.raises(ValueError, match="binding mismatch"):
        Journal(path, p, "d" * 64, 1000)
    with pytest.raises(FileExistsError):
        Journal(path, p, EPOCH, 1000, create=True)


def test_corrupted_event_digest_detected_after_reopen(tmp_path):
    p = candidate(); path = tmp_path / "journal.db"; j = Journal(path, p, EPOCH, 1000, create=True)
    j.append(p.rules[0].name, "intent", None, 1001); j.close()
    with sqlite3.connect(path) as db:
        db.execute("UPDATE events SET digest=?", ("0" * 64,))
    with pytest.raises(ValueError, match="chain mismatch"):
        Journal(path, p, EPOCH, 1000)


@pytest.mark.parametrize("commit", [False, True])
def test_abrupt_process_exit_preserves_only_committed_journal(tmp_path, commit):
    p = candidate(); path = tmp_path / "journal.db"
    j = Journal(path, p, EPOCH, 1000, create=True); j.close()
    # A real child process writes a fictional intent; no OS policy operation.
    code = """import os, sys
from pathlib import Path
from scripts import prepare_b06_builder_isolation as iso
from scripts.prepare_b06_isolation_journal import Journal
p = iso.plan(iso.Inventory(iso._BACKEND, 'b'*64, iso._WSL, ('docker-desktop',), 0,
                           (), (), 'c'*64, True, True, False, True, True), 'a'*32)
j = Journal(Path(sys.argv[1]), p, 'e'*64, 1000)
if sys.argv[2] == 'True':
    j.append(p.rules[0].name, 'intent', None, 1001)
else:
    j.db.execute('BEGIN IMMEDIATE')
    j.db.execute('INSERT INTO events VALUES(1,?,?)', ('uncommitted', '0'*64))
os._exit(73)
"""
    result = subprocess.run([sys.executable, "-c", code, str(path), str(commit)],
                            cwd=Path(__file__).resolve().parents[2], timeout=20, check=False)
    assert result.returncode == 73
    j = Journal(path, p, EPOCH, 1000)
    try:
        assert j.db.execute("SELECT COUNT(*) FROM events").fetchone() == (int(commit),)
        r = observe(j)
        assert r["ambiguous_names"] == ([p.rules[0].name] if commit else [])
        assert r["candidate_exact_owned_removals"] == [] and not r["execution_authorized"]
    finally:
        j.close()
