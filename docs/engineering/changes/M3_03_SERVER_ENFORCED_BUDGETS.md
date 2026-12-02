# M3-03 server-enforced model and compute budgets

Status: local synthetic transactional ledger implemented experimentally on the unpublished M3 continuation. Production quota policy is not approved. This document adds no commercial provider, public route, production tenant quota or operational claim.

## 1. Goal and current behavior

M3-03 must bound model usage and simulation compute as separate resources. The
accepted [MM-005 decision](../../DECISIONS.md) requires separate,
enforceable budgets; it does not define numeric production quotas, accounting
periods, reservation semantics or tenant aggregation rules.

Current controls are useful but have different meanings:

- [`ExecutionBudget`](../../../src/mirrormind/core/contracts.py) carries
  `max_simulation_runs`, `max_model_calls`, `max_output_tokens` and
  `timeout_seconds`. Scenario validation rejects runs above the request's
  declared run budget. A request budget alone is not a server-owned quota.
- [`run_worldkernel_scenario`](../../../src/mirrormind/modules/simulation/worldkernel_runner.py)
  rejects nonzero model/token budgets because the local simulation runner has
  no model provider. It intersects scenario timeout with an operator-owned
  runtime timeout. The mapper intersects requested runs with
  [`WorldKernelOperatorLimits`](../../../src/mirrormind/modules/simulation/worldkernel_mapping.py)
  and also checks total transitions.
- [`AgentRunRequest`](../../../src/mirrormind/modules/agents/contracts.py)
  caps a single experimental test-double run at three provider turns, two tool
  calls and 65,536 context bytes. The orchestrator counts turns and tool calls.
  It does not receive tokenizer usage, provider billing data or a durable
  account identity; these turn counts must not be described as billed model
  calls.
- [`JobStore`](../../../src/mirrormind/api/durable_jobs.py) caps admission and
  permits only one globally running fixed synthetic job at a time. With an
  explicitly supplied [`LocalBudgetPolicy`](../../../src/mirrormind/api/local_budgets.py),
  it also reserves and settles a local synthetic counter vector transactionally.
  The optional ledger is not a provider billing ledger or production quota.

The existing tests demonstrate local fail-closed boundaries, including
`test_provider_turn_budget_stops_before_an_extra_tool_call`,
`test_tool_call_budget_records_the_refused_attempt_and_never_executes_it`,
`test_local_runner_rejects_nonzero_model_budgets_before_execution`,
`test_scenario_timeout_cannot_exceed_effective_operator_deadline` and
`test_atomic_claim_and_recovery_generation`. They do not establish aggregate
model-token accounting, paid-provider usage, multi-process tenant quotas or
production limits.

The regression `test_local_runner_rejects_nonzero_model_budgets_before_execution`
is parameterized over both `max_model_calls` and `max_output_tokens`; both must
fail before `subprocess.Popen`. This proves the fixed simulator cannot silently
consume unsupported model budgets, not that a provider token ledger exists.
Evidence map entry: `MM-BUDGET-001`.

## 2. Proposed production design

The local schema-v4 implementation is described in section 9 below. This section records requirements for a future reviewed provider/production boundary; its arrows do not claim a provider is integrated.

Keep two independent ledgers:

1. **Model usage:** count provider invocations and provider-reported input and
   output tokens separately. A trusted adapter supplies a per-call remaining
   allowance; the server validates returned usage before persisting a minimized
   receipt. Provider prompts, completions, credentials and raw claims are not
   part of the ledger. Unknown usage or malformed receipts fail closed.
2. **Compute usage:** count simulation runs and transitions and enforce a
   monotonic execution deadline. The server-owned operator policy is an upper
   bound; a request may ask for less but may not raise it. Compute units are
   not converted to model tokens or monetary cost.

The local experiment now reserves capacity atomically before dispatch and settles only validated synthetic usage. A store-bound policy has separate lifetime caps for exact owner `(issuer, subject, tenant)` and tenant `(issuer, tenant)` scopes. It has no calendar period or reset. Every retry consumes a new reservation; uncertain running attempts are conservatively charged at their reserved amount, while queued work canceled before a claim releases its zero-start reservation. The experimental rule for fake provider calls is explicit: allowance is reserved before invocation, and absent or excessive usage fails closed. These semantics support deterministic offline verification; production retry, billing and refund rules still require owner/provider decisions.

### Sequence

```mermaid
sequenceDiagram
    participant C as Trusted composition
    participant L as Budget ledger
    participant A as Provider or simulator adapter
    C->>L: reserve under server-owned policy
    L-->>C: bounded remaining allowance
    C->>A: execute with remaining model/compute budget
    A-->>C: result plus minimized usage receipt
    C->>L: settle validated actual usage
    L-->>C: accept or fail closed on overspend
```

The test-double agent provider cannot supply production token evidence. The
WorldKernel worker currently rejects model budgets rather than silently
ignoring them. Preserve both boundaries until a reviewed provider contract and
an owner-selected budget policy exist.

## 3. Decisions required before a production implementation

The owner must select or approve:

- quota scope: per tenant, per principal, per project, or a hierarchy;
- period and reset behavior, including clock source and daylight/timezone
  semantics;
- provider usage source and treatment of missing, estimated or corrected
  token reports;
- reservation/refund rules for provider errors, retries, cancellation and
  process crashes;
- concurrency consistency requirement and the authorized durable store;
- numeric limits and alert/denial thresholds for each target environment;
- whether requests can choose a stricter sub-budget and who can change server
  policy versions.

No values are proposed as defaults here. Existing local hard caps remain in
force and are not relabeled as production quotas.

## 4. Local experiment acceptance and production gates

The checks below describe only the opt-in local ledger. Production quotas, external providers, accounting periods and operational acceptance remain separate under B-05/B-06.

### Local synthetic experiment

- [x] Trusted local composition supplies an immutable policy; job requests and fake usage cannot raise its limits.
- [x] Separate simulation-run, transition, wall-time, model-call and token counters are validated and settled where applicable.
- [x] BEGIN IMMEDIATE reservation and settlement transactions prevent concurrent owner or tenant overspend.
- [x] Retry, expired lease, stale completion, cancellation, timeout and worker failure produce deterministic release, settlement or conservative forfeiture semantics.
- [x] Automated tests use fictional counters and a fake counter provider only; no commercial provider or real data is needed.
- [x] Local ledger rows contain counters, policy version and job/generation linkage only; no prompts, completions, raw claims or provider credentials are stored.

### Production acceptance (open)

- [ ] Owner-selected numeric quotas and accounting periods for each intended environment.
- [ ] Reviewed provider contract that enforces a passed allowance and authenticates usage receipts.
- [ ] Accepted reservation, retry, refund and crash semantics for real provider billing.
- [ ] Named deployment and concurrency model with durable server-owned policy and verified tenant aggregation.
- [ ] Measured and accepted operational targets; none are inferred from the local synthetic sample.

## 5. Impact map

| Layer | Current surface | Change state | Evidence or decision |
| --- | --- | --- | --- |
| Scenario contract | `core/contracts.py::ExecutionBudget` | Existing | Strict schema; request value is not operator authority |
| Simulation enforcement | `modules/simulation/worldkernel_mapping.py::build_worldkernel_exchange_request` | Existing | Run/transition intersection tests |
| Simulation execution | `modules/simulation/worldkernel_runner.py::run_worldkernel_scenario` | Existing | Model budgets fail closed; operator timeout applies |
| Agent orchestration | `modules/agents/orchestrator.py::run_bounded_tool_orchestration` | Existing experimental | Test-double turn/tool counters; no tokenizer usage |
| Durable work | `api/durable_jobs.py::JobStore._claim` | Local synthetic ledger | One running job and generation-fenced owner/tenant reservations; no provider usage ledger |
| Local owner/tenant ledger | `api/local_budgets.py` + `JobStore` | Implemented experimentally | Synthetic counters, one local SQLite transaction, explicit lifetime caps; no provider or production policy |

## 6. Security, failures and limits

Token counts reported by a provider are untrusted until checked against the
adapter's reservation. A post-hoc check alone cannot prevent provider-side
spend if the adapter failed to pass the remaining allowance. A local in-memory
counter is not safe against process restart or multiple workers. The current
fixed synthetic jobs contain no model call and must remain separate from a
future paid-provider path. Logs and evidence should contain only bounded
counters and sanitized outcome codes.

## 7. Reproduction and learning

Run the focused current tests from the repository root:

```powershell
uv run --no-sync --extra dev python -m pytest -q `
  tests/unit/test_bounded_tool_orchestration.py `
  tests/unit/test_worldkernel_runner.py `
  tests/unit/test_durable_jobs.py
```

To investigate the gap, follow `AgentRunRequest` into
`run_bounded_tool_orchestration`, then follow `ScenarioSpec.budget` through
`build_worldkernel_exchange_request` and `run_worldkernel_scenario`. Identify
which values originate in the request, which arrive from trusted composition,
and which are actual usage measurements. Explain why a byte limit is not a
token count and why a test-double turn is not billed-provider evidence.

## 8. Maintenance and evolution

When a real provider is proposed, first add a versioned verified usage receipt and adapter contract, then select server-owned production policy and transactional reservation/refund semantics. The local fake allowance path is not a drop-in provider integration. Keep the synchronous simulation path rejecting nonzero model
budgets until it has an explicit supported provider boundary. Update this
proposal, the decision log only after approval, the evidence map and learning
walkthrough in the same change. Production acceptance remains under B-06.


## 9. Implemented local synthetic ledger (schema v4)

### Component responsibilities and stored contract

`LocalBudgetUsage` is a strict immutable vector of six nonnegative bounded integers: `simulation_runs`, `transitions`, `model_calls`, `input_tokens`, `output_tokens`, and `wall_ms`. It rejects booleans, floats, unknown fields, negative values and values above signed SQLite integer range. These fields are counters, not dollars, provider invoices or claims about observed real tokens.

`LocalBudgetPolicy` is an explicit immutable object with a version plus distinct owner and tenant limit vectors. There are deliberately no defaults. `JobStore` persists its canonical JSON in the singleton `budget_policy` table and refuses a reopened or restored store unless the caller supplies the exact matching policy. The `budget_reservations` table stores only job ID, generation, policy version, status and reserved/used counters. Owner identity is not copied into the ledger; the validator derives scope by joining the bounded reservation to the authoritative job row. SQLite STRICT tables, checks and the primary key `(job_id, generation)` constrain the ledger shape.

### Transaction and execution flow

```mermaid
sequenceDiagram
    participant C as Trusted local composition
    participant J as JobStore / BEGIN IMMEDIATE
    participant L as LocalBudgetPolicy + ledger
    participant W as Fixed synthetic worker
    C->>J: submit(owner, idempotency key, bounded JobInput)
    J->>L: reserve deterministic simulation/transition/time vector
    J-->>C: commit job row and reservation atomically
    C->>J: supervisor claims queued job
    J->>L: bind generation 0 to generation 1 (or reserve retry)
    J-->>C: fenced claim
    opt Synthetic provider experiment only
      C->>J: reserve_model_allowance(claim, counters)
      J->>L: capacity check under owner and tenant scopes
      J-->>C: commit allowance before fake invocation
    end
    W-->>J: fixed validated workflow result
    J->>L: settle actual counters under the same live generation
    J-->>C: commit result and settled ledger atomically
```

The initial compute reservation is calculated from the fixed workflow contract: `replications × number_of_policy_ids × demand_scenario_count` simulation runs, that run count multiplied by `HORIZON_DAYS` transitions, zero model calls/tokens, and the existing `EXECUTION_MS` cap. These counts are tied to the local synthetic policy comparison; they do not describe physical-world compute or billed tokens. `reserve_model_allowance()` can extend only model-call/input-token/output-token fields on a live claim, after rechecking current local dispatch authority and fence. The production worker currently does not invoke a provider; the only provider-shaped exercise is the test-local `FakeCounterProvider`.

`ensure_budget_capacity()` runs inside the job store's `BEGIN IMMEDIATE` transaction. It sums charges for the exact owner and for the issuer+tenant tuple, adds the proposed vector and rejects if either supplied policy cap would be crossed. SQLite serializes concurrent writers, so two concurrent submissions cannot both spend the same remaining lifetime capacity. Retries receive new generation rows and must pass capacity again. Generation/status history is checked by `validate_budget_storage()` whenever the store opens a transaction, for health, and for backup/restore.

### Accounting, recovery, and fencing semantics

- `reserved`: capacity is held; only a generation-0 queued job or the exact current running generation may have a live reservation.
- `settled`: successful fenced completion records actual counters; each field must be at or below its reservation.
- `forfeited`: running work whose usage is uncertain at failure, cancellation, timeout or lease expiry is charged at the reserved vector. Recovery cannot refund an unknown provider/work amount.
- `released`: a queued job canceled/expired before it ever ran records zero usage and frees its initial reservation.

A retry never reuses or edits the prior generation's charge. Stale claims cannot reserve allowance or settle after recovery because `_matching_claim()` checks generation, attempt, timestamps and digest. An unaffordable retry transitions to a fixed `budget_exhausted` failure; missing/excess/malformed usage yields `invalid_usage`. Settlement, result persistence and state transition share one SQLite transaction, preventing a successful result with an unsettled ledger. `validate_budget_storage()` rejects missing/duplicate generation history, dangling reservations, wrong policy version, live-reservation mismatch, illegal state/status combinations, counter overflow and aggregate owner/tenant cap violation.

### Reproduction, contracts, and limits

Run the focused tests:

```powershell
uv run --no-sync --extra dev python -m pytest -q `
  tests/unit/test_durable_jobs.py -k 'budget or owner_quota or corrupt_budget'
```

The regression functions include `test_budget_owner_tenant_and_issuer_scopes_are_independent`, `test_concurrent_budget_reservations_cannot_overspend_owner_scope`, `test_budget_recovery_forfeits_usage_and_fences_fake_provider_settlement`, `test_budget_settlement_fails_closed_on_missing_or_excess_fake_usage`, `test_budget_policy_is_bound_to_store_and_restore_destination`, `test_health_backup_and_restore_reject_corrupt_budget_totals` and `test_budget_retry_forfeits_previous_fence_and_denies_unaffordable_retry`. Their fixtures create independent local databases, concurrent reservations and fake counter invocations; they do not contact any provider. The lifecycle regressions test_budget_cancel_releases_never_started_reservation and test_budget_terminal_transition_forfeits_running_reservation additionally prove release before first execution and full forfeiture for uncertain running cancellation, worker failure, and timeout.

No multi-host writer, cross-store aggregation, periodic reset, policy administration, paid provider, tokenizer, provider invoice reconciliation, commercial contract, production resource cap or billing evidence is implemented. Local policy is lifetime scoped to one SQLite store; operator must keep that file and its policy immutable. The feature is not exposed in `/v1/capabilities`, routes or the public API. Production acceptance still needs scope, period, limits, telemetry source, reservation/refund rules and deployment controls under B-05/B-06.

### Evidence map selectors

- `MM-BUDGET-002` — `tests/unit/test_durable_jobs.py::test_budget_owner_tenant_and_issuer_scopes_are_independent`.
- `MM-BUDGET-003` — `tests/unit/test_durable_jobs.py::test_concurrent_budget_reservations_cannot_overspend_owner_scope`.
- `MM-BUDGET-004` — `tests/unit/test_durable_jobs.py::test_budget_recovery_forfeits_usage_and_fences_fake_provider_settlement`.
- `MM-BUDGET-005` — `tests/unit/test_durable_jobs.py::test_budget_settlement_fails_closed_on_missing_or_excess_fake_usage`.
- `MM-BUDGET-006` — `tests/unit/test_durable_jobs.py::test_health_backup_and_restore_reject_corrupt_budget_totals`.
