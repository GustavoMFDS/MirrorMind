"""Local fictional job store ownership, persistence and admission tests."""
import json
import sqlite3
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from datetime import date

import pytest

from mirrormind.api.auth import AuthenticatedPrincipal
from mirrormind.api.durable_jobs import (
    MAX_BACKUP_BYTES,
    MAX_OWNER_JOBS,
    DispatchGrant,
    DispatchSnapshot,
    JobConflict,
    JobInput,
    JobLimit,
    JobStore,
    LocalBudgetPolicy,
    LocalBudgetUsage,
)
from mirrormind.api.local_budgets import BudgetLimit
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


def _local_budget_policy(*, owner_jobs=1, tenant_jobs=1, model_calls_per_job=0,
                         input_tokens_per_job=0, output_tokens_per_job=0):
    def limit(jobs):
        return LocalBudgetUsage(
            simulation_runs=9 * jobs,
            transitions=252 * jobs,
            model_calls=model_calls_per_job * jobs,
            input_tokens=input_tokens_per_job * jobs,
            output_tokens=output_tokens_per_job * jobs,
            wall_ms=30_000 * jobs,
        )

    return LocalBudgetPolicy(
        version="synthetic-test-v1",
        owner_limit=limit(owner_jobs),
        tenant_limit=limit(tenant_jobs),
    )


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


def test_schema_v3_explicit_copy_migration_preserves_original_and_jobs(tmp_path):
    import hashlib

    from mirrormind.api.durable_jobs import _SCHEMA_V3_TABLE, _canonical, _digest

    legacy_path = tmp_path / "schema-v3.sqlite"
    payload = _canonical(request())
    with sqlite3.connect(legacy_path) as con:
        con.execute(_SCHEMA_V3_TABLE)
        con.execute("PRAGMA user_version=3")
        con.execute(
            "INSERT INTO jobs(job_id,issuer,subject,tenant,kind,idem,input_json,input_sha256,"
            "created_ms,deadline_ms,state) VALUES(?,?,?,?,?,?,?,?,?,?,?)",
            ("1" * 32, A.issuer, A.subject, A.tenant_id,
             "retail.synthetic_decision.v1", "legacy-key", payload, _digest(payload),
             1000, 121000, "queued"),
        )
    source_before = hashlib.sha256(legacy_path.read_bytes()).hexdigest()
    destination = tmp_path / "schema-v4.sqlite"

    migrated = JobStore.migrate_schema_v3(
        legacy_path, destination, authority(A), clock=lambda: 1000,
    )

    assert migrated.get(A, "1" * 32).state == "queued"
    assert migrated.health_snapshot().database_schema_version == 4
    assert hashlib.sha256(legacy_path.read_bytes()).hexdigest() == source_before
    with sqlite3.connect(legacy_path) as con:
        assert con.execute("PRAGMA user_version").fetchone()[0] == 3
    with sqlite3.connect(destination) as con:
        assert con.execute("PRAGMA user_version").fetchone()[0] == 4
        assert con.execute("SELECT count(*) FROM budget_policy").fetchone()[0] == 0


def test_fenced_completion_and_result_reopen(store):
    from mirrormind.domains.retail.synthetic_decision_workflow import (
        run_synthetic_decision_workflow,
    )

    job = store.submit(A, "result", request())
    claim = store._claim(lambda: dispatch(A))
    assert claim is not None
    output = run_synthetic_decision_workflow(claim.request.workflow_request())
    assert store._complete_claim(claim, output, lambda: dispatch(A))
    reopened = JobStore(store.path, authority(A, B), clock=lambda: 2000)
    receipt = reopened.get(A, job.job_id)
    assert receipt.state == "succeeded" and receipt.result_sha256 is not None
    result = reopened.result(A, job.job_id)
    assert result.workflow == json.loads(json.dumps(output)) and result.generation == 1
    assert result.input_sha256 == receipt.input_sha256
    assert result.result_sha256 == receipt.result_sha256
    assert not reopened._complete_claim(claim, output, lambda: dispatch(A))
    assert reopened.cancel(A, job.job_id) == receipt
    with pytest.raises(ResourceDenied):
        reopened.result(B, job.job_id)


@pytest.mark.parametrize("mutation", ["flag", "digest", "seed", "schema", "extra", "oversize"])
def test_invalid_worker_output_never_persists(store, mutation):
    from mirrormind.domains.retail.synthetic_decision_workflow import (
        _canonical_json_sha256,
        run_synthetic_decision_workflow,
    )

    job = store.submit(A, "result", request())
    claim = store._claim(lambda: dispatch(A))
    output = run_synthetic_decision_workflow(claim.request.workflow_request())
    if mutation == "flag":
        output["action_authorized"] = True
    elif mutation == "digest":
        output["trace_sha256"] = "0" * 64
    elif mutation == "seed":
        output["simulation"]["result"]["seed"] = 99
    elif mutation == "schema":
        output["schema_version"] = "unknown"
    elif mutation == "extra":
        output["extra"] = "unexpected"
    else:
        output["extra"] = "x" * 300000
    output.pop("workflow_result_sha256")
    output["workflow_result_sha256"] = _canonical_json_sha256(output)
    assert not store._complete_claim(claim, output, lambda: dispatch(A))
    assert store.get(A, job.job_id).failure_code == "invalid_output"
    with pytest.raises(ValueError):
        store.result(A, job.job_id)


def test_completion_rechecks_authority_and_cancellation(store):
    from mirrormind.domains.retail.synthetic_decision_workflow import (
        run_synthetic_decision_workflow,
    )

    job = store.submit(A, "a", request())
    claim = store._claim(lambda: dispatch(A))
    output = run_synthetic_decision_workflow(claim.request.workflow_request())
    assert not store._complete_claim(claim, output, lambda: dispatch())
    assert store.get(A, job.job_id).failure_code == "authority_denied"
    job = store.submit(A, "b", request())
    claim = store._claim(lambda: dispatch(A))
    store.cancel(A, job.job_id)
    assert not store._complete_claim(claim, output, lambda: dispatch(A))
    assert store.get(A, job.job_id).state == "cancelled"


def test_abstention_is_successful_non_authorizing_job(store):
    from mirrormind.domains.retail.synthetic_decision_workflow import (
        run_synthetic_decision_workflow,
    )

    req = request().model_copy(update={"as_of": date(2011, 1, 27)})
    job = store.submit(A, "abstain", req)
    claim = store._claim(lambda: dispatch(A))
    output = run_synthetic_decision_workflow(claim.request.workflow_request())
    assert store._complete_claim(claim, output, lambda: dispatch(A))
    result = store.result(A, job.job_id)
    assert result.workflow["status"] == "abstained_required_history_unavailable"
    assert not result.action_authorized and not result.writes_performed


def test_persisted_result_corruption_refused(store):
    from mirrormind.domains.retail.synthetic_decision_workflow import (
        run_synthetic_decision_workflow,
    )

    job = store.submit(A, "result", request())
    claim = store._claim(lambda: dispatch(A))
    output = run_synthetic_decision_workflow(claim.request.workflow_request())
    assert store._complete_claim(claim, output, lambda: dispatch(A))
    with sqlite3.connect(store.path) as con:
        con.execute("UPDATE jobs SET result_sha256=? WHERE job_id=?", ("0" * 64, job.job_id))
    with pytest.raises(ValueError, match="invalid persisted job"):
        store.get(A, job.job_id)
    with pytest.raises(ValueError, match="invalid persisted job"):
        store.result(A, job.job_id)


def test_cancel_completion_race_is_transactional(tmp_path):
    from mirrormind.domains.retail.synthetic_decision_workflow import (
        run_synthetic_decision_workflow,
    )

    store = JobStore(tmp_path / "jobs.db", authority(A), create=True, clock=lambda: 1000)
    for i in range(6):
        job = store.submit(A, f"race-{i}", request())
        claim = store._claim(lambda: dispatch(A))
        output = run_synthetic_decision_workflow(claim.request.workflow_request())
        other = JobStore(store.path, authority(A), clock=lambda: 1000)
        with ThreadPoolExecutor(max_workers=2) as pool:
            completion = pool.submit(store._complete_claim, claim, output, lambda: dispatch(A))
            cancellation = pool.submit(other.cancel, A, job.job_id)
            completed = completion.result()
            cancelled = cancellation.result()
        final = store.get(A, job.job_id)
        assert final == cancelled
        assert final.state == ("succeeded" if completed else "cancelled")
        assert (final.result_sha256 is not None) == completed
        if not completed:
            with pytest.raises(ValueError, match="job result unavailable"):
                store.result(A, job.job_id)


def test_result_binding_rejects_another_valid_request(store):
    from mirrormind.domains.retail.synthetic_decision_workflow import (
        run_synthetic_decision_workflow,
    )

    job = store.submit(A, "result", request())
    claim = store._claim(lambda: dispatch(A))
    wrong = run_synthetic_decision_workflow(request(318).workflow_request())
    assert not store._complete_claim(claim, wrong, lambda: dispatch(A))
    assert store.get(A, job.job_id).failure_code == "invalid_output"


def test_result_expiry_during_final_authority_check(tmp_path):
    from mirrormind.domains.retail.synthetic_decision_workflow import (
        run_synthetic_decision_workflow,
    )

    now = [1000]
    store = JobStore(tmp_path / "jobs.db", authority(A), create=True, clock=lambda: now[0])
    job = store.submit(A, "result", request())
    claim = store._claim(lambda: dispatch(A))
    output = run_synthetic_decision_workflow(claim.request.workflow_request())
    def expired():
        now[0] = 31000
        return dispatch(A, issued=31000, expires=61000)
    assert not store._complete_claim(claim, output, expired)
    assert store.get(A, job.job_id).state == "timed_out"


def _test_python_argv(source, *args):
    import os
    import sys
    from pathlib import Path

    if os.name == "nt":
        executable = getattr(sys, "_base_executable", None)
        site_packages = Path(sys.prefix) / "Lib" / "site-packages"
        if not isinstance(executable, str) or not Path(executable).is_file():
            raise RuntimeError("base Python interpreter unavailable for process test")
        if not site_packages.is_dir():
            raise RuntimeError("virtualenv packages unavailable for process test")
        bootstrap = (
            "import site; "
            f"site.addsitedir({str(site_packages)!r}); "
            f"exec({source!r})"
        )
        return [str(executable), "-c", bootstrap, *args]
    return [sys.executable, "-c", source, *args]


def _install_test_worker(monkeypatch, source):
    from mirrormind.api import job_supervisor

    monkeypatch.setattr(
        job_supervisor, "_worker_argv", lambda: _test_python_argv(source)
    )


def _test_child_alive(pid):
    import ctypes
    import os

    if os.name == "nt":
        from ctypes import wintypes

        win_dll_name = "WinDLL"
        kernel32 = getattr(ctypes, win_dll_name)("kernel32", use_last_error=True)
        kernel32.OpenProcess.argtypes = [wintypes.DWORD, wintypes.BOOL, wintypes.DWORD]
        kernel32.OpenProcess.restype = wintypes.HANDLE
        kernel32.WaitForSingleObject.argtypes = [wintypes.HANDLE, wintypes.DWORD]
        kernel32.WaitForSingleObject.restype = wintypes.DWORD
        kernel32.CloseHandle.argtypes = [wintypes.HANDLE]
        kernel32.CloseHandle.restype = wintypes.BOOL
        handle = kernel32.OpenProcess(0x00100000, False, pid)  # SYNCHRONIZE
        if not handle:
            return False
        try:
            return kernel32.WaitForSingleObject(handle, 0) == 0x00000102
        finally:
            kernel32.CloseHandle(handle)
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        return True
    return True


def _wait_for_test_child_exit(pid, timeout=5.0):
    import time

    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        if not _test_child_alive(pid):
            return
        time.sleep(0.02)
    assert not _test_child_alive(pid)


def _kill_test_child(pid):
    import ctypes
    import os
    import signal

    if os.name == "nt":
        from ctypes import wintypes

        win_dll_name = "WinDLL"
        kernel32 = getattr(ctypes, win_dll_name)("kernel32", use_last_error=True)
        kernel32.OpenProcess.argtypes = [wintypes.DWORD, wintypes.BOOL, wintypes.DWORD]
        kernel32.OpenProcess.restype = wintypes.HANDLE
        kernel32.TerminateProcess.argtypes = [wintypes.HANDLE, wintypes.UINT]
        kernel32.TerminateProcess.restype = wintypes.BOOL
        kernel32.WaitForSingleObject.argtypes = [wintypes.HANDLE, wintypes.DWORD]
        kernel32.WaitForSingleObject.restype = wintypes.DWORD
        kernel32.CloseHandle.argtypes = [wintypes.HANDLE]
        kernel32.CloseHandle.restype = wintypes.BOOL
        handle = kernel32.OpenProcess(0x0001 | 0x00100000, False, pid)
        if handle:
            try:
                kernel32.TerminateProcess(handle, 1)
                kernel32.WaitForSingleObject(handle, 5000)
            finally:
                kernel32.CloseHandle(handle)
        return
    try:
        os.kill(pid, signal.SIGKILL)
    except ProcessLookupError:
        pass


def test_supervisor_runs_fixed_worker_and_persists_bound_result(store):
    from mirrormind.api.job_supervisor import LocalJobSupervisor

    job = store.submit(A, "supervisor-success", request())
    supervisor = LocalJobSupervisor(store, lambda: dispatch(A))
    assert supervisor.run_once()
    receipt = store.get(A, job.job_id)
    result = store.result(A, job.job_id)
    assert receipt.state == "succeeded"
    assert result.generation == receipt.generation == 1
    assert result.input_sha256 == receipt.input_sha256
    assert result.workflow["status"] == "synthetic_comparison_ready_experimental"
    assert result.action_authorized is False and result.writes_performed is False


def test_windows_native_api_adapters_are_platform_guarded():
    import os

    from mirrormind.api import job_supervisor

    if os.name == "nt":
        windows_ctypes = job_supervisor._windows_ctypes_api()
        windows_msvcrt = job_supervisor._windows_msvcrt_api()
        assert callable(windows_ctypes.WinDLL)
        assert callable(windows_ctypes.get_last_error)
        assert callable(windows_msvcrt.locking)
        assert windows_msvcrt.LK_NBLCK != windows_msvcrt.LK_UNLCK
        return

    with pytest.raises(RuntimeError, match="Windows-only"):
        job_supervisor._windows_ctypes_api()
    with pytest.raises(RuntimeError, match="Windows-only"):
        job_supervisor._windows_msvcrt_api()


def test_job_health_snapshot_is_aggregate_and_complete(store):
    store.submit(A, "health-key", request())

    health = store.health_snapshot()

    assert health.queued == 1
    assert health.running == health.cancelled == health.timed_out == 0
    assert health.failed == health.succeeded == 0
    assert health.total == 1
    assert health.database_schema_version == 4
    assert health.schema_status == "supported"
    assert "alice" not in health.model_dump_json()
    assert "tenant-a" not in health.model_dump_json()


def test_job_health_snapshot_fails_closed_when_store_disappears(store):
    store.path.unlink()

    with pytest.raises(ValueError, match="job store unavailable"):
        store.health_snapshot()


def test_job_health_snapshot_fails_closed_on_unsupported_schema(store):
    with sqlite3.connect(store.path) as con:
        con.execute("PRAGMA user_version=99")

    with pytest.raises(ValueError, match="unsupported job store schema"):
        store.health_snapshot()


def test_job_store_backup_and_restore_round_trip(store, tmp_path):
    from mirrormind.api.job_supervisor import LocalJobSupervisor

    job = store.submit(A, "backup-key", request())
    assert LocalJobSupervisor(store, lambda: dispatch(A)).run_once()
    receipt = store.get(A, job.job_id)
    result = store.result(A, job.job_id)
    backup_path = tmp_path / "jobs-backup.sqlite"

    backup = store.backup_to(backup_path)
    restored = JobStore.restore_from(
        backup_path, tmp_path / "jobs-restored.sqlite", authority(A, B, C, D),
        clock=lambda: 1000,
    )

    assert backup.job_count == 1
    assert backup.database_schema_version == 4
    assert len(backup.database_sha256) == 64
    assert "alice" not in backup.model_dump_json()
    assert restored.get(A, job.job_id) == receipt
    assert restored.result(A, job.job_id) == result
    assert restored.health_snapshot().succeeded == 1


def test_job_store_backup_refuses_overwrite_and_corrupt_restore(store, tmp_path):
    existing = tmp_path / "keep.sqlite"
    existing.write_bytes(b"preserve existing bytes")

    with pytest.raises(ValueError, match="backup destination already exists"):
        store.backup_to(existing)
    assert existing.read_bytes() == b"preserve existing bytes"

    corrupt = tmp_path / "corrupt.sqlite"
    corrupt.write_bytes(b"not a sqlite database")
    restored_path = tmp_path / "must-not-install.sqlite"
    with pytest.raises(ValueError, match="invalid local job database"):
        JobStore.restore_from(corrupt, restored_path, authority(A), clock=lambda: 1000)
    assert not restored_path.exists()


def test_job_store_restore_rejects_oversized_and_unknown_schemas(tmp_path):
    oversized = tmp_path / "oversized.sqlite"
    with oversized.open("wb") as stream:
        stream.truncate(MAX_BACKUP_BYTES + 1)
    oversized_target = tmp_path / "oversized-restored.sqlite"
    with pytest.raises(ValueError, match="invalid local job database"):
        JobStore.restore_from(oversized, oversized_target, authority(A), clock=lambda: 1000)
    assert not oversized_target.exists()

    unknown_schema = tmp_path / "unknown-schema.sqlite"
    with sqlite3.connect(unknown_schema) as con:
        con.execute("CREATE TABLE jobs (unexpected TEXT)")
        con.execute("PRAGMA user_version=99")
    schema_target = tmp_path / "unknown-schema-restored.sqlite"
    with pytest.raises(ValueError, match="unsupported or corrupt local job database"):
        JobStore.restore_from(unknown_schema, schema_target, authority(A), clock=lambda: 1000)
    assert not schema_target.exists()


def test_job_store_restore_rejects_semantically_corrupt_rows(store, tmp_path):
    store.submit(A, "corrupt-backup-key", request())
    with sqlite3.connect(store.path) as con:
        con.execute("UPDATE jobs SET input_json='{}'")
    restored_path = tmp_path / "invalid-row-restored.sqlite"

    with pytest.raises(ValueError, match="invalid persisted job"):
        JobStore.restore_from(store.path, restored_path, authority(A), clock=lambda: 1000)
    assert not restored_path.exists()


def _insert_raw_job(store, *, job_id: str, owner: tuple[str, str, str] | None = None,
                    idem: str | None = None, state: str | None = None,
                    running_attempt: bool = False) -> None:
    """Clone a real valid row while allowing a test to corrupt one collection invariant."""
    with sqlite3.connect(store.path) as con:
        base = con.execute("SELECT * FROM jobs ORDER BY created_ms,job_id LIMIT 1").fetchone()
        assert base is not None
        fields = list(base)
        fields[0] = job_id
        fields[5] = f"raw-{job_id[:20]}"
        if owner is not None:
            fields[1:4] = owner
        if idem is not None:
            fields[5] = idem
        if state is not None:
            fields[10] = state
        if running_attempt:
            fields[10] = "running"
            fields[11] = fields[12] = 1
            fields[13] = fields[8]
            fields[14] = min(fields[8] + 45_000, fields[9])
        con.execute(
            "INSERT INTO jobs VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)", fields
        )


def test_health_backup_and_restore_reject_owner_quota_overflow(store, tmp_path):
    store.submit(A, "quota-base", request())
    for index in range(MAX_OWNER_JOBS):
        _insert_raw_job(
            store,
            job_id=f"{index + 1:032x}",
            owner=(A.issuer, A.subject, A.tenant_id),
            idem=f"quota-overflow-{index}",
        )
    assert MAX_OWNER_JOBS + 1 == 9
    backup_path = tmp_path / "over-quota-backup.sqlite"
    restored_path = tmp_path / "over-quota-restored.sqlite"

    with pytest.raises(ValueError, match="owner quota"):
        store.health_snapshot()
    with pytest.raises(ValueError, match="owner quota"):
        store.backup_to(backup_path)
    with pytest.raises(ValueError, match="owner quota"):
        JobStore.restore_from(store.path, restored_path, authority(A), clock=lambda: 1000)

    assert not backup_path.exists()
    assert not restored_path.exists()


def test_health_backup_and_restore_reject_multiple_running_jobs(store, tmp_path):
    store.submit(A, "running-base", request())
    _insert_raw_job(store, job_id="a" * 32, running_attempt=True)
    _insert_raw_job(store, job_id="b" * 32, running_attempt=True)
    backup_path = tmp_path / "multiple-running-backup.sqlite"
    restored_path = tmp_path / "multiple-running-restored.sqlite"

    with pytest.raises(ValueError, match="running job limit"):
        store.health_snapshot()
    with pytest.raises(ValueError, match="running job limit"):
        store.backup_to(backup_path)
    with pytest.raises(ValueError, match="running job limit"):
        JobStore.restore_from(store.path, restored_path, authority(A), clock=lambda: 1000)

    assert not backup_path.exists()
    assert not restored_path.exists()


@pytest.mark.parametrize(
    ("column", "value"),
    [("issuer", "not-a-url"), ("tenant", "invalid tenant"), ("idem", "has space")],
)
def test_job_health_and_backup_reject_invalid_identity_or_idempotency(
    store, column: str, value: str, tmp_path,
):
    job = store.submit(A, f"identity-{column}", request())
    with sqlite3.connect(store.path) as con:
        con.execute(f"UPDATE jobs SET {column}=? WHERE job_id=?", (value, job.job_id))

    with pytest.raises(ValueError, match="invalid persisted job"):
        store.health_snapshot()
    backup_path = tmp_path / f"invalid-{column}-backup.sqlite"
    restore_path = tmp_path / f"invalid-{column}-restore.sqlite"
    with pytest.raises(ValueError, match="invalid persisted job"):
        store.backup_to(backup_path)
    with pytest.raises(ValueError, match="invalid persisted job"):
        JobStore.restore_from(
            store.path, restore_path, authority(A), clock=lambda: 1000,
        )
    assert not backup_path.exists()
    assert not restore_path.exists()


def test_sqlite_unique_constraint_rejects_duplicate_persisted_idempotency_key(
    store,
):
    job = store.submit(A, "duplicate-key", request())
    with pytest.raises(sqlite3.IntegrityError, match="UNIQUE constraint failed"):
        _insert_raw_job(
            store,
            job_id="f" * 32,
            owner=(A.issuer, A.subject, A.tenant_id),
            idem="duplicate-key",
        )
    assert store.health_snapshot().total == 1
    assert store.get(A, job.job_id).job_id == job.job_id


def test_health_backup_and_restore_reject_invalid_terminal_state(store, tmp_path):
    job = store.submit(A, "invalid-state", request())
    with sqlite3.connect(store.path) as con:
        con.execute("PRAGMA ignore_check_constraints=ON")
        con.execute(
            "UPDATE jobs SET state='failed',failure_code=NULL WHERE job_id=?", (job.job_id,)
        )
    backup_path = tmp_path / "invalid-state-backup.sqlite"
    restored_path = tmp_path / "invalid-state-restored.sqlite"

    with pytest.raises(ValueError, match="invalid persisted job"):
        store.health_snapshot()
    with pytest.raises(ValueError, match="invalid persisted job"):
        store.backup_to(backup_path)
    with pytest.raises(ValueError, match="invalid persisted job"):
        JobStore.restore_from(store.path, restored_path, authority(A), clock=lambda: 1000)

    assert not backup_path.exists()
    assert not restored_path.exists()


def test_backup_contention_is_bounded_and_preserves_source_and_destination(store, tmp_path):
    import time

    destination = tmp_path / "locked-backup.sqlite"
    source_before = store.path.read_bytes()
    locker = sqlite3.connect(store.path, timeout=0, isolation_level=None)
    try:
        locker.execute("BEGIN EXCLUSIVE")
        started = time.monotonic()
        with pytest.raises(ValueError, match="backup timed out"):
            store.backup_to(destination)
        elapsed = time.monotonic() - started
        assert elapsed < 1.5
    finally:
        locker.rollback()
        locker.close()

    assert store.path.read_bytes() == source_before
    assert not destination.exists()


def test_global_quota_is_revalidated_on_health_backup_and_restore(store, tmp_path):
    principals = (A, B, C, D)
    index = 0
    for principal in principals:
        existing = 1 if principal == A else 0
        if principal == A:
            store.submit(principal, "global-base", request())
        for owner_index in range(MAX_OWNER_JOBS - existing):
            _insert_raw_job(
                store,
                job_id=f"{index + 1:032x}",
                owner=(principal.issuer, principal.subject, principal.tenant_id),
                idem=f"global-{index}",
            )
            index += 1
    _insert_raw_job(
        store,
        job_id="f" * 32,
        owner=("https://fifth.example.test/", "subject-e", "tenant-e"),
        idem="global-overflow",
    )
    backup_path = tmp_path / "global-overflow-backup.sqlite"
    restored_path = tmp_path / "global-overflow-restored.sqlite"

    with pytest.raises(ValueError, match="row limit"):
        store.health_snapshot()
    with pytest.raises(ValueError, match="row limit"):
        store.backup_to(backup_path)
    with pytest.raises(ValueError, match="row limit"):
        JobStore.restore_from(store.path, restored_path, authority(A, B, C, D))

    assert not backup_path.exists()
    assert not restored_path.exists()


def test_budget_owner_tenant_and_issuer_scopes_are_independent(tmp_path):
    policy = _local_budget_policy(owner_jobs=1, tenant_jobs=2)
    store = JobStore(
        tmp_path / "budget-scopes.sqlite", authority(A, B, C, D), create=True,
        clock=lambda: 1000, budget_policy=policy,
    )

    store.submit(A, "owner-one", request())
    with pytest.raises(BudgetLimit, match="budget exhausted"):
        store.submit(A, "owner-over", request(seed=318))
    store.submit(C, "same-tenant-other-owner", request(seed=319))
    store.submit(D, "same-label-other-issuer", request(seed=320))
    store.submit(B, "same-subject-other-tenant", request(seed=321))

    assert store.health_snapshot().total == 4
    with sqlite3.connect(store.path) as con:
        columns = {row[1] for row in con.execute("PRAGMA table_info(budget_reservations)")}
    assert not columns.intersection({"issuer", "subject", "tenant"})


def test_concurrent_budget_reservations_cannot_overspend_owner_scope(tmp_path):
    policy = _local_budget_policy(owner_jobs=1, tenant_jobs=2)
    store = JobStore(
        tmp_path / "budget-concurrent.sqlite", authority(A), create=True,
        clock=lambda: 1000, budget_policy=policy,
    )

    def submit(index):
        try:
            store.submit(A, f"concurrent-budget-{index}", request(seed=317 + index))
            return "reserved"
        except BudgetLimit:
            return "denied"

    with ThreadPoolExecutor(max_workers=2) as pool:
        outcomes = list(pool.map(submit, range(2)))

    assert sorted(outcomes) == ["denied", "reserved"]
    assert store.health_snapshot().total == 1


def test_budget_recovery_forfeits_usage_and_fences_fake_provider_settlement(
    tmp_path,
):
    from mirrormind.domains.retail.synthetic_decision_workflow import (
        run_synthetic_decision_workflow,
    )

    now = [1000]
    policy = _local_budget_policy(
        owner_jobs=2, tenant_jobs=2, model_calls_per_job=1,
        input_tokens_per_job=80, output_tokens_per_job=40,
    )
    store = JobStore(
        tmp_path / "budget-recovery.sqlite", authority(A), create=True,
        clock=lambda: now[0], budget_policy=policy,
    )
    job = store.submit(A, "budget-recovery", request())
    claim_one = store._claim(lambda: dispatch(A))
    assert claim_one is not None
    first_allowance = LocalBudgetUsage(
        simulation_runs=0, transitions=0, model_calls=1,
        input_tokens=80, output_tokens=40, wall_ms=0,
    )
    assert store.reserve_model_allowance(
        claim_one, first_allowance, lambda: dispatch(A)
    ) == first_allowance

    now[0] = claim_one.lease_until_ms
    assert store.get(A, job.job_id).state == "queued"
    claim_two = store._claim(
        lambda: dispatch(A, issued=now[0], expires=now[0] + 30_000)
    )
    assert claim_two is not None and claim_two.generation == 2
    assert not store._complete_claim(
        claim_one, {}, lambda: dispatch(A, issued=now[0], expires=now[0] + 30_000)
    )
    assert store.reserve_model_allowance(
        claim_two, first_allowance,
        lambda: dispatch(A, issued=now[0], expires=now[0] + 30_000),
    ) == first_allowance

    class FakeCounterProvider:
        @staticmethod
        def invoke(allowance: LocalBudgetUsage) -> LocalBudgetUsage:
            assert allowance.model_calls == 1
            return LocalBudgetUsage(
                simulation_runs=0, transitions=0, model_calls=1,
                input_tokens=72, output_tokens=23, wall_ms=0,
            )

    reported = FakeCounterProvider.invoke(first_allowance)
    output = run_synthetic_decision_workflow(claim_two.request.workflow_request())
    assert store._complete_claim(
        claim_two, output,
        lambda: dispatch(A, issued=now[0], expires=now[0] + 30_000),
        model_usage=reported,
    )
    assert store.get(A, job.job_id).state == "succeeded"
    with sqlite3.connect(store.path) as con:
        ledger = con.execute(
            "SELECT generation,status,used_model_calls,used_input_tokens,used_output_tokens "
            "FROM budget_reservations WHERE job_id=? ORDER BY generation", (job.job_id,),
        ).fetchall()
    assert ledger == [(1, "forfeited", 1, 80, 40), (2, "settled", 1, 72, 23)]


@pytest.mark.parametrize("reported_usage", [None, "overspend"])
def test_budget_settlement_fails_closed_on_missing_or_excess_fake_usage(
    tmp_path, reported_usage,
):
    from mirrormind.domains.retail.synthetic_decision_workflow import (
        run_synthetic_decision_workflow,
    )

    policy = _local_budget_policy(
        model_calls_per_job=1, input_tokens_per_job=80, output_tokens_per_job=40,
    )
    store = JobStore(
        tmp_path / f"budget-invalid-{reported_usage}.sqlite", authority(A), create=True,
        clock=lambda: 1000, budget_policy=policy,
    )
    job = store.submit(A, "budget-invalid", request())
    claim = store._claim(lambda: dispatch(A))
    assert claim is not None
    allowance = LocalBudgetUsage(
        simulation_runs=0, transitions=0, model_calls=1,
        input_tokens=80, output_tokens=40, wall_ms=0,
    )
    store.reserve_model_allowance(claim, allowance, lambda: dispatch(A))
    output = run_synthetic_decision_workflow(claim.request.workflow_request())
    if reported_usage == "overspend":
        reported_usage = LocalBudgetUsage(
            simulation_runs=0, transitions=0, model_calls=2,
            input_tokens=160, output_tokens=80, wall_ms=0,
        )

    assert not store._complete_claim(
        claim, output, lambda: dispatch(A), model_usage=reported_usage,
    )
    receipt = store.get(A, job.job_id)
    assert receipt.state == "failed" and receipt.failure_code == "invalid_usage"


def test_budget_policy_is_bound_to_store_and_restore_destination(tmp_path):
    policy = _local_budget_policy(owner_jobs=2, tenant_jobs=2)
    store = JobStore(
        tmp_path / "policy-bound.sqlite", authority(A), create=True,
        clock=lambda: 1000, budget_policy=policy,
    )
    store.submit(A, "policy-bound", request())
    with pytest.raises(ValueError, match="policy does not match"):
        JobStore(store.path, authority(A), clock=lambda: 1000)

    backup_path = tmp_path / "policy-bound-backup.sqlite"
    store.backup_to(backup_path)
    wrong_policy = policy.model_copy(update={"version": "other-policy-v1"})
    missing_policy_target = tmp_path / "missing-policy-restore.sqlite"
    wrong_policy_target = tmp_path / "wrong-policy-restore.sqlite"
    with pytest.raises(ValueError, match="policy does not match"):
        JobStore.restore_from(
            backup_path, missing_policy_target, authority(A), clock=lambda: 1000,
        )
    with pytest.raises(ValueError, match="policy does not match"):
        JobStore.restore_from(
            backup_path, wrong_policy_target, authority(A), clock=lambda: 1000,
            budget_policy=wrong_policy,
        )
    assert not missing_policy_target.exists()
    assert not wrong_policy_target.exists()
    restored = JobStore.restore_from(
        backup_path, tmp_path / "matching-policy-restore.sqlite", authority(A),
        clock=lambda: 1000, budget_policy=policy,
    )
    assert restored.health_snapshot().total == 1


def test_health_backup_and_restore_reject_corrupt_budget_totals(tmp_path):
    policy = _local_budget_policy(owner_jobs=1, tenant_jobs=1)
    store = JobStore(
        tmp_path / "budget-corrupt.sqlite", authority(A), create=True,
        clock=lambda: 1000, budget_policy=policy,
    )
    store.submit(A, "budget-corrupt", request())
    with sqlite3.connect(store.path) as con:
        con.execute(
            "UPDATE budget_reservations SET reserved_simulation_runs=999 "
            "WHERE generation=0"
        )
    backup_path = tmp_path / "budget-corrupt-backup.sqlite"
    restored_path = tmp_path / "budget-corrupt-restored.sqlite"

    with pytest.raises(ValueError, match="owner budget exceeds"):
        store.health_snapshot()
    with pytest.raises(ValueError, match="owner budget exceeds"):
        store.backup_to(backup_path)
    with pytest.raises(ValueError, match="owner budget exceeds"):
        JobStore.restore_from(
            store.path, restored_path, authority(A), budget_policy=policy,
        )
    assert not backup_path.exists()
    assert not restored_path.exists()


def test_budget_retry_forfeits_previous_fence_and_denies_unaffordable_retry(tmp_path):
    now = [1000]
    policy = _local_budget_policy(owner_jobs=1, tenant_jobs=1)
    store = JobStore(
        tmp_path / "budget-retry-exhausted.sqlite", authority(A), create=True,
        clock=lambda: now[0], budget_policy=policy,
    )
    job = store.submit(A, "budget-retry-exhausted", request())
    first_claim = store._claim(lambda: dispatch(A))
    assert first_claim is not None
    now[0] = first_claim.lease_until_ms

    assert store.get(A, job.job_id).state == "queued"
    assert store._claim(
        lambda: dispatch(A, issued=now[0], expires=now[0] + 30_000)
    ) is None
    receipt = store.get(A, job.job_id)
    assert receipt.state == "failed" and receipt.failure_code == "budget_exhausted"
    with sqlite3.connect(store.path) as con:
        ledger = con.execute(
            "SELECT generation,status FROM budget_reservations WHERE job_id=?",
            (job.job_id,),
        ).fetchall()
    assert ledger == [(1, "forfeited")]


def test_budget_cancel_releases_never_started_reservation(tmp_path):
    policy = _local_budget_policy(owner_jobs=1, tenant_jobs=1)
    store = JobStore(
        tmp_path / "budget-queued-cancel.sqlite", authority(A), create=True,
        clock=lambda: 1000, budget_policy=policy,
    )
    job = store.submit(A, "budget-queued-cancel", request())

    assert store.cancel(A, job.job_id).state == "cancelled"
    with sqlite3.connect(store.path) as con:
        ledger = con.execute(
            "SELECT status,used_simulation_runs,used_transitions,used_model_calls,"
            "used_input_tokens,used_output_tokens,used_wall_ms "
            "FROM budget_reservations WHERE job_id=? AND generation=0",
            (job.job_id,),
        ).fetchone()
    assert ledger == ("released", 0, 0, 0, 0, 0, 0)
    assert store.health_snapshot().total == 1


@pytest.mark.parametrize("transition", ["cancel", "fail", "timeout"])
def test_budget_terminal_transition_forfeits_running_reservation(tmp_path, transition):
    policy = _local_budget_policy(
        owner_jobs=1, tenant_jobs=1, model_calls_per_job=1,
        input_tokens_per_job=80, output_tokens_per_job=40,
    )
    store = JobStore(
        tmp_path / f"budget-running-{transition}.sqlite", authority(A), create=True,
        clock=lambda: 1000, budget_policy=policy,
    )
    job = store.submit(A, f"budget-running-{transition}", request())
    claim = store._claim(lambda: dispatch(A))
    assert claim is not None
    allowance = LocalBudgetUsage(
        simulation_runs=0, transitions=0, model_calls=1,
        input_tokens=80, output_tokens=40, wall_ms=0,
    )
    assert store.reserve_model_allowance(claim, allowance, lambda: dispatch(A)) == allowance

    if transition == "cancel":
        assert store.cancel(A, job.job_id).state == "cancelled"
    elif transition == "fail":
        assert store._fail_claim(claim, "worker_failed")
        assert store.get(A, job.job_id).state == "failed"
    else:
        assert store._timeout_claim(claim)
        assert store.get(A, job.job_id).state == "timed_out"

    assert not store._complete_claim(claim, {}, lambda: dispatch(A))
    with sqlite3.connect(store.path) as con:
        ledger = con.execute(
            "SELECT status,reserved_simulation_runs,used_simulation_runs,"
            "reserved_transitions,used_transitions,reserved_model_calls,used_model_calls,"
            "reserved_input_tokens,used_input_tokens,reserved_output_tokens,used_output_tokens,"
            "reserved_wall_ms,used_wall_ms FROM budget_reservations "
            "WHERE job_id=? AND generation=1",
            (job.job_id,),
        ).fetchone()
    assert ledger is not None and ledger[0] == "forfeited"
    assert ledger[1::2] == ledger[2::2]
    assert store.health_snapshot().total == 1


def test_supervisor_emits_redacted_structured_event(store, caplog, monkeypatch):
    import logging

    from mirrormind.api import job_supervisor
    from mirrormind.api.job_supervisor import LocalJobSupervisor

    monkeypatch.setattr(
        job_supervisor, "_child_resource_usage",
        lambda _process, _baseline: {
            "worker_cpu_ms": 3, "worker_peak_memory_bytes": 4096,
        },
    )
    monkeypatch.setenv("MIRRORMIND_EVENT_SECRET", "event-secret-sentinel")
    caplog.set_level(logging.INFO, logger="mirrormind.api.job_supervisor")
    job = store.submit(A, "event-private-key", request())

    supervisor = LocalJobSupervisor(store, lambda: dispatch(A))
    assert supervisor.run_once()
    assert supervisor.last_worker_metrics is not None
    assert supervisor.last_worker_metrics == {
        "worker_cpu_ms": 3, "worker_peak_memory_bytes": 4096,
    }

    records = [record for record in caplog.records
               if getattr(record, "mirrormind_event_code", None) == "job.execution"]
    assert len(records) == 1
    event = records[0]
    assert event.mirrormind_outcome == "succeeded"
    assert event.mirrormind_attempt == 1
    assert 0 <= event.mirrormind_duration_ms <= 30_000
    for secret in ("alice", "tenant-a", ISSUER, "event-private-key",
                   job.job_id, "event-secret-sentinel"):
        assert secret not in caplog.text
    assert not hasattr(event, "mirrormind_job_id")
    assert not hasattr(event, "mirrormind_subject")


def test_supervisor_logging_failure_does_not_change_job_outcome(store, monkeypatch):
    from mirrormind.api import job_supervisor
    from mirrormind.api.job_supervisor import LocalJobSupervisor

    job = store.submit(A, "log-failure-key", request())

    def fail_log(*args, **kwargs):
        raise OSError("synthetic log sink failure")

    monkeypatch.setattr(job_supervisor._LOGGER, "info", fail_log)
    assert LocalJobSupervisor(store, lambda: dispatch(A)).run_once()
    assert store.get(A, job.job_id).state == "succeeded"


def test_supervisor_redacts_execution_exception_text_from_event(
    store, caplog, monkeypatch,
):
    import logging

    from mirrormind.api import job_supervisor
    from mirrormind.api.job_supervisor import LocalJobSupervisor

    secret = "exception-secret-sentinel"
    caplog.set_level(logging.INFO, logger="mirrormind.api.job_supervisor")
    job = store.submit(A, "exception-key", request())

    def fail_launch(*_args, **_kwargs):
        raise RuntimeError(secret)

    monkeypatch.setattr(job_supervisor.subprocess, "Popen", fail_launch)
    assert LocalJobSupervisor(store, lambda: dispatch(A)).run_once()

    event = next(record for record in caplog.records
                 if getattr(record, "mirrormind_event_code", None) == "job.execution")
    assert event.mirrormind_outcome == "worker_failed"
    assert store.get(A, job.job_id).failure_code == "worker_failed"
    assert secret not in caplog.text


def test_worker_argv_uses_direct_interpreter_process():
    import os
    import sys
    from pathlib import Path

    from mirrormind.api import job_supervisor

    argv = job_supervisor._worker_argv()
    if os.name == "nt":
        assert Path(argv[0]).resolve() == Path(sys._base_executable).resolve()
        assert argv[1] == "-c"
        assert "site.addsitedir" in argv[2]
        assert "runpy.run_module('mirrormind.api.synthetic_job_worker'" in argv[2]
    else:
        assert argv == [sys.executable, "-m", "mirrormind.api.synthetic_job_worker"]


def test_supervisor_sanitizes_environment_and_rejects_wrong_response(
    store, tmp_path, monkeypatch
):
    from mirrormind.api.job_supervisor import LocalJobSupervisor

    marker = tmp_path / "environment.txt"
    monkeypatch.setenv("MIRRORMIND_TEST_SECRET", "m3-test-secret-sentinel")
    source = (
        "import os, pathlib, sys; "
        f"pathlib.Path({str(marker)!r}).write_text("
        "os.getenv('MIRRORMIND_TEST_SECRET', 'absent')); "
        "sys.stdin.buffer.read(); sys.stdout.write('{}\\\n')"
    )
    _install_test_worker(monkeypatch, source)
    job = store.submit(A, "bad-response", request())

    assert LocalJobSupervisor(store, lambda: dispatch(A)).run_once()
    assert marker.read_text(encoding="utf-8") == "absent"
    receipt = store.get(A, job.job_id)
    assert receipt.state == "failed" and receipt.failure_code == "invalid_output"


def test_supervisor_bounds_child_output(store, monkeypatch):
    from mirrormind.api.job_supervisor import LocalJobSupervisor

    _install_test_worker(
        monkeypatch,
        "import sys; sys.stdin.buffer.read(); "
        "sys.stdout.buffer.write(b'x' * 300000); sys.stdout.buffer.flush()",
    )
    job = store.submit(A, "oversized-response", request())

    assert LocalJobSupervisor(store, lambda: dispatch(A)).run_once()
    receipt = store.get(A, job.job_id)
    assert receipt.state == "failed" and receipt.failure_code == "invalid_output"


def test_supervisor_sanitizes_worker_crash(store, monkeypatch):
    from mirrormind.api.job_supervisor import LocalJobSupervisor

    _install_test_worker(monkeypatch, "import sys; sys.stdin.buffer.read(); raise SystemExit(9)")
    job = store.submit(A, "worker-crash", request())

    assert LocalJobSupervisor(store, lambda: dispatch(A)).run_once()
    receipt = store.get(A, job.job_id)
    assert receipt.state == "failed" and receipt.failure_code == "worker_failed"


def test_supervisor_terminates_and_reaps_child_on_cancel(store, tmp_path, monkeypatch):
    import threading
    import time

    from mirrormind.api.job_supervisor import LocalJobSupervisor

    pid_file = tmp_path / "child.pid"
    source = (
        "import os, pathlib, time; "
        f"pathlib.Path({str(pid_file)!r}).write_text(str(os.getpid())); "
        "time.sleep(30)"
    )
    _install_test_worker(monkeypatch, source)
    job = store.submit(A, "cancel-running", request())
    supervisor = LocalJobSupervisor(store, lambda: dispatch(A))
    results = []
    errors = []

    def run():
        try:
            results.append(supervisor.run_once())
        except BaseException as error:  # noqa: BLE001 - surfaced in the test thread
            errors.append(error)

    thread = threading.Thread(target=run)
    thread.start()
    deadline = time.monotonic() + 5
    while not pid_file.exists() and time.monotonic() < deadline:
        time.sleep(0.02)
    assert pid_file.exists()
    child_pid = int(pid_file.read_text(encoding="utf-8"))
    store.cancel(A, job.job_id)
    thread.join(5)
    assert not thread.is_alive() and not errors and results == [True]
    assert store.get(A, job.job_id).state == "cancelled"
    _wait_for_test_child_exit(child_pid)


def test_supervisor_enforces_monotonic_execution_deadline(
    tmp_path, monkeypatch
):
    import time

    from mirrormind.api import durable_jobs
    from mirrormind.api.job_supervisor import LocalJobSupervisor

    monkeypatch.setattr(durable_jobs, "EXECUTION_MS", 150)
    clock = lambda: time.time_ns() // 1_000_000
    local_store = JobStore(
        tmp_path / "timeout.db", authority(A), create=True, clock=clock
    )
    job = local_store.submit(A, "short-deadline", request())
    _install_test_worker(monkeypatch, "import sys, time; sys.stdin.buffer.read(); time.sleep(30)")

    def fresh_short_grant():
        now = clock()
        return dispatch(A, issued=now, expires=now + durable_jobs.EXECUTION_MS)

    assert LocalJobSupervisor(local_store, fresh_short_grant).run_once()
    receipt = local_store.get(A, job.job_id)
    assert receipt.state == "timed_out"


def test_worker_lock_excludes_a_second_process(tmp_path):
    import subprocess

    from mirrormind.api import job_supervisor

    store_path = tmp_path / "locked.db"
    code = (
        "import sys\n"
        "from pathlib import Path\n"
        "from mirrormind.api.job_supervisor import _exclusive_worker_lock\n"
        "with _exclusive_worker_lock(Path(sys.argv[1])) as acquired:\n"
        "    print('acquired' if acquired else 'busy')\n"
    )
    with job_supervisor._exclusive_worker_lock(store_path) as acquired:
        assert acquired
        result = subprocess.run(
            _test_python_argv(code, str(store_path)),
            cwd=job_supervisor._SOURCE_ROOT,
            env=job_supervisor._worker_environment(),
            capture_output=True,
            text=True,
            timeout=10,
            check=True,
            shell=False,
        )
    assert result.stdout == "busy\n" and result.stderr == ""


def test_worker_parent_guard_exits_after_supervisor_process_dies():
    import json
    import subprocess

    from mirrormind.api import job_supervisor

    child_code = (
        "import time; "
        "from mirrormind.api.synthetic_job_worker import _install_parent_guard; "
        "guard = _install_parent_guard(); "
        "assert guard is not None; time.sleep(30)"
    )
    child_argv = _test_python_argv(child_code)
    parent_code = (
        "import json, os, subprocess, sys; "
        "env = json.loads(sys.argv[1]); "
        "env['MIRRORMIND_JOB_PARENT_PID'] = str(os.getpid()); "
        "child = subprocess.Popen(json.loads(sys.argv[2]), env=env, "
        "stdin=subprocess.DEVNULL, stdout=sys.stdout, stderr=subprocess.DEVNULL, "
        "cwd=sys.argv[3], close_fds=True); "
        "print(child.pid, flush=True); os._exit(0)"
    )
    parent = subprocess.Popen(
        _test_python_argv(
            parent_code,
            json.dumps(job_supervisor._worker_environment()),
            json.dumps(child_argv),
            str(job_supervisor._SOURCE_ROOT),
        ),
        cwd=job_supervisor._SOURCE_ROOT,
        env=job_supervisor._worker_environment(),
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        shell=False,
    )
    child_pid = None
    try:
        assert parent.stdout is not None
        child_pid = int(parent.stdout.readline().strip())
        parent.wait(timeout=5)
        assert parent.returncode == 0
        parent.communicate(timeout=5)
        _wait_for_test_child_exit(child_pid)
    finally:
        if parent.poll() is None:
            parent.kill()
            parent.wait()
        if child_pid is not None and _test_child_alive(child_pid):
            _kill_test_child(child_pid)


def test_fenced_completion_rejects_monotonic_late_result(store, monkeypatch):
    import time

    from mirrormind.api import durable_jobs
    from mirrormind.domains.retail.synthetic_decision_workflow import (
        run_synthetic_decision_workflow,
    )

    monkeypatch.setattr(durable_jobs, "EXECUTION_MS", 150)
    job = store.submit(A, "monotonic-late-result", request())
    claim = store._claim(
        lambda: dispatch(A, issued=1000, expires=1150)
    )
    assert claim is not None
    output = run_synthetic_decision_workflow(claim.request.workflow_request())

    assert not store._complete_claim(
        claim, output, lambda: dispatch(A, issued=1000, expires=1150),
        monotonic_started=time.monotonic() - 0.2,
    )
    receipt = store.get(A, job.job_id)
    assert receipt.state == "timed_out"


def test_process_tree_cleanup_kills_the_exact_child():
    import os
    import subprocess
    import time

    from mirrormind.api.job_supervisor import _ProcessTree

    process = subprocess.Popen(
        _test_python_argv("import time; time.sleep(30)"),
        stdin=subprocess.DEVNULL,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        start_new_session=os.name != "nt",
        creationflags=(getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0x200)
                       if os.name == "nt" else 0),
        shell=False,
    )
    tree = _ProcessTree(process)
    started = time.monotonic()
    try:
        tree.terminate()
        tree.close()
        process.wait(timeout=5)
        assert time.monotonic() - started < 5
        assert not _test_child_alive(process.pid)
    finally:
        if process.poll() is None:
            process.kill()
            process.wait()


def test_supervisor_crash_reaps_worker_and_restart_recovers_lease(tmp_path, store):
    import json
    import subprocess
    import time

    from mirrormind.api import durable_jobs, job_supervisor
    from mirrormind.api.job_supervisor import LocalJobSupervisor

    job = store.submit(A, "supervisor-crash-recovery", request())
    assigned_pid_file = tmp_path / "assigned-worker.pid"
    guarded_pid_file = tmp_path / "guarded-worker.pid"
    child_code = (
        "import os, time; from pathlib import Path; "
        "from mirrormind.api.synthetic_job_worker import _install_parent_guard; "
        "guard = _install_parent_guard(); "
        "assert guard is not None; "
        f"Path({str(guarded_pid_file)!r}).write_text(str(os.getpid()), encoding='utf-8'); "
        "time.sleep(30)"
    )
    parent_code = """\
import json, sys
from pathlib import Path
from mirrormind.api import job_supervisor
from mirrormind.api.durable_jobs import DispatchGrant, DispatchSnapshot, JobStore
from mirrormind.api.job_supervisor import LocalJobSupervisor
from mirrormind.api.resource_authorization import ResourceAuthorizer, ResourceGrant, TenantCorpus
issuer = 'https://issuer.example.test/'
grant = ResourceGrant(issuer=issuer, subject='alice', tenant_id='tenant-a', fixture_principal_id='opaque-owner', tool_names=('run_synthetic_retail_decision',))
authority = ResourceAuthorizer((grant,), (TenantCorpus(issuer=issuer, tenant_id='tenant-a', documents=()),))
store = JobStore(Path(sys.argv[1]), authority, create=False, clock=lambda: 1000)
job_supervisor._worker_argv = lambda: json.loads(sys.argv[2])
parent_tree = job_supervisor._ProcessTree
class CapturedProcessTree(parent_tree):
    def __init__(self, process):
        super().__init__(process)
        Path(sys.argv[3]).write_text(str(process.pid), encoding='utf-8')
job_supervisor._ProcessTree = CapturedProcessTree
snapshot = DispatchSnapshot(grants=(DispatchGrant(issuer=issuer, subject='alice', tenant_id='tenant-a', issued_ms=1000, expires_ms=31000),))
LocalJobSupervisor(store, lambda: snapshot).run_once()
"""
    child_argv = _test_python_argv(child_code)
    supervisor_process = subprocess.Popen(
        _test_python_argv(
            parent_code, str(store.path), json.dumps(child_argv),
            str(assigned_pid_file),
        ),
        cwd=job_supervisor._SOURCE_ROOT,
        env=job_supervisor._worker_environment(),
        stdin=subprocess.DEVNULL,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        shell=False,
        close_fds=True,
    )
    worker_pid = None
    try:
        deadline = time.monotonic() + 5
        while ((not assigned_pid_file.exists() or not guarded_pid_file.exists())
               and supervisor_process.poll() is None and time.monotonic() < deadline):
            time.sleep(0.02)
        assert assigned_pid_file.exists() and guarded_pid_file.exists()
        assert supervisor_process.poll() is None
        worker_pid = int(guarded_pid_file.read_text(encoding="utf-8"))
        assert worker_pid == int(assigned_pid_file.read_text(encoding="utf-8"))
        assert store.get(A, job.job_id).state == "running"
        supervisor_process.kill()
        supervisor_process.wait(timeout=5)
        _wait_for_test_child_exit(worker_pid)
    finally:
        if supervisor_process.poll() is None:
            supervisor_process.kill()
            supervisor_process.wait(timeout=5)
        if worker_pid is not None and _test_child_alive(worker_pid):
            _kill_test_child(worker_pid)

    now = 1000 + durable_jobs.LEASE_MS + 1
    recovered = JobStore(store.path, authority(A), create=False, clock=lambda: now)
    assert recovered.get(A, job.job_id).state == "queued"
    supervisor = LocalJobSupervisor(
        recovered, lambda: dispatch(A, issued=now, expires=now + 30_000)
    )
    assert supervisor.run_once()
    receipt = recovered.get(A, job.job_id)
    result = recovered.result(A, job.job_id)
    assert receipt.state == "succeeded"
    assert receipt.attempt == receipt.generation == 2
    assert result.generation == 2 and result.action_authorized is False
