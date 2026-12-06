"""Bounded autonomous fictional supervisor; no real firewall or arbitrary command runner."""
from __future__ import annotations

import multiprocessing
import os
import tempfile
import time
from pathlib import Path

from scripts import prepare_b06_builder_isolation as iso
from scripts.prepare_b06_isolation_adapter import (
    Coordinator,
    PersistentFakeBackend,
    UncertainOperation,
)
from scripts.prepare_b06_isolation_journal import Journal

_MODES = {"normal", "abrupt", "timeout", "uncertain_create", "uncertain_remove"}
_EPOCH = "e" * 64


def _plan():
    return iso.plan(iso.Inventory(iso._BACKEND, "b" * 64, iso._WSL, ("docker-desktop",), 0,
                                  (), (), "c" * 64, True, True, False, True, True), "a" * 32)


def _clock_ms():
    return time.monotonic_ns() // 1_000_000


def _controller(jp: Path, bp: Path, started: int, mode: str, ready):
    p = _plan()
    j = Journal(jp, p, _EPOCH, started)
    b = PersistentFakeBackend(bp, p)
    try:
        c = Coordinator(j, b)
        if mode == "uncertain_create":
            b.fault = "create_after"
        try:
            c.apply(epoch=_EPOCH, now_ms=_clock_ms(), local_recovery_ready=True)
            if mode == "uncertain_remove":
                b.fault = "remove_after"
                c.recover(epoch=_EPOCH, now_ms=_clock_ms(), local_recovery_ready=True)
        except UncertainOperation:
            if mode not in {"uncertain_create", "uncertain_remove"}:
                raise
            ready.set()
            os._exit(73)
        ready.set()
        if mode == "abrupt":
            os._exit(73)
        if mode == "timeout":
            time.sleep(30)
    finally:
        b.close()
        j.close()


def supervise_fixture(mode: str) -> dict[str, object]:
    """Own one fixed synthetic child and recover only after it is reaped.

    The fixture's 250ms post-readiness timeout is not the operational deadline.
    No external path or command is accepted; all state is temporary fictional SQLite.
    """
    if type(mode) is not str or mode not in _MODES:
        raise ValueError("unsupported fixture mode")
    with tempfile.TemporaryDirectory(prefix="b06-fictional-") as directory:
        jp, bp = Path(directory) / "journal.db", Path(directory) / "fake.db"
        p, started = _plan(), _clock_ms()
        j = Journal(jp, p, _EPOCH, started, create=True)
        j.close()
        b = PersistentFakeBackend(bp, p, create=True)
        b.db.execute("INSERT INTO rules VALUES(?,?)", ("foreign", "d" * 64))
        b.close()
        ctx = multiprocessing.get_context("spawn")
        ready = ctx.Event()
        child = ctx.Process(target=_controller, args=(jp, bp, started, mode, ready))
        child.start()
        timeout = False
        try:
            # Bound startup separately so a slow import is not reported as a ready controller timeout.
            if not ready.wait(10):
                raise RuntimeError("fictional controller readiness not observed")
            wait_start = time.monotonic_ns()
            child.join(0.25 if mode == "timeout" else 5)
            timeout = child.is_alive()
            wait_ms = (time.monotonic_ns() - wait_start) // 1_000_000
            if timeout:
                child.terminate()
                child.join(3)
            if child.is_alive():
                child.kill()
                child.join(3)
            if child.is_alive() or child.exitcode is None:
                raise RuntimeError("fictional controller not reaped; recovery refused")
            exitcode = child.exitcode
        finally:
            if child.is_alive():
                child.kill()
                child.join(3)
            if not child.is_alive():
                child.close()
        if mode == "timeout" and not timeout:
            raise RuntimeError("fixture timeout not observed")
        if mode != "timeout" and (timeout or exitcode != (0 if mode == "normal" else 73)):
            raise RuntimeError("unexpected fictional controller exit")
        j = Journal(jp, p, _EPOCH, started)
        b = PersistentFakeBackend(bp, p)
        try:
            before = b.db.execute("SELECT COUNT(*) FROM writes").fetchone()[0]
            report = Coordinator(j, b).recover(epoch=_EPOCH, now_ms=_clock_ms(), local_recovery_ready=True)
            after = b.db.execute("SELECT COUNT(*) FROM writes").fetchone()[0]
            return {**report, "controller_exitcode": exitcode, "controller_reaped": True,
                    "fixture_timeout": timeout, "fixture_wait_ms": wait_ms,
                    "writes_before_recovery": before, "writes_after_recovery": after,
                    "remaining_scoped_rules": len(b.observe()),
                    "foreign_preserved": b.db.execute("SELECT identity FROM rules WHERE name='foreign'").fetchone() == ("d" * 64,),
                    "live_watchdog_implemented": False, "operational_deadline_verified": False,
                    "firewall_modified": False}
        finally:
            b.close()
            j.close()
