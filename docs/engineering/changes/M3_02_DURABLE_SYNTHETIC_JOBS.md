# M3-02 durable bounded synthetic jobs - design proposal

Status: owner-authorized local experimental implementation. The preserved M3 code candidate is `c6a4542935d95f5216f115051f8c915d2c054715`, based on main `334dbcbe25a3a48057230f3b29cff0b2228a0bd3`; PR #134 later published head `90d68352f7e8904134c6520d91407c4f05f9ff73`. The current local descendant fixes the official Linux mypy failure for Windows-only APIs without changing worker, store, lock or process semantics. Local platform-targeted typing and Windows regression results are recorded below. The descendant remains unpublished; hosted checks, independent review, public service and operational acceptance remain separate.

## Latest local storage-hardening continuation (schema v4)

The earlier A1/A2/B1/B2 checkpoints below are preserved historical receipts, not the latest schema or validation scope. Current code still includes the fixed local supervisor and worker; the worker is implemented. The current continuation makes `_validate_job_rows()` the shared semantic boundary for normal store operations, `health_snapshot()`, backup and restore. It validates every canonical row, global/per-owner quotas, idempotency uniqueness, at-most-one running row and the persisted synthetic budget ledger. `backup_to()` uses a read transaction for the validated snapshot and a monotonic two-second copy deadline; source and pre-existing destination bytes remain untouched. Schema-v3 data is not opened as v4 automatically; use the explicit copy-to-new-path migration, which preserves the v3 source and adds no budget policy.

See [the local storage and budget change request](M3_03_LOCAL_SYNTHETIC_BUDGET_AND_STORAGE_INVARIANTS.md) and [M3-04 operations walkthrough](M3_04_REDACTED_OPERATIONS_AND_RECOVERY.md) for the detailed invariants, reproduction commands and limits. This remains local experimental engineering: no route, arbitrary worker or operational recovery guarantee is added.

## PR #134 Linux typing correction (2026-12-02)

Repository Quality run [46799110467](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46799110467) checked the published PR #134 head `90d68352f7e8904134c6520d91407c4f05f9ff73` on Ubuntu with Python 3.11. Its `Whole-package typing` step ran `python -m mypy --warn-unused-ignores src/mirrormind` and produced eight `[attr-defined]` errors: `ctypes.get_last_error` at pre-fix lines 214, 220 and 227; `ctypes.WinDLL` at line 281; `msvcrt.locking`/`LK_NBLCK` at line 419; and `msvcrt.locking`/`LK_UNLCK` at line 449. This was a real static compatibility defect: the source guarded these Windows-only calls at runtime, but Linux typeshed correctly omits members unavailable on Linux. It was not a missing runtime dependency or evidence of billing failure.

`_WindowsCtypesApi` and `_WindowsMsvcrtApi` are narrow `Protocol` contracts for the exact native members this supervisor consumes. `_windows_ctypes_api()` and `_windows_msvcrt_api()` check `os.name` before casting a dynamically platform-specific module to those contracts. `_windows_kernel32()`, Job Object setup/error reporting, Windows resource sampling and `_WorkerLock` still call the same Windows APIs with the same flags, constants and failure handling. POSIX process-group and `fcntl` paths remain unchanged. This keeps platform facts at the adapter boundary rather than applying `type: ignore`, weakening mypy, or substituting `CDLL` for the intentional `WinDLL` calling convention.

The regression `tests/unit/test_durable_jobs.py::test_windows_native_api_adapters_are_platform_guarded` checks the actual Windows module exports and CRT lock modes on Windows; on non-Windows it checks that the Windows adapters refuse access. The mypy checks below statically analyze all 124 source modules for Python 3.11 under both platform stubs. A Linux type check does not execute the POSIX supervisor or prove subprocess cleanup. The previous published head's Python API workflow did execute its test suite on Ubuntu and passed; that hosted evidence does not transfer to this local descendant, for which no workflow was retried. Existing Windows integration tests exercise Job Object setup, cleanup and the actual sidecar lock.

Run these checks from the repository root in an environment with the locked development dependencies:

    python -m mypy --warn-unused-ignores --python-version 3.11 --platform linux src/mirrormind
    python -m mypy --warn-unused-ignores --python-version 3.11 --platform win32 src/mirrormind
    python -m pytest -q tests/unit/test_durable_jobs.py::test_windows_native_api_adapters_are_platform_guarded
    python -m pytest -q tests/unit/test_durable_jobs.py tests/unit/test_resource_authorization.py tests/integration/test_api.py

Both mypy commands report `Success: no issues found in 124 source files` on this local candidate. The composed Windows suite passed 138 tests with one existing Starlette/httpx deprecation warning. These are local results; use the exact-SHA receipt in `results/` for the complete gate. The previous 16-iteration M3-05 measurement remains bound to its original SHA: no workload, execution algorithm, accepted limit or measurement method changed, so the old receipt is preserved without claiming new performance evidence.

## 1. Goal and current behavior

[API composition](../../../src/mirrormind/api/app.py) exposes synchronous scenario validation and a synthetic retail decision POST. [Synthetic retail workflow](../../../src/mirrormind/domains/retail/synthetic_decision_workflow.py) executes a bounded deterministic fictional comparison and returns a versioned trace and digest without persistence or business writes. [M3-01 resource composition](../../../src/mirrormind/api/resource_authorization.py) validates a local immutable exact-grant snapshot against a trusted request principal; it does not provide durable job authority or revocation. [SQLite review registry](../../../src/mirrormind/modules/evidence/sqlite_review_registry.py) is a separate bounded signed-history store, not a job queue or trusted identity authority. [WorldKernel worker](../../../src/mirrormind/modules/simulation/worldkernel_worker.py) illustrates a separate versioned worker protocol, but the job slice must not depend on the optional engine. At the original proposal baseline there was no job API or store; the current branch adds an internal local store and fixed supervisor/worker without a public job route.

Desired behavior: a local experimental job can be submitted, reopened after restart, claimed atomically, completed with validated nonauthorizing output, cancelled, timed out or recovered from a crashed worker. No new HTTP route, live provider, arbitrary worker, real source, external queue, deployment or operational claim. Existing synchronous routes, CLI, contracts and dependencies remain unchanged. M3-02 depends on M1F-02 and M3-01; this proposal advances the synthetic increment only, not the full operational gate.

## 2. Approved local design boundaries (production decisions remain open)

Use Python stdlib SQLite on an explicitly supplied absolute local path, separate from all review/evidence registries. Prefer a bounded local database over Redis/Celery or a managed queue: no additional dependency, infrastructure or expense; transactions make ownership, idempotency and claim fencing testable. Use explicit create/open and schema-version checks; refuse incompatible schema, invalid path or missing store; no implicit reset/migration. Operator-controlled test directory only, not a shared/network filesystem. SQLite transactional consistency is not tamper resistance, independent freshness, encrypted storage or backup certification. Trusted operator owns local OS access and clock.

One code-owned kind `retail.synthetic_decision.v1`, using the existing fictional workflow and local policy test double. Strict versioned submission with calendar date, bounded seed, 1-3 replications (narrower than the synchronous contract), and opaque idempotency key. No arbitrary arguments, paths, provider, comparator or tool registry. Persist canonical validated input and digest; results use a separate versioned job envelope around existing validated workflow output, including execution generation, input/result digests and nonauthorizing flags. Do not conflate a successful execution with a recommendation or action. Preserve workflow abstention as its own business result; distinguish it from job failure.

Ownership: a job belongs to exact `(issuer, subject, tenant)` derived only from a trusted verified principal at local entry. Use parameterized queries with all owner columns, not client-supplied identity; opaque random job IDs; idempotency unique per owner and kind. Identical normalized input/key returns the same job, differing digest yields conflict without mutation. No cross-owner enumeration; unknown and foreign job IDs receive the same sanitized denial. Proposed code-owned scopes `jobs:submit`, `jobs:read`, `jobs:cancel`, plus `decisions:execute` on submission and explicit existing decision-tool grant. Recheck current local authorization on every owner operation. No token, raw claims, free text, secret, request scope snapshot or user-supplied owner in persisted job metadata. Owner IDs are fictional test identifiers, not anonymization.

Execution authority: a queued job is not an indefinite grant. Require a fresh, operator-owned, immutable per-dispatch local execution permission for the exact owner/job kind, explicit short expiry and revocation by removal from the current local allowlist. Validate current grant/expiry before launching and before committing a result; missing/unavailable/expired authority denies without launching, or discards the result and terminates the job with sanitized authority-denied status. Recheck under the trusted supervisor's control; no asynchronous permission based solely on stored scopes, token or queue row. No claim of live issuer revocation, durable cross-process policy consistency or authorization of arbitrary Python. Define local grant replacement and failure tests before source changes. Owner authorization covers this local fixed worker only; no hosted operational worker or real issuer setup is included.

## 3. State machine and transaction contract

```mermaid
stateDiagram-v2
  [*] --> queued
  queued --> running: atomic claim and generation
  queued --> cancelled: owner cancel
  queued --> timed_out: deadline
  queued --> failed: authority denied
  running --> succeeded: validated fenced commit
  running --> failed: sanitized failure or authority denial
  running --> cancelled: cancellation wins
  running --> timed_out: deadline wins
  running --> queued: expired lease and remaining attempts
  running --> failed: expired lease and exhausted attempts
```

Every transition is transactional; terminal states immutable. Atomic claim selects at most one eligible row in deterministic order, increments attempt and fencing generation, records a bounded lease and commits before launch. No transaction held during work. Compare-and-swap completion checks running state, matching generation, lease/deadline validity and cancellation/authority; stale worker cannot overwrite a later attempt. Cancellation is a terminal state, not proof that an OS process immediately died; supervisor stops/reaps its own fixed child and rejects all late output. Timeout checks both persisted deadline and monotonic local execution budget, kills/reaps child, rejects late results. Expired running rows recover only when attempts remain and deadline valid; exhausted or corrupt records fail closed, not retry forever. At-least-once attempts may duplicate pure computation after crash; no exactly-once external-effects claim. No external effects allowed.

Initial proposed engineering caps (not measured production targets): 32 total stored jobs (terminal rows count until explicit retention/deletion), 8 per owner, at most one claimed running job globally, 2 attempts per job, 120s total wall deadline from submit, 30s execution limit per attempt, 45s lease, 2s bounded database busy timeout, 4 KiB normalized request, 256 KiB output. Single fixed local child with bounded streaming stdout/stderr, no shell, no caller-selected executable, no inherited secrets, no network or WorldKernel. No automatic deletion/reuse of idempotency keys: when full, deny new jobs rather than silently evict; explicit retention/reset proposal separate. Verify caps against actual synthetic workflow size and duration prior to implementation; if incompatible, report and review rather than silently relax. Bound read and parse operations too. Use integer UTC milliseconds, injected trusted test clock and monotonic timeout; fail closed on backwards time detected within a supervisor session. No claim of external time integrity. SQLite process/restart tests must use actual local DB files and independent connections; failure tests must not rely only on mocks.

## 4. Local acceptance and separate gates

The fixed local experiment meets the checked implementation criteria below; the exact-SHA receipt records repository-wide verification. Hosted Linux process validation, independent review, publication and operational acceptance remain separate.

- [x] Strict local contracts reject malformed or oversized input, unknown kind, invalid owner or scope, unknown schema and unauthorized resources; persisted canonical bytes and digests are revalidated before dispatch and result read, and raw tokens or claims are not stored.
- [x] Owner identity, tenant, issuer and idempotency namespaces are isolated; denied owners receive uniform refusal, request fields do not choose identity or handler, and exact-grant checks apply at each boundary.
- [x] Concurrent identical submissions are idempotent; conflicting payloads do not mutate rows; quotas and claims are transactional; state, generation, attempt and deadlines survive reopen and recovery.
- [x] The fixed worker executes the existing synthetic workflow and binds its response to job ID, generation and input digest. It has no network client, real-data connector or action-authority path; this is not OS-level network isolation.
- [x] Local cancellation, timeout, worker failure, crash/reap, bounded output, lease recovery, stale-fence refusal, database contention and authority loss have real local process and SQLite regressions.
- [x] Local storage, input, attempt, runtime and output bounds fail closed; backup and restore use actual SQLite files and reject semantic corruption without replacing source or destination.
- [x] Existing API/CLI, resource-authorizer, review-registry and optional WorldKernel regressions are included in the exact-head local gate.
- [ ] Hosted Linux process termination/reaping and cross-platform portability acceptance.
- [ ] Independent review, publication/integration decisions, public service, production identity, load/multi-host behavior and operational targets.

## 5. Impact map and sequence

| Layer | Existing or proposed surface | Verification |
| --- | --- | --- |
| Trusted identity/resource | Existing `AuthenticatedPrincipal` and `ResourceAuthorizer`; narrow code-owned local authorization seam for job operations | Generated-key OIDC tests, negative scope and owner tests; do not persist tokens |
| Job contracts | New local module for strict input, status, receipt and versioned result | Canonical digest, bounds, transition invariant tests |
| Store | New separate SQLite job database; no reuse of signed review history | Multi-connection transactions, restart, lock contention, corruption, recovery tests |
| Worker/supervisor | Fixed retail synthetic handler in one bounded local child; no arbitrary executable or engine | Real local process success, crash, cancel, timeout, bounded output tests |
| Consumers | Local service composition/tests only; no new public endpoints or CLI requirement | Verify existing API OpenAPI/ledger unchanged |
| Docs and gates | Atlas, catalog, system map, debugging, learning, evidence | Structural guards, targeted suite, full local gate and official matrix |

Implement in small reviewable increments: (A) contracts + ownership + transactional storage and recovery; (B) fresh local dispatch authority and fenced supervisor + real worker; (C) adverse concurrency/failure and restart integration plus documentation. Keep intermediate store-only code non-executable until dispatch authority is in place. No capability promotion before reviewed actual composition; no public job route. Rollback: code revert, preserve separate synthetic DB for inspection; no schema auto-downgrade or deletion. The owner must approve this storage, authority and execution design before implementation. No B-06 waiver, real data, UCI #352 retry, Census option B change, external service, release or additional spend. M3-03 budgets and M3-04 monitoring/recovery are distinct, not closed by these local caps.

## 6. Evidence before implementation

No job code or tests executed for the proposed feature. Source audit identifies reusable patterns only. The M3-01 exact-head gate and official matrix are recorded in PR #133; post-merge verification is separate. Record actual implementation tests and receipt hashes only after execution; do not invent acceptance.

## 7. A1 local implementation checkpoint (2026-12-01)

M3-01 post-merge baseline `334dbcbe` passed all nine checks. Python 3.11/3.12/3.13 each recorded 1923 passed, three optional engine skips and one warning; full coverage and per-file coverage exactly match PR #133 (88.91789962286046%). Post-merge receipt SHA-256 `97ab3e33840e83780cbdb8c76d9338cbc826b6a20342ac7619435b556191834c`. This is local synthetic acceptance only. PR #132 now conflicts with current main; no branch change attempted.

Measured the actual fixed local workflow on dates 2011-01-26 and 2011-01-27, seed 317, one and three replications: compact result sizes 64263, 71756, 9947, 9947 bytes respectively; elapsed 0.055, 0.037, 0.029, 0.030 seconds in-process. These four observations fit the proposed cap, not a latency guarantee or a bounded subprocess benchmark. The abstention result remained nonauthorizing. The local limits remain unchanged.

[JobStore](../../../src/mirrormind/api/durable_jobs.py) implements admission, owner-only retrieval and queued cancellation/expiry using a separate explicitly created SQLite STRICT table and exact schema/version check. SQLite connections are transaction-scoped with BEGIN IMMEDIATE, 2-second busy timeout, bounded SQLite value size and parameterized owner-keyed queries. The fixed input uses the existing workflow request validation and 1-3 replications; canonical bytes and SHA-256 are revalidated on reads. No token, scope snapshot or raw claims are persisted. The current [resource grant](../../../src/mirrormind/api/resource_authorization.py) is rechecked on each owner operation using jobs:submit/read/cancel and explicit decision-tool grant; submission also needs decisions:execute. Idempotency is owner/kind/key scoped, and conflicting digests fail without mutation. Limits of 32 total/8 per owner count terminal rows; no automatic eviction. Cancel/expiry is terminal at this stage. Receipts omit owner and key and keep business-action flags false; local job metadata writes are real SQLite writes, not business actions. A1 supports queued/cancelled/timed_out only. There is intentionally no claim, launch, completion or recovery API; do not publish the intermediate schema as a supported migration target. Running and result schema changes belong to A2/B before any accepted dispatch.

[Tests](../../../tests/unit/test_durable_jobs.py) cover separate issuer/tenant/subject owners, uniform denial, concurrent independent SQLite connections for idempotency, quota, reopen, cancellation/deadline, invalid input, digest and schema corruption, backward time before creation, absent dispatch and minimized receipts. Initial red phase was missing implementation; initial five tests passed. Corrected import ordering and a literal annotation; final focused regression suite 105 passed, zero skips, one existing Starlette/httpx warning in 4.44s; Ruff clean; mypy 120 source files clean. Full exact-head gate pending. Local path and clock are trusted operator inputs; no tamper-resistance, arbitrary Python security, live revocation, monotonic supervisor, or production persistence claim.

## 8. A2 local fenced-reservation checkpoint

Schema version 2 is deliberately incompatible with the unreleased A1 intermediate schema; open refuses version/schema mismatch without migration or deletion. Job receipts now include attempt, generation and sanitized failure code. `JobStore._claim` serializes claims in BEGIN IMMEDIATE, validates stored input/digest and running-state invariants, enforces one running database row, two attempts, deterministic ordering by creation and opaque ID, 45-second lease capped by the total deadline, and transactional expired-lease recovery. Generation increments with attempt. `_matching_claim` binds the exact row, input, generation, attempt, timestamps and digest. `_check_claim` and `_fail_claim` refuse stale or terminal claims; timeout, cancellation, authority denial and attempts exhausted are terminal. A backward clock observation within one store instance fails closed. No automatic retries after explicit worker failure.

`DispatchSnapshot` admits at most 64 exact owner/kind grants with a maximum 30-second lifetime. `_dispatch_allowed` requires the resource authorizer's existing decision grant and a fresh operator snapshot; unavailable, revoked, invalid, expired and mismatched snapshots deny. Wall clock is checked after snapshot retrieval. This is a trusted synchronous local composition seam, not live issuer revocation or cross-process authority; the supervisor must supply current snapshots and enforce bounded callbacks and monotonic runtime. No persisted scopes or bearer tokens. A claim is a reservation only, not a process launch. A cancelled or expired row can release its logical slot before a hypothetical child exits; therefore actual process concurrency and reaping must be enforced by B, not inferred from the one-running-row constraint. No success transition or persisted result yet. A2 must not be exposed as an executable queue.

Tests cover concurrent independent connections, exclusive claim, reopening and recovery, fencing, exhausted attempts, stale and forged claim refusal, cancellation, elapsed execution budget, total deadline, authority outage/revocation/expiry during lookup, malformed/duplicate grants, schema mismatch and backward clock. Final targeted regression suite: 118 passed, zero skips, one known Starlette/httpx warning in 5.61s. Ruff clean; mypy 120 files clean. Initial loop-variable lint finding corrected. Full gate remains pending. Next B: fixed bounded subprocess, actual supervisor concurrency, cancellation/termination/reaping, versioned validated output and final authority/fence check in the completion transaction. No public route, real data, provider, new dependency or operational release.

## 9. B1 local result persistence checkpoint

At the B1 checkpoint, schema version 3 added `succeeded` and result columns; schemas 1/2 remained incompatible and were never silently migrated. The current local continuation is schema 4; v3 migration is explicit and copy-only (see the latest section above). `JobResult` binds version, job ID, generation, canonical request digest, workflow JSON, and result digest. `_validate_workflow` normalizes JSON, checks bounded size, exact top-level workflow fields, known schema/status, fictional/non-authorizing flags, workflow/artifact digests, local test-double engine selection, decision identity and typed DecisionTraceV2 for comparisons, and explicit abstention structure. The comparison is bound to the request seed and replication count; an abstaining workflow does not use either and therefore has no independent seed/replication evidence. The envelope still binds the submitted request. This validates selected contracts and consistency of trusted fixed code output, not all nested scientific semantics or adversarially forged data with recomputed digests. No real data or operational authority.

`_complete_claim` validates the result, then rechecks current local dispatch authority and wall-clock bounds inside the fenced SQLite transaction. Only the matching running generation may transition to success; terminal rows cannot be overwritten. `result` requires current owner read permission and revalidates canonical stored bytes, digests and workflow contract. Cancellation and completion races serialize at the transaction boundary. An abstaining workflow is a successful execution with a nonauthorizing business result, not a failure or recommendation. Local persistence is a real metadata write; workflow flags describe business writes, not the SQLite operation.

Final targeted suite: 131 passed, zero skips, one known Starlette/httpx warning in 6.53s; Ruff and mypy (120 source files) clean. The 35 job tests include ten initial result cases, additional cancel/completion races, a valid result from a different request, and timeout at final authority lookup. The red phase had ten failures due to missing completion; a raw Python tuple/list equality assertion was corrected to compare canonical JSON representation, lint/type annotations corrected, and regressions rerun. No worker launch yet. B2 must implement a fixed bounded subprocess and supervisor with actual process exclusivity, monotonic deadlines, termination/reaping and bounded output; no implication that reserving a row or invoking internal completion from tests constitutes an executable job service. Full exact-head gate and integration remain pending.

## 10. B2 local supervisor and worker checkpoint

### Purpose and status

B2 makes the approved local synthetic job store executable through one fixed child process. LocalJobSupervisor.run_once() claims at most one queued row, launches mirrormind.api.synthetic_job_worker, validates its response, then persists only through the fenced JobStore._complete_claim. On POSIX the fixed command uses the current interpreter as a module. On Windows it uses sys._base_executable directly and bootstraps the active venv site-packages directory; this avoids the venv launcher whose PID can differ from its Python child. No route, background daemon, CLI command, caller-selected executable, model provider, real source, WorldKernel handler or business write was added. The job API remains internal composition used by tests. At this B2 checkpoint, hosted Linux process validation had not yet been run. The later Python API workflow on published head `90d6835` passed its Ubuntu tests, but that pre-correction result does not validate this local descendant. M3-02 is not operationally accepted: read the candidate-bound local gate receipt for exact checks.

### Architecture and execution flow

    Trusted local composition -> JobStore.submit -> SQLite queued row
    LocalJobSupervisor.run_once -> JobStore._claim -> fenced running generation
    LocalJobSupervisor -> fixed versioned child -> existing synthetic retail workflow
    LocalJobSupervisor -> bounded response validation -> JobStore._complete_claim
    Trusted local composition -> owner-scoped JobStore.result

The supervisor commits the claim before launching the process, so no SQLite transaction is held across computation. A per-store in-process lock and OS sidecar lock prevent a second supervisor from launching while a child is being stopped or reaped. The database's one-running-row invariant alone does not provide this physical process guarantee.

### Contracts and source walkthrough

job_worker_protocol.py defines strict request/response schemas mirrormind.synthetic_job_worker_request.v1 and mirrormind.synthetic_job_worker_response.v1. The request carries only opaque job ID, generation, canonical input digest and JobInput. The normalized input remains capped at 4 KiB; the canonical newline-terminated request is capped at 4,608 bytes. The response binds the same identifiers to a workflow object. It must be one canonical newline-terminated JSON record. Capture retains at most 262,656 stdout bytes and 16 KiB stderr; any stderr fails the run and neither stream is logged or placed in a receipt.

- [durable_jobs.py](../../../src/mirrormind/api/durable_jobs.py) owns the state machine. _claim reserves a row; _matching_claim fences later transitions; _check_claim rechecks cancellation, deadline and local authority; _timeout_claim persists the monotonic hard timeout; _complete_claim validates and commits output with the final authority/fence check.
- [job_worker_protocol.py](../../../src/mirrormind/api/job_worker_protocol.py) owns canonical framing and strict versioned wire models.
- [synthetic_job_worker.py](../../../src/mirrormind/api/synthetic_job_worker.py) reads only bounded stdin, verifies canonical input and digest, calls only run_synthetic_decision_workflow, emits one response and suppresses exception details. Linux installs PR_SET_PDEATHSIG and checks supervisor PID. Windows watches a synchronization handle to the supervisor process.
- [job_supervisor.py](../../../src/mirrormind/api/job_supervisor.py) uses a fixed command with shell=False, a source-root working directory and a fresh environment without inherited tokens/provider settings. Windows starts the base interpreter directly with a bounded bootstrap for the fixed module; POSIX uses sys.executable with `-m`. It bounds trusted authority callbacks at two seconds, checks authority every 250 ms, drains output concurrently, and enforces the 30-second attempt with monotonic time. POSIX uses a new process group with terminate-then-kill cleanup; Windows uses a kill-on-close Job Object.
- [test_durable_jobs.py](../../../tests/unit/test_durable_jobs.py) exercises the fixed success path and uses private argv monkeypatches only in tests for deterministic slow, failing and oversized children. Production exposes no command-selection parameter.

### Safety, failure behavior and limitations

worker_failed and invalid_output contain only fixed failure codes; timeout and cancellation remain distinct terminal states. The minimal environment and no-log policy avoid copying parent secrets or child payloads into diagnostics. Late output cannot overwrite a cancelled or newer fenced attempt.

This is process separation for one trusted fixed workload, not a hostile-Python sandbox. There is no OS firewall/network namespace, memory quota, multi-host lock, tamper-resistant store or guaranteed backup/restore. The code has no network connector and accepts no caller-provided code or path, but the operating system does not deny networking. Do not use arbitrary handlers or claim production isolation. Computation is pure and may repeat after lease recovery; it is not exactly-once side-effect execution. The local subprocess tests in this Windows worktree do not execute Linux process cleanup. The separate Python API CI on the earlier published head ran on Ubuntu and passed; this local correction has no hosted rerun.

### Tests and reproducible learning exercise

At the original B2 code checkpoint 697b969, the related suites reported 103 passed with one existing Starlette/httpx warning. Windows testing then reproduced the venv launcher PID mismatch; commit 2ba24d0 fixes it by launching the base interpreter and adds a direct-command regression plus a supervisor-crash/restart recovery regression. At 2ba24d0, the job, resource-authorization and API suites reported 105 passed and one existing Starlette/httpx deprecation warning in 13.03s. Ruff passed on the four job modules and test file; targeted mypy passed on all four modules. These are focused Windows-local results only; they are not the exact documentation-inclusive gate or hosted CI. Evidence-map claims MM-JOB-001 and MM-JOB-002 point to the direct-interpreter and supervisor-recovery functions and state their limits. Key selectors include test_worker_argv_uses_direct_interpreter_process, test_supervisor_crash_reaps_worker_and_restart_recovers_lease, test_supervisor_runs_fixed_worker_and_persists_bound_result, test_supervisor_sanitizes_environment_and_rejects_wrong_response, test_supervisor_bounds_child_output, test_supervisor_sanitizes_worker_crash, test_supervisor_terminates_and_reaps_child_on_cancel, test_supervisor_enforces_monotonic_execution_deadline, test_fenced_completion_rejects_monotonic_late_result, test_worker_lock_excludes_a_second_process, test_worker_parent_guard_exits_after_supervisor_process_dies and test_process_tree_cleanup_kills_the_exact_child.

Reproduce the composed suite from the checkout root in PowerShell:

    $env:PYTHONPATH = (Resolve-Path src).Path
    & D:\MirrorMind\.venv\Scripts\python.exe -m pytest -q tests/unit/test_durable_jobs.py tests/unit/test_resource_authorization.py tests/integration/test_api.py

Trace the success test through _claim, SyntheticWorkerRequest, encode_worker_request, Popen, decode_worker_response and _complete_claim. Then run the wrong-response test and explain why exit code zero cannot make an unbound response valid. Finally run the cancellation test: identify the transaction that sets cancelled, the OS process-tree operation that stops the exact child, and why late output cannot persist. Change the test child's job ID or generation and predict invalid_output; do not introduce a production executable hook.

### Recovery and next gate

Rollback is a code revert, not a database reset. The schema-3 checkpoint is historical; schema 4 is the current local format. Schema 3 may be copied through `JobStore.migrate_schema_v3(source, new_path, authority)` only after strict v3 validation. The source is never modified, the new destination must not exist, and the resulting v4 store has no budget policy until explicitly created under the local policy contract. Other incompatible schemas are refused. Preserve source files for inspection; do not silently migrate, overwrite or delete them. The consolidated candidate requires a clean exact-SHA local receipt. Independent review, publication authorization, Linux process evidence, operational M3-04 acceptance, production M3-03 policy, M3-05 SLO acceptance and B-06 remain separate.


## 11. Current local invariant validation and bounded backup

### Why collection validation is separate from row validation

A valid individual row does not prove the database is valid as a whole. Nine rows can each pass the identity, digest and state contracts while violating the eight-job owner quota. Two individually valid `running` rows violate the single-worker limit. Duplicate idempotency keys can exist in a hand-edited SQLite file even though normal submissions avoid them. The validator therefore loads the bounded collection (`MAX_JOBS + 1`), calls `_receipt()` on every row and then checks cross-row properties before any store operation reports success.

The current invariant set is:

| Invariant | Enforced by | Failure example |
| --- | --- | --- |
| Exact schema v4 and supported tables | `_validate_job_schema` | Missing or reordered budget table/schema version mismatch |
| Canonical job input, digest, kind, opaque ID, owner identity and key syntax | `_receipt` | Invalid issuer/tenant or malformed idempotency key |
| State/result/failure/fence/time consistency | `_receipt`, `_stored_result` | Failed row without a fixed failure code; running row without a valid lease; invalid terminal result |
| At most 32 rows and 8 per `(issuer, subject, tenant)` | `_validate_job_collection` | Direct SQL inserts beyond either quota |
| Unique `(issuer, subject, tenant, kind, idem)` | `_validate_job_collection` | Duplicate persisted key even when inserted outside `JobStore.submit` |
| At most one running job | `_validate_job_collection` | Two state-valid running rows |
| Reservation generations, statuses, usage counters and owner/tenant totals | `validate_budget_storage` | Missing fence history, settled usage above reservation, stale live reservation, or quota overflow |

`JobStore._connection()` invokes this chain before yielding a transaction. `health_snapshot()` uses that same connection, so it cannot report healthy counts for a semantically corrupt database. `_copy_job_database()` performs the same checks against the source snapshot before copying, validates SQLite integrity and the full v4 contract on the temporary copy, then installs with an atomic hard link that refuses overwrite. `restore_from()` validates the source and policy before installation and validates the opened destination again. A corrupt source cannot create a successful health, backup or restore receipt.

### Backup contention and source preservation

`BACKUP_TIMEOUT_SECONDS` remains a fixed code-owned two seconds. SQLite connections for backup use a 100 ms busy timeout; the SQLite online-backup callback checks a monotonic deadline. Busy/locked errors are normalized to `ValueError("local job database backup timed out")`. A temporary copy is removed on failure. The source is opened read-only and is never rewritten. The target must be a new local path; final installation is atomic and cannot replace a path that appeared concurrently. The bound governs the copy/lock path; it is not an SLO for filesystem hashing, host scheduling, or a large hostile storage device.

### Explicit v3-to-v4 copy migration

`JobStore.migrate_schema_v3(source, destination, authority)` is a separate explicit migration function. It checks the exact v3 schema, integrity and all v3 row/collection invariants, copies to a new temporary file, changes the user version to 4 and installs only if the destination is absent. It does not attach a policy or invent historical budget usage. Existing schema-v3 data remains usable only as an unbudgeted v4 local store unless a new experimental store is created with a policy; no retrospective usage is inferred. Other schemas are refused.

Reproduce the independent-review failures and their fixes:

```powershell
uv run --no-sync --extra dev python -m pytest -q `
  tests/unit/test_durable_jobs.py::test_health_backup_and_restore_reject_owner_quota_overflow `
  tests/unit/test_durable_jobs.py::test_health_backup_and_restore_reject_multiple_running_jobs `
  tests/unit/test_durable_jobs.py::test_job_health_and_backup_reject_invalid_identity_or_idempotency `
  tests/unit/test_durable_jobs.py::test_health_backup_and_restore_reject_invalid_terminal_state `
  tests/unit/test_durable_jobs.py::test_backup_contention_is_bounded_and_preserves_source_and_destination `
  tests/unit/test_global_quota_is_revalidated_on_health_backup_and_restore `
  tests/unit/test_durable_jobs.py::test_schema_v3_explicit_copy_migration_preserves_original_and_jobs
```

The actual SQL fixtures exceed the owner/global limits, create multiple running jobs, or corrupt identity, idempotency and state data; each asserts all three surfaces refuse the invalid file and that destinations stay absent. The lock regression holds `BEGIN EXCLUSIVE`, checks a finite refusal, hashes the source before/after and confirms no destination is installed. These are single-host local file tests, not power-loss, multi-process-host or off-host recovery evidence.

### Evidence map selectors

- `MM-JOB-003` — `tests/unit/test_durable_jobs.py::test_health_backup_and_restore_reject_owner_quota_overflow`.
- `MM-JOB-004` — `tests/unit/test_durable_jobs.py::test_schema_v3_explicit_copy_migration_preserves_original_and_jobs`.
- `MM-JOB-005` — `tests/unit/test_durable_jobs.py::test_windows_native_api_adapters_are_platform_guarded`.
