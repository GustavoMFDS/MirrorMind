"""Fixed fictional backend and recovery coordinator; no Windows or network adapter."""
from __future__ import annotations

import sqlite3
from dataclasses import dataclass, field
from pathlib import Path

from scripts.prepare_b06_builder_isolation import Plan, Rule, _digest, _validate_plan
from scripts.prepare_b06_isolation_journal import Journal


class UncertainOperation(RuntimeError):
    """A fictional response was lost; retrying could repeat a mutation."""


@dataclass
class FakeBackend:
    plan: Plan
    baseline_matches: bool = True
    rules: dict[str, str] = field(default_factory=dict)
    writes: list[tuple[str, str]] = field(default_factory=list)
    fault: str | None = None

    def __post_init__(self):
        _validate_plan(self.plan)

    def _scope(self, rule: Rule):
        if type(rule) is not Rule or rule not in self.plan.rules:
            raise ValueError("outside fictional scope")

    def create(self, rule: Rule) -> str:
        self._scope(rule)
        if not self.baseline_matches or rule.name in self.rules:
            raise ValueError("fictional baseline drift or collision")
        if self.fault == "create_before":
            raise UncertainOperation("fictional create response unavailable before write")
        identity = _digest({"plan": self.plan.plan_sha256, "rule": rule.name, "serial": len(self.writes)})
        self.rules[rule.name] = identity
        self.writes.append(("create", rule.name))
        if self.fault == "create_after":
            raise UncertainOperation("fictional create response unavailable after write")
        return identity

    def remove(self, rule: Rule, identity: str):
        self._scope(rule)
        if not self.baseline_matches or self.rules.get(rule.name) != identity:
            raise ValueError("fictional compare-and-delete refused")
        if self.fault == "remove_before":
            raise UncertainOperation("fictional remove response unavailable before write")
        del self.rules[rule.name]
        self.writes.append(("remove", rule.name))
        if self.fault == "remove_after":
            raise UncertainOperation("fictional remove response unavailable after write")

    def observe(self) -> dict[str, str]:
        if self.fault == "observe":
            raise UncertainOperation("fictional observation unavailable")
        return {r.name: self.rules[r.name] for r in self.plan.rules if r.name in self.rules}


class PersistentFakeBackend:
    """Separate local fixture database, never a real firewall policy store."""

    def __init__(self, path: Path, plan: Plan, *, create: bool = False):
        _validate_plan(plan)
        self.plan = plan
        self.baseline_matches = True
        self.fault: str | None = None
        if create:
            with path.open("xb"):
                pass
        self.db = sqlite3.connect(path.resolve().as_uri() + "?mode=rw", uri=True,
                                  isolation_level=None, timeout=1)
        try:
            self.db.execute("PRAGMA synchronous=FULL")
            if create:
                self.db.execute("BEGIN IMMEDIATE")
                self.db.execute("CREATE TABLE binding (digest TEXT NOT NULL)")
                self.db.execute("CREATE TABLE rules (name TEXT PRIMARY KEY, identity TEXT NOT NULL)")
                self.db.execute("CREATE TABLE writes (seq INTEGER PRIMARY KEY, action TEXT NOT NULL, name TEXT NOT NULL)")
                self.db.execute("INSERT INTO binding VALUES(?)", (plan.plan_sha256,))
                self.db.execute("COMMIT")
            self._binding()
        except BaseException:
            self.db.close()
            raise

    def _binding(self):
        if self.db.execute("SELECT digest FROM binding LIMIT 2").fetchall() != [(self.plan.plan_sha256,)]:
            raise ValueError("fictional backend binding mismatch")

    def close(self):
        self.db.close()

    def _scope(self, rule: Rule):
        if type(rule) is not Rule or rule not in self.plan.rules:
            raise ValueError("outside fictional scope")

    def _write(self, rule: Rule, action: str, identity: str | None = None):
        self._scope(rule)
        if not self.baseline_matches:
            raise ValueError("fictional baseline drift")
        if self.fault == action + "_before":
            raise UncertainOperation("fictional response unavailable before write")
        self.db.execute("BEGIN IMMEDIATE")
        try:
            self._binding()
            row = self.db.execute("SELECT identity FROM rules WHERE name=?", (rule.name,)).fetchone()
            serial = self.db.execute("SELECT COUNT(*) FROM writes").fetchone()[0]
            if serial >= 4:
                raise ValueError("fictional write budget exhausted")
            if action == "create":
                if row is not None:
                    raise ValueError("fictional collision")
                identity = _digest({"plan": self.plan.plan_sha256, "rule": rule.name, "serial": serial})
                self.db.execute("INSERT INTO rules VALUES(?,?)", (rule.name, identity))
            elif action == "remove":
                if identity is None or row != (identity,):
                    raise ValueError("fictional compare-and-delete refused")
                self.db.execute("DELETE FROM rules WHERE name=? AND identity=?", (rule.name, identity))
            else:
                raise ValueError("unsupported fictional operation")
            self.db.execute("INSERT INTO writes VALUES(?,?,?)", (serial + 1, action, rule.name))
            self.db.execute("COMMIT")
        except BaseException:
            if self.db.in_transaction:
                self.db.execute("ROLLBACK")
            raise
        if self.fault == action + "_after":
            raise UncertainOperation("fictional response unavailable after write")
        return identity

    def create(self, rule: Rule) -> str:
        identity = self._write(rule, "create")
        assert identity is not None
        return identity

    def remove(self, rule: Rule, identity: str):
        self._write(rule, "remove", identity)

    def observe(self) -> dict[str, str]:
        if self.fault == "observe":
            raise UncertainOperation("fictional observation unavailable")
        self._binding()
        return {r.name: row[0] for r in self.plan.rules
                if (row := self.db.execute("SELECT identity FROM rules WHERE name=?", (r.name,)).fetchone()) is not None}


class Coordinator:
    """Test harness only; accepts exact fictional classes, never a dispatch callback."""

    def __init__(self, journal: Journal, backend: FakeBackend | PersistentFakeBackend):
        if type(journal) is not Journal or type(backend) not in (FakeBackend, PersistentFakeBackend) or journal.plan != backend.plan:
            raise ValueError("exact matching fictional backend required")
        self.journal = journal
        self.backend = backend

    def apply(self, *, epoch: str, now_ms: int, local_recovery_ready: bool):
        j, b = self.journal, self.backend
        if local_recovery_ready is not True:
            raise ValueError("fictional recovery readiness missing")
        review = j.review(epoch=epoch, now_ms=now_ms, controller_connected=True,
                          observed=b.observe(), baseline_matches=b.baseline_matches)
        states, _, _, _ = j._read()
        if review["recovery_required"] or any(phase != "new" for phase, _ in states.values()):
            raise ValueError("refuse replay or uncertain state")
        for rule in j.plan.rules:
            j.append(rule.name, "intent", None, now_ms)
            identity = b.create(rule)
            if b.observe().get(rule.name) != identity:
                raise UncertainOperation("fictional readback mismatch")
            j.append(rule.name, "confirmed", identity, now_ms)
        return {"fictional_apply_complete": True, "isolation_verified": False, "execution_authorized": False}

    def recover(self, *, epoch: str, now_ms: int, local_recovery_ready: bool):
        j, b = self.journal, self.backend
        if local_recovery_ready is not True:
            raise ValueError("fictional recovery readiness missing")
        review = j.review(epoch=epoch, now_ms=now_ms, controller_connected=False,
                          observed=b.observe(), baseline_matches=b.baseline_matches)
        states, _, last, _ = j._read()
        # Uncertain removal intent is NOT retried; leave it for independent operator review.
        if epoch != j.epoch or now_ms < last or review["ambiguous_names"] or not b.baseline_matches or any(
                phase == "remove_intent" for phase, _ in states.values()):
            return {"fictional_recovery_complete": False, "local_operator_required": True,
                    "restoration_verified": False, "execution_authorized": False}
        for rule in reversed(j.plan.rules):
            if rule.name not in review["candidate_exact_owned_removals"]:
                continue
            phase, identity = states[rule.name]
            if phase != "confirmed" or identity is None:
                raise ValueError("unexpected fictional ownership state")
            j.append(rule.name, "remove_intent", identity, now_ms)
            b.remove(rule, identity)
            if rule.name in b.observe():
                raise UncertainOperation("fictional removal not observed")
            j.append(rule.name, "removed", identity, now_ms)
        complete = not b.observe() and b.baseline_matches
        return {"fictional_recovery_complete": complete, "local_operator_required": not complete,
                "restoration_verified": False, "execution_authorized": False}
