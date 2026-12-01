"""Local fictional job store ownership, persistence and admission tests."""
import sqlite3
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from datetime import date

import pytest

from mirrormind.api.auth import AuthenticatedPrincipal
from mirrormind.api.durable_jobs import (
    DispatchGrant,
    DispatchSnapshot,
    JobConflict,
    JobInput,
    JobLimit,
    JobStore,
)
from mirrormind.api.resource_authorization import (
    ResourceAuthorizer,
    ResourceDenied,
    ResourceGrant,
    TenantCorpus,
)

ISSUER = "https://issuer.example.test/"
SCOPES = frozenset({"jobs:submit", "jobs:read", "jobs:cancel", "decisions:execute"})
A = AuthenticatedPrincipal(ISSUER, "alice", "tenant-a", SCOPES)
B = AuthenticatedPrincipal(ISSUER, "alice", "tenant-b", SCOPES)
C = AuthenticatedPrincipal(ISSUER, "bob", "tenant-a", SCOPES)
D = AuthenticatedPrincipal("https://other.example.test/", "alice", "tenant-a", SCOPES)


def authority(*principals):
    grants = tuple(ResourceGrant(issuer=p.issuer, subject=p.subject, tenant_id=p.tenant_id,
                                 fixture_principal_id=f"opaque-{i}",
                                 tool_names=("run_synthetic_retail_decision",))
                   for i, p in enumerate(principals))
    partitions = sorted({(p.issuer, p.tenant_id) for p in principals})
    return ResourceAuthorizer(grants, tuple(TenantCorpus(issuer=i, tenant_id=t, documents=())
                                           for i, t in partitions))


def request(seed=317):
    return JobInput(as_of=date(2011, 1, 26), replications=1, seed=seed)


@pytest.fixture
def store(tmp_path):
    return JobStore(tmp_path / "jobs.db", authority(A, B, C, D), create=True, clock=lambda: 1000)


def test_idempotency_reopen_and_conflict(store):
    first = store.submit(A, "key-one", request())
    assert first.state == "queued" and first.deadline_ms == 121000
    reopened = JobStore(store.path, authority(A, B, C, D), clock=lambda: 2000)
    assert reopened.submit(A, "key-one", request()) == first
    assert reopened.get(A, first.job_id) == first
    with pytest.raises(JobConflict):
        reopened.submit(A, "key-one", request(318))
    assert reopened.get(A, first.job_id) == first


def test_foreign_owners_and_scopes_deny_uniformly(store):
    job = store.submit(A, "same-key", request())
    for p in (B, C, D):
        assert store.submit(p, "same-key", request()).job_id != job.job_id
        for key in (job.job_id, "0" * 32):
            with pytest.raises(ResourceDenied, match="^forbidden$"):
                store.get(p, key)
            with pytest.raises(ResourceDenied, match="^forbidden$"):
                store.cancel(p, key)
    with pytest.raises(ResourceDenied):
        store.submit(replace(A, scopes=frozenset({"jobs:submit"})), "x", request())
    with pytest.raises(ResourceDenied):
        store.get(replace(A, scopes=frozenset({"jobs:cancel"})), job.job_id)
    revoked = JobStore(store.path, authority(B), clock=lambda: 1000)
    with pytest.raises(ResourceDenied):
        revoked.get(A, job.job_id)


def test_concurrent_idempotent_submission_and_owner_quota(store):
    def submit(_):
        s = JobStore(store.path, authority(A, B, C, D), clock=lambda: 1000)
        return s.submit(A, "same", request()).job_id
    with ThreadPoolExecutor(max_workers=4) as pool:
        assert len(set(pool.map(submit, range(8)))) == 1
    for i in range(7):
        store.submit(A, f"key-{i}", request())
    with pytest.raises(JobLimit):
        store.submit(A, "overflow", request())
    assert store.submit(A, "same", request()).state == "queued"


def test_cancel_and_expiry_are_terminal(store):
    a = store.submit(A, "first", request())
    b = store.submit(A, "second", request())
    assert store.cancel(A, a.job_id).state == "cancelled"
    assert store.cancel(A, a.job_id).state == "cancelled"
    reopened = JobStore(store.path, authority(A), clock=lambda: 121000)
    assert reopened.get(A, b.job_id).state == "timed_out"
    assert reopened.cancel(A, b.job_id).state == "timed_out"
    assert reopened.submit(A, "first", request()).state == "cancelled"


def test_bad_inputs_and_missing_store_refused(store, tmp_path):
    with pytest.raises(ValueError):
        JobStore(tmp_path / "missing.db", authority(A))
    with pytest.raises(ValueError):
        JobStore(store.path, authority(A), create=True)
    for req in (JobInput.model_construct(as_of=date(2011, 1, 26), replications=4, seed=317),
                JobInput.model_construct(as_of=date(2026, 1, 1), replications=1, seed=317)):
        with pytest.raises(ValueError):
            store.submit(A, "bad", req)
    with pytest.raises(ValueError):
        store.submit(A, "*", request())


def test_corrupt_persisted_input_and_schema_refused(store):
    job = store.submit(A, "key", request())
    with sqlite3.connect(store.path) as con:
        con.execute("UPDATE jobs SET input_sha256=? WHERE job_id=?", ("0" * 64, job.job_id))
    with pytest.raises(ValueError, match="invalid persisted job"):
        store.get(A, job.job_id)
    with sqlite3.connect(store.path) as con:
        con.execute("PRAGMA user_version=99")
    with pytest.raises(ValueError, match="unsupported job store schema"):
        JobStore(store.path, authority(A))


def test_global_limit_counts_terminal_rows(store):
    for principal in (A, B, C, D):
        for i in range(8):
            job = store.submit(principal, f"key-{i}", request())
            store.cancel(principal, job.job_id)
    extra = AuthenticatedPrincipal(ISSUER, "extra", "tenant-a", SCOPES)
    reopened = JobStore(store.path, authority(A, B, C, D, extra), clock=lambda: 1000)
    with pytest.raises(JobLimit):
        reopened.submit(extra, "key", request())


def test_backward_clock_and_no_dispatch(store):
    job = store.submit(A, "key", request())
    reopened = JobStore(store.path, authority(A), clock=lambda: 999)
    with pytest.raises(ValueError, match="job clock precedes creation"):
        reopened.cancel(A, job.job_id)
    assert store.get(A, job.job_id).state == "queued"
    assert not hasattr(store, "claim") and not hasattr(store, "dispatch")


def test_job_store_never_persists_token_or_scope(store):
    job = store.submit(A, "key", request())
    data = store.path.read_bytes()
    assert b"jobs:submit" not in data and b"decisions:execute" not in data
    assert "alice" not in job.model_dump_json() and "tenant-a" not in job.model_dump_json()


def dispatch(*principals, issued=1000, expires=31000):
    return DispatchSnapshot(grants=tuple(DispatchGrant(issuer=p.issuer, subject=p.subject,
        tenant_id=p.tenant_id, issued_ms=issued, expires_ms=expires) for p in principals))


def test_atomic_claim_and_recovery_generation(tmp_path):
    now = [1000]
    path = tmp_path / "jobs.db"
    store = JobStore(path, authority(A, B), create=True, clock=lambda: now[0])
    first = store.submit(A, "a", request())
    store.submit(B, "b", request())
    def take(_):
        other = JobStore(path, authority(A, B), clock=lambda: now[0])
        return other._claim(lambda: dispatch(A, B))
    with ThreadPoolExecutor(max_workers=4) as pool:
        claims = [c for c in pool.map(take, range(8)) if c is not None]
    assert len(claims) == 1
    claim = claims[0]
    assert claim.generation == claim.attempt == 1 and claim.lease_until_ms == 46000
    assert store.get(A if claim.job_id == first.job_id else B, claim.job_id).state == "running"
    now[0] = 46000
    reopened = JobStore(path, authority(A, B), clock=lambda: now[0])
    replacement = reopened._claim(lambda: dispatch(A, B, issued=46000, expires=76000))
    assert replacement.job_id == claim.job_id and replacement.generation == replacement.attempt == 2
    assert not reopened._fail_claim(claim, "worker_failed")
    assert reopened._fail_claim(replacement, "worker_failed")
    assert not reopened._fail_claim(replacement, "worker_failed")


def test_expired_lease_attempt_limit_and_deadline(tmp_path):
    now = [1000]
    store = JobStore(tmp_path / "jobs.db", authority(A), create=True, clock=lambda: now[0])
    job = store.submit(A, "a", request())
    for instant in (1000, 46000):
        now[0] = instant
        claim = store._claim(lambda instant=instant: dispatch(A, issued=instant, expires=instant+30000))
        assert claim is not None
    now[0] = 91000
    assert store._claim(lambda: dispatch(A, issued=91000, expires=121000)) is None
    result = store.get(A, job.job_id)
    assert result.state == "failed" and result.failure_code == "attempts_exhausted"
    next_job = store.submit(A, "b", request())
    now[0] = next_job.deadline_ms
    assert store._claim(lambda: dispatch(A, issued=now[0], expires=now[0]+30000)) is None
    assert store.get(A, next_job.job_id).state == "timed_out"


@pytest.mark.parametrize("source", [lambda: dispatch(), lambda: dispatch(A, issued=0, expires=1000), lambda: None])
def test_dispatch_denied_without_claim(store, source):
    job = store.submit(A, "a", request())
    assert store._claim(source) is None
    result = store.get(A, job.job_id)
    assert result.state == "failed" and result.failure_code == "authority_denied" and result.attempt == 0


def test_cancel_wins_and_late_worker_failure_does_not_overwrite(store):
    job = store.submit(A, "a", request())
    claim = store._claim(lambda: dispatch(A))
    assert claim is not None and claim.job_id == job.job_id
    assert store.cancel(A, job.job_id).state == "cancelled"
    assert not store._fail_claim(claim, "worker_failed")
    assert store.get(A, job.job_id).state == "cancelled"


def test_recheck_revocation_and_expiry(store):
    job = store.submit(A, "a", request())
    claim = store._claim(lambda: dispatch(A))
    assert claim is not None and store._check_claim(claim, lambda: dispatch(A))
    assert not store._check_claim(claim, lambda: dispatch())
    assert store.get(A, job.job_id).failure_code == "authority_denied"
    assert not store._check_claim(claim, lambda: dispatch(A))


def test_backward_clock_after_observation_refused(tmp_path):
    now = [1000]
    store = JobStore(tmp_path / "jobs.db", authority(A), create=True, clock=lambda: now[0])
    job = store.submit(A, "a", request())
    now[0] = 2000
    store.get(A, job.job_id)
    now[0] = 1500
    with pytest.raises(ValueError, match="clock moved backwards"):
        store.cancel(A, job.job_id)


def test_dispatch_snapshot_rejects_duplicate_and_long_grants():
    g = dispatch(A).grants[0]
    with pytest.raises(ValueError):
        DispatchSnapshot(grants=(g, g))
    with pytest.raises(ValueError):
        dispatch(A, expires=31001)


def test_authority_outage_and_revoked_resource_grant(store):
    first = store.submit(A, "first", request())
    def unavailable():
        raise RuntimeError("sensitive diagnostic")
    assert store._claim(unavailable) is None
    assert store.get(A, first.job_id).failure_code == "authority_denied"
    second = store.submit(A, "second", request())
    revoked = JobStore(store.path, authority(B), clock=lambda: 1000)
    assert revoked._claim(lambda: dispatch(A)) is None
    assert store.get(A, second.job_id).failure_code == "authority_denied"


def test_grant_expires_during_authority_lookup(tmp_path):
    now = [1000]
    store = JobStore(tmp_path / "jobs.db", authority(A), create=True, clock=lambda: now[0])
    job = store.submit(A, "first", request())
    def slow():
        now[0] = 31000
        return dispatch(A)
    assert store._claim(slow) is None
    assert store.get(A, job.job_id).failure_code == "authority_denied"


def test_running_attempt_timeout_and_forged_fence(tmp_path):
    now = [1000]
    store = JobStore(tmp_path / "jobs.db", authority(A), create=True, clock=lambda: now[0])
    job = store.submit(A, "first", request())
    claim = store._claim(lambda: dispatch(A))
    assert claim is not None
    assert not store._fail_claim(replace(claim, generation=2), "worker_failed")
    now[0] = 31000
    assert not store._check_claim(claim, lambda: dispatch(A, issued=31000, expires=61000))
    result = store.get(A, job.job_id)
    assert result.state == "timed_out" and result.attempt == 1
    assert not store._fail_claim(claim, "worker_failed")


def test_intermediate_a1_schema_not_silently_migrated(store):
    with sqlite3.connect(store.path) as con:
        con.execute("PRAGMA user_version=1")
    with pytest.raises(ValueError, match="unsupported job store schema"):
        JobStore(store.path, authority(A))
