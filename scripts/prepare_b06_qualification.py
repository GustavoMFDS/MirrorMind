"""Preparation-only B-06 instrumentation; intentionally no campaign executor."""
from __future__ import annotations

import hashlib
import json
import math
import re
from datetime import date

from mirrormind.api.auth import AuthenticatedPrincipal
from mirrormind.api.durable_jobs import (
    MAX_ATTEMPTS,
    JobInput,
    JobStore,
    _job_budget_reservation,
)
from mirrormind.api.local_budgets import (
    COUNTER_FIELDS,
    LocalBudgetPolicy,
    LocalBudgetUsage,
    _charge_from_row,
    read_budget_policy,
)
from mirrormind.api.resource_authorization import ResourceAuthorizer, ResourceGrant, TenantCorpus

_SCOPE = frozenset({"jobs:submit", "jobs:read", "jobs:cancel", "decisions:execute"})


def proposal_policy() -> LocalBudgetPolicy:
    """Exact proposed four-owner/two-tenant cohort caps; never a production default."""
    unit = _job_budget_reservation(JobInput(as_of=date(2011, 1, 26), replications=1, seed=317))
    expected = (9, 252, 0, 0, 0, 30000)
    if tuple(getattr(unit, key) for key in COUNTER_FIELDS) != expected or MAX_ATTEMPTS != 2:
        raise ValueError("reservation contract changed; review the proposal")

    def cap(jobs: int) -> LocalBudgetUsage:
        return LocalBudgetUsage(**{
            key: getattr(unit, key) * jobs * MAX_ATTEMPTS for key in COUNTER_FIELDS
        })

    return LocalBudgetPolicy(version="b06-proposal-v1", owner_limit=cap(4), tenant_limit=cap(8))


def composition() -> tuple[tuple[AuthenticatedPrincipal, ...], ResourceAuthorizer]:
    principals = tuple(AuthenticatedPrincipal(
        "https://b06.synthetic.invalid/", f"b06-owner-{i}", f"b06-tenant-{i // 2}", _SCOPE,
    ) for i in range(4))
    grants = tuple(ResourceGrant(
        issuer=p.issuer, subject=p.subject, tenant_id=p.tenant_id,
        fixture_principal_id=f"b06-fixture-{i}", tool_names=("run_synthetic_retail_decision",),
    ) for i, p in enumerate(principals))
    corpora = tuple(TenantCorpus(issuer=i, tenant_id=t, documents=()) for i, t in sorted({
        (p.issuer, p.tenant_id) for p in principals
    }))
    return principals, ResourceAuthorizer(grants, corpora)


def budget_snapshot(store: JobStore, expected_policy: LocalBudgetPolicy) -> dict[str, object]:
    """Use the validated store transaction; export only aggregate synthetic charges."""
    with store._connection() as con:
        policy = read_budget_policy(con)
        if policy is None or policy != expected_policy:
            raise ValueError("qualification requires the explicit matching ledger policy")
        counts = dict.fromkeys(("reserved", "settled", "forfeited", "released"), 0)
        totals = LocalBudgetUsage(**dict.fromkeys(COUNTER_FIELDS, 0))
        for row in con.execute("SELECT * FROM budget_reservations ORDER BY job_id,generation"):
            counts[row["status"]] += 1
            totals = totals.plus(_charge_from_row(row))
        if any(getattr(totals, field) != 0 for field in (
            "model_calls", "input_tokens", "output_tokens",
        )):
            raise ValueError("nonzero model usage is outside qualification scope")
        return {
            "policy_version": policy.version,
            "policy_sha256": hashlib.sha256(policy.model_dump_json().encode()).hexdigest(),
            "reservation_counts": counts,
            "charged_totals": totals.model_dump(mode="json"),
            "scope": "aggregate_validated_local_synthetic_charges_not_billing",
        }


# Deliberately pure: no worker, provider, OS probe or launch path here. Missing
# environment measurements remain NOT_MEASURED, even when other metrics pass.
_THRESHOLDS = {
    "submission_p95_ms": ("max", 250),
    "completion_p95_ms": ("max", 60000),
    "completion_max_ms": ("max", 120000),
    "drain_jobs_per_second": ("min", 0.25),
    "aggregate_peak_memory_bytes": ("max", 512 * 1024 * 1024),
    "backup_refusal_ms": ("max", 2000),
    "actual_fault_recovery_ms": ("max", 90000),
}


def evaluate_proposed_metrics(samples: dict[str, float | int | None]) -> dict[str, str]:
    if set(samples) - set(_THRESHOLDS):
        raise ValueError("unknown measurement field")
    results = {}
    for name, (direction, limit) in _THRESHOLDS.items():
        value = samples.get(name)
        if value is None:
            results[name] = "NOT_MEASURED"
        elif type(value) not in (int, float) or not math.isfinite(value) or value < 0:
            raise ValueError("invalid measurement")
        else:
            results[name] = "PASS" if (value <= limit if direction == "max" else value >= limit) else "FAIL"
    return results


def _counter(raw: str) -> int:
    if type(raw) is not str or re.fullmatch(r"(?:0|[1-9][0-9]{0,18})", raw) is None:
        raise ValueError("invalid bounded resource counter")
    value = int(raw)
    if value > (1 << 63) - 1:
        raise ValueError("invalid bounded resource counter")
    return value


def linux_cgroup_observation(files: dict[str, str]) -> dict[str, object]:
    """Decode an operator-supplied cgroup v2 snapshot, not host attestation.

    memory.peak accounts cgroup-charged memory, including cache/kernel charges;
    it is not a sum of per-process RSS or a Windows Job Object commit peak.
    This function reads no host files, changes no limits, and proves no membership.
    """
    required = {"memory.peak", "memory.max", "memory.events", "cpu.max", "pids.max"}
    if set(files) != required or any(type(v) is not str or len(v) > 4096 for v in files.values()):
        raise ValueError("invalid resource snapshot shape")
    peak = _counter(files["memory.peak"].strip())
    memory_limit = files["memory.max"].strip()
    memory_max = None if memory_limit == "max" else _counter(memory_limit)
    pids_limit = files["pids.max"].strip()
    pids_max = None if pids_limit == "max" else _counter(pids_limit)
    cpu = files["cpu.max"].split()
    if len(cpu) != 2:
        raise ValueError("invalid cpu.max")
    quota = None if cpu[0] == "max" else _counter(cpu[0])
    period = _counter(cpu[1])
    if period == 0 or quota == 0 or memory_max == 0 or pids_max == 0:
        raise ValueError("invalid resource limit")
    events: dict[str, int] = {}
    for line in files["memory.events"].splitlines():
        fields = line.split()
        if len(fields) != 2 or fields[0] in events or re.fullmatch(r"[a-z_]{1,32}", fields[0]) is None:
            raise ValueError("invalid memory.events")
        events[fields[0]] = _counter(fields[1])
    if not {"low", "high", "max", "oom", "oom_kill"}.issubset(events):
        raise ValueError("incomplete memory.events")
    return {
        "source": "operator_supplied_linux_cgroup_v2_snapshot",
        "memory_metric": "cgroup_charged_memory_peak_bytes_not_rss",
        "memory_peak_bytes": peak,
        "memory_max_bytes": memory_max,
        "cpu_quota_us": quota,
        "cpu_period_us": period,
        "pids_max": pids_max,
        "oom_events": events["oom"],
        "oom_kill_events": events["oom_kill"],
        "membership_verified": False,
        "enforcement_verified": False,
        "egress_verified": False,
        "acl_verified": False,
        "eligible_for_acceptance": False,
    }


def recovery_interval_ms(loss_confirmed_ns: int, completion_verified_ns: int) -> float:
    """Monotonic interval only; caller must separately prove loss and recovery."""
    if (type(loss_confirmed_ns) is not int or type(completion_verified_ns) is not int
            or not 0 <= loss_confirmed_ns <= completion_verified_ns < (1 << 63)):
        raise ValueError("invalid monotonic recovery interval")
    return (completion_verified_ns - loss_confirmed_ns) / 1_000_000


def preparation_status() -> dict[str, object]:
    """Report readiness only; no caller-supplied flag can authorize a campaign."""
    return {
        "schema_version": "mirrormind.b06_preparation.v1",
        "status": "preparation_only",
        "campaign_execution_available": False,
        "campaign_authorized": False,
        "environment_approved": False,
        "protocol_approved": False,
        "operational_release": False,
        "policy_proposal": proposal_policy().model_dump(mode="json"),
        "required_missing_evidence": [
            "approved_target_and_protocol", "aggregate_process_tree_peak_and_enforced_limits",
            "host_egress_and_acl_evidence", "actual_fault_recovery", "independent_review",
        ],
        "resource_snapshot_decoder": "linux_cgroup_v2_unverified_operator_snapshot_only",
        "recovery_interval_instrumentation": "monotonic_interval_only_not_fault_attestation",
        "metric_status": evaluate_proposed_metrics({}),
    }


if __name__ == "__main__":
    print(json.dumps(preparation_status(), sort_keys=True, indent=2))
