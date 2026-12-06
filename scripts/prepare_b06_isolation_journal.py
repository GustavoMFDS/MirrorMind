"""Synthetic-only persistent rule journal and watchdog decision model. No OS adapter."""
from __future__ import annotations

import json
import sqlite3
from pathlib import Path

from scripts.prepare_b06_builder_isolation import Plan, _digest, _sha, _validate_plan

_TRANSITIONS = {"intent": {"new"}, "confirmed": {"intent"},
                "remove_intent": {"confirmed"}, "removed": {"remove_intent"}}


class Journal:
    """Caller-owned local SQLite model, never a source of actual mutation authority."""

    def __init__(self, path: Path, plan: Plan, epoch: str, started_ms: int, *, create: bool = False):
        _validate_plan(plan)
        _sha(epoch)
        if type(started_ms) is not int or not 0 <= started_ms < 2**63 - 600001:
            raise ValueError("invalid monotonic start")
        self.plan = plan
        self.epoch = epoch
        self.started_ms = started_ms
        self.deadline_ms = started_ms + 600000
        self.header = {"plan": plan.plan_sha256, "epoch": epoch, "start": started_ms,
                       "deadline": self.deadline_ms, "schema": 1}
        if create:
            with path.open("xb"):
                pass
        self.db = sqlite3.connect(path.resolve().as_uri() + "?mode=rw", uri=True,
                                  isolation_level=None, timeout=1)
        try:
            self.db.execute("PRAGMA synchronous=FULL")
            if create:
                self.db.execute("BEGIN IMMEDIATE")
                self.db.execute("CREATE TABLE meta (id INTEGER PRIMARY KEY CHECK(id=1), header TEXT NOT NULL)")
                self.db.execute("CREATE TABLE events (seq INTEGER PRIMARY KEY, payload TEXT NOT NULL, digest TEXT NOT NULL)")
                self.db.execute("INSERT INTO meta VALUES(1,?)", (json.dumps(self.header, sort_keys=True),))
                self.db.execute("COMMIT")
            self._read()
        except BaseException:
            self.db.close()
            raise

    def close(self):
        self.db.close()

    def _read(self):
        meta = self.db.execute("SELECT id,header FROM meta").fetchall()
        if meta != [(1, json.dumps(self.header, sort_keys=True))]:
            raise ValueError("journal binding mismatch")
        states = {r.name: ("new", None) for r in self.plan.rules}
        previous = _digest(self.header)
        last = self.started_ms
        rows = self.db.execute("SELECT seq,payload,digest FROM events ORDER BY seq LIMIT 9").fetchall()
        if len(rows) > 8:
            raise ValueError("journal event bound exceeded")
        for i, (seq, raw, digest) in enumerate(rows, 1):
            if len(raw) > 4096:
                raise ValueError("journal entry bound exceeded")
            event = json.loads(raw)
            if set(event) != {"name", "phase", "identity", "at_ms", "previous"} or seq != i or event["previous"] != previous or _digest(event) != digest:
                raise ValueError("journal chain mismatch")
            self._advance(states, event, last)
            last = event["at_ms"]
            previous = digest
        return states, previous, last, len(rows)

    def _advance(self, states, event, last):
        name, phase, identity, at = (event[k] for k in ("name", "phase", "identity", "at_ms"))
        if name not in states or phase not in _TRANSITIONS or type(at) is not int or not last <= at < 2**63:
            raise ValueError("invalid event")
        state, old = states[name]
        if state not in _TRANSITIONS[phase]:
            raise ValueError("invalid transition")
        if phase in {"intent", "confirmed"} and at >= self.deadline_ms:
            raise ValueError("creation deadline expired")
        if phase == "intent":
            if identity is not None:
                raise ValueError("intent cannot attest ownership")
        else:
            _sha(identity)
            if phase != "confirmed" and identity != old:
                raise ValueError("rule identity mismatch")
        states[name] = (phase, identity)

    def append(self, name: str, phase: str, identity: str | None, at_ms: int):
        """Atomic fictional transition only; this function has no mutation callback."""
        self.db.execute("BEGIN IMMEDIATE")
        try:
            states, previous, last, n = self._read()
            event = {"name": name, "phase": phase, "identity": identity, "at_ms": at_ms,
                     "previous": previous}
            self._advance(states, event, last)
            self.db.execute("INSERT INTO events VALUES(?,?,?)", (n + 1, json.dumps(event, sort_keys=True), _digest(event)))
            self.db.execute("COMMIT")
        except BaseException:
            if self.db.in_transaction:
                self.db.execute("ROLLBACK")
            raise

    def review(self, *, epoch: str, now_ms: int, controller_connected: bool,
               observed: dict[str, str], baseline_matches: bool):
        """Inert watchdog decision; neither starts a timer nor performs rollback."""
        _sha(epoch)
        if type(now_ms) is not int or not 0 <= now_ms < 2**63 or type(controller_connected) is not bool or type(baseline_matches) is not bool:
            raise ValueError("invalid observation")
        states, _, last, _ = self._read()
        if type(observed) is not dict or len(observed) > 2 or any(n not in states for n in observed):
            raise ValueError("outside scoped observation")
        for identity in observed.values():
            _sha(identity)
        expired = epoch != self.epoch or now_ms < last or now_ms >= self.deadline_ms
        candidates, ambiguous = [], []
        for name, (phase, identity) in states.items():
            actual = observed.get(name)
            if phase == "intent" or (phase in {"new", "removed"} and actual is not None):
                ambiguous.append(name)
            elif phase in {"confirmed", "remove_intent"}:
                if actual == identity:
                    candidates.append(name)
                else:
                    ambiguous.append(name)
        recovery = expired or not controller_connected or bool(ambiguous) or not baseline_matches
        return {"recovery_required": recovery, "deadline_or_clock_uncertain": expired,
                "ambiguous_names": sorted(ambiguous),
                "candidate_exact_owned_removals": sorted(candidates) if recovery and not ambiguous and baseline_matches else [],
                "local_operator_required": recovery, "actual_watchdog_implemented": False,
                "restoration_verified": False, "execution_authorized": False}
