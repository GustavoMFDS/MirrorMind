# Change request — M4-01 synthetic maintenance domain selection

> Status: owner-selected domain and proposed M4-02 design only. No maintenance
> source code, API capability, real-data permission, actuation, or WorldKernel
> integration is delivered by this record.

## 1. Goal in plain language

**Current behavior:** Retail is the first reference domain. The M1 decision
workflow, public decision route, and current WorldKernel mappings are retail
specific. The shared ScenarioSpec, DecisionTraceV2, and SimulationGateway
contracts are generic envelopes, not maintenance data models.

**Desired behavior:** Complete M4-01 by recording a source-based comparison
and the owner's selection of a synthetic maintenance workflow. Define a
reviewable M4-02 scope that exercises a distinct domain without adding retail
semantics to shared core contracts.

**Why:** Maintenance decisions have different state, event and cost semantics:
equipment exposure, failure events, planned work and unplanned downtime. A
synthetic reference can test whether the existing platform separates domain
contracts from generic decision and execution interfaces without obtaining
operational data or connecting to real equipment.

**Out of scope:** This is a decision/proposal record, not M4-02 implementation.
It does not add source files under src/, alter an API or capability, ingest
real maintenance data, evaluate an operational model, recommend a real
maintenance schedule, control equipment, change WorldKernel, or claim
production readiness. Census remains option B and the stopped UCI snapshot is
not reread.

## Capability status change

- Previous and proposed status: no runtime capability status change.
- Production behavior versus interface/experiment-only: no runtime behavior
  changes. A future M4-02 workflow would be explicitly local, synthetic and
  experimental.
- Current test selectors prove only existing generic/retail behavior; see
  tests and evidence below.
- GET /v1/capabilities remains unchanged because no user-visible capability
  is added.

## 2. Acceptance criteria

### M4-01 decision record

- [x] Read the generic contracts, domain adapter, callers and relevant tests
  in the exact main-based source tree.
- [x] Compare at least two candidate domains and identify their evidence,
  modeling and integration costs.
- [x] Record the owner's selected domain: **synthetic maintenance**, selected
  in the conversation on 2026-11-30.
- [x] State the scope and gates for M4-02 without representing it as delivered.
- [ ] Independent documentation review and integration of this decision
  record remain pending.

### M4-02 remains planned

M4-02 should not start until M4-01 receives independent review and integrates.
M2-05 is integrated experimentally through PR #99 at merge
`f94296fdbc6128037fc11591c97bc5d5793369cc`; this satisfies only the local
offline-report composition dependency. It does not approve M4-01, M4-02 or
any live-provider, durable workflow or production capability.

## 3. Source walkthrough and impact map

| Layer | Current source / symbol | Confirmed behavior and relevance | M4-01 change |
| --- | --- | --- | --- |
| Shared input contracts | [core/contracts.py](../../../src/mirrormind/core/contracts.py): EvidenceRef, ForecastRef, Intervention, ExecutionBudget, ScenarioSpec | Pydantic envelope with a day-based horizon, run/seed limits and generic dictionaries for state, parameters and interventions. The model does not validate domain-specific meaning inside those dictionaries. | No code change. Use strict domain models at a future adapter boundary. |
| Shared result contract | [core/decision_trace.py](../../../src/mirrormind/core/decision_trace.py): EvidenceReference, ObservedFact, ForecastEstimate, OutcomeMetric, ConditionalOutcome, DecisionTraceV2 | Immutable typed references separate observed facts, estimates, assumptions and conditional outcomes. V2 records execution provenance; it does not authenticate the producer or authorize actions. | No code change. Map maintenance facts and results without changing the generic result contract. |
| Generic gateway | [simulation/gateway.py](../../../src/mirrormind/modules/simulation/gateway.py): SimulationGateway, SimulationSummary | A protocol accepts ScenarioSpec and returns a generic summary. It has no retail import. A generic summary alone cannot validate maintenance units or semantics. | No code change. Future domain adapter must validate before and after this boundary. |
| Current WorldKernel mapping | [simulation/worldkernel_mapping.py](../../../src/mirrormind/modules/simulation/worldkernel_mapping.py): build_worldkernel_exchange_request | The allowlisted exchange maps the supported inventory scenario and rejects unknown units or unrepresentable fields. It is not a maintenance adapter. | Do not route maintenance through it or relax its allowlist. |
| Retail policy reference | [retail/policy_simulation.py](../../../src/mirrormind/domains/retail/policy_simulation.py): RetailPolicyAssumptions, RetailPolicyComparisonRequest, advance_retail_policy_day, compare_synthetic_retail_policies | Provides a useful pattern: frozen strict Pydantic inputs, explicit units, bounded work, deterministic seeds, paired comparisons, integer metrics and clear non-forecast limits. Its state transition is inventory-specific. | No reuse of retail state or policies. |
| Retail workflow and route | [retail/synthetic_decision_workflow.py](../../../src/mirrormind/domains/retail/synthetic_decision_workflow.py); [api/routes/decisions.py](../../../src/mirrormind/api/routes/decisions.py) | Composes retail evidence, forecasts, policy outputs and DecisionTrace. The route is explicitly retail-specific. | No new public route or extension of the retail request. |
| Offline M2-05 report | [examples/m2_portfolio_demo.py](../../../examples/m2_portfolio_demo.py); [PORTFOLIO_DEMO.md](../PORTFOLIO_DEMO.md) | Reuses the existing retail workflow and optional scripted M2-03 path. It is a rendering and bounded-composition example, not a domain-neutral maintenance workflow. | Reuse only as a local-report usability pattern; do not treat it as maintenance semantics or a live agent. |
| Current regressions | [test_contracts.py](../../../tests/unit/test_contracts.py), [test_decision_trace.py](../../../tests/unit/test_decision_trace.py), [test_worldkernel_mapping.py](../../../tests/unit/test_worldkernel_mapping.py), [test_portfolio_demo.py](../../../tests/integration/test_portfolio_demo.py) | Existing tests cover generic validation, trace consistency, inventory mapping rejection, optional-engine imports and the retail report. They do not demonstrate a second domain. | No current tests changed or claimed as M4 evidence. |

The confirmed dependency boundary is narrower than “all modules are domain
neutral”: core/ and modules/simulation/gateway.py contain generic contracts,
while retail-specific adapters and tools also exist under modules/. M4-02
should add its maintenance behavior under domains/maintenance/ and must not
add a new maintenance import to core/ or the generic gateway. Removing every
existing retail-specific module is a separate refactor and is not required by
this proposal.

## 4. Candidate comparison

| Candidate | Generalization test | Data and modeling risk | Decision workflow | Outcome |
| --- | --- | --- | --- | --- |
| Synthetic maintenance | Distinct asset state, operating exposure, failure events, preventive actions and downtime units; tests event-time and availability-time handling. | Can use generated records only. Synthetic hazard assumptions remain artificial and cannot establish real reliability. | Compare corrective-only, age-scheduled and risk-threshold policies using paired synthetic failure streams; report planned and unplanned downtime and declared cost units. | **Selected by the owner on 2026-11-30.** |
| Synthetic energy dispatch | Tests power, load, storage and dispatch constraints. | Requires additional physical, market and grid assumptions; external data rights and unit consistency add a separate review. | Compare dispatch actions and unmet load/cost. | Deferred; not the selected next reference domain. |
| Defer M4 | Adds no new domain assumptions while the review queue is active. | Lowest immediate risk. | Leaves M4 generalization untested. | Not selected for M4-01; current PR review dependencies remain tracked separately. |

## 5. Proposed M4-02 reference workflow

The proposed v1 is a local command-line study over entirely generated
fictional assets. It must never read network data, local operational files or
equipment-control interfaces.

Data flow: seeded synthetic cohort generator → strict maintenance contracts
→ as-of eligibility by observed_at and available_at → rolling seven-day
failure-risk evaluation → three bounded maintenance policies using shared
seeded failure innovations → DecisionTraceV2 conditional outcomes →
deterministic local report → human review only, with no actuation.

### Proposed data and forecasting method

- Generate synthetic asset-age/exposure observations and failure/maintenance
  events from a versioned discrete daily hazard process. Every record carries
  separate observed_at and available_at times, plus declared units.
- At each origin, count F observed failures over E at-risk asset-days using
  only the available prefix. The pooled baseline is h_global = (F + 1) /
  (E + 2), with a Beta(1,1) prior.
- For each predeclared age band b, use empirical-Bayes shrinkage
  h_b = (f_b + 30 * h_global) / (e_b + 30), where f_b and e_b are failures
  and exposure days in that band and 30 is a fixed prior exposure strength.
  Freeze bands and prior strength before opening test labels.
- For an asset that crosses bands, the proposed seven-day point risk is
  1 - product(1 - h_b(age + d)) for d = 1..7. Here each daily h is the
  conditional probability of the first failure on that day given survival
  through prior days and continued exposure; the product is the corresponding
  no-failure survival probability. This is a discrete-hazard plug-in estimate,
  not a posterior predictive interval. Competing events and repair during the
  seven-day forecast window require explicit modeling rather than being folded
  into this formula. Report it as uncalibrated unless a separate
  disjoint validation demonstrates uncertainty coverage; abstain when a
  predeclared minimum exposure requirement is not met.
- Use non-overlapping per-asset evaluation origins at least seven days apart,
  a chronological train/calibration/test split, Brier score, log loss,
  reliability counts, denominators and coverage/abstention reporting. Do not
  tune the age bands, prior strength, threshold or split after inspecting
  test outcomes.
- Test fixed and misspecified synthetic generators with frozen seeds. A good
  synthetic score is not evidence of real equipment accuracy, causal effects
  or model promotion. The exact generator and protocol digest must be frozen
  before M4-02 implementation. The model card must state that uncertainty is
  uncalibrated until independently validated.

### Proposed policy simulation

- Compare at least three explicit alternatives: corrective-only,
  age-scheduled preventive maintenance, and forecast-risk-triggered
  maintenance using a predeclared threshold.
- Use independent state copies and the same per-asset/per-day seeded uniform
  innovations across alternatives. Each policy's state-dependent hazard may
  differ after a maintenance action; common innovations improve pairing but
  do not imply a causal estimate.
- Model only declared state transitions: normal operation, planned service,
  failure, corrective repair and return to service. Use bounded daily steps
  and record downtime in hours as an outcome metric; do not imply hourly
  simulation when the scenario contract only represents days.
- Report failures, planned/unplanned downtime hours, service availability,
  maintenance count and arbitrary synthetic cost units. The report must state
  every cost, duration, hazard and reset assumption; never label a policy
  “optimal” or transfer its result to real equipment.

### Proposed contract and adapter seam

- Add strict, frozen, extra-forbid versioned models under
  src/mirrormind/domains/maintenance/ for synthetic observations, asset
  state, forecast output, policy alternatives, scenario bounds and report.
  Reject non-finite/out-of-range values, unknown units, duplicate identifiers,
  naive timestamps, unknown policy kinds and future/unavailable records.
- Keep the domain adapter outside core/. If it uses ScenarioSpec, translate
  only the fields that can be represented losslessly, revalidate nested
  dictionaries into the maintenance models on entry, and reject unknown or
  dropped data. A typed maintenance report remains the source of domain
  metric meaning.
- The local reference simulator is the only M4-02 engine. Do not send
  maintenance.synthetic to the current retail-only WorldKernel mapping.
  Optional WorldKernel compatibility is a separate M4-03 review after M4-02;
  it must follow the versioned gateway gate and never edit the WorldKernel
  repository from MirrorMind.
- Compose forecast and simulated outcomes into DecisionTraceV2 with separate
  evidence, forecast, assumption, engine and result references. Keep human
  review pending, action_authorized=false and writes_performed=false. A trace
  is provenance metadata, not a signed result or operating instruction.

## 6. Proposed M4-02 acceptance criteria

- [ ] This proposal receives independent documentation review and integration
  before source implementation. M2-05's local report dependency is integrated
  experimentally through PR #99; this does not approve M4-01 or M4-02.
- [ ] Synthetic dataset and forecast model cards freeze generator version,
  rights (generated only), temporal cutoffs, split, baseline, metrics,
  uncertainty limits, retention and non-promotion claims.
- [ ] Strict domain contracts reject malformed, extra, non-finite,
  unavailable, out-of-order and unrepresentable inputs without altering
  core/ schemas.
- [ ] Rolling-origin tests prove that future observations and labels cannot
  influence an earlier forecast; test origins have no overlapping
  seven-day target windows per asset.
- [ ] Paired policy tests prove seed replay, isolated mutable state, shared
  exogenous innovations and exact metric accounting at failure, service and
  horizon boundaries.
- [ ] End-to-end CLI produces byte-reproducible report and trace digests,
  explicit assumptions, conditional outcomes, abstention on insufficient
  history and no action/write authority.
- [ ] Layering regressions prove core/ and the generic gateway remain
  importable without a maintenance or retail implementation. Retail tests
  continue unchanged.
- [ ] Atlas, symbol catalog, semantic coverage, system map, evidence map,
  capability ledger and API parity are updated only if their relevant source
  surfaces change. No API capability is promoted from a local CLI.
- [ ] Full local quality gate runs on the exact candidate SHA; independent
  review and the separate M4-03/owner release gates remain distinct.

Proposed future top-level test names (not present today) include
test_maintenance_as_of_excludes_unavailable_events,
test_maintenance_rolling_origins_use_only_disjoint_future_windows,
test_maintenance_hazard_risk_matches_survival_product,
test_maintenance_policies_share_innovations_without_sharing_state,
test_maintenance_trace_identifies_selected_simulator,
test_maintenance_adapter_rejects_unrepresentable_fields, and
test_maintenance_cli_replays_report_and_abstains_on_short_history.
These names are suggestions, not evidence that such tests exist.

## 7. Constraints, safety and failure behavior

- Synthetic inputs are generated in memory; no real assets, locations,
  operating schedules, employee data, telemetry or customer payloads are
  accepted. No source acquisition or external transfer is part of M4-02.
- All records must have explicit units, timezone-aware timestamps, bounded
  identifiers and finite numeric values. Missing or late evidence yields
  abstention; it is never imputed as “no failure.”
- Unknown fields, actions, time bases, engine versions, metrics and cost
  units fail closed. Do not coerce an unrepresentable maintenance scenario
  into the retail mapping.
- A deterministic seed and digest make a local replay inspectable, not
  authenticated. The local test double is not a hostile-code sandbox.
- Maintenance outputs are conditional synthetic scenarios, not safety
  advice, reliability guarantees, causal effects, work orders or control
  commands. No actuation, write route or automation is permitted.

## 8. Tests and evidence

Current baseline references:

- [test_contracts.py](../../../tests/unit/test_contracts.py):
  test_valid_scenario, test_exceeding_budget_rejected and
  test_forecast_coverage_rejected demonstrate generic scenario validation
  and its present bounds.
- [test_decision_trace.py](../../../tests/unit/test_decision_trace.py):
  test_valid_trace_keeps_decision_evidence_categories_separate,
  test_unknown_local_references_are_rejected and
  test_future_or_naive_evidence_times_are_rejected demonstrate current
  trace separation and temporal checks.
- [test_worldkernel_mapping.py](../../../tests/unit/test_worldkernel_mapping.py):
  test_supported_inventory_scenario_maps_to_exact_v1_request,
  test_unrepresentable_scenario_fields_are_rejected and
  test_unknown_units_are_rejected demonstrate that the current engine
  mapping is allowlisted and rejects unsupported values.
- [test_portfolio_demo.py](../../../tests/integration/test_portfolio_demo.py):
  test_agent_preview_composes_matching_bounded_workflow_and_digest and
  test_abstention_payload_and_renderer_guard_handle_missing_success_fields
  demonstrate the existing offline retail report and its abstention boundary.

These tests do not demonstrate a maintenance domain, maintenance forecast,
policy quality or equipment safety. M4-01 adds no runtime behavior and no
maintenance tests. Any checks run on this proposal validate documentation
structure only unless their outputs explicitly report otherwise.

## 9. Debugging and learning plan

When implementing M4-02, trace ScenarioSpec through
[api/routes/scenarios.py](../../../src/mirrormind/api/routes/scenarios.py),
[worldkernel_mapping.py](../../../src/mirrormind/modules/simulation/worldkernel_mapping.py)
and [worldkernel_runner.py](../../../src/mirrormind/modules/simulation/worldkernel_runner.py)
before designing an adapter. Use
test_unrepresentable_scenario_fields_are_rejected as the compatibility
pattern. Inspect DecisionTraceV2 validation and the M1F-02 workflow before
mapping maintenance evidence, forecasts and outcomes. The future maintenance
tests listed above should isolate cutoff, risk arithmetic, paired state
transitions, result provenance and CLI replay rather than asserting only a
successful report.

The corresponding learner exercise is added to
[LEARNING.md](../LEARNING.md). The current system map and semantic coverage
identify the candidate as planned, not implemented.

## 10. Current evidence and next action

- Owner decision: synthetic maintenance selected on 2026-11-30.
- Integration: PR #127 merged normally into main at `eede530ce3bdf798bbd67047b8c436ed461d8dca`; parents are main #122 `8d6ef6c3e5b038a40e117f977e7bfcedd4fb670a` and PR candidate `5eb59e9ea36d97706ad5494c49a32d05fd8928c4`. The merge tree `f2e675cf56c5543c3043131e53b0fe30b7cb6a3a` matches the tested candidate.
- Exact-head local evidence: 1,810 tests, zero skips, ten schema-2 checks, integrity preserved; receipt SHA-256 `3e5687cb73fea8ae822dd817dbd3f9e290d6046280dd6911641396707e9287c3` ([PR record](https://github.com/GustavoMFDS/MirrorMind/pull/127#issuecomment-7296958891)). The receipt itself records installation provenance as unverified.
- Exact-head hosted evidence: six workflows, 12 successful checks, two conditional skips, zero failures; Python CI reported 1,807 passed, three optional WorldKernel skips and 88.88% coverage ([final PR record](https://github.com/GustavoMFDS/MirrorMind/pull/127#issuecomment-7297468871)).
- Review state: GitHub review and inline-thread queries returned no independent review entries. Integration does not establish independent technical or scientific approval.
- M4-01 status: integrated documentation proposal only. No maintenance code, behavioral test, model card, dataset card, runtime capability, engine edit or real-data permission was added.
- M4-02 status: planned; no maintenance code, test, model card or dataset card exists. Keep implementation gated on independent review of M4-01 and the acceptance criteria above.
- The synthetic proposal does not establish equipment reliability, empirical calibration, causal effects, policy optimality, production deployment or action authority. No data was acquired and no paid service or branch-protection change was used.
- Next action: obtain independent review of the integrated proposal. Only after that review and any required changes may M4-02 implementation begin.

## 11. Reconciliation with integrated OIDC

Main `eede530ce3bdf798bbd67047b8c436ed461d8dca` includes PR #122 at `8d6ef6c3e5b038a40e117f977e7bfcedd4fb670a` and PR #127. The experimental OIDC boundary still covers only two sensitive POST routes. It does not add a maintenance route, resource ACL, new identity provider or deployment acceptance. The M4-01 proposal preserves decisions MM-026 and MM-027; M4-02 remains unimplemented and review-gated.

## 12. Subsequent acceptance and local implementation checkpoint

The historical proposal above is preserved. PR #127 integrated it under a scoped merge exception; the owner subsequently accepted frozen M4-02 v4 under a separate explicit proposal-review exception, recorded in [acceptance](m4_02_protocol/ACCEPTANCE.json). The [M4-02 candidate guide](../M4_SYNTHETIC_MAINTENANCE.md) records implemented local behavior and tests; independent implementation review, integration, M4-03 and owner release are still distinct. Do not interpret earlier historical pending statements as current source-start prohibition or claim independent review occurred.
