"""Fixed fictional backend and recovery coordinator; no Windows or network adapter."""
from __future__ import annotations

from dataclasses import dataclass, field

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


class Coordinator:
    """Test harness only; accepts the exact fake class, never a dispatch callback."""

    def __init__(self, journal: Journal, backend: FakeBackend):
        if type(journal) is not Journal or type(backend) is not FakeBackend or journal.plan != backend.plan:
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
