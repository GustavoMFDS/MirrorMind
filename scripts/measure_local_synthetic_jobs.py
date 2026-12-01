"""Measure the fixed local synthetic job path without external services or data."""
from __future__ import annotations

import argparse
import json
import platform
import subprocess
import sys
import tempfile
import time
from datetime import date
from math import ceil
from pathlib import Path

from mirrormind.api.auth import AuthenticatedPrincipal
from mirrormind.api.durable_jobs import (
    EXECUTION_MS,
    MAX_JOBS,
    MAX_OWNER_JOBS,
    DispatchGrant,
    DispatchSnapshot,
    JobInput,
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


def _fresh_dispatch(principals: tuple[AuthenticatedPrincipal, ...]) -> DispatchSnapshot:
    issued_ms = time.time_ns() // 1_000_000
    expires_ms = issued_ms + EXECUTION_MS
    return DispatchSnapshot(grants=tuple(
        DispatchGrant(
            issuer=p.issuer,
            subject=p.subject,
            tenant_id=p.tenant_id,
            issued_ms=issued_ms,
            expires_ms=expires_ms,
        )
        for p in principals
    ))


def measure(iterations: int) -> dict[str, object]:
    if type(iterations) is not int or not 1 <= iterations <= _MAX_ITERATIONS:
        raise ValueError(f"iterations must be from 1 to {_MAX_ITERATIONS}")
    candidate_sha = _candidate_sha()
    principals, authority = _composition()
    latencies_ms: list[float] = []
    result_sizes: list[int] = []
    failures: list[dict[str, object]] = []

    with tempfile.TemporaryDirectory(prefix="mirrormind-m3-05-") as directory:
        store = JobStore(Path(directory) / "jobs.sqlite", authority, create=True)
        supervisor = LocalJobSupervisor(store, lambda: _fresh_dispatch(principals))
        for index in range(iterations):
            principal = principals[index % len(principals)]
            started = time.perf_counter()
            job = store.submit(
                principal,
                f"benchmark-{index:02d}",
                JobInput(
                    as_of=date(2011, 1, 26),
                    replications=1,
                    seed=317 + index,
                ),
            )
            handled = supervisor.run_once()
            receipt = store.get(principal, job.job_id)
            elapsed_ms = (time.perf_counter() - started) * 1000
            latencies_ms.append(elapsed_ms)
            if not handled or receipt.state != "succeeded":
                failures.append({
                    "outcome": receipt.state,
                    "failure_code": receipt.failure_code,
                    "elapsed_ms": round(elapsed_ms, 3),
                })
                continue
            result = store.result(principal, job.job_id)
            result_sizes.append(len(result.model_dump_json().encode("utf-8")))

        health = store.health_snapshot()

    elapsed_total_seconds = sum(latencies_ms) / 1000
    return {
        "schema_version": "mirrormind.local_synthetic_job_measurement.v1",
        "candidate_sha": candidate_sha,
        "scope": {
            "synthetic_only": True,
            "external_data_used": False,
            "external_services_used": False,
            "model_provider": "none",
            "worldkernel": "not_used_fixed_policy_test_double",
            "concurrency": "one_sequential_local_supervisor",
            "measurement": "submit_through_owner_verified_result_or_terminal_status",
        },
        "environment": {
            "python": sys.version.split()[0],
            "platform": platform.system(),
            "platform_release": platform.release(),
        },
        "protocol": {
            "iterations": iterations,
            "as_of": "2011-01-26",
            "replications": 1,
            "seed_start": 317,
            "owner_fixtures": min(4, iterations),
            "max_jobs_per_store": MAX_JOBS,
        },
        "metrics": {
            "completed_jobs": health.succeeded,
            "failed_jobs": len(failures),
            "job_state_counts": health.model_dump(
                mode="json",
                exclude={
                    "schema_version", "database_schema_version", "schema_status", "total"
                },
            ),
            "latency_ms": {
                "p50": _percentile(latencies_ms, 50),
                "p95": _percentile(latencies_ms, 95),
                "max": max(latencies_ms, default=None),
                "sample_count": len(latencies_ms),
            },
            "verified_result_bytes": {
                "p50": _percentile([float(size) for size in result_sizes], 50),
                "p95": _percentile([float(size) for size in result_sizes], 95),
                "max": max(result_sizes, default=None),
                "sample_count": len(result_sizes),
            },
            "sequential_jobs_per_second": (
                iterations / elapsed_total_seconds if elapsed_total_seconds else None
            ),
            "failures": failures,
        },
        "limitations": [
            "A local synthetic sample is not a production target or service-level objective.",
            "Sequential execution does not measure multi-worker throughput or contention.",
            "Process memory, host load, network isolation and Linux behavior are not measured.",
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
        "latency_ms": report["metrics"]["latency_ms"],
    }, sort_keys=True))
    return 2 if report["metrics"]["failed_jobs"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
