# M3-02 durable bounded synthetic jobs - design proposal

Status: owner-approved local implementation at proposal `aafa5fe96b2d9fabde6e896b8c64ef09a048810d`; A1 admission and queued-state persistence implemented locally; dispatch, running transitions, supervisor and full gate pending. Baseline main `334dbcbe25a3a48057230f3b29cff0b2228a0bd3` contains the local synthetic M3-01 increment (#133); post-merge checks must be verified before implementation. M3-01 operational acceptance remains open. PR #132 is a separate candidate and now needs reconciliation with the new main; do not change it in this worktree.

## 1. Goal and current behavior

[API composition](../../../src/mirrormind/api/app.py) exposes synchronous scenario validation and a synthetic retail decision POST. [Synthetic retail workflow](../../../src/mirrormind/domains/retail/synthetic_decision_workflow.py) executes a bounded deterministic fictional comparison and returns a versioned trace and digest without persistence or business writes. [M3-01 resource composition](../../../src/mirrormind/api/resource_authorization.py) validates a local immutable exact-grant snapshot against a trusted request principal; it does not provide durable job authority or revocation. [SQLite review registry](../../../src/mirrormind/modules/evidence/sqlite_review_registry.py) is a separate bounded signed-history store, not a job queue or trusted identity authority. [WorldKernel worker](../../../src/mirrormind/modules/simulation/worldkernel_worker.py) illustrates a separate versioned worker protocol, but the job slice must not depend on the optional engine. There is no job API or store.

Desired behavior: a local experimental job can be submitted, reopened after restart, claimed atomically, completed with validated nonauthorizing output, cancelled, timed out or recovered from a crashed worker. No new HTTP route, live provider, arbitrary worker, real source, external queue, deployment or operational claim. Existing synchronous routes, CLI, contracts and dependencies remain unchanged. M3-02 depends on M1F-02 and M3-01; this proposal advances the synthetic increment only, not the full operational gate.

## 2. Proposed decisions (owner approval required)

Use Python stdlib SQLite on an explicitly supplied absolute local path, separate from all review/evidence registries. Prefer a bounded local database over Redis/Celery or a managed queue: no additional dependency, infrastructure or expense; transactions make ownership, idempotency and claim fencing testable. Use explicit create/open and schema-version checks; refuse incompatible schema, invalid path or missing store; no implicit reset/migration. Operator-controlled test directory only, not a shared/network filesystem. SQLite transactional consistency is not tamper resistance, independent freshness, encrypted storage or backup certification. Trusted operator owns local OS access and clock.

One code-owned kind `retail.synthetic_decision.v1`, using the existing fictional workflow and local policy test double. Strict versioned submission with calendar date, bounded seed, 1-3 replications (narrower than the synchronous contract), and opaque idempotency key. No arbitrary arguments, paths, provider, comparator or tool registry. Persist canonical validated input and digest; results use a separate versioned job envelope around existing validated workflow output, including execution generation, input/result digests and nonauthorizing flags. Do not conflate a successful execution with a recommendation or action. Preserve workflow abstention as its own business result; distinguish it from job failure.

Ownership: a job belongs to exact `(issuer, subject, tenant)` derived only from a trusted verified principal at local entry. Use parameterized queries with all owner columns, not client-supplied identity; opaque random job IDs; idempotency unique per owner and kind. Identical normalized input/key returns the same job, differing digest yields conflict without mutation. No cross-owner enumeration; unknown and foreign job IDs receive the same sanitized denial. Proposed code-owned scopes `jobs:submit`, `jobs:read`, `jobs:cancel`, plus `decisions:execute` on submission and explicit existing decision-tool grant. Recheck current local authorization on every owner operation. No token, raw claims, free text, secret, request scope snapshot or user-supplied owner in persisted job metadata. Owner IDs are fictional test identifiers, not anonymization.

Execution authority: a queued job is not an indefinite grant. Require a fresh, operator-owned, immutable per-dispatch local execution permission for the exact owner/job kind, explicit short expiry and revocation by removal from the current local allowlist. Validate current grant/expiry before launching and before committing a result; missing/unavailable/expired authority denies without launching, or discards the result and terminates the job with sanitized authority-denied status. Recheck under the trusted supervisor's control; no asynchronous permission based solely on stored scopes, token or queue row. No claim of live issuer revocation, durable cross-process policy consistency or authorization of arbitrary Python. Define local grant replacement and failure tests before source changes. No operational worker or issuer setup.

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

## 4. Acceptance criteria

- [ ] Strict contracts reject malformed/oversized input, unknown kind, invalid owner or scope, unknown schema and unauthorized resources; persisted canonical bytes/digests revalidated before dispatch and result read. No raw token/claims in DB or errors.
- [ ] Two tenants, two subjects within a tenant, same subject under different issuers, and idempotency namespaces demonstrably isolated. Denied owner cannot learn whether a foreign job exists. A request cannot choose the owner or handler.
- [ ] Concurrent submit of identical key creates one job; conflicting payload loses without changing row; quota enforced transactionally. Concurrent independent connections cannot double-claim. State/generation/attempt/deadline invariants survive restart.
- [ ] Actual fixed synthetic worker completes, validates schema/digests/flags, and persisted result reads identically after reopen. No network, engine, real-data access or action authority. Existing local workflow output remains unchanged.
- [ ] Cancel before claim and during running; deterministic cancellation/completion race; deadline and timeout; worker crash/no output/malformed/oversized result; exhausted lease recovery; stale worker commit refusal; busy/corrupt DB and missing/expired/revoked execution authority; no new launch on denial and no terminal overwrite. Test actual subprocess termination/reaping on Windows and hosted Linux before accepting portability.
- [ ] Storage, input, attempt, runtime and output bounds fail closed. Tests demonstrate only local correctness; load, multi-host leases, backup/restore, monitoring, real identity and production targets remain M3-03/04/05 and B-06.
- [ ] Existing API/CLI, resource authorizer, review registry, WorldKernel optional separation and capability ledger regressions remain green; full exact-head gate and independent review/publication/integration decisions separate.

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
