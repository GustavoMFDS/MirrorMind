# M3-03 local synthetic budgets and durable storage invariants

Status: implementation complete on the local unpublished candidate. The initial focused suites passed 81 tests; after adding the SQLite uniqueness regression, the focused suites passed 82 tests. The full Quality Gate outcome is candidate-bound in its ignored SHA-keyed receipt. This change does not define
production limits, accounting periods, commercial provider contracts, or
operational acceptance. No external provider, real dataset, or paid service is
used.

## 1. Goal and motivation

**Reproduced baseline defect:** at candidate `c6a4542`, `submit` enforced the global 32-row cap, the eight-row `(issuer, subject, tenant)` cap and SQL owner-scoped unique idempotency, but backup/restore/health did not validate all collection invariants. An actual temporary database with nine jobs for one owner passed those boundaries. Current implementation runs full semantic validation before health, backup and restore; the nine-row regression now fails closed on all three surfaces.

**Desired behavior:** every boundary that asserts a stored job database is
usable (health, backup, restore, and runtime admission/recovery) validates
canonical identities and idempotency keys, every row's state/result/fence
contract, global and owner quotas, owner-scoped idempotency uniqueness, and the
single-running-job rule. Backup must fail within a documented finite bound when
SQLite is locked, leave the source bytes intact, and never install a partial
destination.

M3-03 also adds an opt-in local experimental budget ledger. A caller supplies
an explicit versioned synthetic policy; no production values are inferred.
Reservations are committed in the same SQLite transaction as the job fence,
owner and tenant scopes are independently enforced, validated synthetic usage
is settled once, and stale generations cannot settle or refund a newer
reservation. Missing usage, crash, retry, cancellation, and recovery have
conservative deterministic handling. Only integer synthetic counters and a
fake local usage source are used; no real model/provider is connected.

M3-05 expands the ignored local receipt with process CPU/memory where the host
supports them, database/storage size, concurrent submission and SQLite lock
contention observations, and deterministic lease-recovery elapsed time. These
are descriptive samples, not SLOs or capacity claims.

**Why:** independent review reproduced collection-invariant bypass, while the
owner explicitly authorized local synthetic M3-03 work and broader M3-05
measurements under existing limits. The fixed worker is implemented and
bounded; old descriptions that say otherwise must be reconciled with current
code and evidence.

**Out of scope:** public job routes, capability promotion, any production quota
or budget period, paid or commercial provider integration, real token/billing
evidence, external data, changes to `MAX_JOBS`, `MAX_OWNER_JOBS`, lease,
execution, deadline, backup-size, or worker limits, changes to PR #132, push,
merge, operational release, and closure of external blockers. Existing local
SQLite files are never overwritten or silently migrated. Any schema evolution
must be explicit and preserve the source file.

## Capability status change

- Previous/proposed public status: unchanged; the ledger is an internal local
  experiment and introduces no route or externally visible capability.
- Production behavior: none. Local synthetic enforcement is explicitly
  opt-in and cannot be described as production-ready.
- Narrow evidence: real SQLite regression tests cover collection corruption,
  SQL uniqueness, concurrent reservation overspend, scope isolation,
  generation fencing, conservative recovery and measurement receipt shape;
  exact selectors and limitations are recorded in the evidence map.
- `GET /v1/capabilities`: no change because no public capability is added.

## 2. Acceptance criteria

- [x] A nine-job owner, more than 32 global jobs, more than one running row,
  malformed identity/idempotency fields or an invalid state/result/fence
  combination is rejected by health, backup, and restore. SQLite uniqueness
  rejects duplicate owner-scoped idempotency inserts before persistence.
- [x] Existing quotas, state transitions, row/result limits, and owner checks
  remain unchanged; test fixtures cover tenant and issuer separation.
- [x] A persistent SQLite lock makes backup return a sanitized bounded error;
  pre-existing source and destination bytes remain unchanged.
- [x] Explicit local policy limits are never increased by request or usage
  input. Owner and tenant counters are isolated and transactionally enforce
  their separate ceilings under concurrent reservations.
- [x] The budget receipt binds to policy version, job, owner scope, attempt,
  and generation without storing prompts, tokens, credentials, or raw
  identities. Valid settlement is idempotent; invalid/stale settlement cannot
  spend/refund another fence. Uncertain crash/recovery is conservative.
- [x] Local worker tests use synthetic counters/fakes only. The default fixed
  workflow continues to make no model-provider call.
- [x] Measurement output remains SHA-bound, local, identity-redacted, ignored,
  and non-thresholded; unsupported host metrics are reported as unavailable,
  not fabricated.
- [x] Documentation distinguishes local engineering evidence from hosted CI,
  operational acceptance, and production limits; old claims about an
  unimplemented worker are corrected.
Final verification is candidate-specific: the ignored Quality Gate receipt under `results/` records the exact commit SHA, tests, checks and integrity result. Prior receipts remain untouched; this local receipt is not CI or operational acceptance.

## 3. Impact map

| Layer | Relevant file/symbol | Change? | Evidence / tests |
| --- | --- | --- | --- |
| Durable state | `api/durable_jobs.py::_receipt`, `_validate_job_database`, `JobStore.health_snapshot`, `_claim`, `_complete_claim` | Yes | Durable-job regressions |
| SQLite copy | `api/durable_jobs.py::_copy_job_database` | Yes | Locked-source bounded backup and byte-preservation regression |
| Budget contract | `api/local_budgets.py` policy/usage/ledger; `api/durable_jobs.py::JobStore` transactions | Yes | Synthetic reservation, settlement, isolation and fencing regressions |
| Worker/measurement observation | `api/job_supervisor.py::LocalJobSupervisor._execute` | Yes, sample available child CPU/memory after reap | Successful-worker metric collection regression and M3-05 receipt-shape test |
| M3-05 experiment | `scripts/measure_local_synthetic_jobs.py::measure` | Yes | `tests/unit/test_local_synthetic_job_measurement.py` |
| Test coverage | `tests/unit/test_durable_jobs.py` and measurement tests | Yes | Actual malformed SQLite fixtures and concurrent worker/submission scenarios |
| Human docs | M3-02/03/04/05 docs, README, roadmap, backlog, status, system map, debugging, learning, handoff, atlas, symbol catalog, evidence map, gate receipt | Yes | Corresponding static guards and documented commands |
| External projects/contracts | WorldKernel and providers | No | No cross-project change or commercial integration |

## Data, model and decision review

- Dataset card: not applicable; no real data is read or acquired.
- Forecast model card: not applicable; no forecast or model is changed.
- Decision trace: not applicable to budget accounting; no recommendation is
  created or approved.
- WorldKernel gateway: unchanged; local budgets do not alter its contract.
- Evidence: usage is measured only from local fixed workloads or explicit fake
  counters; timings remain host-specific observations.

## 4. Constraints and risks

The job database is local SQLite and the fixed worker has one active execution
at a time. A transactional budget ledger must share the job transaction to
avoid a gap between fencing and reservation. Local policy versions are
operator-supplied and immutable for a store; the ledger does not infer a
calendar reset. Migration, if required, creates a new destination and leaves
the source intact. Backup contention is bounded by a monotonic deadline and
short SQLite busy timeout; errors do not reveal database contents.

The experiment cannot prove multi-host behavior, power-loss durability, paid
provider usage, tenant onboarding, production resource isolation, or target
hardware capacity. An opt-in local policy is not a production quota. CPU and
memory metrics differ by platform and process API; missing metrics must remain
explicitly unavailable.

## 5. Implementation plan

1. [x] Reproduce the nine-job owner bypass with a real SQLite fixture.
2. [x] Add corrupted-database, idempotency and bounded-contention regressions.
3. [x] Implement the strict versioned local policy/vector and transactional
   owner/tenant reservations bound to atomic job generations.
4. [x] Add fake usage settlement, recovery, fencing and concurrency regressions.
5. [x] Extend measurement v2 without changing approved workload limits.
6. [x] Update source walkthroughs, architecture, debugging, learning, evidence,
   atlas and current status; correct worker descriptions.
7. Run the complete unchanged local Quality Gate on the final clean commit; preserve prior receipts and keep the new exact-SHA receipt under ignored `results/`.

## 6. Evidence after implementation

- Commit / PR: local-only candidate based on `c6a4542`; no push or merge; PR #132 untouched.
- Modified symbols: `JobStore._validate_job_schema`, `_validate_job_collection`, `_validate_job_rows`, `_copy_job_database`, `_migrate_v3_job_database`, budget reservation/settlement transitions, and `LocalJobSupervisor` resource sampling; new `local_budgets.py` ledger and measurement-v2 runner.
- Regression files: `tests/unit/test_durable_jobs.py` and `tests/unit/test_local_synthetic_job_measurement.py`; focused final consolidated run passed 82 tests. The full-gate outcome is recorded by exact SHA in the ignored local receipt; it is not official CI.
- Evidence selectors: `test_health_backup_and_restore_reject_owner_quota_overflow`, `test_global_quota_is_revalidated_on_health_backup_and_restore`, `test_health_backup_and_restore_reject_multiple_running_jobs`, `test_job_health_and_backup_reject_invalid_identity_or_idempotency`, `test_sqlite_unique_constraint_rejects_duplicate_persisted_idempotency_key`, `test_health_backup_and_restore_reject_invalid_terminal_state`, `test_backup_contention_is_bounded_and_preserves_source_and_destination`, budget scope/concurrency/recovery/settlement tests, and `test_measurement_runs_one_fixed_synthetic_job_without_identity_output`. Each claim includes limitations in `EVIDENCE_MAP.json`.

- External review scope: independent report reproduced the per-owner quota
  bypass; no new external review is represented as completed.
- New contracts: local versioned budget policy/receipt only; no production
  contract.
- Known limitations: B-06 and all operational/hosting/provider gates remain
  open.
- Independent inspection: follow this request into the SQLite invariants,
  ledger transaction and synthetic measurement walkthrough; run the listed
  focused tests before the full gate.
