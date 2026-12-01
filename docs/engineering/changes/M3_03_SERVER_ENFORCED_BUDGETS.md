# M3-03 server-enforced model and compute budgets

Status: design and local evidence reconciliation. Production budget policy is
not approved. This document does not add a provider, public route, tenant quota
or operational claim.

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
  permits only one globally running fixed synthetic job at a time. Those are
  queue/workload limits, not a tenant compute quota or model-token ledger.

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

## 2. Proposed design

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

For shared tenant budgets, reserve capacity atomically before dispatch and
settle only validated usage. Store only the minimum owner-scoped counters and
policy version needed for audit. Process-local counters cannot satisfy a
multi-worker quota. Job retry semantics must state whether a repeated pure
simulation consumes compute again (it does) and whether failed provider calls
consume a call reservation (the production policy must decide).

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

## 4. Acceptance criteria for the full task

- [ ] Server-owned policy cannot be raised by request fields or provider
  output.
- [ ] Separate model-call, input-token, output-token, simulation-run,
  transition and wall-time accounting is covered where applicable.
- [ ] Concurrent reservations cannot overspend the authorized scope.
- [ ] Missing/invalid usage, timeout, crash, retry, cancellation and stale
  completion have deterministic settlement behavior.
- [ ] Tests use synthetic providers and worlds; no paid provider or real data
  is required for automated tests.
- [ ] Receipts contain counters, policy version and correlation-safe metadata
  only; no prompts, completions, identity tokens or secrets.
- [ ] Selected numeric targets are measured against a named environment and
  separately accepted by the owner.

## 5. Impact map

| Layer | Current surface | Change state | Evidence or decision |
| --- | --- | --- | --- |
| Scenario contract | `core/contracts.py::ExecutionBudget` | Existing | Strict schema; request value is not operator authority |
| Simulation enforcement | `modules/simulation/worldkernel_mapping.py::build_worldkernel_exchange_request` | Existing | Run/transition intersection tests |
| Simulation execution | `modules/simulation/worldkernel_runner.py::run_worldkernel_scenario` | Existing | Model budgets fail closed; operator timeout applies |
| Agent orchestration | `modules/agents/orchestrator.py::run_bounded_tool_orchestration` | Existing experimental | Test-double turn/tool counters; no tokenizer usage |
| Durable work | `api/durable_jobs.py::JobStore._claim` | Existing local | One running job and fencing; no tenant usage ledger |
| Provider and tenant ledger | Not implemented | Owner decision needed | No live provider or production policy |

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

When a real provider is proposed, first add a versioned usage receipt and
adapter contract, then select server-owned policy and transactional reservation
semantics. Keep the synchronous simulation path rejecting nonzero model
budgets until it has an explicit supported provider boundary. Update this
proposal, the decision log only after approval, the evidence map and learning
walkthrough in the same change. Production acceptance remains under B-06.
