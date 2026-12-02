# M3-05 local synthetic job measurement protocol

Status: local synthetic measurement protocol v2. The harness records resource, storage, contention, submission-concurrency and recovery observations where the host exposes them. It has no production target or service-level objective; samples are descriptive until the owner names an acceptance environment and goals under B-06.

## 1. Goal and motivation

M3-05 needs local measurements that show what the fixed experimental job path actually does, including admission contention and failure recovery—not just an in-process workflow duration. [`measure_local_synthetic_jobs.py`](../../../scripts/measure_local_synthetic_jobs.py) v2 creates temporary SQLite stores and four fictional principals, submits a bounded batch from up to four concurrent threads, processes jobs through one sequential fixed worker, and runs separate lock-contention and expired-lease recovery probes.

The v2 receipt records candidate/environment metadata, completed and failed counts, completion and submission latency percentiles, parent CPU time, worker CPU and peak memory when available, process high-water memory scopes when available, validated result sizes, database/WAL/SHM footprint, bounded backup-contention outcome/elapsed time, and synthetic recovery elapsed time/generation. All values are observations from that process and host. The script does not define or assert a threshold, workload SLO or production capacity claim.

## 2. Architecture and execution flow

```mermaid
sequenceDiagram
    participant B as Measurement driver
    participant A as Synthetic authority
    participant J as JobStore / temporary SQLite
    participant S as One fixed local supervisor
    participant W as Fixed synthetic child
    B->>A: build four fictional principals and exact grants
    B->>J: create fresh schema-v4 store
    par Up to four concurrent submitters
      B->>J: submit fixed bounded requests
    end
    loop One supervisor, sequential claims
      S->>A: obtain fresh synthetic dispatch grant
      S->>W: fixed versioned request, shell disabled, clean environment
      W-->>S: bounded fictional workflow result
      S->>J: validate generation, result and budget if opted in
      B->>J: read owner-authorized receipt and result
    end
    B->>J: hold BEGIN EXCLUSIVE and time bounded backup refusal
    B->>J: advance synthetic clock past lease and run recovery probe
    B-->>B: emit redacted measurements and state counts
```

The script uses `_composition()` to create local exact grants and four fictional owners. `measure(iterations)` refuses values outside `1..min(MAX_JOBS, 4 * MAX_OWNER_JOBS)` before writing a receipt or submitting. A `ThreadPoolExecutor` with at most four workers submits rows to the same `JobStore`; its `BEGIN IMMEDIATE` transactions serialize SQLite writes, so the recorded concurrent admission throughput is a bounded local observation, not multi-worker execution. One `LocalJobSupervisor` then runs the fixed child sequentially, preserving the approved one-running-job limit.

The supervisor samples child CPU and peak working set through Windows `GetProcessTimes`/`GetProcessMemoryInfo`, or child CPU through a POSIX `RUSAGE_CHILDREN` delta. The receipt explicitly marks per-child memory unavailable where the OS does not expose it. Parent CPU and POSIX RSS high-water marks use `time.process_time()` and `resource.getrusage()`; each field has a scope label. `_sqlite_storage()` measures the main database plus present `-wal` and `-shm` files. `_measure_backup_contention()` holds an actual exclusive SQLite lock and records elapsed time, timeout/refusal outcome, source hash equality and target existence. `_measure_lease_recovery()` advances only a synthetic injected clock past one lease and times requeue plus generation-2 fixed-worker completion; it does not kill or simulate a real lost host process.

`_percentile()` uses nearest-rank order statistics (`ceil(p*n)-1`) over sorted samples. The supervisor's normal completion path retains available worker resource samples; inability to collect metrics is suppressed and cannot change job outcome. No process metric is interpreted as a limit or SLO.

## 3. Reproducible command and outputs

Run from a clean committed repository root with the locked environment already prepared:

```powershell
uv run --no-sync --extra dev python scripts/measure_local_synthetic_jobs.py `
  --iterations 16
```

The default filename includes the current commit SHA and is written only under ignored `results/`. A second run on the same SHA must use a distinct `--output results/<new-name>.json`; the script refuses to overwrite an existing receipt. Its exact v2 fields include `metrics.concurrent_submission_latency_ms`, `concurrent_submissions_per_second`, `completion_latency_ms`, `worker_cpu_ms`, `worker_peak_memory_bytes`, `measurement_process_cpu_ms`, `measurement_process_peak_memory_bytes`, `reaped_child_peak_memory_bytes`, `verified_result_bytes`, `sqlite_storage`, `sqlite_backup_contention`, and `lease_recovery`.

Each metric preserves `sample_count` or scope/source metadata. `null` indicates unavailable or no sample; it is never replaced with a guessed value. A nonzero process exit or `failed_jobs > 0` is retained as failure evidence; do not remove failed samples or retry under a new identity to improve the result. The receipt omits job/tenant identifiers, idempotency keys, payloads, result bodies, credentials and exception strings. `test_measurement_runs_one_fixed_synthetic_job_without_identity_output` verifies the schema/privacy boundary and absence of a timing threshold; `test_measurement_percentile_uses_nearest_rank` verifies percentile selection. Dirty-tree tests prove candidate binding rejects both tracked and untracked edits before composition.

The smoke test is a shape regression, not a performance sample. The manual 16-job run includes submission concurrency, sequential worker resource usage, storage, SQLite lock contention and recovery. Its report remains descriptive and SHA-specific; there are no accepted target hardware, memory limit, CPU limit, latency/throughput goals or SLOs.

### Preserved initial candidate diagnostic

The first 16-iteration run on `ffcce158cc1320406f356d2863155c559152d322`
completed 16 jobs with zero failures. Receipt
`results/m3-05-synthetic-jobs-ffcce158cc1320406f356d2863155c559152d322.json`
(SHA-256 `CDF5E6EA40BEA1DCCFF20B5CE90C9E3DE3698C6C41941F594511CB3901A5195D`)
was retained after inspection found that `job_state_counts` also included
schema metadata. That violated the documented count-only output contract, so
this receipt is superseded and must not be used as the M3-05 measurement
result. The smoke test now asserts the exact six state keys. The retained
corrected sample follows below.

### Corrected local sample and exact-head gate

Candidate `3ee7bbda2055afb29ff9f12367329d9a61d1a1fb` passed the unchanged
schema-2 local gate with **1,991 tests, zero skips and all ten checks**. Pytest
reported one existing Starlette/httpx deprecation warning. The gate receipt is
`results/local-quality-gate-3ee7bbda2055afb29ff9f12367329d9a61d1a1fb-m3-03-05.json`
(SHA-256 `F3CE5BE6BF124C2DA59F4F590DBF1EE310DF99F3CA2E5739E1317350ABB8B369`).
It reports `integrity_preserved: true` and
`official_github_actions_status: not_checked_by_this_script`; this is not CI.
Python was `3.13.5`. WorldKernel `0.0.1` was independently verified through
PEP 610 metadata at source commit
`9b133ef873f2b6a7206c9c5742d40df4fccdb04a`; the gate's own generic provenance
field remains `not_verified`.

The corrected 16-job measurement on that same candidate completed all jobs
with zero failures. Windows 11/Python 3.13.5 results: p50 `1295.758 ms`, p95
and maximum `1375.030 ms`, `0.769193` sequential jobs/second; verified result
size p50 `64,595` bytes, p95/maximum `64,611` bytes. Receipt:
`results/m3-05-synthetic-jobs-3ee7bbda2055afb29ff9f12367329d9a61d1a1fb.json`
(SHA-256 `BBFBDCBD1A1D38C8D675734C96DAF75DFE742AD30AFFE945AF7D6AAB57E03C06`).
State counts contain only the six job states. This is local synthetic evidence
for that exact commit; it establishes no performance target or production
capacity. The documentation-only descendant requires a fresh exact-head gate.

## 4. Scope, security and failure semantics

- Inputs are one fixed historical date, one replication and deterministic synthetic seeds; the script neither opens UCI/Census files nor connects to external data/services/providers or WorldKernel.
- At most four concurrent submitter threads share one local SQLite database. The worker remains sequential and the existing total/owner quotas, execution limits, lease, output cap and backup timeout are unchanged.
- The lock test holds a real `BEGIN EXCLUSIVE` SQLite lock. Expected `sqlite_backup_contention.outcome` is a bounded refusal, `source_unchanged` is true, and `destination_installed` is false. The configured deadline is recorded; scheduler or filesystem latency is not a service guarantee.
- Lease recovery uses a synthetic test clock and one local SQLite file. The reported `elapsed_ms` covers status recovery and a real fixed worker retry through generation 2. It is not a crash-recovery time objective or multi-host test.
- CPU and memory are platform dependent. Windows worker CPU/peak working set comes from process APIs; POSIX worker CPU is a cumulative child-resource delta attributable to this sequential measurement process, while per-child peak memory is unavailable. Parent and child high-water scopes are labeled; a missing API returns `null`.
- Storage bytes include the main file and any extant WAL/SHM files at the observation time. This does not measure backups, filesystem allocation, external log storage or retention.
- The temporary DB is removed when measurement exits; only aggregate JSON remains. Platform metadata can identify a host, so follow the operator's local evidence-retention policy.
- This does not measure concurrent workers, multi-process deployment, network isolation, Linux process-tree behavior, power loss, provider cost, external monitoring, SLO compliance or production capacity.

## 5. Related failure and recovery evidence

The measurement complements deterministic regressions in `tests/unit/test_durable_jobs.py`:

- `test_supervisor_crash_reaps_worker_and_restart_recovers_lease` covers local child cleanup, expired lease, retry and generation-2 completion.
- `test_supervisor_terminates_and_reaps_child_on_cancel` covers exact owned-child cancellation.
- `test_backup_contention_is_bounded_and_preserves_source_and_destination` verifies the lock refusal, source hash and absent destination.
- `test_health_backup_and_restore_reject_owner_quota_overflow` and related semantic corruption tests prove diagnostic/copy operations refuse invalid collections.
- `test_supervisor_emits_redacted_structured_event` verifies fixed operations metadata without identity.
- The measurement smoke test validates receipt shape and privacy, while the separate manual 16-iteration command produces a candidate-bound local sample.

None proves power-loss durability, off-host backups, Linux process behavior, multi-host locks, resource isolation, a recovery objective or production acceptance.

## 6. Acceptance path and learning exercise

Before M3-05 operational acceptance, an owner/operator must name target hardware/deployment, load and concurrency distribution, latency/throughput goals, CPU/memory limits, failure matrix, backup retention and recovery objectives. The harness does not invent these values and cannot declare unknown goals met.

Learning exercise: run 1 iteration and 16 iterations on the same clean committed candidate with distinct output names. Compare the submission and completion sample counts; inspect whether worker CPU/memory sources are available on that host; explain why nearest-rank p95 for one sample equals the maximum sample; sum SQLite main/WAL/SHM sizes; confirm the contention probe leaves the source hash unchanged and target absent; and trace the recovery probe to generation 2. Then verify the same SHA in each receipt. Do not copy raw rows or owner identity into a report.

## 7. Current local measurement implementation

The current protocol is measurement schema `mirrormind.local_synthetic_job_measurement.v2`. It preserves previous measurement receipts as historical, candidate-specific evidence; those older receipts do not contain v2 resource/concurrency/contention/recovery fields. The new clean-candidate sample, when run, must be evaluated only from its own JSON receipt under ignored `results/`. A measurement file is not the full Quality Gate receipt; each proves a different scope.

For local development only, direct tests are:

```powershell
uv run --no-sync --extra dev python -m pytest -q `
  tests/unit/test_local_synthetic_job_measurement.py `
  tests/unit/test_durable_jobs.py
```

The full repository Quality Gate remains governed by [`LOCAL_QUALITY_GATE.md`](../LOCAL_QUALITY_GATE.md) and must run against the final clean commit. Do not modify code-owned caps or assert that a passing local sample satisfies B-06.

### Evidence map selectors

- `MM-MEASURE-001` and `MM-MEASURE-003` — `tests/unit/test_local_synthetic_job_measurement.py::test_measurement_runs_one_fixed_synthetic_job_without_identity_output`.
- `MM-MEASURE-002` — `tests/unit/test_local_synthetic_job_measurement.py::test_candidate_sha_rejects_dirty_worktree_before_measurement`.
