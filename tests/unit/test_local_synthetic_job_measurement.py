"""Local-only correctness tests for the bounded M3-05 measurement harness."""
from __future__ import annotations

import json
import subprocess

import pytest

from scripts import measure_local_synthetic_jobs as benchmark


def test_measurement_percentile_uses_nearest_rank() -> None:
    assert benchmark._percentile([1.0, 2.0, 3.0, 4.0], 50) == 2.0
    assert benchmark._percentile([1.0, 2.0, 3.0, 4.0], 95) == 4.0
    assert benchmark._percentile([], 95) is None


@pytest.mark.parametrize("iterations", [0, benchmark._MAX_ITERATIONS + 1])
def test_measurement_rejects_iteration_bounds_before_composition(
    iterations: int, monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(
        benchmark, "_composition", lambda: pytest.fail("composition must not run")
    )

    with pytest.raises(ValueError, match="iterations must be from"):
        benchmark.measure(iterations)


def test_measurement_runs_one_fixed_synthetic_job_without_identity_output(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(benchmark, "_candidate_sha", lambda: "a" * 40)
    report = benchmark.measure(1)

    assert report["schema_version"] == "mirrormind.local_synthetic_job_measurement.v2"
    assert report["scope"]["synthetic_only"] is True
    assert report["scope"]["external_data_used"] is False
    assert report["scope"]["external_services_used"] is False
    assert report["metrics"]["completed_jobs"] == 1
    assert report["metrics"]["failed_jobs"] == 0
    assert report["metrics"]["concurrent_submission_latency_ms"]["sample_count"] == 1
    assert report["metrics"]["sqlite_storage"]["total_bytes"] > 0
    assert report["metrics"]["sqlite_backup_contention"]["outcome"] == "bounded_lock_refusal"
    assert report["metrics"]["sqlite_backup_contention"]["source_unchanged"] is True
    assert report["metrics"]["sqlite_backup_contention"]["destination_installed"] is False
    assert report["metrics"]["lease_recovery"]["recovered"] is True
    assert report["metrics"]["lease_recovery"]["generation"] == 2
    assert isinstance(report["metrics"]["worker_cpu_ms"]["sample_count"], int)
    assert set(report["metrics"]["job_state_counts"]) == {
        "queued", "running", "cancelled", "timed_out", "failed", "succeeded"
    }
    serialized = json.dumps(report, sort_keys=True)
    assert "synthetic-subject-" not in serialized
    assert "synthetic-tenant-" not in serialized
    assert "benchmark-00" not in serialized


@pytest.mark.parametrize("status", [" M src/example.py\n", "?? new-file.txt\n"])
def test_candidate_sha_rejects_dirty_worktree_before_measurement(
    status: str, monkeypatch: pytest.MonkeyPatch,
) -> None:
    def fake_run(args: list[str], **kwargs: object) -> subprocess.CompletedProcess[str]:
        del kwargs
        if args[1] == "status":
            return subprocess.CompletedProcess(args, 0, stdout=status, stderr="")
        pytest.fail("dirty tree must be rejected before reading the candidate SHA")

    monkeypatch.setattr(benchmark.subprocess, "run", fake_run)

    with pytest.raises(RuntimeError, match="clean committed candidate"):
        benchmark._candidate_sha()


def test_candidate_sha_returns_head_only_for_clean_worktree(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    candidate = "a" * 40

    def fake_run(args: list[str], **kwargs: object) -> subprocess.CompletedProcess[str]:
        del kwargs
        output = candidate if args[1] == "rev-parse" else ""
        return subprocess.CompletedProcess(args, 0, stdout=output, stderr="")

    monkeypatch.setattr(benchmark.subprocess, "run", fake_run)

    assert benchmark._candidate_sha() == candidate
