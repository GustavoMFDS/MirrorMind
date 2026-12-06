# Semantic learning and implementation status — source-reviewed map

This matrix separates **implemented methods** from **interface-only**
and **planned** work. It is a qualitative learning map, not a percentage
of source, assertion, or business correctness coverage. The generated
[source catalog](generated/SYMBOLS.md) and the
[linked repository atlas](REPOSITORY_ATLAS.md) index the current Python
sources without relying on a manually maintained file-count assertion.

## Labels

- **G — guided:** source-reviewed method/route explanation, example and
  test references exist. This does **not** mean every symbol or path was tested.
- **R — reference / interface only:** a contract or module boundary is
  described, but does not implement the named future capability.
- **I — index only:** small export/namespace files, or future learning
  work, for which the AST index remains the main navigation tool.

| Source module | Level | Current behavior and learning guide |
| --- | :---: | --- |
| [`src/mirrormind/__init__.py`](../../src/mirrormind/__init__.py) | I | Package marker; no automatic execution |
| [`src/mirrormind/api/__init__.py`](../../src/mirrormind/api/__init__.py) | I | Stable `app` export |
| [`src/mirrormind/api/app.py`](../../src/mirrormind/api/app.py) | G | Explicit app composition and fail-closed OIDC setup; [API walkthrough](API_WALKTHROUGH.md), [OIDC walkthrough](OIDC_API_AUTHENTICATION.md) |
| [`src/mirrormind/api/auth.py`](../../src/mirrormind/api/auth.py) | G | Configured RFC 9068-style access-token verification and route-level tenant/scope policy; generated-key tests only; [OIDC walkthrough](OIDC_API_AUTHENTICATION.md) |
| [`src/mirrormind/api/routes/__init__.py`](../../src/mirrormind/api/routes/__init__.py) | I | Package boundary |
| [`src/mirrormind/api/routes/system.py`](../../src/mirrormind/api/routes/system.py) | G | Health and truthful capabilities; [API walkthrough](API_WALKTHROUGH.md) |
| [`src/mirrormind/api/routes/scenarios.py`](../../src/mirrormind/api/routes/scenarios.py) | G | OIDC tenant/scope boundary plus data validation only; [API walkthrough](API_WALKTHROUGH.md) |
| [`src/mirrormind/api/routes/decisions.py`](../../src/mirrormind/api/routes/decisions.py) | G | OIDC tenant/scope boundary plus strict experimental generated retail workflow; no real ingestion, engine or write path; [API walkthrough](API_WALKTHROUGH.md) |
| [`src/mirrormind/core/__init__.py`](../../src/mirrormind/core/__init__.py) | I | Core package marker |
| [`src/mirrormind/core/contracts.py`](../../src/mirrormind/core/contracts.py) | G | Versioned Pydantic fields and two cross-field rules; [contracts walkthrough](CONTRACT_WALKTHROUGH.md) |
| [`src/mirrormind/core/decision_trace.py`](../../src/mirrormind/core/decision_trace.py) | G | Immutable v1 decision-result contract with local reference, time and review-digest validation; used by one synthetic producer; [walkthrough](DECISION_TRACE_RESULT.md) |
| [`src/mirrormind/domains/__init__.py`](../../src/mirrormind/domains/__init__.py) | I | Domain package only; no automatic sector adapter |
| [`src/mirrormind/domains/retail/__init__.py`](../../src/mirrormind/domains/retail/__init__.py) | I | Retail namespace without source acquisition |
| [`src/mirrormind/domains/retail/calendar_coverage.py`](../../src/mirrormind/domains/retail/calendar_coverage.py) | G | Strict caller-declared date schedule compared with positive-line observations; [guide](DECLARED_CALENDAR_COVERAGE.md), no verified operating calendar |
| [`src/mirrormind/domains/retail/declared_releases.py`](../../src/mirrormind/domains/retail/declared_releases.py) | G | Hypothetical source-unverified per-product release declarations at retrospective cutoff; [guide](DECLARED_RETAIL_RELEASES.md) |
| [`src/mirrormind/domains/retail/release_backtest.py`](../../src/mirrormind/domains/retail/release_backtest.py) | G | Fictional positive-line baseline comparison with per-origin abstention and caller-declared releases; [method](RETAIL_RELEASE_BACKTEST.md) |
| [`src/mirrormind/domains/retail/evaluation_flow.py`](../../src/mirrormind/domains/retail/evaluation_flow.py) | G | Compose a prepared retail evidence flow with fixed matched-origin baselines; [M1 evaluation guide](M1_RETAIL_SYNTHETIC_EVALUATION.md), experimental and source-unverified |
| [`src/mirrormind/domains/retail/policy_simulation.py`](../../src/mirrormind/domains/retail/policy_simulation.py) | G | Own strict synthetic request/assumption contracts, shared day transition and paired seeded comparison for three policies; [M1 guide](M1_RETAIL_POLICY_SIMULATION.md), no forecast, ranking or engine import |
| [`src/mirrormind/domains/retail/coverage_gate.py`](../../src/mirrormind/domains/retail/coverage_gate.py) | G | Gate conditional fictional model ranking on exact scored-origin coverage; no calibrated uncertainty; [guide](RETAIL_COVERAGE_GATE.md) |
| [`src/mirrormind/domains/retail/residual_envelope.py`](../../src/mirrormind/domains/retail/residual_envelope.py) | G | Retrospective maximum-absolute-residual heuristic with a fixed pre-holdout calibration target interval, disjoint holdout labels, origin-specific release checks and an independent quadratic oracle; no calibration guarantee; [guide](RETAIL_RESIDUAL_ENVELOPE.md) |
| [`src/mirrormind/domains/retail/eligibility_drift.py`](../../src/mirrormind/domains/retail/eligibility_drift.py) | G | Adjacent-window eligible-origin and abstention counts at distinct cutoffs; source-unverified; [guide](RETAIL_ELIGIBILITY_DRIFT.md) |
| [`src/mirrormind/domains/retail/eligible_values.py`](../../src/mirrormind/domains/retail/eligible_values.py) | G | Gated mean/median comparison on observed eligible fictional retail proxies, no actual distribution shift claim; [guide](RETAIL_ELIGIBLE_VALUES.md) |
| [`src/mirrormind/domains/retail/selection_sensitivity.py`](../../src/mirrormind/domains/retail/selection_sensitivity.py) | G | Bounded fictional excluded-date counterfactual scenarios with explicit unverifiable ceiling; [guide](RETAIL_SELECTION_SENSITIVITY.md) |
| [`src/mirrormind/domains/retail/sensitivity_sweep.py`](../../src/mirrormind/domains/retail/sensitivity_sweep.py) | G | Coverage-gated bounded sweep that reuses two independently cutoff-audited summaries for all ceilings; no genuine demand shift claim; [guide](RETAIL_SENSITIVITY_SWEEP.md) |
| [`src/mirrormind/domains/retail/coverage.py`](../../src/mirrormind/domains/retail/coverage.py) | G | Internal positive-line product-day calendar gaps, aggregate-only and no imputation; [reviewed guide](RETAIL_COVERAGE.md) |
| [`src/mirrormind/domains/retail/uci_transactions.py`](../../src/mirrormind/domains/retail/uci_transactions.py) | G | Bounded transaction-to-day positive-unit projection on fictional mappings; [source walkthrough](UCI_RETAIL_PROJECTION.md) |
| [`src/mirrormind/domains/retail/uci_workbook.py`](../../src/mirrormind/domains/retail/uci_workbook.py) | G | Optional bounded local UCI-shaped XLSX reader; [source guide](UCI_WORKBOOK_READER.md), **not authorized real-file ingestion** |
| [`src/mirrormind/domains/retail/uci_xlsx_xml.py`](../../src/mirrormind/domains/retail/uci_xlsx_xml.py) | G | Selective bounded OOXML stream parser with excluded-cell character callbacks disabled; [reader guide](UCI_WORKBOOK_READER.md), not hostile-file isolation |
| [`src/mirrormind/domains/retail/uci_event_time.py`](../../src/mirrormind/domains/retail/uci_event_time.py) | G | Fixed event-time retrospective over caller-declared synthetic complete dates; [research guide](M1_UCI_EVENT_TIME_RESEARCH.md); no historical publication or point-in-time claim |
| [`src/mirrormind/domains/retail/census_vintages.py`](../../src/mirrormind/domains/retail/census_vintages.py) | G | Pure bounded selector over normalized fictional monthly vintage records; [adapter guide](CENSUS_VINTAGE_ADAPTER.md); no source parser, byte verification, authorization or forecast scoring |
| [`src/mirrormind/domains/retail/evidence_flow.py`](../../src/mirrormind/domains/retail/evidence_flow.py) | G | Experimental composition of bounded CSV/XLSX readers, review-only packets, declared calendar/release checks and CSV as-of selection; [M1 flow guide](M1_SYNTHETIC_EVIDENCE_FLOW.md), no authorization or forecast eligibility |
| [`src/mirrormind/domains/retail/synthetic_fixtures.py`](../../src/mirrormind/domains/retail/synthetic_fixtures.py) | G | Canonical in-memory fictional workbook and release dates reused by examples/API; no external data or publisher proof |
| [`src/mirrormind/domains/retail/synthetic_decision_workflow.py`](../../src/mirrormind/domains/retail/synthetic_decision_workflow.py) | G | Compose synthetic evidence, diagnostics, release-gated profile, selected policy engine and DecisionTrace v2 with outcome-linked selected execution and optional parity evidence; [M1F-02 guide](M1_RETAIL_SYNTHETIC_DECISION_WORKFLOW.md), API remains test-double-only |
| [`src/mirrormind/domains/retail/worldkernel_policy_world.py`](../../src/mirrormind/domains/retail/worldkernel_policy_world.py) | G | Fixed code-owned `mm-retail-policy-v1` handler reuses the tested daily transition across paired policy and lead-time states; [M1E-04 guide](WORLDKERNEL_POLICY_WORLD.md), no request-supplied code or real-data claim |
| [`src/mirrormind/modules/__init__.py`](../../src/mirrormind/modules/__init__.py) | I | Feature module namespace |
| [`src/mirrormind/modules/agents/__init__.py`](../../src/mirrormind/modules/agents/__init__.py) | I | M2-03 local orchestration namespace; no provider or route is created on import |
| [`src/mirrormind/modules/agents/contracts.py`](../../src/mirrormind/modules/agents/contracts.py) | G | Strict request, provider-turn, tool-call, observation, receipt and report contracts with bounded JSON and human-review/non-authorization invariants; [M2-03 walkthrough](M2_TOOL_ORCHESTRATION.md) |
| [`src/mirrormind/modules/agents/registry.py`](../../src/mirrormind/modules/agents/registry.py) | G | Frozen tool definitions, immutable registry, exact input/output validation, canonical JSON digests and size ceilings; no runtime plugin loading; [M2-03 walkthrough](M2_TOOL_ORCHESTRATION.md) |
| [`src/mirrormind/modules/agents/synthetic_tools.py`](../../src/mirrormind/modules/agents/synthetic_tools.py) | G | Two adapters over existing fictional retrieval and M1F-02 workflow; model output is not accepted as forecast/simulation input; [M2-03 walkthrough](M2_TOOL_ORCHESTRATION.md) |
| [`src/mirrormind/modules/agents/orchestrator.py`](../../src/mirrormind/modules/agents/orchestrator.py) | G | Sequential local test-double loop with fixed tool/turn/context budgets; reconstructs exact provider turns from plain data so nested Pydantic validators run before dispatch; sanitized refusals and observed citation-reference membership, with no semantic entailment; [M2-03 walkthrough](M2_TOOL_ORCHESTRATION.md) |
| [`src/mirrormind/modules/evidence/__init__.py`](../../src/mirrormind/modules/evidence/__init__.py) | I | Evidence package marker; no connectors or authorization |
| [`src/mirrormind/modules/evidence/atomic_governed_publisher.py`](../../src/mirrormind/modules/evidence/atomic_governed_publisher.py) | G | Experimental new shared SQLite file, atomic current policy admission and signed publication CAS; [guide](ATOMIC_GOVERNED_PUBLISHER.md); no external authority or source grant |
| [`src/mirrormind/modules/evidence/operator_governance.py`](../../src/mirrormind/modules/evidence/operator_governance.py) | G | Experimental dual-admin local key policy, expiry and revocation ledger; [guide](OPERATOR_GOVERNANCE.md); not enforced by publisher or externally anchored |
| [`src/mirrormind/modules/evidence/local_checkpoint_publisher.py`](../../src/mirrormind/modules/evidence/local_checkpoint_publisher.py) | G | Local SQLite CAS for externally signed witness and operator commands; [guide](LOCAL_CHECKPOINT_PUBLISHER.md); no independent head/identity or ingestion rights |
| [`src/mirrormind/modules/evidence/authority_transcript.py`](../../src/mirrormind/modules/evidence/authority_transcript.py) | G | Offline linked witness receipts and dual-signed rotation; [guide](AUTHORITY_TRANSCRIPT.md); no live authority, global non-equivocation or authorization |
| [`src/mirrormind/modules/evidence/head_checkpoints.py`](../../src/mirrormind/modules/evidence/head_checkpoints.py) | G | Domain-separated signed checkpoint vs SQLite head and caller-provided sequence; [guide](SIGNED_HEAD_CHECKPOINTS.md); no independent freshness or permission |
| [`src/mirrormind/modules/evidence/sqlite_review_registry.py`](../../src/mirrormind/modules/evidence/sqlite_review_registry.py) | G | Transactional local review log, signed-history revalidation and restart recovery; [guide](SQLITE_REVIEW_REGISTRY.md); no independent head or source permission |
| [`src/mirrormind/modules/evidence/local_review_registry.py`](../../src/mirrormind/modules/evidence/local_review_registry.py) | G | Thread-safe in-process signed event CAS, terminal revocation; [guide](LOCAL_REVIEW_REGISTRY.md); no persistence or authority |
| [`src/mirrormind/modules/evidence/review_decisions.py`](../../src/mirrormind/modules/evidence/review_decisions.py) | G | Offline signed reviewer chain, denial and revocation; [guide](SIGNED_SOURCE_REVIEW.md); no ingestion authorization or trusted registry |
| [`src/mirrormind/modules/evidence/remote_fence_head_protocol.py`](../../src/mirrormind/modules/evidence/remote_fence_head_protocol.py) | G | Shared challenged-head record, signing domain, parser and compact wire encoder; [protocol guide](REMOTE_FENCE_HEAD_CLIENT.md); canonical bytes do not establish remote truth |
| [`src/mirrormind/modules/evidence/remote_fence_head_client.py`](../../src/mirrormind/modules/evidence/remote_fence_head_client.py) | G | Optional fixed-path HTTPS read and local signed-head comparison; [client guide](REMOTE_FENCE_HEAD_CLIENT.md); no deployed authority or access grant |
| [`src/mirrormind/modules/evidence/remote_fence_head_service.py`](../../src/mirrormind/modules/evidence/remote_fence_head_service.py) | G | Experimental in-process signed response over a read-only `Protocol`; [G-01 service guide](REMOTE_FENCE_HEAD_SERVICE.md); no HTTP transport, persistence, authenticated access or independent custody |
| [`src/mirrormind/modules/evidence/intake_review.py`](../../src/mirrormind/modules/evidence/intake_review.py) | G | Bind staged CSV/XLSX digests to caller-declared review refs, never authorize; [guide](SOURCE_INTAKE_REVIEW.md) |
| [`src/mirrormind/modules/evidence/snapshots.py`](../../src/mirrormind/modules/evidence/snapshots.py) | G | Strict local staging/as-of semantics in [M1 snapshot guide](M1_LOCAL_CSV_STAGING.md); no approved ingestion |
| [`src/mirrormind/modules/retrieval/__init__.py`](../../src/mirrormind/modules/retrieval/__init__.py) | I | Package namespace for the experimental local retrieval slice |
| [`src/mirrormind/modules/retrieval/contracts.py`](../../src/mirrormind/modules/retrieval/contracts.py) | G | Frozen strict query, scope, document and citation contracts; [M2 retrieval walkthrough](M2_EVIDENCE_RETRIEVAL.md); caller scope is not authentication |
| [`src/mirrormind/modules/retrieval/fictional_fixture.py`](../../src/mirrormind/modules/retrieval/fictional_fixture.py) | G | Generated fictional documents and a fixed demo scope; [M2 retrieval walkthrough](M2_EVIDENCE_RETRIEVAL.md) |
| [`src/mirrormind/modules/retrieval/index.py`](../../src/mirrormind/modules/retrieval/index.py) | G | Scope-first in-memory BM25, deterministic ties and exact citation mapping; [M2 retrieval walkthrough](M2_EVIDENCE_RETRIEVAL.md); no persistent or authenticated index |
| [`src/mirrormind/modules/retrieval/evaluation.py`](../../src/mirrormind/modules/retrieval/evaluation.py) | G | Bounded synthetic relevance, abstention, scope, lineage and excerpt-support metrics; [M2-02 walkthrough](M2_EVIDENCE_RETRIEVAL.md); no real-corpus quality inference or authorization |
| [`src/mirrormind/modules/forecasting/__init__.py`](../../src/mirrormind/modules/forecasting/__init__.py) | I | Offline forecast module marker, no model registry |
| [`src/mirrormind/modules/forecasting/baselines.py`](../../src/mirrormind/modules/forecasting/baselines.py) | G | Matched one-step baselines and a bounded repeated lag-seven profile using the same one-step rule; [method guide](M1_STAGED_ROLLING_BASELINES.md) and [M1F-02 workflow](M1_RETAIL_SYNTHETIC_DECISION_WORKFLOW.md) |
| [`src/mirrormind/modules/simulation/__init__.py`](../../src/mirrormind/modules/simulation/__init__.py) | I | Simulation module namespace |
| [`src/mirrormind/modules/simulation/gateway.py`](../../src/mirrormind/modules/simulation/gateway.py) | R | `SimulationGateway` Protocol and `SimulationSummary` model, **no live adapter**; [API guide](API_WALKTHROUGH.md) |
| [`src/mirrormind/modules/simulation/worldkernel_mapping.py`](../../src/mirrormind/modules/simulation/worldkernel_mapping.py) | G | Pure allowlisted `ScenarioSpec` to WorldKernel v1 request construction with explicit units and operator limits; no execution; [walkthrough](WORLDKERNEL_MAPPING_WALKTHROUGH.md) |
| [`src/mirrormind/modules/simulation/worldkernel_policy_mapping.py`](../../src/mirrormind/modules/simulation/worldkernel_policy_mapping.py) | G | Strict revalidation and fixed exchange-v1 mapping for the M1 synthetic policy world; enforces step/run/fan-out limits before launch; [M1E-04 guide](WORLDKERNEL_POLICY_WORLD.md) |
| [`src/mirrormind/modules/simulation/worldkernel_policy_gateway.py`](../../src/mirrormind/modules/simulation/worldkernel_policy_gateway.py) | G | Optional local policy executor; validates WorldKernel states/demand streams, records engine and reference result digests, and returns engine-derived metrics only after parity; [M1E-04 guide](WORLDKERNEL_POLICY_WORLD.md), CLI opt-in only |
| [`src/mirrormind/modules/simulation/worldkernel_runner.py`](../../src/mirrormind/modules/simulation/worldkernel_runner.py) | G | Fixed pinned worker launch with timeout/output bounds and strict exchange result validation; [runtime guide](WORLDKERNEL_MAPPING_WALKTHROUGH.md), not a hostile-code sandbox |
| [`src/mirrormind/modules/simulation/worldkernel_worker.py`](../../src/mirrormind/modules/simulation/worldkernel_worker.py) | G | Verifies optional package metadata then registers only fixed trusted worlds; never accepts modules or registration values from request JSON |

## Synthetic Census vintage evaluation

| Source module | Level | Current behavior and learning guide |
| --- | :---: | --- |
| [census_evaluation.py](../../src/mirrormind/domains/retail/census_evaluation.py) | G | Fixed lag-12 and trailing-12 monthly baselines on date-selected fictional vintages; [evaluation guide](CENSUS_VINTAGE_EVALUATION.md); no real-source or empirical forecast claim |

## Capability readiness — do not confuse existence with deployment

| Capability | Current status | Evidence needed before promotion |
| --- | --- | --- |
| Health endpoint | Implemented in scaffold | Actual endpoint regression; not a dependency readiness probe |
| Scenario API contract | Implemented validation behind experimental OIDC tenant/scope authorization | Pydantic unit and API tests; still no scenario execution, runtime quota or resource-level ACL |
| Local retail synthetic evidence flow | Experimental composition only | Generated fixture tests; no real-source rights, publisher provenance, authorized ingestion or API execution |
| Synthetic retail decision workflow | Experimental local CLI/API composition | V2 trace references the selected engine contract and output digest; WorldKernel path separately links parity-oracle evidence and replays deterministically; source and empirical gates remain open |
| SimulationGateway Protocol | Interface only | A concrete executor and validated engine result; pure request translation now has separate unit evidence |
| WorldKernel request mapping | Pure local translation only | A pinned optional SDK adapter, registered-world execution, result validation and runtime failure evidence |
| WorldKernel execution | Experimental local-only | Exact pin, fixed inventory demo and M1 policy worlds, bounded worker, validated results, synthetic parity and local CLI integration; no HTTP, arbitrary handler, CPU/memory sandbox or production claim |
| Local fictional retrieval and evaluation | Experimental | Generated-fixture unit and CLI regressions; aggregate metrics and verified refs only; no identity, private-data guard, public endpoint or real-corpus quality claim |
| Evidence ingestion/RAG | Planned | Permission checks, provenance, retention, source-specific tests |
| Forecasting | Planned | Temporal holdout, leakage prevention, baselines, uncertainty evaluation |
| Agentic workflow | Planned | Tool privilege boundaries, approval and cost limits, audit |
| Decision evaluation | Planned | Reproducible objectives/assumptions and comparison outputs |
| Current API OIDC authentication | Experimental | Generated-key route tests only; real issuer, tenant store/resource ACL, retrieval/tool propagation, audit, operational isolation and security review remain outstanding |

**No function in the repository currently provides** live forecasting,
retrieval, authorized source connectors, autonomous actions, verified business
provenance, service-enforced shared quotas or production-grade security.
A typed reference does not imply its target exists.

## Independent teaching goals

First: follow `POST /v1/scenarios/validate` from
`api/app.py` to `ScenarioSpec.check_budget` and
`tests/integration/test_api.py`. Predict valid, invalid
and *valid but non-executed* cases.

Second: inspect `SimulationGateway.execute` in
`modules/simulation/gateway.py`. Explain why a Python
Protocol signature does not implement or authorize any
engine call. Find the mismatch between `ScenarioSpec`
and WorldKernel's v1 exchange; plan a safe translator
without inventing data, unsupported interventions or model revisions.

Third: for a future evidence/forecast/agent module, record
the caller, input authority, observable output, failure paths,
consent and retention, temporal cutoff, resource budget,
precise regression and a human-review gate **before**
claiming the capability is implemented.

For tracked test references see
[EVIDENCE_MAP.json](EVIDENCE_MAP.json). That map verifies
claim identifiers and test names, **not the semantic truth
of a claimed effect**.

## Initial M1 demonstration outside the production Python package

| Experiment | Status and evidence |
| --- | --- |
| [`examples/m1_observation_preflight.py`](../../examples/m1_observation_preflight.py) | **Experimental** standalone CLI; see [M1_DATA_PREFLIGHT](M1_DATA_PREFLIGHT.md) and [unit tests](../../tests/unit/test_m1_observation_preflight.py). This is **not** a new production `src/mirrormind/modules/evidence` implementation. |
| [`examples/m2_evidence_retrieval.py`](../../examples/m2_evidence_retrieval.py) | **Experimental** deterministic CLI over generated fictional documents; see [M2_EVIDENCE_RETRIEVAL](M2_EVIDENCE_RETRIEVAL.md), [unit tests](../../tests/unit/test_evidence_retrieval.py) and [CLI integration test](../../tests/integration/test_m2_evidence_retrieval_cli.py). It is not authenticated retrieval or RAG. |
| [`examples/m2_evidence_retrieval_evaluation.py`](../../examples/m2_evidence_retrieval_evaluation.py) | **Experimental** query-free metrics over a fixed declared synthetic set; see [M2_EVIDENCE_RETRIEVAL](M2_EVIDENCE_RETRIEVAL.md), [unit regressions](../../tests/unit/test_evidence_retrieval_evaluation.py) and [CLI integration test](../../tests/integration/test_m2_evidence_retrieval_evaluation_cli.py). The scores do not generalize to another corpus. |

The reviewed capability ledger declares
`synthetic_observation_preflight` `experimental`;
all live evidence/RAG and forecasting capabilities remain
`planned`. The generated catalog indexes current Python
declarations; example scripts and the G-01 service boundary are
navigated through the full repository atlas. These index and guide
levels do not imply deployment or operational acceptance.

## M1c local evaluation, not source-model deployment

| Experiment | Reviewed behavior and limitation |
| --- | --- |
| [`examples/m1_temporal_backtest.py`](../../examples/m1_temporal_backtest.py) | **Experimental** source-reviewed one-step rolling evaluation; [guide](M1_TEMPORAL_BACKTEST.md), [synthetic model card](model_cards/SYNTHETIC_WEEKLY_BASELINES.md) and [unit regressions](../../tests/unit/test_m1_temporal_backtest.py). No real-data forecasting module has been added under `src/`. |

The `forecasting` capability remains **planned**; the
new `synthetic_rolling_backtest` is **experimental** and
evaluates exactly two predeclared heuristics on invented data.
Its outcome does not generalize to actual retail demand.

## M1b local as-of availability learning

| Experiment | Scope |
| --- | --- |
| [`examples/m1_availability_preflight.py`](../../examples/m1_availability_preflight.py) | **Experimental** source-backed publication-time gate for generated records; see [guide](M1_AVAILABILITY_PRECHECK.md) and [unit tests](../../tests/unit/test_m1_availability_preflight.py). No verified real source or executable evidence module. |

The `evidence_and_rag` capability remains **planned**;
`synthetic_asof_availability` is a self-contained local
teaching example, not an authorized data ingestion service.

## Per-origin availability-aware synthetic learning

| Experiment | Review boundary |
| --- | --- |
| [`examples/m1_asof_rolling_backtest.py`](../../examples/m1_asof_rolling_backtest.py) | **Experimental** only. Combines the declared two-timestamp gate with one-step lag-7 forecasts, including explicit abstentions. See [source-method guide](M1_ASOF_ROLLING_EVALUATION.md) and [unit tests](../../tests/unit/test_m1_asof_rolling_backtest.py). No real source data or production inference. |

Neither the `forecasting` nor the `evidence_and_rag`
capability is implemented by these teaching scripts.

## Local CSV staging at source level

[`src/mirrormind/modules/evidence/snapshots.py`](../../src/mirrormind/modules/evidence/snapshots.py)
is a **guided** reusable primitive, not a new
source-authorized Evidence Engine. Read the
[staging guide](M1_LOCAL_CSV_STAGING.md) and
[adverse tests](../../tests/unit/test_evidence_snapshots.py)
to identify byte/row limits, strict headers,
two-date as-of behavior and the receipt's
`not_authorized` status. The API registers
`local_csv_snapshot_preflight` as experimental;
`evidence_and_rag` remains planned.

## First reusable offline baseline evaluator

The [forecasting source](../../src/mirrormind/modules/forecasting/baselines.py)
implements **fixed** temporal comparisons with
[unit regression evidence](../../tests/unit/test_staged_rolling_baselines.py).
Read [the reviewed guide](M1_STAGED_ROLLING_BASELINES.md)
for its documented 4/7 synthetic coverage.
This is only `local_staged_rolling_baselines`
**experimental**; real `forecasting` in the
capability ledger stays **planned** until independent
data/provenance/model validation and a safe deployment
are established.

## Sector-specific schema projection does not authenticate data

The [retail projection source](../../src/mirrormind/domains/retail/uci_transactions.py)
accepts UCI-shaped **already supplied** row mappings, not
`Online Retail.xlsx`. Its [method guide](UCI_RETAIL_PROJECTION.md)
and [unit tests](../../tests/unit/test_uci_retail_projection.py)
explain cancelled/nonpositive lines, bounded
grouping, customer-field minimization and
the deliberately missing publication timestamp.
The capability is `local_uci_transaction_projection`
**experimental** only. Actual authorized ingestion,
historically proven release vintages, deployed
forecasting and simulation remain **planned**.

## Experimental optional XLSX parser is not the entire UCI source pipeline

[`domains/retail/uci_workbook.py`](../../src/mirrormind/domains/retail/uci_workbook.py)
provides a **bounded local** XLSX stream reader
that passes only needed transaction fields
into the preexisting projection.
Read [method guide](UCI_WORKBOOK_READER.md),
[fictional data card](datasets/SYNTHETIC_UCI_XLSX_CARD.md)
and [unit security cases](../../tests/unit/test_uci_workbook.py).
The reader defaults remain deliberately small;
explicit caps can represent the catalog's 541,909 rows,
but original bytes have not been tested. Privacy,
attribution and source identity are not approved. This remains
`local_uci_xlsx_reader` **experimental**;
authorized ingestion and genuine forecasting
stay planned.

## Synthetic UCI event-time retrospective

[`domains/retail/uci_event_time.py`](../../src/mirrormind/domains/retail/uci_event_time.py)
compares two fixed one-day baselines on a frozen
fit-period product cohort. Matched target eligibility,
declared-date abstention, MAE/RMSE and zero-safe WAPE
are exercised by
[`test_uci_event_time.py`](../../tests/unit/test_uci_event_time.py)
and the
[`synthetic CLI test`](../../tests/integration/test_uci_event_time_cli.py).
This capability is experimental and event-time-only:
`InvoiceDate` does not establish source publication,
and no original UCI records were processed. See the
[dataset card](datasets/SYNTHETIC_UCI_EVENT_TIME_CARD.md)
and [model card](model_cards/SYNTHETIC_UCI_EVENT_TIME.md).

## Synthetic aggregate Census vintage selector

[`domains/retail/census_vintages.py`](../../src/mirrormind/domains/retail/census_vintages.py)
validates normalized in-memory records and selects the latest publication
strictly before an exclusive target-release date for each reference month.
It rejects any release dated inside or before its reference month and verifies
anchored revision chronology; the lower bound does not authenticate a real
publisher schedule.
[`test_census_vintages.py`](../../tests/unit/test_census_vintages.py)
checks revisions, same-day leakage rejection, period-close boundaries,
missing-month preservation, malformed metadata and deterministic receipt
behavior. It consumes invented records only, validates digest syntax rather
than source bytes, and keeps
ingestion/forecast authorization false. The [adapter walkthrough](CENSUS_VINTAGE_ADAPTER.md)
is not a Census or ALFRED file/API parser; source rights, archive completeness,
source-specific parsing, target cross-checks and empirical evaluation remain
open under B-01/B-02.

The separate census_evaluation.py consumes these selected vintages at fixed
synthetic origins, uses lag-12 and trailing-12 baselines at horizons 1, 3 and
6, and scores only later first-estimate labels. [Unit tests](../../tests/unit/test_census_vintage_evaluation.py)
cover revisions, same-day exclusion, matched metrics, zero-safe WAPE, split
abstention and no-leakage behavior. The [source walkthrough](CENSUS_VINTAGE_EVALUATION.md)
and [model card](model_cards/SYNTHETIC_CENSUS_VINTAGE_EVALUATION.md) explain
that all scores are fixture arithmetic, not empirical forecasting evidence.

The Census evaluation guide also covers its opt-in fictional paired-loss
collector and explicit inference abstention; default v2, CLI and source
authority are unchanged. This is guided local behavior, not empirical
or operational acceptance.

The [Census split wrapper](../../src/mirrormind/domains/retail/census_split.py)
has guided experimental behavior in [CENSUS_VINTAGE_EVALUATION.md](CENSUS_VINTAGE_EVALUATION.md):
predeclared partition, digest comparison and strict boundary validation,
not trusted registration, external authorization or empirical acceptance.

The [Census experiment contract](../../src/mirrormind/domains/retail/census_experiment.py)
is guided experimental local identity and replay, not a trusted registry.
See [evaluation guide](CENSUS_VINTAGE_EVALUATION.md).

The [Census journal](../../src/mirrormind/domains/retail/census_experiment_journal.py)
has guided experimental metadata persistence and replay admission, not
trusted registration or source authorization. See
[Census evaluation guide](CENSUS_VINTAGE_EVALUATION.md).

The [research runner](../../examples/m1_census_research_runner.py)
is guided experimental local CLI behavior in
[Census evaluation](CENSUS_VINTAGE_EVALUATION.md), not empirical acceptance.

The [observatory example](../../examples/m1_census_research_observatory.py)
has guided local static report behavior in
[Census evaluation](CENSUS_VINTAGE_EVALUATION.md), not deployment acceptance.

The closed runner/observatory scenario catalog has guided fictional
identity and comparison behavior in [Census evaluation](CENSUS_VINTAGE_EVALUATION.md).
No empirical model selection or inference.

The all-scenarios observatory is guided fictional comparison and local
replay behavior in [Census evaluation](CENSUS_VINTAGE_EVALUATION.md);
no inference or operational acceptance.

The [history example](../../examples/m1_census_research_history.py) has
guided read-only metadata and explicit local replay behavior in
[Census evaluation](CENSUS_VINTAGE_EVALUATION.md); not trusted audit history.

The [sensitivity example](../../examples/m1_census_research_sensitivity.py)
has guided fixed fictional sensitivity and replay behavior in
[Census evaluation](CENSUS_VINTAGE_EVALUATION.md), not statistical inference.

The [five-model library](../../src/mirrormind/domains/retail/census_models.py)
has guided experimental exact forecasts, common-sample validation and
canonical replay in [Census evaluation](CENSUS_VINTAGE_EVALUATION.md).
No empirical selection or inference.

The [probability core](../../src/mirrormind/domains/retail/census_probability.py)
has guided exact bounded mathematical behavior in
[Census evaluation](CENSUS_VINTAGE_EVALUATION.md), not empirical calibration.

The [probability study](../../examples/m1_census_probability_study.py)
has guided fixed fictional design and complete receipt replay in
[Census evaluation](CENSUS_VINTAGE_EVALUATION.md), not operational forecasts.

The [probabilistic observatory](../../examples/m1_census_probability_observatory.py)
has guided offline fictional report and replay behavior in
[Census evaluation](CENSUS_VINTAGE_EVALUATION.md); no operational acceptance.

The [bivariate core](../../src/mirrormind/domains/retail/census_bivariate.py)
has guided finite exact joint mathematical behavior in
[Census evaluation](CENSUS_VINTAGE_EVALUATION.md), not fitted dependence
or empirical calibration.

The [bivariate study](../../examples/m1_census_bivariate_study.py)
has guided exact fictional comparison and receipt replay in
[Census evaluation](CENSUS_VINTAGE_EVALUATION.md), not empirical skill.

The [bivariate observatory](../../examples/m1_census_bivariate_observatory.py)
has guided offline report behavior in
[Census evaluation](CENSUS_VINTAGE_EVALUATION.md), not operational forecasting.

The [joint Markov engine](../../src/mirrormind/domains/retail/census_joint_markov.py)
has guided exact finite transition behavior in
[Census evaluation](CENSUS_VINTAGE_EVALUATION.md), not fitted dynamics
or causal identification.

The [temporal estimators](../../src/mirrormind/domains/retail/census_temporal_models.py)
have guided bounded exact estimation and forecast behavior in
[Census evaluation](CENSUS_VINTAGE_EVALUATION.md), not empirical skill.

The [temporal study](../../examples/m1_census_temporal_study.py)
has guided exact fictional comparison and local replay in
[Census evaluation](CENSUS_VINTAGE_EVALUATION.md), not empirical skill.

The [temporal observatory](../../examples/m1_census_temporal_observatory.py)
has guided offline replayed report behavior in
[Census evaluation](CENSUS_VINTAGE_EVALUATION.md), not operational forecasting.

The [network3 engine](../../src/mirrormind/domains/retail/census_network3.py)
has guided exact bounded joint/lineage propagation in
[Census evaluation](CENSUS_VINTAGE_EVALUATION.md), not graph discovery
or arbitrary network inference.

The [local structure module](../../src/mirrormind/domains/retail/census_network_structure.py)
has guided exact bounded parent evidence and one-step integration in
[Census evaluation](CENSUS_VINTAGE_EVALUATION.md), not causal discovery.

The [persistent engine](../../src/mirrormind/domains/retail/census_network_bayes.py)
and [fixed study](../../examples/m1_census_network_bayes_study.py)
have guided bounded exact prediction/replay in
[Census evaluation](CENSUS_VINTAGE_EVALUATION.md), not arbitrary graph
inference, causal discovery or empirical skill.

The [modular engine](../../src/mirrormind/domains/retail/census_modular.py)
has guided exact bounded graph integration, composition and projection
in [Census evaluation](CENSUS_VINTAGE_EVALUATION.md), not automatic
port discovery, arbitrary-horizon scalability or empirical skill.

The [sampling engine](../../src/mirrormind/domains/retail/census_modular_sampling.py)
has bounded empirical subset PMFs and simultaneous conditional
event error arithmetic in [Census evaluation](CENSUS_VINTAGE_EVALUATION.md),
not empirical calibration, full-distribution certification or authority.

The [intervention engine](../../src/mirrormind/domains/retail/census_modular_interventions.py)
has bounded exact mechanism replacement and paired conditional event
contrast tests in [Census evaluation](CENSUS_VINTAGE_EVALUATION.md),
not empirical causal or individual counterfactual identification.

The [counterfactual engine](../../src/mirrormind/domains/retail/census_counterfactual.py)
has bounded supplied-mechanism abduction and response-type
sensitivity checks in [Census evaluation](CENSUS_VINTAGE_EVALUATION.md),
not learned SCMs or real-world causal identification.

The [port learning engine](../../src/mirrormind/domains/retail/census_port_learning.py)
has bounded sequential likelihood and conditional candidate inclusion
tests in [Census evaluation](CENSUS_VINTAGE_EVALUATION.md), not
empirical graph calibration, causal discovery or admission.

The [adaptive engine](../../src/mirrormind/domains/retail/census_modular_adaptive.py)
has bounded reset-mixture evidence checks in
[Census evaluation](CENSUS_VINTAGE_EVALUATION.md), not calibrated
change detection, empirical skill or automatic promotion.

The [World Observatory](../../examples/m1_census_world_observatory.py)
has bounded integrated fixed-fixture execution, canonical replay
and tamper checks in [Census evaluation](CENSUS_VINTAGE_EVALUATION.md),
not a live simulation service, empirical validation or causal authority.

The [World Laboratory](../../examples/m1_census_world_lab.py)
has bounded configuration, exact replay and sampled scope checks
in [Census evaluation](CENSUS_VINTAGE_EVALUATION.md), not production
hosting, authentication, empirical calibration or causal authority.

The [temporal example](../../examples/m1_census_world_timeline.py)
has fixed synthetic issuance isolation and retrospective scoring
checks in [Census evaluation](CENSUS_VINTAGE_EVALUATION.md), not
independent holdout, empirical calibration or causal authority.

The [hypothesis example](../../examples/m1_census_world_hypotheses.py)
has matched synthetic scoring and joint Brier enumeration in
[Census evaluation](CENSUS_VINTAGE_EVALUATION.md), not empirical
holdout, calibrated structure, causal identification or authority.

The [stress example](../../examples/m1_census_world_validation.py)
has protocol-locked fresh synthetic evaluation, common-shock
joint reference and replay in [Census evaluation](CENSUS_VINTAGE_EVALUATION.md),
not external holdout, empirical calibration or causal authority.

The [shared-innovation engine](../../src/mirrormind/domains/retail/census_shared_innovations.py)
has exact marginal invariance and grid-update checks in
[Census evaluation](CENSUS_VINTAGE_EVALUATION.md), not latent
causal identification, dynamic propagation or empirical calibration.

The [partition engine](../../src/mirrormind/domains/retail/census_innovation_partitions.py)
has bounded enumeration, exact marginal and posterior checks in
[Census evaluation](CENSUS_VINTAGE_EVALUATION.md), not general
overlapping latent structure, empirical or causal identification.

The [intensity engine](../../src/mirrormind/domains/retail/census_innovation_intensity.py)
has finite posterior, marginal invariance and fixed reference
checks in [Census evaluation](CENSUS_VINTAGE_EVALUATION.md), not
empirical calibration, overlapping factors, dynamics or causal authority.

The [structured marginal engine](../../src/mirrormind/domains/retail/census_structured_marginals.py)
has exact sequential family evidence and flexible reference checks
in [Census evaluation](CENSUS_VINTAGE_EVALUATION.md), not empirical
model selection, general mathematical discovery or causal authority.

The [joint family engine](../../src/mirrormind/domains/retail/census_joint_family.py)
has finite conditional likelihood enumeration and fixed partition
parity in [Census evaluation](CENSUS_VINTAGE_EVALUATION.md), not
physical latent inference, dynamics, interventions or empirical claims.

The [frozen dynamics engine](../../src/mirrormind/domains/retail/census_frozen_dynamics.py)
has exact bounded one-step parity and path enumeration checks
in [Census evaluation](CENSUS_VINTAGE_EVALUATION.md), not empirical
multi-step calibration, intervention semantics or causal authority.

The isolated [Issue #118 P3-C experiment](../../scripts/research/issue118_p3c.py)
and its [regression tests](../../tests/unit/test_issue118_p3c.py) compare a
synthetic Bayesian mixture over lag structure and relation intensity with
existing retail predictors. They are research tooling only, are not imported
by `src/`, and do not add or promote an API capability. Two exact deterministic
replays match, but the candidate has worse macro joint error than the existing
adaptive baseline and severe error when same-step residuals are shared. See
the [model card](model_cards/ISSUE_118_P3C_SYNTHETIC.md); no production,
empirical or causal claim follows from these tests or scores.


| Source module | Level | Current behavior and learning guide |
| --- | :---: | --- |
| [Structural residual](../../src/mirrormind/domains/retail/census_structural_residual.py) | G | [Bounded exact three-axis posterior](CENSUS_STRUCTURAL_RESIDUAL.md); experimental local opt-in only. |


| Source module | Level | Current behavior and learning guide |
| --- | :---: | --- |
| [Structural multiscale](../../src/mirrormind/domains/retail/census_structural_multiscale.py) | G | [Chronological complete-law pooling](CENSUS_STRUCTURAL_MULTISCALE.md); opt-in experimental only. |


| Source module | Level | Current behavior and learning guide |
| --- | :---: | --- |
| [Dictionary pool](../../src/mirrormind/domains/retail/census_dictionary_pool.py) | G | [Adaptive complete-law mixture](CENSUS_DICTIONARY_POOL.md); experimental opt-in only. |

- [P6 temporal context](CENSUS_TEMPORAL_CONTEXT.md): experimental exact lag-context law and parent posterior; no empirical/causal or operational claim.

- [P6 structured temporal functions](CENSUS_TEMPORAL_FUNCTIONS.md): experimental canonical Boolean dictionary, exact posterior, no causal or operational claim.

- [P6 temporal pool](CENSUS_TEMPORAL_POOL.md): experimental bounded complete-law window and expert combination; no causal, empirical or operational claim.

## Second-domain experimental candidate

M4-01 selected synthetic maintenance; the exact v4 proposal received scoped owner acceptance. [M4-02 guide](M4_SYNTHETIC_MAINTENANCE.md) records a local candidate, not an integrated or production capability.

| Source module | Level | Current candidate behavior |
| --- | :---: | --- |
| [`__init__.py`](../../src/mirrormind/domains/maintenance/__init__.py) | I | Local synthetic domain; [guide](M4_SYNTHETIC_MAINTENANCE.md). |
| [`contracts.py`](../../src/mirrormind/domains/maintenance/contracts.py) | G | Local synthetic domain; [guide](M4_SYNTHETIC_MAINTENANCE.md). |
| [`generator.py`](../../src/mirrormind/domains/maintenance/generator.py) | G | Local synthetic domain; [guide](M4_SYNTHETIC_MAINTENANCE.md). |
| [`innovations.py`](../../src/mirrormind/domains/maintenance/innovations.py) | G | Local synthetic domain; [guide](M4_SYNTHETIC_MAINTENANCE.md). |
| [`metrics.py`](../../src/mirrormind/domains/maintenance/metrics.py) | G | Local synthetic domain; [guide](M4_SYNTHETIC_MAINTENANCE.md). |
| [`policies.py`](../../src/mirrormind/domains/maintenance/policies.py) | G | Local synthetic domain; [guide](M4_SYNTHETIC_MAINTENANCE.md). |
| [`report_contract.py`](../../src/mirrormind/domains/maintenance/report_contract.py) | G | Local synthetic domain; [guide](M4_SYNTHETIC_MAINTENANCE.md). |
| [`risk.py`](../../src/mirrormind/domains/maintenance/risk.py) | G | Local synthetic domain; [guide](M4_SYNTHETIC_MAINTENANCE.md). |
| [`temporal.py`](../../src/mirrormind/domains/maintenance/temporal.py) | G | Local synthetic domain; [guide](M4_SYNTHETIC_MAINTENANCE.md). |
| [`trace.py`](../../src/mirrormind/domains/maintenance/trace.py) | G | Local synthetic domain; [guide](M4_SYNTHETIC_MAINTENANCE.md). |
| [`workflow.py`](../../src/mirrormind/domains/maintenance/workflow.py) | G | Local synthetic domain; [guide](M4_SYNTHETIC_MAINTENANCE.md). |

## M3-02 internal durable synthetic jobs

These modules implement a local internal path only; there is no public job route, capability promotion or operational acceptance. See the [M3-02 walkthrough](changes/M3_02_DURABLE_SYNTHETIC_JOBS.md) for component ownership, flow, limits and reproducible exercises.

| Source module | Level | Current behavior and learning guide |
| --- | :---: | --- |
| [`durable_jobs.py`](../../src/mirrormind/api/durable_jobs.py) | G | Owner-keyed SQLite state machine, idempotent admission, fenced lease/recovery and validated non-authorizing result persistence; local-only. |
| [`job_worker_protocol.py`](../../src/mirrormind/api/job_worker_protocol.py) | G | Strict bounded canonical request/response schemas bind job, generation and input digest. |
| [`synthetic_job_worker.py`](../../src/mirrormind/api/synthetic_job_worker.py) | G | Fixed synthetic M1 workflow subprocess with parent-liveness guard and sanitized failure output. |
| [`job_supervisor.py`](../../src/mirrormind/api/job_supervisor.py) | G | Fixed worker command, fresh environment, local authority rechecks, monotonic deadline, bounded streams and process-tree cleanup. Narrow runtime-guarded protocols type the Windows-only ctypes and msvcrt APIs; Python 3.11 mypy checks pass for linux and win32. The former published PR #134 head's Ubuntu API tests passed, but the local correction has no hosted rerun and mypy is not runtime evidence. |
| [`test_durable_jobs.py`](../../tests/unit/test_durable_jobs.py) | G | Local SQLite, authority, protocol, process, cancellation, timeout, crash/restart, generation-fencing and platform-adapter regressions; not production isolation evidence. |

## Shared binary types and temporal internals

[Binary type aliases](../../src/mirrormind/core/binary_types.py) are
structural annotations only. Shared masks, rolling preparation and
grouped exact predictions are internal optimizations of the existing
experimental [temporal pool](CENSUS_TEMPORAL_POOL.md); they add no
capability, validation guarantee, or real-data authority.

## B-06 PR #136 audit correction coverage

The [audit walkthrough](changes/PR136_AUDIT_CORRECTIONS.md) maps the preparation-only image, Linux observer, journal and fictional controller paths to targeted tests. This is source-guided coverage of static contracts and local fixtures, not operational evidence: Linux tests use fake descriptors/clocks, controller tests are in-process, image tests do not build, and wheel tests do not install or execute code. A passing test or local gate cannot clear B-06 operational blockers.
