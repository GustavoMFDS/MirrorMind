# M3-05 local synthetic job measurement protocol

Status: reproducible local measurement harness. This protocol has no
production target or service-level objective; measurements are descriptive
until the owner names an acceptance environment and goals under B-06.

## 1. Goal and motivation

M3-05 requires measured performance and failure/recovery evidence. Existing
M3-02 measurements exercised the workflow in-process and did not include the
bounded child process, SQLite admission, authorization checks or result read.
[`measure_local_synthetic_jobs.py`](../../../scripts/measure_local_synthetic_jobs.py)
measures that fixed path with synthetic-only inputs and records a JSON receipt
under the ignored `results/` directory.

The script first requires a clean worktree and then binds measurements to
`git rev-parse HEAD`. It records
Python/platform metadata, run counts, state totals, percentile elapsed times,
verified serialized result sizes and failures. It emits no job IDs, tenant
identifiers, idempotency keys, payloads, credentials or exception strings.

## 2. Architecture and execution flow

```mermaid
sequenceDiagram
    participant B as Benchmark script
    participant A as Synthetic local authority
    participant J as JobStore / temporary SQLite
    participant S as LocalJobSupervisor
    participant W as Fixed synthetic child
    B->>A: compose four fictional principals and exact grants
    B->>J: create fresh temporary store
    loop bounded sequential iterations
        B->>J: submit fixed schema, date and seed
        B->>S: run_once
        S->>A: refresh short-lived synthetic dispatch snapshot
        S->>W: fixed versioned request, no shell or inherited secrets
        W-->>S: bounded fictional workflow response
        S->>J: validate and fence result
        B->>J: owner-authorized result and aggregate health
    end
    B-->>B: aggregate timings, sizes, state counts and sanitized failures
```

The script reuses these contracts and components:

- `measure(iterations)` rejects values outside `1..min(MAX_JOBS, 4 *
  MAX_OWNER_JOBS)` before creating work.
- `_composition()` builds only synthetic principal/resource fixtures; the
  opaque names are generated and not written into the measurement receipt.
- `_fresh_dispatch()` creates a new bounded local grant for each authority
  check, using the job supervisor's existing `EXECUTION_MS` limit.
- `LocalJobSupervisor.run_once()` launches the existing fixed worker. No
  provider, real dataset or WorldKernel execution is used.
- `_percentile()` uses nearest-rank order statistics: sort values, select
  `ceil(p*n)-1`, and clamp the index. For one sample, p50, p95 and max all equal
  that sample; these are not population estimates.
- `main()` refuses to write outside `results/` or replace an existing receipt.

## 3. Reproducible command and outputs

Run from a clean committed repository root with the locked environment already prepared:

```powershell
uv run --no-sync --extra dev python scripts/measure_local_synthetic_jobs.py `
  --iterations 16
```

The default output name includes the current commit SHA. A second run on the
same SHA must use a distinct `--output results/<new-name>.json`; existing
receipts are never overwritten. Inspect the JSON for
`metrics.latency_ms`, `metrics.verified_result_bytes`, `metrics.failures` and
`metrics.job_state_counts`. A nonzero exit means the receipt records one or
more terminal job failures; preserve it and investigate the sanitized outcome
codes instead of deleting failed samples.

Automated tests remain synthetic. The pytest smoke test invokes one fixed job
to validate output shape, identity omission and state accounting; it asserts
no timing threshold. The benchmark remains a manual experiment because hard
latency thresholds would be host-dependent and have not been accepted. A
benchmark result is valid only for its recorded commit and environment. The
one-iteration development smoke test used to validate the harness is not an
M3-05 performance receipt. The shape/privacy regression is
`tests/unit/test_local_synthetic_job_measurement.py::test_measurement_runs_one_fixed_synthetic_job_without_identity_output`.
`test_candidate_sha_rejects_dirty_worktree_before_measurement` rejects both
tracked and untracked modifications before job composition, while
`test_candidate_sha_returns_head_only_for_clean_worktree` verifies the positive
path. Evidence map entries: `MM-MEASURE-001` (measurement shape/privacy) and
`MM-MEASURE-002` (clean candidate binding).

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

- Workload uses a fixed historical date, one replication and deterministic
  seeds; it does not read or acquire UCI, Census or other real data.
- Up to four fictional principals are rotated to respect the existing
  per-owner quota. The single supervisor and SQLite store remain local and
  sequential; this does not benchmark concurrent workers or tenant-wide quota
  contention.
- Elapsed time covers submission through status/result verification. The
  script records results only for succeeded jobs; fixed failure state and
  elapsed time are retained for unsuccessful jobs.
- The temporary database is removed when the run ends. The JSON receipt omits
  result bodies and identity fields. Timing and platform metadata can still
  identify a host and should remain within the operator's local evidence
  policy.
- It does not measure peak memory, CPU pressure, external network isolation,
  deployment behavior, Linux process handling, paid provider usage, recovery
  point/objective, or production availability.
- Do not compare these timings to M4 experiment timings or in-process M3-02
  timings without accounting for their different boundaries.

## 5. Related failure and recovery evidence

The manual measurement complements, rather than replaces, deterministic
failure tests:

- `test_supervisor_crash_reaps_worker_and_restart_recovers_lease` covers a
  local Windows supervisor crash, child reaping, expired lease, retry and
  generation-2 completion.
- `test_supervisor_terminates_and_reaps_child_on_cancel` covers cancellation
  cleanup of the exact owned child.
- `test_job_store_backup_and_restore_round_trip` validates a real local SQLite
  backup and restore of a successful synthetic result.
- `test_supervisor_emits_redacted_structured_event` checks allowlisted
  operational metadata and omission of synthetic identity/key/secret sentinels.

These tests do not establish power-loss durability, off-host backups, Linux
process behavior, multi-host locks, resource isolation or production recovery
objectives.

## 6. Acceptance path and learning exercise

Before M3-05 can pass operational acceptance, the owner/operator must name the
target hardware and deployment shape, load/concurrency distribution,
latency/throughput goals, memory/CPU limits, failure-injection matrix, backup
retention, and recovery objectives. The local protocol currently provides
measurement capability only; it cannot declare those unknown goals met.

Learning exercise: run 1 iteration and then 16 iterations on the same clean
candidate with distinct output names. Explain why a one-sample p95 is only the
maximum sample, why the result size is measured after envelope validation, and
why sequential single-worker throughput says nothing about contention. Then
inspect the receipt's candidate SHA and verify the temporary store disappears
after completion. Never copy raw database rows or owner data into the receipt.
