"""Preparation correctness only: no qualification cohorts or target acceptance."""
import json
from datetime import date

import pytest

from mirrormind.api.durable_jobs import JobInput, JobStore
from mirrormind.api.job_supervisor import LocalJobSupervisor
from mirrormind.api.local_budgets import BudgetLimit, LocalBudgetPolicy
from mirrormind.api.resource_authorization import ResourceDenied
from scripts import prepare_b06_qualification as prep
from scripts.measure_local_synthetic_jobs import _dispatch_at


def request(seed=317):
    return JobInput(as_of=date(2011, 1, 26), replications=1, seed=seed)


def test_preparation_never_authorizes_campaign_and_preserves_missing_metrics(monkeypatch):
    monkeypatch.setattr(prep, "composition", lambda: pytest.fail("no store or worker"))
    status = prep.preparation_status()
    assert status["campaign_execution_available"] is False
    assert status["campaign_authorized"] is False
    assert status["environment_approved"] is False
    assert status["protocol_approved"] is False
    assert status["operational_release"] is False
    assert set(status["metric_status"].values()) == {"NOT_MEASURED"}
    assert prep.proposal_policy().owner_limit.simulation_runs == 72
    assert prep.proposal_policy().tenant_limit.transitions == 4032
    assert prep.proposal_policy().tenant_limit.wall_ms == 480000


def test_proposed_metric_thresholds_are_pure_and_missing_is_not_pass():
    values = prep.evaluate_proposed_metrics({"submission_p95_ms": 250,
                                            "drain_jobs_per_second": 0.24})
    assert values["submission_p95_ms"] == "PASS"
    assert values["drain_jobs_per_second"] == "FAIL"
    assert values["aggregate_peak_memory_bytes"] == "NOT_MEASURED"
    assert values["actual_fault_recovery_ms"] == "NOT_MEASURED"
    for invalid in (True, -1, float("nan"), float("inf")):
        with pytest.raises(ValueError, match="invalid measurement"):
            prep.evaluate_proposed_metrics({"submission_p95_ms": invalid})
    with pytest.raises(ValueError, match="unknown measurement"):
        prep.evaluate_proposed_metrics({"child_peak_memory_bytes": 100})


def test_preparation_real_single_job_ledger_and_owner_isolation(tmp_path):
    principals, authority = prep.composition()
    assert len({(p.issuer, p.tenant_id) for p in principals}) == 2
    policy = prep.proposal_policy()
    store = JobStore(tmp_path / "probe.db", authority, create=True, clock=lambda: 1000,
                     budget_policy=policy)
    job = store.submit(principals[0], "probe-one", request())
    before = prep.budget_snapshot(store, policy)
    assert before["reservation_counts"]["reserved"] == 1
    assert before["charged_totals"]["simulation_runs"] == 9
    for foreign in principals[1:]:
        for access in (store.get, store.cancel, store.result):
            with pytest.raises(ResourceDenied, match="^forbidden$"):
                access(foreign, job.job_id)
    assert prep.budget_snapshot(store, policy) == before
    supervisor = LocalJobSupervisor(store, lambda: _dispatch_at(principals, 1000))
    assert supervisor.run_once()
    result = store.result(principals[0], job.job_id)
    assert result.action_authorized is False and result.writes_performed is False
    after = prep.budget_snapshot(store, policy)
    assert after["reservation_counts"] == {"reserved": 0, "settled": 1, "forfeited": 0, "released": 0}
    assert after["charged_totals"]["simulation_runs"] == 9
    assert after["charged_totals"]["transitions"] == 252
    for name in ("model_calls", "input_tokens", "output_tokens"):
        assert after["charged_totals"][name] == 0
    serialized = json.dumps(after)
    assert not any(value in serialized for value in (job.job_id, "b06-owner-", "b06-tenant-", "probe-one"))
    backup = tmp_path / "backup.db"
    store.backup_to(backup)
    restored = JobStore.restore_from(backup, tmp_path / "restore.db", authority,
                                     clock=lambda: 1000, budget_policy=policy)
    assert prep.budget_snapshot(restored, policy) == after


def test_preparation_denies_shared_tenant_budget_before_extra_dispatch(tmp_path):
    principals, authority = prep.composition()
    proposed = prep.proposal_policy()
    unit = prep._job_budget_reservation(request())
    policy = LocalBudgetPolicy(version="b06-negative-test-v1", owner_limit=unit, tenant_limit=unit)
    store = JobStore(tmp_path / "denial.db", authority, create=True, clock=lambda: 1000,
                     budget_policy=policy)
    job = store.submit(principals[0], "first", request())
    with pytest.raises(BudgetLimit):
        store.submit(principals[1], "denied", request(318))
    store.submit(principals[2], "other-tenant", request(319))
    assert store.health_snapshot().total == 2
    assert store.cancel(principals[0], job.job_id).state == "cancelled"
    assert prep.budget_snapshot(store, policy)["reservation_counts"]["released"] == 1
    assert proposed != policy
    with pytest.raises(ValueError, match="matching ledger"):
        prep.budget_snapshot(store, proposed)


def _cgroup_fixture():
    return {"memory.peak": "104857600\n", "memory.max": "536870912\n",
            "cpu.max": "100000 100000\n", "pids.max": "32\n",
            "memory.events": "low 0\nhigh 0\nmax 0\noom 0\noom_kill 0\n"}


def test_cgroup_decoder_distinguishes_accounted_memory_from_rss_and_attestation():
    report = prep.linux_cgroup_observation(_cgroup_fixture())
    assert report["memory_peak_bytes"] == 104857600
    assert report["memory_max_bytes"] == 536870912
    assert report["memory_metric"] == "cgroup_charged_memory_peak_bytes_not_rss"
    for flag in ("membership_verified", "enforcement_verified", "egress_verified",
                 "acl_verified", "eligible_for_acceptance"):
        assert report[flag] is False
    unlimited = prep.linux_cgroup_observation({**_cgroup_fixture(), "memory.max": "max",
                                                "cpu.max": "max 100000", "pids.max": "max"})
    assert unlimited["memory_max_bytes"] is None
    assert unlimited["cpu_quota_us"] is None and unlimited["pids_max"] is None
    assert prep.preparation_status()["metric_status"]["aggregate_peak_memory_bytes"] == "NOT_MEASURED"


@pytest.mark.parametrize("field,value", [
    ("memory.peak", "-1"), ("memory.peak", "9" * 30), ("memory.max", "0"),
    ("memory.events", "oom 0\noom 1\n"), ("memory.events", "oom 0\n"),
    ("cpu.max", "100 0"), ("pids.max", "0"), ("memory.max", "1" * 4097),
])
def test_cgroup_decoder_rejects_invalid_snapshots(field, value):
    with pytest.raises(ValueError):
        prep.linux_cgroup_observation({**_cgroup_fixture(), field: value})


def test_recovery_interval_rejects_invalid_monotonic_order():
    assert prep.recovery_interval_ms(1000000, 3500000) == 2.5
    for start, end in ((True, 5), (5, 4), (-1, 5), (0, 1 << 63)):
        with pytest.raises(ValueError, match="invalid monotonic"):
            prep.recovery_interval_ms(start, end)


def test_preparation_worker_environment_does_not_inherit_synthetic_secret(monkeypatch):
    from mirrormind.api.job_supervisor import _worker_environment

    monkeypatch.setenv("B06_SYNTHETIC_SECRET_SENTINEL", "fictional-only")
    monkeypatch.setenv("HTTPS_PROXY", "http://synthetic.invalid:9999")
    env = _worker_environment()
    assert "B06_SYNTHETIC_SECRET_SENTINEL" not in env
    assert "HTTPS_PROXY" not in env
    assert env["PYTHONNOUSERSITE"] == "1"


def test_preparation_claim_process_exit_recovery_with_explicit_ledger(tmp_path, monkeypatch):
    import subprocess
    import sys
    import time
    from pathlib import Path

    from mirrormind.api import durable_jobs, job_supervisor

    # Shortened lease is explicitly test-only in both processes. No accepted
    # protocol timing or active-worker crash claim follows from this probe.
    lease_ms = 6000
    monkeypatch.setattr(durable_jobs, "LEASE_MS", lease_ms)
    principals, authority = prep.composition()
    policy = prep.proposal_policy()
    store = JobStore(tmp_path / "claim-loss.db", authority, create=True, budget_policy=policy)
    job = store.submit(principals[0], "claim-loss", request())
    root = Path(__file__).resolve().parents[2]
    code = """import os, sys
from pathlib import Path
from mirrormind.api import durable_jobs
from mirrormind.api.durable_jobs import JobStore
from scripts import prepare_b06_qualification as prep
from scripts.measure_local_synthetic_jobs import _fresh_dispatch
durable_jobs.LEASE_MS = int(sys.argv[2])
principals, authority = prep.composition()
store = JobStore(Path(sys.argv[1]), authority, budget_policy=prep.proposal_policy())
claim = store._claim(lambda: _fresh_dispatch(principals))
assert claim is not None and claim.generation == 1
assert store.get(principals[0], claim.job_id).state == 'running'
print('claim committed before dispatch', flush=True)
os._exit(73)
"""
    child = subprocess.run([sys.executable, "-c", code, str(store.path), str(lease_ms)],
                           cwd=root, env=job_supervisor._worker_environment(),
                           capture_output=True, text=True, timeout=15, check=False)
    loss = time.monotonic_ns()
    assert child.returncode == 73, child.stderr
    assert child.stdout.strip() == "claim committed before dispatch"
    reopened = JobStore(store.path, authority, budget_policy=policy)
    assert reopened.get(principals[0], job.job_id).state == "running"
    assert prep.budget_snapshot(reopened, policy)["reservation_counts"]["reserved"] == 1
    deadline = time.monotonic() + 10
    while reopened.get(principals[0], job.job_id).state == "running" and time.monotonic() < deadline:
        time.sleep(0.05)
    assert reopened.get(principals[0], job.job_id).state == "queued"
    assert prep.budget_snapshot(reopened, policy)["reservation_counts"]["forfeited"] == 1
    from scripts.measure_local_synthetic_jobs import _fresh_dispatch
    assert LocalJobSupervisor(reopened, lambda: _fresh_dispatch(principals)).run_once()
    receipt = reopened.get(principals[0], job.job_id)
    result = reopened.result(principals[0], job.job_id)
    elapsed_ms = prep.recovery_interval_ms(loss, time.monotonic_ns())
    assert receipt.state == "succeeded" and receipt.attempt == receipt.generation == 2
    assert result.generation == 2 and result.action_authorized is False
    after = prep.budget_snapshot(reopened, policy)
    assert after["reservation_counts"] == {"reserved": 0, "settled": 1, "forfeited": 1, "released": 0}
    assert after["charged_totals"]["simulation_runs"] == 18
    assert after["charged_totals"]["transitions"] == 504
    assert elapsed_ms > 0
    assert prep.preparation_status()["metric_status"]["actual_fault_recovery_ms"] == "NOT_MEASURED"
