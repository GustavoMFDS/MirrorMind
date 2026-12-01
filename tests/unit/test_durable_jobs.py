"""Local fictional job store ownership, persistence and admission tests."""
import sqlite3
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from datetime import date

import pytest

from mirrormind.api.auth import AuthenticatedPrincipal
from mirrormind.api.durable_jobs import JobConflict, JobInput, JobLimit, JobStore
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
