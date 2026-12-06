# B-06 ALT-07 performance measurement protocol

**State: methodology only.** No ALT-07 sample, benchmark, SLO, or target
performance result has been produced. The desired sampling interval is one
second; this is a protocol objective, not an achieved measurement.

## 1. Goal and scope

ALT-07 defines a reproducible measurement method for the later admitted
ALT-06 Linux synthetic session. It separates cycle latency from the time spent
collecting metrics, collecting events, persisting evidence, and reconciling
the local journal with the external anchor. It also records CPU, memory,
filesystem, contention, submission concurrency, and recovery behavior when
the selected target can measure them safely.

This document does not add SLOs, threshold values, a benchmark runner, or
production claims. It does not authorize execution, parallel workloads,
resource-limit changes, paid services, or data acquisition. Use only the
owner-approved synthetic fixture and the ALT-06 cycle cap.

## 2. Measurement contract

| Metric | Definition | Source / clock | Boundaries and caveats |
| --- | --- | --- | --- |
| Cycle latency | Monotonic time from accepted cycle start through terminal local record and external-anchor acknowledgement | `time.monotonic_ns()` at cycle boundaries; use one declared clock | Includes queue wait only if the protocol explicitly defines cycle start before queueing; report both end-to-end and active-work time |
| Resource acquisition | Time surrounding each complete identity/cgroup/filesystem snapshot call | `monotonic_ns` immediately before and after the call | Keep failed calls and timeouts as failures; never substitute zero or omit them from the denominator |
| Event collection | Time from cursor request through complete validated window, including wait/poll time | Event collector timestamps and `monotonic_ns` | No collector exists yet. Include loss/overflow and cursor gaps; incomplete windows are failures, not samples |
| Persistence | Separate canonical encoding, write, flush, `fsync`, and directory-sync intervals where the journal API exposes boundaries | `monotonic_ns`; exact journal transition and result | Do not time only the Python method if it hides write/flush/fsync. Preserve ambiguous failures separately |
| Reconciliation overhead | Wall duration of local `OfflineSession`/journal checks and external CAS/anchor reconciliation | Bracket each phase separately | Report CPU/wall time separately if available; include remote wait and retries as distinct phases |
| CPU | Delta of cgroup `cpu.stat` `usage_usec` between stable samples | cgroup v2; convert to core-equivalents using elapsed microseconds | `cpu.max` is a configured quota, not utilization. Do not normalize against host cores or effective parent quota unless the full hierarchy and cpuset are measured |
| Memory | `memory.current` and `memory.peak` from the workload cgroup | cgroup v2 | Cgroup-charged memory, not process RSS. Use a fresh cgroup for each run because this read-only observer does not reset `memory.peak` |
| Storage | Filesystem total/free/used from `statvfs`, plus exact local journal/artifact byte sizes | `statvfs` on a stable mount; `observe_regular_file` measures size through a no-follow descriptor without reading content | Filesystem used bytes are shared/global, not per-session. Record both facts; do not call global bytes session consumption |
| Contention | Time waiting for journal lock, SQLite lock, cgroup/process-manager operations, and anchor CAS | Instrument each wait boundary with monotonic timestamps | Record conflicts, wait duration, timeout, retry, and unknown outcomes. No unbounded wait is acceptable |
| Submission concurrency | Number of requests started, accepted, queued, active, refused, and completed during the authorized run | Supervisor counters with cycle/session IDs | ALT-06 campaign remains sequential; concurrency characterization needs separate admission and cannot exceed the agreed envelope |
| Recovery | Time from injected/observed failure to frozen state, custody reconciliation, and approved new session | Separate monotonic spans plus external receipt times | Never resume the failed nonce. Report recovery phases and unresolved/unknown outcomes; no RTO is defined here |

The current [`LinuxCgroupV2Observer`](../../../scripts/prepare_b06_alt06_linux.py)
provides read-only CPU, memory, PID, and OOM observations plus the target leaf's
available controllers and relative cgroup-mount depth. Parent limits remain
unobserved by this snapshot.
`observe_filesystem` reports filesystem-wide counters, while
`observe_regular_file` records exact file metadata/size without reading file
content. The sanitized read-only smoke is wired into the existing Ubuntu API CI job;
it is not executed on this Windows host. No current module collects events,
measures persistence subphases, or submits concurrent work. These Linux methods
remain unverified until the authorized job or an admitted Linux target runs.

## 3. Clock and sampling procedure

1. Choose one monotonic clock for all local phase boundaries. Record its
   implementation and whether suspend time is included. The first protocol
   version uses `time.monotonic_ns()`; do not mix wall clock and monotonic
   durations.
2. Schedule a one-second target interval from an absolute monotonic schedule,
   not by sleeping one second after each completed read. This avoids cumulative
   drift. Record intended and actual sample timestamps.
3. At each tick, bracket the full read operation with `started_ns` and
   `finished_ns`. A sample is valid only if source identity, cgroup path,
   mount identity, and process start time remain stable.
4. Record sample delay, duration, missed ticks, duplicate ticks, and failed
   samples. Do not interpolate or carry forward a prior sample as if it were
   current.
5. Record the read observer's own overhead. Use a predeclared baseline with
   identical synthetic work but observation disabled only if separately
   admitted; do not infer instrumentation overhead from unrelated runs.
6. Stop at the ALT-06 cycle cap. The default admitted campaign maximum remains
   30 sequential cycles; any concurrent or larger characterization requires a
   separate owner decision.

The one-second interval is a sampling target. Kernel scheduling, blocked I/O,
clock resolution, and observer work can cause delay. Report actual intervals
and missed samples; never describe the target as achieved frequency unless
the timestamp evidence supports that statement.

## 4. Phase timing and aggregation

For each cycle, retain sanitized timestamps for:

```text
cycle_start
queue_enter / queue_leave (if the authorized path has a queue)
identity_read_start / identity_read_end
resource_read_start / resource_read_end
event_read_start / event_read_end
encode_start / encode_end
journal_write_start / journal_write_end
flush_start / flush_end
fsync_start / fsync_end
directory_sync_start / directory_sync_end (where the implementation performs it)
local_reconcile_start / local_reconcile_end
anchor_request_start / anchor_ack_or_timeout
cleanup_start / cleanup_end
cycle_terminal
```

Use a phase outcome field: `ok`, `refused`, `timeout`, `failed`, or
`unknown_persistence`. Unknown persistence is not a successful duration.
Keep local persistence and remote anchor timings separate, then report
end-to-end latency as their enclosing cycle span. Do not add overlapping spans
to derive total time.

For a completed run report `n`, failed/invalid count, min, median, p95, max,
and the exact order-statistic rule. Use nearest-rank quantiles:
`rank = ceil(p * n)` with one-based rank and sorted values. For `n = 0`, emit
`not_measured`; for any `n < 30`, label p95 as a descriptive sample statistic,
not a stable population estimate. Do not suppress failed cycles when computing
failure counts. Do not compute a latency percentile from fabricated,
interpolated, or cross-environment samples.

## 5. CPU, memory, and storage calculations

Given two monotonic samples from the same cgroup generation:

```text
elapsed_usec = (sample_2.sampled_ns - sample_1.sampled_ns) / 1000
cpu_core_equivalents = (sample_2.cpu_usage_usec - sample_1.cpu_usage_usec) / elapsed_usec
```

Require positive elapsed time, nondecreasing CPU counter, same mount ID,
same cgroup-path digest, and stable target membership. `cpu_core_equivalents`
may exceed 1.0 when multiple CPUs are used. Preserve the integer numerator and
elapsed time; any displayed ratio is derived. A negative delta, counter reset,
membership change, or generation change invalidates that interval.

Record `memory.current_bytes`, `memory.peak_bytes`, and `memory_limit_bytes`
as three distinct facts. The limit is configuration; the peak is a
cgroup-charged high-water observation; the current value is a point sample.
Record OOM counters before and after. A limit file by itself does not establish
that the intended process was constrained by that value.

For storage record filesystem mount ID, type, total/free/available bytes,
journal file bytes from `observe_regular_file`, and whether the journal path
shares its filesystem with any other workload. `statvfs` usage is not
attributable to one session. A session-level total requires a dedicated
filesystem/quota or exact file-set accounting that has been reviewed
separately; do not approximate it from global free-space deltas.

## 6. Contention, concurrency, and recovery

- Instrument every SQLite/journal lock acquisition with start, acquired, and
  release timestamps plus transaction outcome. Keep the existing lock timeout;
  do not increase it for measurement. A timeout is a refusal/failure result.
- Record anchor CAS expected head, response version, and idempotency key as
  opaque digests/receipt IDs. If the response is uncertain, freeze and measure
  reconciliation; do not count a client retry as a second successful append.
- ALT-06 smoke and the optional 30-cycle campaign remain sequential. Record
  `submitted`, `accepted`, `active`, `queued`, and `completed` counts. To
  measure concurrent submission, define the concurrency envelope and obtain a
  separate admission first; preserve per-owner isolation and do not place
  unbounded work in the queue.
- For a failure, record failure detection, freeze, anchor query, local journal
  inspection, operator review, and fresh-session admission as separate spans.
  Failed-session resume is prohibited. A recovery duration is descriptive
  until an owner defines and accepts a target.

## 7. Evidence and PASS/FAIL/BLOCKED

Each result package includes exact SHA/tree, environment and protocol digests,
sampling interval target, actual timestamp distribution, missed/failed
samples, per-phase outcomes, cgroup and filesystem identity digests, metric
units, aggregation rule, `n`, raw sanitized integers, and the signed ALT-06
review decision. Keep private process identifiers and raw ACLs out of the
report; retain originals only under owner-approved custody.

| Result | Rule |
| --- | --- |
| **PASS — measurement record only** | All predeclared measurements have complete exact-head and environment provenance; clocks and units are consistent; all failures/misses are represented; external-anchor and ALT-06 integrity checks pass. This does not establish a service SLO or production fitness. |
| **FAIL** | Invalid timing/counter arithmetic, identity drift, unreported drops, false session attribution, missing failure samples, or evidence mismatch. Preserve the run; do not rerun to replace the failed result. |
| **BLOCKED** | No admitted target, no selected event source, no stable cgroup, no valid external anchor, no approved metric access, or no explicit measurement admission. No result is recorded as a performance pass. |

## 8. Reproduction, tests, and learning

The focused parser regressions are in
[`test_b06_alt06_linux.py`](../../../tests/unit/test_b06_alt06_linux.py).
They validate cgroup counter syntax and invalid values, but do not benchmark
performance or exercise a Linux kernel. The earlier ALT-05 receipt applies to
its own exact SHA and must not be copied to a new measurement run.

Reproduce the offline checks in an already provisioned project environment:

```powershell
python -m pytest -q tests/unit/test_b06_alt06_linux.py
python -m ruff check scripts/prepare_b06_alt06_linux.py tests/unit/test_b06_alt06_linux.py
```

Learning exercises:

1. Given two `cpu.stat` snapshots, calculate core-equivalents and explain why
   the result can exceed one.
2. Construct a timeline with a failed `fsync` and an anchor timeout. Explain
   why neither span is a successful persistence latency sample.
3. Show how a one-second relative sleep loop drifts, then write an absolute
   monotonic schedule and record missed ticks.
4. Explain why filesystem-wide free-space delta cannot be attributed to one
   concurrent session.
5. Compare nearest-rank p95 at `n=10` and `n=30`; state why neither result
   creates an SLO.

## 9. References and evolution

- [Linux cgroup v2 CPU/memory/PID interfaces](https://docs.kernel.org/admin-guide/cgroup-v2.html)
- [`time.monotonic_ns()` documentation](https://docs.python.org/3/library/time.html#time.monotonic_ns)
- [ALT-06 operational readiness and admission protocol](B06_ALT06_OPERATIONAL_READINESS.md)
- [ALT-02 contracts and journal](B06_ALT02_PLATFORM_CONTRACTS.md)

Future changes that add a live benchmark, asynchronous sampler, storage quota,
or concurrency executor require a focused change request, owner review,
regression tests, updated code atlas and evidence limits. Do not add numeric
targets to this document without an explicit owner decision.
