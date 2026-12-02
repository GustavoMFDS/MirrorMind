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
