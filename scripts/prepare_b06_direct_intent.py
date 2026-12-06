"""Bounded, nonauthorizing SQLite intent journal for direct preparation fixtures."""
from __future__ import annotations

import json
import sqlite3
from dataclasses import asdict
from pathlib import Path

from scripts import prepare_b06_direct_image as direct
from scripts import prepare_b06_direct_monitor as monitor
from scripts.validate_b06_build_context import _checked_stat

MAX_DB = 1024 * 1024


def _header(plan, identity, started_ns, client_sha256, epoch):
    direct.validate_plan(plan)
    if type(identity) is not monitor.StorageIdentity:
        raise ValueError("invalid storage identity")
    identity.validate()
    monitor._uint(started_ns)
    if started_ns + plan.duration_seconds * 10**9 >= 2**63:
        raise ValueError("deadline overflow")
    direct._hex(client_sha256, 64)
    direct._hex(epoch, 64)
    return {"schema": 1, "plan": plan.digest, "session": plan.session,
            "head": plan.head, "tag": plan.tag, "name": plan.name,
            "identity": asdict(identity), "client_sha256": client_sha256,
            "epoch": epoch, "start": started_ns,
            "deadline": started_ns + plan.duration_seconds * 10**9}


def _canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"))


def _path(path: Path):
    if not path.is_absolute():
        raise ValueError("absolute journal path required")
    for parent in path.parents:
        _checked_stat(parent, directory=True)


def _reject_sidecars(path):
    for suffix in ("-journal", "-wal", "-shm"):
        sidecar = Path(str(path) + suffix)
        if sidecar.exists() or sidecar.is_symlink():
            raise ValueError("journal sidecar requires operator reconciliation")


def _advance(header, state, event):
    fields = {"step", "phase", "at", "container", "image", "receipt", "previous"}
    if type(event) is not dict or set(event) != fields or event["previous"] != state["last_digest"]:
        raise ValueError("journal chain mismatch")
    step, phase, at, cid, iid, receipt = (event[k] for k in
        ("step", "phase", "at", "container", "image", "receipt"))
    monitor._uint(at)
    n = len(state["completed"])
    if n >= len(direct.STEPS) or step != direct.STEPS[n] or not state["last_at"] <= at < header["deadline"]:
        raise ValueError("journal order or deadline")
    old_cid, old_iid = state["container"], state["image"]
    if phase == "intent":
        if state["pending"] is not None or (cid, iid, receipt) != (old_cid, old_iid, None):
            raise ValueError("duplicate or divergent intent")
        state["pending"] = step
    elif phase == "complete":
        if state["pending"] != step:
            raise ValueError("missing intent")
        direct._hex(receipt, 64)
        if step == "create":
            direct._hex(cid, 64)
        elif cid != old_cid:
            raise ValueError("container identity drift")
        if step == "commit":
            if type(iid) is not str or not iid.startswith("sha256:") or iid == direct.BASE:
                raise ValueError("invalid image identity")
            direct._hex(iid[7:], 64)
        elif iid != old_iid:
            raise ValueError("image identity drift")
        state["container"], state["image"] = cid, iid
        state["completed"].append(step)
        state["pending"] = None
    else:
        raise ValueError("invalid journal phase")
    state["last_at"] = at
    state["last_digest"] = direct._hash(event)


def _read(db, header):
    if db.execute("SELECT id,header FROM meta LIMIT 2").fetchall() != [(1, _canonical(header))]:
        raise ValueError("journal binding mismatch")
    state = {"completed": [], "pending": None, "container": None, "image": None,
             "last_at": header["start"], "last_digest": direct._hash(header)}
    rows = db.execute("SELECT seq,payload,digest FROM events ORDER BY seq LIMIT 19").fetchall()
    if len(rows) > 2 * len(direct.STEPS):
        raise ValueError("journal bound exceeded")
    for index, (seq, raw, digest) in enumerate(rows, 1):
        if seq != index or type(raw) is not str or len(raw) > 4096:
            raise ValueError("invalid journal record")
        event = json.loads(raw)
        if _canonical(event) != raw or direct._hash(event) != digest:
            raise ValueError("journal digest mismatch")
        _advance(header, state, event)
    return state, len(rows)


class IntentJournal:
    """New-session writer only; no reopening for write or operation dispatch."""

    def __init__(self, path: Path, plan, identity, started_ns: int, client_sha256: str, epoch: str):
        self.header = _header(plan, identity, started_ns, client_sha256, epoch)
        _path(path)
        _reject_sidecars(path)
        self._bound = False
        with path.open("xb"):
            pass
        self.db = sqlite3.connect(path.as_uri() + "?mode=rw", uri=True, isolation_level=None, timeout=1)
        try:
            self.db.execute("PRAGMA synchronous=FULL")
            self.db.execute("PRAGMA journal_mode=DELETE")
            self.db.execute("PRAGMA max_page_count=256")
            self.db.execute("BEGIN IMMEDIATE")
            self.db.execute("CREATE TABLE meta (id INTEGER PRIMARY KEY CHECK(id=1), header TEXT NOT NULL)")
            self.db.execute("CREATE TABLE events (seq INTEGER PRIMARY KEY, payload TEXT NOT NULL, digest TEXT NOT NULL)")
            self.db.execute("INSERT INTO meta VALUES(1,?)", (_canonical(self.header),))
            self.db.execute("COMMIT")
        except BaseException:
            self.db.close()
            raise

    def close(self):
        self.db.close()

    def bind(self, plan, identity, started_ns):
        if self._bound:
            raise ValueError("journal already bound")
        expected = _header(plan, identity, started_ns, self.header["client_sha256"], self.header["epoch"])
        if expected != self.header or _read(self.db, expected)[1] != 0:
            raise ValueError("journal not a fresh matching session")
        self._bound = True

    def append(self, step, phase, at, cid, iid, receipt=None):
        self.db.execute("BEGIN IMMEDIATE")
        try:
            state, n = _read(self.db, self.header)
            event = {"step": step, "phase": phase, "at": at, "container": cid,
                     "image": iid, "receipt": receipt, "previous": state["last_digest"]}
            _advance(self.header, state, event)
            self.db.execute("INSERT INTO events VALUES(?,?,?)", (n + 1, _canonical(event), state["last_digest"]))
            self.db.execute("COMMIT")
        except BaseException:
            if self.db.in_transaction:
                self.db.execute("ROLLBACK")
            raise


def inspect_journal(path: Path, plan, identity, started_ns: int, client_sha256: str, epoch: str):
    """Read-only reconciliation evidence. Any error is a refusal, never permission."""
    header = _header(plan, identity, started_ns, client_sha256, epoch)
    _path(path)
    if _checked_stat(path, directory=False).st_size > MAX_DB:
        raise ValueError("journal size bound exceeded")
    # A hot rollback journal is uncertain; do not recover it via a read-only open.
    _reject_sidecars(path)
    db = sqlite3.connect(path.as_uri() + "?mode=ro", uri=True, isolation_level=None, timeout=1)
    try:
        db.execute("PRAGMA query_only=ON")
        db.execute("BEGIN")
        state, count = _read(db, header)
        return {**state, "records": count, "uncertain_operation": state["pending"],
                "operator_reconciliation_required": True, "resume_authorized": False,
                "actual_ownership_verified": False, "execution_authorized": False}
    finally:
        db.close()
