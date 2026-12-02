"""Measure the fixed local synthetic job path without external services or data."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import platform
import sqlite3
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from datetime import date
from math import ceil
from pathlib import Path

from mirrormind.api.auth import AuthenticatedPrincipal
from mirrormind.api.durable_jobs import (
    BACKUP_TIMEOUT_SECONDS,
    EXECUTION_MS,
    MAX_JOBS,
    MAX_OWNER_JOBS,
    DispatchGrant,
    DispatchSnapshot,
    JobInput,
    JobReceipt,
    JobStore,
)
from mirrormind.api.job_supervisor import LocalJobSupervisor
from mirrormind.api.resource_authorization import (
    ResourceAuthorizer,
    ResourceGrant,
    TenantCorpus,
)

_ROOT = Path(__file__).resolve().parents[1]
_SCOPE = frozenset({"jobs:submit", "jobs:read", "jobs:cancel", "decisions:execute"})
_MAX_ITERATIONS = min(MAX_JOBS, 4 * MAX_OWNER_JOBS)
_SUBMISSION_WORKERS = 4


@dataclass(slots=True)
class _MeasuredJob:
    principal: AuthenticatedPrincipal
    receipt: JobReceipt
    submitted_at: float
    completed_at: float | None = None


def _percentile(values: list[float], percentile: float) -> float | None:
    if not values:
        return None
    ordered = sorted(values)
    return ordered[max(0, ceil(percentile / 100 * len(ordered)) - 1)]


def _candidate_sha() -> str:
    status = subprocess.run(
        ["git", "status", "--porcelain", "--untracked-files=all"], cwd=_ROOT,
        check=True, capture_output=True, text=True,
    )
    if status.stdout.strip():
        raise RuntimeError("synthetic measurement requires a clean committed candidate")
    result = subprocess.run(
        ["git", "rev-parse", "HEAD"], cwd=_ROOT, check=True,
        capture_output=True, text=True,
    )
    return result.stdout.strip()


def _composition() -> tuple[
    tuple[AuthenticatedPrincipal, ...], ResourceAuthorizer
]:
    principals = tuple(
        AuthenticatedPrincipal(
            "https://synthetic.invalid/",
            f"synthetic-subject-{index}",
            f"synthetic-tenant-{index}",
            _SCOPE,
        )
        for index in range(4)
    )
    grants = tuple(
        ResourceGrant(
            issuer=principal.issuer,
            subject=principal.subject,
            tenant_id=principal.tenant_id,
            fixture_principal_id=f"opaque-benchmark-{index}",
            tool_names=("run_synthetic_retail_decision",),
        )
        for index, principal in enumerate(principals)
    )
    corpora = tuple(
        TenantCorpus(issuer=p.issuer, tenant_id=p.tenant_id, documents=())
        for p in principals
    )
    return principals, ResourceAuthorizer(grants, corpora)


def _dispatch_at(
    principals: tuple[AuthenticatedPrincipal, ...], issued_ms: int,
) -> DispatchSnapshot:
    return DispatchSnapshot(grants=tuple(
        DispatchGrant(
            issuer=principal.issuer,
            subject=principal.subject,
            tenant_id=principal.tenant_id,
            issued_ms=issued_ms,
            expires_ms=issued_ms + EXECUTION_MS,
        )
        for principal in principals
    ))


def _fresh_dispatch(principals: tuple[AuthenticatedPrincipal, ...]) -> DispatchSnapshot:
    return _dispatch_at(principals, time.time_ns() // 1_000_000)


def _peak_memory_bytes(scope: str) -> int | None:
    """Read process high-water RSS on POSIX; Windows child metrics come from the supervisor."""
    try:
        import resource

        resource_scope = (
            resource.RUSAGE_SELF if scope == "self" else resource.RUSAGE_CHILDREN
        )
        value = int(resource.getrusage(resource_scope).ru_maxrss)
    except (ImportError, OSError, AttributeError, ValueError):
        return None
    if platform.system() == "Darwin":
        return value
    if platform.system() in {"Linux", "FreeBSD", "OpenBSD", "NetBSD"}:
        return value * 1024
    return None


def _sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(65_536), b""):
            digest.update(block)
    return digest.hexdigest()


def _sqlite_storage(path: Path) -> dict[str, int]:
    sizes = {
        "database_file_bytes": path.stat().st_size if path.exists() else 0,
        "wal_file_bytes": Path(str(path) + "-wal").stat().st_size
        if Path(str(path) + "-wal").exists() else 0,
        "shared_memory_file_bytes": Path(str(path) + "-shm").stat().st_size
        if Path(str(path) + "-shm").exists() else 0,
    }
    return {**sizes, "total_bytes": sum(sizes.values())}


def _measure_backup_contention(store: JobStore, temp_dir: Path) -> dict[str, object]:
    destination = temp_dir / "contention-probe.sqlite"
    source_before = _sha256_file(store.path)
    locker = sqlite3.connect(store.path, timeout=0, isolation_level=None)
    outcome = "unexpected_success"
    elapsed_ms: float | None = None
    try:
        locker.execute("BEGIN EXCLUSIVE")
        started = time.perf_counter()
        try:
            store.backup_to(destination)
        except ValueError as exc:
            outcome = (
                "bounded_lock_refusal" if "timed out" in str(exc)
                else "sanitized_database_refusal"
            )
        finally:
            elapsed_ms = (time.perf_counter() - started) * 1000
    finally:
        locker.rollback()
        locker.close()
    return {
        "outcome": outcome,
        "elapsed_ms": elapsed_ms,
        "configured_deadline_ms": round(BACKUP_TIMEOUT_SECONDS * 1000),
        "source_unchanged": _sha256_file(store.path) == source_before,
        "destination_installed": destination.exists(),
    }


def _measure_lease_recovery(
    temp_dir: Path,
    principals: tuple[AuthenticatedPrincipal, ...],
    authority: ResourceAuthorizer,
) -> tuple[dict[str, object], dict[str, int | None] | None]:
    now = [1000]
    store = JobStore(
        temp_dir / "recovery-probe.sqlite", authority, create=True, clock=lambda: now[0]
    )
    principal = principals[0]
    job = store.submit(
        principal, "lease-recovery-probe",
        JobInput(as_of=date(2011, 1, 26), replications=1, seed=9901),
    )
    first_claim = store._claim(lambda: _dispatch_at(principals, now[0]))
    if first_claim is None:
        return {"recovered": False, "elapsed_ms": None, "generation": None}, None

    # Advancing only the synthetic test clock models an expired lost supervisor;
    # no process is killed and no external state is involved.
    now[0] = first_claim.lease_until_ms
    started = time.perf_counter()
    queued = store.get(principal, job.job_id)
    supervisor = LocalJobSupervisor(
        store, lambda: _dispatch_at(principals, now[0])
    )
    handled = supervisor.run_once()
    recovered = store.get(principal, job.job_id)
    elapsed_ms = (time.perf_counter() - started) * 1000
    return {
        "recovered": bool(handled and queued.state == "queued"
                          and recovered.state == "succeeded"),
        "elapsed_ms": round(elapsed_ms, 3),
        "generation": recovered.generation,
        "measurement": "synthetic_expired_lease_to_verified_completion",
    }, supervisor.last_worker_metrics


def measure(iterations: int) -> dict[str, object]:
    if type(iterations) is not int or not 1 <= iterations <= _MAX_ITERATIONS:
        raise ValueError(f"iterations must be from 1 to {_MAX_ITERATIONS}")
    candidate_sha = _candidate_sha()
    principals, authority = _composition()
    parent_cpu_before = time.process_time()
    parent_memory_before = _peak_memory_bytes("self") if os.name != "nt" else None
    worker_cpu_samples: list[float] = []
    worker_memory_samples: list[int] = []
    failures: list[dict[str, object]] = []
    submissions: list[_MeasuredJob] = []
    submit_latency_ms: list[float] = []
    rejected_submissions = 0

    with tempfile.TemporaryDirectory(prefix="mirrormind-m3-05-") as directory:
        temp_dir = Path(directory)
        store_path = temp_dir / "jobs.sqlite"
        store = JobStore(store_path, authority, create=True)

        def submit_one(index: int) -> tuple[AuthenticatedPrincipal, JobReceipt | None,
                                             float, float]:
            principal = principals[index % len(principals)]
            started = time.perf_counter()
            try:
                receipt = store.submit(
                    principal,
                    f"benchmark-{index:02d}",
                    JobInput(
                        as_of=date(2011, 1, 26),
                        replications=1,
                        seed=317 + index,
                    ),
                )
            except (OSError, ValueError):
                return principal, None, started, (time.perf_counter() - started) * 1000
            return principal, receipt, started, (time.perf_counter() - started) * 1000

        submit_started = time.perf_counter()
        with ThreadPoolExecutor(max_workers=min(_SUBMISSION_WORKERS, iterations)) as pool:
            results = list(pool.map(submit_one, range(iterations)))
        concurrent_submit_seconds = time.perf_counter() - submit_started
        for principal, receipt, started, submit_ms in results:
            submit_latency_ms.append(submit_ms)
            if receipt is None:
                rejected_submissions += 1
            else:
                submissions.append(_MeasuredJob(principal, receipt, started))

        supervisor = LocalJobSupervisor(
            store, lambda: _fresh_dispatch(principals)
        )
        execution_started = time.perf_counter()
        for _ in submissions:
            try:
                handled = supervisor.run_once()
            except Exception:  # noqa: BLE001 - retain only a sanitized outcome code
                failures.append({"outcome": "supervisor_error"})
                break
            if not handled:
                break
            metrics = supervisor.last_worker_metrics
            if metrics is not None:
                cpu_ms = metrics.get("worker_cpu_ms")
                memory_bytes = metrics.get("worker_peak_memory_bytes")
                if cpu_ms is not None:
                    worker_cpu_samples.append(float(cpu_ms))
                if memory_bytes is not None:
                    worker_memory_samples.append(memory_bytes)
            observed_at = time.perf_counter()
            for job in submissions:
                if job.completed_at is not None:
                    continue
                receipt = store.get(job.principal, job.receipt.job_id)
                if receipt.state in {"cancelled", "timed_out", "failed", "succeeded"}:
                    job.completed_at = observed_at
                    if receipt.state != "succeeded":
                        failures.append({
                            "outcome": receipt.state,
                            "failure_code": receipt.failure_code,
                        })
        execution_seconds = time.perf_counter() - execution_started
        failures.extend(
            {"outcome": "job_not_completed"}
            for job in submissions if job.completed_at is None
        )

        completion_latencies = [
            (job.completed_at - job.submitted_at) * 1000
            for job in submissions if job.completed_at is not None
        ]
        result_sizes: list[int] = []
        for job in submissions:
            receipt = store.get(job.principal, job.receipt.job_id)
            if receipt.state == "succeeded":
                result_sizes.append(
                    len(store.result(job.principal, receipt.job_id).model_dump_json().encode("utf-8"))
                )
        health = store.health_snapshot()
        contention = _measure_backup_contention(store, temp_dir)
        recovery, recovery_worker = _measure_lease_recovery(
            temp_dir, principals, authority
        )
        if recovery_worker is not None:
            cpu_ms = recovery_worker.get("worker_cpu_ms")
            memory_bytes = recovery_worker.get("worker_peak_memory_bytes")
            if cpu_ms is not None:
                worker_cpu_samples.append(float(cpu_ms))
            if memory_bytes is not None:
                worker_memory_samples.append(memory_bytes)
        storage = _sqlite_storage(store_path)

    parent_memory_after = _peak_memory_bytes("self") if os.name != "nt" else None
    child_memory_after = _peak_memory_bytes("children") if os.name != "nt" else None
    parent_memory = parent_memory_after or parent_memory_before
    parent_memory_scope = (
        "measurement_process_high_water_rss" if parent_memory is not None
        else "unavailable_on_this_host"
    )
    child_memory_scope = (
        "reaped_child_process_high_water_since_process_start"
        if child_memory_after is not None else "unavailable_or_not_attributable_per_job"
    )
    return {
        "schema_version": "mirrormind.local_synthetic_job_measurement.v2",
        "candidate_sha": candidate_sha,
        "scope": {
            "synthetic_only": True,
            "external_data_used": False,
            "external_services_used": False,
            "model_provider": "none",
            "worldkernel": "not_used_fixed_policy_test_double",
            "concurrency": "up_to_four_concurrent_submitters_one_sequential_worker",
            "measurement": (
                "concurrent submission, sequential worker round trip, backup contention, "
                "storage footprint, and synthetic lease recovery"
            ),
        },
        "environment": {
            "python": sys.version.split()[0],
            "platform": platform.system(),
            "platform_release": platform.release(),
        },
        "protocol": {
            "iterations": iterations,
            "submission_workers": min(_SUBMISSION_WORKERS, iterations),
            "recovery_probe_jobs": 1,
            "as_of": "2011-01-26",
            "replications": 1,
            "seed_start": 317,
            "owner_fixtures": min(4, iterations),
            "max_jobs_per_store": MAX_JOBS,
            "max_jobs_per_owner": MAX_OWNER_JOBS,
        },
        "metrics": {
            "completed_jobs": health.succeeded,
            "failed_jobs": len(failures) + rejected_submissions,
            "job_state_counts": health.model_dump(
                mode="json",
                exclude={
                    "schema_version", "database_schema_version", "schema_status", "total"
                },
            ),
            "completion_latency_ms": {
                "p50": _percentile(completion_latencies, 50),
                "p95": _percentile(completion_latencies, 95),
                "max": max(completion_latencies, default=None),
                "sample_count": len(completion_latencies),
            },
            "concurrent_submission_latency_ms": {
                "p50": _percentile(submit_latency_ms, 50),
                "p95": _percentile(submit_latency_ms, 95),
                "max": max(submit_latency_ms, default=None),
                "sample_count": len(submit_latency_ms),
                "rejected_submissions": rejected_submissions,
            },
            "concurrent_submissions_per_second": (
                len(submit_latency_ms) / concurrent_submit_seconds
                if concurrent_submit_seconds else None
            ),
            "worker_cpu_ms": {
                "p50": _percentile(worker_cpu_samples, 50),
                "p95": _percentile(worker_cpu_samples, 95),
                "total": sum(worker_cpu_samples) if worker_cpu_samples else None,
                "sample_count": len(worker_cpu_samples),
                "measurement_source": (
                    "GetProcessTimes" if os.name == "nt"
                    else "resource.RUSAGE_CHILDREN_delta"
                ),
            },
            "worker_peak_memory_bytes": {
                "max": max(worker_memory_samples, default=None),
                "sample_count": len(worker_memory_samples),
                "measurement_source": (
                    "GetProcessMemoryInfo_PeakWorkingSetSize" if os.name == "nt"
                    else "unavailable_per_child_on_this_host"
                ),
            },
            "measurement_process_cpu_ms": round(
                max(0.0, time.process_time() - parent_cpu_before) * 1000, 3
            ),
            "measurement_process_peak_memory_bytes": {
                "value": parent_memory,
                "scope": parent_memory_scope,
            },
            "reaped_child_peak_memory_bytes": {
                "value": child_memory_after,
                "scope": child_memory_scope,
            },
            "verified_result_bytes": {
                "p50": _percentile([float(size) for size in result_sizes], 50),
                "p95": _percentile([float(size) for size in result_sizes], 95),
                "max": max(result_sizes, default=None),
                "sample_count": len(result_sizes),
            },
            "sequential_jobs_per_second": (
                health.succeeded / execution_seconds if execution_seconds else None
            ),
            "sqlite_storage": storage,
            "sqlite_backup_contention": contention,
            "lease_recovery": recovery,
            "failures": failures,
        },
        "limitations": [
            "The local synthetic sample is descriptive and does not define an SLO or capacity target.",
            "Submissions use up to four threads; execution remains one local worker at a time.",
            "Windows worker CPU and peak working set use process-handle counters; POSIX child peak RSS is not attributable per worker and is reported separately as a process high-water mark or unavailable.",
            "The lease-recovery probe advances only a synthetic clock; it is not a power-loss or host-crash test.",
            "SQLite bytes describe one temporary local database and sidecars, not retained or deployed storage.",
            "No provider-token or monetary usage is involved.",
        ],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--iterations", type=int, default=16)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()

    report = measure(args.iterations)
    results_dir = _ROOT / "results"
    results_dir.mkdir(exist_ok=True)
    candidate = str(report["candidate_sha"])
    output = args.output or Path(f"results/m3-05-synthetic-jobs-{candidate}.json")
    if not output.is_absolute():
        output = _ROOT / output
    if output.parent.resolve() != results_dir.resolve():
        parser.error("output must be a file directly inside the ignored results directory")
    with output.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(report, stream, indent=2, sort_keys=True)
        stream.write("\n")
    print(json.dumps({
        "candidate_sha": candidate,
        "output": str(output.relative_to(_ROOT)),
        "completed_jobs": report["metrics"]["completed_jobs"],
        "failed_jobs": report["metrics"]["failed_jobs"],
        "completion_latency_ms": report["metrics"]["completion_latency_ms"],
    }, sort_keys=True))
    return 2 if report["metrics"]["failed_jobs"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
