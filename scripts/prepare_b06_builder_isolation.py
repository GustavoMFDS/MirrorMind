"""Inert B-06 firewall planning and rollback model; no OS access or rule executor."""
from __future__ import annotations

import hashlib
import json
import re
from dataclasses import asdict, dataclass

_BACKEND = r"C:\Program Files\Docker\Docker\resources\com.docker.backend.exe"
_WSL = "{40E0AC32-46A5-438A-A0B2-2B479E8F2E90}"
_DIGEST = re.compile(r"[0-9a-f]{64}")
_SESSION = re.compile(r"[0-9a-f]{32}")


@dataclass(frozen=True)
class Rule:
    name: str
    store: str
    target: str
    direction: str = "Outbound"
    action: str = "Block"
    protocol: str = "Any"
    address: str = "Any"
    enabled: bool = True


def _digest(value: object) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":"),
                                     ensure_ascii=True).encode()).hexdigest()


def _sha(value: str) -> None:
    if type(value) is not str or not _DIGEST.fullmatch(value):
        raise ValueError("exact SHA-256 required")


def _names(names: tuple[str, ...]) -> set[str]:
    if type(names) is not tuple or len(names) > 16384:
        raise ValueError("bounded rule name inventory required")
    if any(type(n) is not str or not n or len(n) > 512 or any(ord(c) < 32 for c in n)
           for n in names):
        raise ValueError("invalid rule name")
    result = {n.casefold() for n in names}
    if len(result) != len(names):
        raise ValueError("ambiguous rule inventory")
    return result


@dataclass(frozen=True)
class Inventory:
    backend_path: str
    backend_sha256: str
    wsl_creator: str
    wsl_distributions: tuple[str, ...]
    running_containers: int
    windows_rule_names: tuple[str, ...]
    hyperv_rule_names: tuple[str, ...]
    baseline_policy_sha256: str
    console_operator_confirmed: bool
    independent_recovery_confirmed: bool
    remote_only: bool
    watchdog_reviewed: bool
    unrelated_workloads_absent: bool


@dataclass(frozen=True)
class Plan:
    session: str
    baseline_policy_sha256: str
    inventory_sha256: str
    backend_sha256: str
    rules: tuple[Rule, Rule]
    maximum_duration_seconds: int
    plan_sha256: str


def plan(inventory: Inventory, session: str) -> Plan:
    """Pure plan for future review, not permission to apply firewall changes."""
    if type(inventory) is not Inventory or type(session) is not str or not _SESSION.fullmatch(session):
        raise ValueError("invalid inventory or unique session")
    _sha(inventory.backend_sha256)
    _sha(inventory.baseline_policy_sha256)
    if inventory.backend_path != _BACKEND or inventory.wsl_creator != _WSL:
        raise ValueError("outside exact Docker/WSL scope")
    if inventory.wsl_distributions != ("docker-desktop",) or type(inventory.running_containers) is not int or inventory.running_containers != 0:
        raise ValueError("shared WSL workload or active containers")
    if (inventory.console_operator_confirmed is not True or inventory.independent_recovery_confirmed is not True
            or inventory.remote_only is not False or inventory.watchdog_reviewed is not True
            or inventory.unrelated_workloads_absent is not True):
        raise ValueError("local recovery and exclusive window required")
    windows, hyperv = _names(inventory.windows_rule_names), _names(inventory.hyperv_rule_names)
    rules = (Rule(f"MirrorMind-B06-{session}-docker", "WindowsLocal", _BACKEND),
             Rule(f"MirrorMind-B06-{session}-wsl", "HyperVLocal", _WSL))
    if any(r.name.casefold() in windows | hyperv for r in rules):
        raise ValueError("existing rule name collision")
    values = {"session": session, "baseline_policy_sha256": inventory.baseline_policy_sha256,
              "inventory_sha256": _digest(asdict(inventory)), "backend_sha256": inventory.backend_sha256,
              "rules": rules, "maximum_duration_seconds": 600}
    digest = _digest({**values, "rules": [asdict(r) for r in rules]})
    return Plan(**values, plan_sha256=digest)


def _validate_plan(p: Plan) -> None:
    if type(p) is not Plan or type(p.session) is not str or not _SESSION.fullmatch(p.session):
        raise ValueError("invalid plan")
    for value in (p.baseline_policy_sha256, p.inventory_sha256, p.backend_sha256, p.plan_sha256):
        _sha(value)
    expected = (Rule(f"MirrorMind-B06-{p.session}-docker", "WindowsLocal", _BACKEND),
                Rule(f"MirrorMind-B06-{p.session}-wsl", "HyperVLocal", _WSL))
    if p.rules != expected or p.maximum_duration_seconds != 600:
        raise ValueError("modified rule scope or duration")
    values = asdict(p)
    digest = values.pop("plan_sha256")
    if _digest(values) != digest:
        raise ValueError("plan digest mismatch")


def rollback_review(p: Plan, observed: tuple[Rule, ...], baseline_without_owned_sha256: str,
                    journaled_created_names: tuple[str, ...]) -> dict[str, object]:
    """Pure proposal: exact journaled matches only; never remove rules or touch OS."""
    _validate_plan(p)
    _sha(baseline_without_owned_sha256)
    expected = {r.name: r for r in p.rules}
    _names(journaled_created_names)
    if any(name not in expected for name in journaled_created_names):
        raise ValueError("journal contains foreign rule")
    if type(observed) is not tuple or len(observed) > 2 or any(type(r) is not Rule for r in observed):
        raise ValueError("invalid scoped observation")
    _names(tuple(r.name for r in observed))
    removable, conflicts = [], []
    for r in observed:
        if r.name not in journaled_created_names or expected.get(r.name) != r:
            conflicts.append(r.name)
        else:
            removable.append(r.name)
    # A changed unrelated baseline requires operator recovery, never broad restoration.
    baseline_match = baseline_without_owned_sha256 == p.baseline_policy_sha256
    if conflicts or not baseline_match:
        removable = []
    return {"candidate_exact_owned_removals": sorted(removable), "conflicts": sorted(conflicts),
            "baseline_matches": baseline_match, "requires_local_operator": bool(conflicts) or not baseline_match,
            "restoration_verified": False, "execution_authorized": False, "rules_modified": False}


def restoration_review(p: Plan, observed_owned_names: tuple[str, ...], current_policy_sha256: str,
                       remote_connectivity_confirmed: bool) -> dict[str, object]:
    """Compare reported recovery state only; no claim of actual policy or connectivity."""
    _validate_plan(p)
    _sha(current_policy_sha256)
    names = _names(observed_owned_names)
    match = current_policy_sha256 == p.baseline_policy_sha256 and not names
    return {"reported_baseline_matches": match,
            "reported_remote_connectivity": remote_connectivity_confirmed is True,
            "reported_recovery_complete": match and remote_connectivity_confirmed is True,
            "restoration_verified": False, "isolation_verified": False, "execution_authorized": False}


def preparation_status() -> dict[str, object]:
    return {"status": "inert_planner_only", "apply_executor_available": False,
            "rollback_executor_available": False, "watchdog_implemented": False,
            "local_console_required": True, "remote_only_apply_permitted": False,
            "isolation_verified": False, "execution_authorized": False,
            "build_authorized": False, "campaign_authorized": False, "operational_release": False}


if __name__ == "__main__":
    print(json.dumps(preparation_status(), indent=2, sort_keys=True))
