# MirrorMind — system map

## PR #136 audit correction architecture — baseline `86546e4`

The [correction walkthrough](changes/PR136_AUDIT_CORRECTIONS.md) covers five connected boundaries: immutable B-06 image references, bounded Linux observation, fictional controller serialization, shared temporal validation across memory and journal paths, and detached journal snapshots. Linux operations are checked before and after synchronous syscalls; late results are rejected, but a syscall that never returns cannot be interrupted by this implementation. Digest pins and wheel byte hashes establish input identity only, not origin or safety. None of these preparation modules is wired into runtime authorization. B-06 operational blockers remain open.

## Historical B-06 Linux smoke evidence — exact code head `554d5cf`

PR #136 code head `554d5cfbeabf1d0cfceca54bda049afc534c9723` passed the local
10-check gate and the official read-only Linux adapter smoke. The hosted smoke
observed identity/procfs, stable cgroup-v2 membership and required controllers,
filesystem capacity, and path-permission metadata. It did not exercise writes,
enforcement, event collection, process control, external custody or an
operational campaign. The preceding `26e8c76` run exposed a bounded
`cgroup_cpu_stats_invalid` parser rejection; a regression now covers a valid
namespaced `cpu.stat` key and malformed-dot refusals. Exact runner input remains
unavailable, so do not claim byte-for-byte reproduction. See the
[ALT-06 walkthrough](changes/B06_ALT06_OPERATIONAL_READINESS.md).

## Historical initial B-06 candidate and Linux evidence — 2026-12-05

PR #136 is under review from `agent/b06-alt02-platform-contracts`, initially
at `f4211ab6170c1a7206fce3eca6d5e9e1e65666ff` based on main
`39a48d9b31bc14b8616f4e152cdf781ba1bc9443`. The first hosted Ubuntu 26.04.1
smoke reported identity/procfs, then failed closed inside
`LinuxCgroupV2Observer.observe` with exit 2. No Linux PASS or operational B-06
acceptance is established. The local diagnostic follow-up adds only
allow-listed stage/error codes; its own exact-head gate and hosted run remain
required. Preserve the original candidate receipt and the frozen Windows
candidate. See [ALT-06 readiness](changes/B06_ALT06_OPERATIONAL_READINESS.md)
for the recorded output and limits.

## Current M3-02/03/04/05 local execution and operations path

The integrated `main` baseline is `334dbcbe25a3a48057230f3b29cff0b2228a0bd3` after PR #133. PR #134 is a draft at published head `90d68352f7e8904134c6520d91407c4f05f9ff73`; its local descendant corrects whole-package Linux typing for Windows-only native APIs. `job_supervisor.py` now describes the narrow `ctypes` and `msvcrt` surfaces with protocols and guards their access by platform. Local mypy checks cover Python 3.11 `linux` and `win32`; the Windows focused suite exercises actual Job Object and CRT lock paths. The candidate remains unpublished; its SHA-bound local receipt, not earlier M3 receipts, records the exact full-gate result. This type correction does not add a public route, deployed service or operational acceptance.

```mermaid
sequenceDiagram
  participant C as Trusted local composition
  participant S as LocalJobSupervisor
  participant D as JobStore / SQLite
  participant W as Fixed synthetic worker
  participant F as Existing M1 workflow
  C->>D: submit(owner, key, validated input)
  S->>D: claim queued row and check dispatch grant
  D-->>S: fenced generation, lease, digest
  S->>W: bounded versioned canonical request
  W->>F: run fixed synthetic workflow
  F-->>W: non-authorizing workflow output
  W-->>S: bounded versioned response
  S->>D: validate, recheck authority and complete fenced claim
  C->>D: owner-scoped status, cancel or result
```

The worker accepts no caller-selected command, code, path, model provider or
real-data source. Windows uses the base interpreter rather than the venv
launcher shim so the Job Object owns the actual Python process. The POSIX
command remains a fixed module invocation with a new process group. These
controls bound this trusted synthetic workload; they are not hostile-code
isolation, an OS network fence, multi-host coordination or operational trust.


## Integrated M4-02 offline synthetic path

CLI -> generated daily records -> two-clock eligibility -> prequential risk and matched diagnostics -> origin-126 local paired policy simulation -> DecisionTraceV2 -> strict validated canonical JSON stdout. [Maintenance guide](M4_SYNTHETIC_MAINTENANCE.md). This synthetic experiment is integrated through PR #130; it has no HTTP route, external engine or shared-core dependency. It does not establish empirical or operational performance. Earlier system-map checkpoints below are historical.


Updated against GitHub `main` `e1d8d2ace9a13a1fbd3a21472fae4f7d9484fd85` on 2026-11-29. This merge integrates PR #121 from exact head `281e4937281cd0c37d0006fa75e0f65d3a9e90ea`; PR #119 and #120 are also integrated. PR #99's offline M2-05 workflow is integrated at `f94296f`. P3-C is a six-axis synthetic dependency-structure/intensity diagnostic with a negative comparison and no model promotion; the P4-D replay remains bound to core `4aa0e1813b06fac52c719d19af629b68e9780ce2`, and P4-E's synthetic recovery findings remain negative. Census option B awaits a release-specific archived artifact; no source acquisition or UCI reread is authorized. The integrated M1 path remains experimental and does not establish real-source performance or production readiness.

The current PR #122 worktree adds the M3-01 OIDC boundary below. Its source,
test and documentation changes are not part of `main` until reviewed and
integrated; use the exact PR head and local receipt for candidate evidence.




## Current request path

HTTP request → `api/app.py:create_app` → public system router or protected
route dependency → `api/auth.py:OIDCAuthenticator` → one configured HTTPS JWKS
key set → verified access-token claims → tenant selector and code-owned scope
check → scenario validation or synthetic decision route. The latter still
uses generated fixture bytes and the in-process test double. Health,
capabilities and static OpenAPI/Swagger/ReDoc metadata remain public and
return no user data. When OIDC is absent,
sensitive routes return 503; partial configuration fails app creation.

The local CLI is a separate boundary: trusted local composition can send an
explicitly mapped `ScenarioSpec` through M1E-02 or an M1E-03 policy request
through M1E-04 to the fixed optional WorldKernel worker. It does not use the
HTTP verifier and these engine paths are not reachable from HTTP.

The local retail policy test double remains the default library/CLI path: a
caller supplies a strict 28-day profile and inventory/cost assumptions to
`domains/retail/policy_simulation.py`; the shared transition generates paired
demand streams, compares three rules and reports lead-time sensitivity. M1E-04
reuses that transition inside a fixed WorldKernel handler, then validates all
engine states and metrics against the in-process reference. M1F-02 composes
generated evidence and the test double through the experimental HTTP route;
only the CLI can explicitly select WorldKernel. No path grants decision
authority.

The local M2-03 orchestration path is separate from HTTP: a strict request
enters a bounded synchronous loop, admits only the fixed scripted test-double
mode, invokes an immutable registry of fictional retrieval and M1F-02 decision
tools, and emits digest-only receipts plus an untrusted draft for human review.
After each provider turn, the orchestrator serializes the exact `AgentTurn` to
plain data and strictly reconstructs it before dispatch or final-draft handling;
this re-runs nested field and model validators that `model_copy(update=...)`
would otherwise bypass. The adapter statically describes the internal M1F-02
fields it consumes; Pydantic contracts continue to validate the trace and
provider-visible result at runtime. Prompt-like retrieved text remains
untrusted data; it cannot extend the registry. This path has no network
provider, persistent state, public route, write capability or business-action
authority. Citation validation checks observed-reference membership, not
semantic entailment. See the [M2-03 walkthrough](M2_TOOL_ORCHESTRATION.md).

The separate UCI event-time CLI builds a deterministic workbook in memory,
passes it through the bounded XLSX reader and product-day projection, then
calls `evaluate_uci_event_time` for a predeclared validation or holdout split.
The evaluator requires caller-declared complete dates before treating an
absent product-day as zero, freezes its product cohort from fit dates, and
returns ordinal-only product summaries. This path does not fetch real source
bytes and does not convert `InvoiceDate` into publication availability.

Current supported routes: public `GET /health`, public
`GET /v1/capabilities`, static `/openapi.json`, `/docs` and `/redoc`, and the sensitive POST routes
`POST /v1/scenarios/validate` and
`POST /v1/decision-workflows/retail/synthetic`. Both POST routes require the
experimental OIDC bearer verifier, a tenant selector contained in the signed
membership claim and the route's required scope. This authenticates the
current API request only. There is no tenant database, resource-level ACL,
retrieval/tool route, request body-size limit, rate limit, concurrency control
or production deployment acceptance. See the [OIDC walkthrough](OIDC_API_AUTHENTICATION.md),
[API guide](API_WALKTHROUGH.md), [capability ledger](CAPABILITY_LEDGER.json)
and [promotion gates](CAPABILITY_GATES.md). See [CONTRACTS](../CONTRACTS.md)
and [STRUCTURE](../STRUCTURE.md).

## Change-location guide
| User request | Inspect first | Evidence |
| --- | --- | --- |
| Evaluate aggregate Census vintages | [census_evaluation.py](../../src/mirrormind/domains/retail/census_evaluation.py), [evaluation guide](CENSUS_VINTAGE_EVALUATION.md), [model card](model_cards/SYNTHETIC_CENSUS_VINTAGE_EVALUATION.md) | [unit regressions](../../tests/unit/test_census_vintage_evaluation.py) and [CLI integration](../../tests/integration/test_census_vintage_evaluation_cli.py) prove fixed horizons, period-close and revision chronology, context-independent exact arithmetic, unanchored-revision abstention, bounded finite metric conversion and synthetic split replay; no source rights, empirical skill or production use |
| Change versioned scenario data | `core/contracts.py`, `api/routes/scenarios.py` | `tests/unit/test_contracts.py`, `tests/integration/test_api.py` |
| Define a reviewable decision result | [`core/decision_trace.py`](../../src/mirrormind/core/decision_trace.py), [result walkthrough](DECISION_TRACE_RESULT.md) | [synthetic contract tests](../../tests/unit/test_decision_trace.py) cover v1 input/reference bounds and review chronology; M1F-02 v2 binds selected-engine/parity evidence and rejects production instants after trace creation; timestamps remain caller-declared logical metadata, with no authenticated producer, trusted engine attestation, public engine API or action execution |
| Retrieve and evaluate locally scoped fictional evidence | [`modules/retrieval/index.py`](../../src/mirrormind/modules/retrieval/index.py) and [`modules/retrieval/evaluation.py`](../../src/mirrormind/modules/retrieval/evaluation.py), [M2 walkthrough](M2_EVIDENCE_RETRIEVAL.md) | [M2-01 scope/citation regressions](../../tests/unit/test_evidence_retrieval.py), [M2-02 metric/lineage/scope regressions](../../tests/unit/test_evidence_retrieval_evaluation.py) and [query/evaluation CLI replays](../../tests/integration/test_m2_evidence_retrieval_cli.py) plus [evaluation CLI regression](../../tests/integration/test_m2_evidence_retrieval_evaluation_cli.py); synthetic metrics only, caller scope is not authenticated authorization, no public route |
| Evaluate UCI-shaped product-day observations | [`uci_event_time.py`](../../src/mirrormind/domains/retail/uci_event_time.py), [event-time research guide](M1_UCI_EVENT_TIME_RESEARCH.md) | [`test_uci_event_time.py`](../../tests/unit/test_uci_event_time.py) and [`test_uci_event_time_cli.py`](../../tests/integration/test_uci_event_time_cli.py) exercise synthetic coverage, cohort, holdout, metrics and redaction; no real source rights, snapshot completeness or point-in-time availability |
| Select an aggregate Census vintage before a target release | [`census_vintages.py`](../../src/mirrormind/domains/retail/census_vintages.py), [adapter walkthrough](CENSUS_VINTAGE_ADAPTER.md), [research protocol](CENSUS_ALFRED_VINTAGE_PROTOCOL.md) | [`test_census_vintages.py`](../../tests/unit/test_census_vintages.py) exercises the strict date cutoff, publication-after-reference-month lower bound, first-estimate/revision chronology, per-month latest release, ambiguity rejection, missing-period preservation and unverified receipt using generated records; no source parser, bytes, rights, completeness or forecast scoring |
| Produce an end-to-end synthetic retail comparison | [`synthetic_decision_workflow.py`](../../src/mirrormind/domains/retail/synthetic_decision_workflow.py), [M1F-02 walkthrough](M1_RETAIL_SYNTHETIC_DECISION_WORKFLOW.md) | [`test_synthetic_decision_workflow.py`](../../tests/unit/test_synthetic_decision_workflow.py), API/default CLI test double plus explicit CLI WorldKernel engine regression with linked selected output and parity records; no source authorization, empirical forecast, authenticated review, public transport controls or writes |
| Map a retail scenario to WorldKernel v1 | [`worldkernel_mapping.py`](../../src/mirrormind/modules/simulation/worldkernel_mapping.py), [mapping walkthrough](WORLDKERNEL_MAPPING_WALKTHROUGH.md) | [strict synthetic mapping tests](../../tests/unit/test_worldkernel_mapping.py) cover revalidation of mutable scenarios and the lower scenario/operator run ceiling; no engine import or execution |
| Execute the M1 policy comparison in WorldKernel | [`worldkernel_policy_world.py`](../../src/mirrormind/domains/retail/worldkernel_policy_world.py), [`worldkernel_policy_gateway.py`](../../src/mirrormind/modules/simulation/worldkernel_policy_gateway.py), [M1E-04 guide](WORLDKERNEL_POLICY_WORLD.md) | Synthetic mapper/state/parity regressions plus exact-pin engine and CLI integration tests; no real data, forecast validity, hostile-code isolation or HTTP execution |
| Change health/capabilities | `api/routes/system.py`, `api/app.py` | `tests/integration/test_api.py` |
| Respond to a challenged remote head request (G-01) | [`modules/evidence/remote_fence_head_service.py`](../../src/mirrormind/modules/evidence/remote_fence_head_service.py), [service walkthrough](REMOTE_FENCE_HEAD_SERVICE.md) | [Generated-key protocol tests and G-03 loopback HTTPS integration](../../tests/unit/test_atomic_governed_publisher.py); test-only local listener, no production HTTP route, persistent store or independent authority |
| Add simulation execution | `modules/simulation/gateway.py`, `core/contracts.py` | New adapter/contract tests; separate WorldKernel integration review |
| Stage and inspect local CSV structure | [`modules/evidence/snapshots.py`](../../src/mirrormind/modules/evidence/snapshots.py), [staging guide](M1_LOCAL_CSV_STAGING.md) | [unit](../../tests/unit/test_evidence_snapshots.py) and [fixture integration](../../tests/integration/test_local_snapshot_flow.py) tests; no authorization |
| Prepare a source review packet (not approval) | [`modules/evidence/intake_review.py`](../../src/mirrormind/modules/evidence/intake_review.py), [guide](SOURCE_INTAKE_REVIEW.md) | [synthetic unit tests](../../tests/unit/test_source_intake_review.py); binds staged byte digest and opaque review references; never grants ingestion |
| Compose local retail evidence preflight | [`domains/retail/evidence_flow.py`](../../src/mirrormind/domains/retail/evidence_flow.py), [M1 guide](M1_SYNTHETIC_EVIDENCE_FLOW.md), [scoped change request](changes/M1B_02_SYNTHETIC_EVIDENCE_FLOW.md) | [integration tests](../../tests/integration/test_retail_evidence_flow.py); CSV as-of rows use caller-declared dates, UCI checks require explicit calendar/release tuples, and receipts are aggregate-only; no source authorization |
| Evaluate a prepared retail evidence flow | [`domains/retail/evaluation_flow.py`](../../src/mirrormind/domains/retail/evaluation_flow.py), [M1 evaluation guide](M1_RETAIL_SYNTHETIC_EVALUATION.md), [fixed synthetic CLI](../../examples/m1_retail_synthetic_evaluation.py) | [integration tests](../../tests/integration/test_retail_synthetic_evaluation.py) prove fixed split, matched-origin statuses, mutation resistance and sanitized receipts on a generated fixture; no authenticated source, empirical performance or HTTP evaluation endpoint |
| Audit fictional retail residual uncertainty | [`domains/retail/residual_envelope.py`](../../src/mirrormind/domains/retail/residual_envelope.py), [uncertainty guide](RETAIL_RESIDUAL_ENVELOPE.md), [M1D-01 change request](changes/M1D_01_DISJOINT_UNCERTAINTY_HOLDOUT.md) | [unit regressions](../../tests/unit/test_retail_residual_envelope.py) verify fixed disjoint target windows, as-of release eligibility, abstention, numerator/denominator and an independent test oracle; results remain uncalibrated and source-unverified |
| Compare retail replenishment policies on paired fictional demand | [`domains/retail/policy_simulation.py`](../../src/mirrormind/domains/retail/policy_simulation.py), [M1 policy simulation guide](M1_RETAIL_POLICY_SIMULATION.md), [synthetic CLI](../../examples/m1_retail_policy_test_double.py) | [unit tests](../../tests/unit/test_retail_policy_simulation.py) and [CLI integration test](../../tests/integration/test_retail_policy_simulation_cli.py) prove local determinism, paired streams and bounded sensitivity only; no trained forecast, actual engine, recommendation or authorization |
| Atomically apply current operator policy to local checkpoint publication (not external authority) | [`modules/evidence/atomic_governed_publisher.py`](../../src/mirrormind/modules/evidence/atomic_governed_publisher.py), [guide](ATOMIC_GOVERNED_PUBLISHER.md) | [signed revocation/race tests](../../tests/unit/test_atomic_governed_publisher.py); opt-in single new SQLite file, real identity/currentness missing |
| Record dual-admin operator key policy (not publisher enforcement) | [`modules/evidence/operator_governance.py`](../../src/mirrormind/modules/evidence/operator_governance.py), [policy guide](OPERATOR_GOVERNANCE.md) | [synthetic dual-admin and rollback tests](../../tests/unit/test_operator_governance.py); separate SQLite, no atomic policy+publication integration |
| Retain signer-gated local witness publication metadata (not a live authority) | [`modules/evidence/local_checkpoint_publisher.py`](../../src/mirrormind/modules/evidence/local_checkpoint_publisher.py), [guide](LOCAL_CHECKPOINT_PUBLISHER.md) | [synthetic operator and CAS tests](../../tests/unit/test_local_checkpoint_publisher.py); distinct key roles and local SQLite, no authenticated current head |
| Verify supplied witness receipt succession (no live authority) | [`modules/evidence/authority_transcript.py`](../../src/mirrormind/modules/evidence/authority_transcript.py), [guide](AUTHORITY_TRANSCRIPT.md) | [synthetic handoff and outage tests](../../tests/unit/test_authority_transcript.py); external start/end fences, witness keys and current head not implemented |
| Compare separately signed review-head checkpoint (no live authority) | [`modules/evidence/head_checkpoints.py`](../../src/mirrormind/modules/evidence/head_checkpoints.py), [guide](SIGNED_HEAD_CHECKPOINTS.md) | [fictional replay and rollback tests](../../tests/unit/test_head_checkpoints.py); signer keys and high-water are caller supplied, never authorize source use |
| Persist local signed review history across restarts (not an authority) | [`modules/evidence/sqlite_review_registry.py`](../../src/mirrormind/modules/evidence/sqlite_review_registry.py), [guide](SQLITE_REVIEW_REGISTRY.md) | [synthetic recovery/concurrency tests](../../tests/unit/test_sqlite_review_registry.py); local SQLite transactions only, no trusted external head or authorization |
| Coordinate signed reviews within one process (not an authority) | [`modules/evidence/local_review_registry.py`](../../src/mirrormind/modules/evidence/local_review_registry.py), [local registry guide](LOCAL_REVIEW_REGISTRY.md) | [adversarial tests](../../tests/unit/test_local_review_registry.py); lost on restart, never authorizes source usage |
| Verify signed source-review metadata (not authorization) | [`modules/evidence/review_decisions.py`](../../src/mirrormind/modules/evidence/review_decisions.py), [signatures/expiry guide](SIGNED_SOURCE_REVIEW.md) | [synthetic tests](../../tests/unit/test_signed_source_review.py); reviewer public keys and current head are externally supplied, not managed in MirrorMind |
| Project offline UCI-shaped retail rows | [`domains/retail/uci_transactions.py`](../../src/mirrormind/domains/retail/uci_transactions.py), [source guide](UCI_RETAIL_PROJECTION.md) | [unit](../../tests/unit/test_uci_retail_projection.py) and [integration](../../tests/integration/test_uci_retail_projection_flow.py) tests on invented rows only; **no as-of availability assertion** |
| Read and validate a bounded UCI-shaped XLSX file offline | [`uci_workbook.py`](../../src/mirrormind/domains/retail/uci_workbook.py), [`uci_xlsx_xml.py`](../../src/mirrormind/domains/retail/uci_xlsx_xml.py), [source guide](UCI_WORKBOOK_READER.md) | [unit](../../tests/unit/test_uci_workbook.py) and [integration](../../tests/integration/test_uci_workbook_flow.py) fixtures prove duplicate-coordinate/scalar rejection, selected-cell type/number validation, mixed-payload rejection in both scans, rich-text compatibility and excluded `Description` privacy; the one approved source attempt stopped above 250,000 product-day groups with no projection or metric |
| Introduce real evidence connectors/RAG | [ARCHITECTURE](../ARCHITECTURE.md), [SECURITY](../SECURITY.md), [data card](DATASET_CARD_TEMPLATE.md) | Separate source-specific permission/provenance tests required |
| Evaluate local staged rolling baselines | [`modules/forecasting/baselines.py`](../../src/mirrormind/modules/forecasting/baselines.py), [method guide](M1_STAGED_ROLLING_BASELINES.md) | [unit](../../tests/unit/test_staged_rolling_baselines.py) and [integration](../../tests/integration/test_staged_rolling_flow.py) tests on invented data only |
| Introduce real forecasting service | [RETAIL_MVP](../RETAIL_MVP.md), [ROADMAP](../ROADMAP.md) | Approved snapshot, locked independent holdout, calibrated risk and serving/permission tests |
| Run bounded local tool orchestration | [`modules/agents/orchestrator.py`](../../src/mirrormind/modules/agents/orchestrator.py), [`modules/agents/registry.py`](../../src/mirrormind/modules/agents/registry.py), [M2-03 walkthrough](M2_TOOL_ORCHESTRATION.md) | [unit regressions](../../tests/unit/test_bounded_tool_orchestration.py) and [CLI integration](../../tests/integration/test_m2_tool_orchestration_cli.py) cover static tools, plain-data revalidation against Pydantic `model_copy(update=...)` bypasses, call/turn/byte limits, immutable registry, sanitized refusals, injection resistance and citation membership; scripted provider only, no route, live provider, semantic entailment or action authority |

## M4 candidate — planned, not implemented

The owner selected a synthetic maintenance workflow as the second reference
domain. The proposal is [M4-01](changes/M4_01_SYNTHETIC_MAINTENANCE_SELECTION.md).
No domains/maintenance/ package, maintenance API, real-source adapter,
forecast, simulation or capability exists yet. core/contracts.py and
modules/simulation/gateway.py are generic envelopes; the current
WorldKernel mapping and M1 workflow remain retail-specific. M4-02 is planned
behind its documented backlog dependencies and must not relax the existing
allowlist or introduce a core-to-domain import.

## Non-negotiable boundaries
- General-purpose decision platform; retail is the first reference domain, not a hard-coded limitation.
- Keep **observed evidence**, **forecast estimates** and **simulated counterfactuals** conceptually separate.
- No core dependency on WorldKernel. Integrate through an optional, versioned simulation gateway.
- Keep the local synthetic retail test double separate from the actual WorldKernel adapter and from forecast quality claims.
- Preserve permission provenance and human review; don't claim live agents, RAG, forecasting, connectors or simulations until implemented and tested.
- An interface alone does not establish functioning integration.

See [ARCHITECTURE](../ARCHITECTURE.md), [DECISIONS](../DECISIONS.md), [ROADMAP](../ROADMAP.md), [STRUCTURE](../STRUCTURE.md).
## Current local evidence staging path

Trusted local caller -> `stage_csv_snapshot(bytes, expected_sha256)`
-> strict UTF-8 CSV/date/duplicate validation ->
`StagedSnapshot` (in memory, explicitly **not authorized**) ->
`available_as_of(..., origin_on)` filters by both
event and declared publication time. The result
contains original observations and **must not**
be returned through an unauthenticated public endpoint.

This code neither obtains source permission nor calls
WorldKernel, an LLM, a data connector or persistent storage.

## Current offline one-step baseline path

Trusted caller -> local `stage_csv_snapshot`
-> `StagedSnapshot` (explicitly *not authorized*)
-> `backtest_staged_snapshot` for one series and
retrospective cutoff -> per-origin `available_as_of`
-> two fixed one-step estimates -> only matched scored
origins and explicit abstentions. This is **not**
a general forecasting endpoint, configured data
connector or real-world decision engine.

## Experimental retail transaction projection (not an HTTP route)

Trusted caller's **already supplied** UCI-shaped
row mappings -> `domains/retail/uci_transactions.py`
-> strict InvoiceNo/StockCode/Quantity/InvoiceDate
validation -> nonpositive and cancellation accounting
-> immutable daily positive-line units **without**
CustomerID, InvoiceNo, Description, price or
publication time. The input's extra fields must
not become output fields. Missing day is **not**
zero demand.

The output cannot go directly into the
generic as-of staging/forecasting pipeline:
UCI `InvoiceDate` is **event time**, not
verified first availability. A separate licensed,
reviewed source-adapter and publication policy
are required. See [UCI source review](datasets/UCI_ONLINE_RETAIL_SOURCE_REVIEW.md).

## Optional UCI-shaped workbook edge (not an API endpoint)

Trusted caller already opens a selected local XLSX
-> `read_uci_workbook` reads bounded compressed
bytes, checks digest/ZIP metadata/sheet/schema ->
passes only `InvoiceNo`, `StockCode`,
`Quantity`, `InvoiceDate` through the
existing bounded retail projection ->
returns a non-authorized digest-coupled
positive-line product/day receipt.

The original UCI source is **not** downloaded
or automatically trusted. Customer and invoice
fields may be parsed inside the workbook library
but are not forwarded to the retail projection.
Event date is still not proven publication
date, so no direct historical forecast
or WorldKernel scenario input is authorized.

## Aggregate monthly vintage selection (synthetic preparation only)

Caller-supplied normalized records ->
`select_census_vintage_as_of(records, series_id, target_release_on)` ->
strict metadata and period-close validation -> reject releases dated inside
or before their `reference_month` -> exclude records where
`published_on >= target_release_on` -> choose the latest remaining record
per `reference_month` -> `CensusVintageView` with release IDs and digest
strings. Empty months remain absent. A date-only same-day publication is
ambiguous and rejected; the selector never uses row order to resolve it.

The selector is a pure in-memory adapter against fictional records. It checks
digest syntax but cannot read source bytes, verify a Census/ALFRED manifest,
authenticate the actual release schedule or authorize ingestion. The
downstream synthetic evaluator is also local-only;
real source parsing, vintage archive verification, rights and empirical
evaluation remain blocked by B-01/B-02. See the
[adapter walkthrough](CENSUS_VINTAGE_ADAPTER.md),
[synthetic fixture card](datasets/SYNTHETIC_CENSUS_VINTAGES.md) and
[protocol](CENSUS_ALFRED_VINTAGE_PROTOCOL.md).

## Aggregate monthly vintage baseline evaluation (synthetic preparation only)

The [Census vintage evaluator](../../src/mirrormind/domains/retail/census_evaluation.py)
uses each predeclared date-only origin to select the latest visible monthly
vintage, then scores the target first estimate one, three and six reference
months ahead. It compares fixed lag-12 seasonal naive and trailing-12-month
mean baselines on identical eligible targets. Incomplete history, missing
labels and already-published targets abstain; no months are zero-filled.

The validation/holdout example builds a fictional series in memory and emits
metrics plus per-origin vintage fingerprints, publication dates, release IDs
and source digest strings. It omits values and predictions, keeps
authorization/forecast flags false, and cannot verify the caller-provided
snapshot strings. See the [evaluation guide](CENSUS_VINTAGE_EVALUATION.md),
[model card](model_cards/SYNTHETIC_CENSUS_VINTAGE_EVALUATION.md),
[synthetic example](../../examples/m1_census_vintage_evaluation.py) and
[regressions](../../tests/unit/test_census_vintage_evaluation.py).

## Offline combined-head fence — experimental, no authority service

The [integrated head-fence verifier](INTEGRATED_HEAD_FENCE.md) reads
the existing [atomic governed publisher](ATOMIC_GOVERNED_PUBLISHER.md)
through its transactional `snapshot` API. A caller supplies an
Ed25519-signed record covering the source packet, policy revision/head,
publication sequence/head and expiry, plus **separately** pinned
expected current sequence/digest and trusted signer public key.
Nothing is fetched, appended or used for publication admission:
the combined SQLite state remains a local evidence object, not a
globally trusted current state or legal ingestion entitlement.

## Optional dual-witness chain of combined heads (MM-M1b)

The [experimental transcript verifier](INTEGRATED_FENCE_TRANSCRIPT.md)
takes caller-pinned anchors and latest hashes, validates a bounded
sequence of authority-signed integrated-state fences with two separately
configured Ed25519 witness signatures per transition, and calls the
existing combined-state SQLite verifier only for the final head.
The [fork classifier](INTEGRATED_FENCE_TRANSCRIPT.md) can report two
supplied valid competing successors. No external witness node or
current-head discovery service is deployed; neither verifier is a
publisher, forecast engine or permission authority.

## Bounded separate local checkpoint registry

The [local signed integrated-fence registry](LOCAL_INTEGRATED_FENCE_REGISTRY.md)
is an opt-in **second local SQLite file** next to, not within, the
existing [atomic publisher](ATOMIC_GOVERNED_PUBLISHER.md).
It persists fully signed [dual-witness transition JSON](INTEGRATED_FENCE_TRANSCRIPT.md)
and stores a packet/roster/schema marker; every read replays signatures
and each append takes a registry-only `BEGIN IMMEDIATE` lock and
verifies terminal publisher state. A publisher-only coherent backup
restore becomes detectable if the registry is intact. No independent
server, backup custodian, distributed transaction, signer identity
or legally authorized source processing was created.

## MM-M1b experimental challenged remote current-head reader

The [remote head client](REMOTE_FENCE_HEAD_CLIENT.md) is a narrow
optional **outbound HTTPS read** adapter with a random per-request
nonce, fixed DNS endpoint, standard TLS validation and a
domain-separated Ed25519 service signature. It binds exact
source-review declaration/snapshot and compares the returned
sequence/digest with [the separate local signed-fence registry](LOCAL_INTEGRATED_FENCE_REGISTRY.md),
which verifies the [governed publisher](ATOMIC_GOVERNED_PUBLISHER.md).
The code neither deploys an external service nor certifies its
administrative independence, durable latest-state operation, key
custody or honesty. This network read does not grant any access
rights or alter publisher transactions.

The [G-01 responder](REMOTE_FENCE_HEAD_SERVICE.md) provides an in-process
implementation of the existing response contract through a read-only store
`Protocol`. It shares canonicalization with the client, but no production
transport, persistence, authentication or independent administration is
implemented. G-03 exercises the existing urllib reader against that responder
through a test-only TLS listener bound to an ephemeral loopback port. The
fixture generates its own CA and maps only the fictional service hostname
locally; production endpoint validation and certificate verification remain
unchanged. This proves the local client/server path, not a deployed or
independently operated authority.

## Standalone M1 examples — adjacent-date invariant

The [as-of rolling example](../../examples/m1_asof_rolling_backtest.py)
parses and sorts event dates before evaluating rolling origins. Its private
`_require_contiguous_days` helper checks ordered neighbors with
`itertools.pairwise`; a calendar gap raises the existing fail-closed error
before any forecasts are scored. The helper does not synthesize a date or
count. Python 3.11 is the declared minimum, and `pairwise` preserves the
previous `zip(days, days[1:])` boundaries for empty, singleton and longer
lists. The standalone observation preflight and earlier rolling baseline
remain unchanged apart from import cleanup. Unit and CLI references are
listed in the [repository atlas](REPOSITORY_ATLAS.md); see the [as-of method
guide](M1_ASOF_ROLLING_EVALUATION.md) for evaluation semantics.

This is a local synthetic example, not an API path or source adapter. A
contiguous sequence of declared dates proves neither original publication
availability nor source permission.

## Experimental offline portfolio report

The [report generator](PORTFOLIO_DEMO.md) calls the existing synthetic decision workflow and embeds its exact result in a new local HTML file. Optional `--agent-preview` reuses the bounded M2-03 scripted provider and fixed tools with matching request values, then embeds the minimized report and digest-linked untrusted draft separately. The page handles explicit history abstention before reading success-only fields. Browser interactions only select precomputed cases; no new server route, live provider, external dependency or production claim.

The synthetic retail workflow reuses its generated XLSX bytes within one
request only. The two release audits and reader invocations remain separate;
see [the M1F-02 walkthrough](M1_RETAIL_SYNTHETIC_DECISION_WORKFLOW.md).

The experimental local BM25 index performs binary lookups on immutable sorted
frequency tables for query terms only. It retains the original corpus-wide
statistics and scope-first build; see [M2 retrieval](M2_EVIDENCE_RETRIEVAL.md).

The compact local retrieval index retains total token counts and sorted
term frequency/first code-point offset triples, not every token occurrence.
The original excerpt selection is equivalent to the minimum first offset
among matching terms. See [M2 retrieval](M2_EVIDENCE_RETRIEVAL.md).

### Census descriptive companion (M1C-04 experimental)

`evaluate_census_vintage_descriptive` shares the existing scoring pass
and adds matched absolute loss rows plus a complete report fingerprint.
The original v2 entrypoint does not expose those rows. No API, persistence,
inference or authority changes. See [evaluation](CENSUS_VINTAGE_EVALUATION.md).

### Experimental predeclared Census split
The local [schedule wrapper](../../src/mirrormind/domains/retail/census_split.py)
checks a caller-retained fingerprint and target/publication embargo before
calling the descriptive evaluator. No trusted registration or holdout lock
is asserted. See [evaluation guide](CENSUS_VINTAGE_EVALUATION.md).

### Experimental Census experiment commitment
The [pure contract](../../src/mirrormind/domains/retail/census_experiment.py)
binds normalized manifest, schedule, protocol and declared code revision,
executes the split wrapper and compares complete canonical receipt bytes
on explicit replay. It neither persists nor attests execution.

### Experimental Census experiment journal
The [SQLite adapter](../../src/mirrormind/domains/retail/census_experiment_journal.py)
calls the pure commitment and replay contract, writes only identity metadata
and result digests, and rechecks the registered spec in a transaction after
replay. No API or independent trust authority. See
[Census evaluation guide](CENSUS_VINTAGE_EVALUATION.md).

### Fictional Census research runner
The [local CLI](../../examples/m1_census_research_runner.py) connects
a generated fixture, commitment, split evaluation and journal replay.
It emits deterministic summary JSON, not an external service or authority.
See [evaluation guide](CENSUS_VINTAGE_EVALUATION.md).

### Fictional research observatory
The [static HTML generator](../../examples/m1_census_research_observatory.py)
renders the runner's freshly replayed synthetic summary. No external
report input, service, new storage or authority.

### Closed fictional scenario catalog
The [runner](../../examples/m1_census_research_runner.py) generates four
fixed value sequences with the same temporal schedule. Each normalized
manifest binds its scenario to a distinct experiment commitment. The
[observatory](../../examples/m1_census_research_observatory.py) displays
the selected scenario. No new core models or authority.

### Comparative fictional observatory
The [observatory](../../examples/m1_census_research_observatory.py) also
supports an explicit all-catalog mode with independent scenario receipts,
per-split comparison tables and separate provenance. Temporary journal,
no persistent history or new core contracts.

### Fictional experiment history
The [history example](../../examples/m1_census_research_history.py)
renders a bounded read-only snapshot from
[census_experiment_journal.py](../../src/mirrormind/domains/retail/census_experiment_journal.py).
An explicit selected receipt may be reproduced by the current evaluator;
no default scoring, admission, historical runtime attestation or new schema.

### Fictional sensitivity grid
The [sensitivity example](../../examples/m1_census_research_sensitivity.py)
prepares a fixed one-factor grid, deduplicates the shared zero baseline,
executes and replays the existing experiment contract and emits separate
per-horizon summaries. Temporary journal; no model or API change.

### Experimental five-model comparison
The [pure model library](../../src/mirrormind/domains/retail/census_models.py)
adds persistence, seasonal drift and linear trend to the original methods
in a separate validation-only comparison and canonical replay contract.
The [example catalog](../../examples/m1_census_model_comparison.py)
includes a fixed validation break. No changes to legacy receipts or journal.

### Experimental discrete probability core
The [pure probability module](../../src/mirrormind/domains/retail/census_probability.py)
provides bounded canonical mass functions, integer convolution and
Markov propagation, exact quantiles and scores. No connection to
provider dispatch, source ingestion, legacy evaluation or persistence.

### Fixed fictional probabilistic study
The [study example](../../examples/m1_census_probability_study.py)
uses the discrete probability core with a committed fixed design,
exact aggregate scores and streaming event transcript digests.
Explicit complete receipt replay; no journal, API or new authority.

### Fictional probabilistic observatory
The [offline report](../../examples/m1_census_probability_observatory.py)
renders freshly replayed fixed probability study summaries and fixed
example distributions. No new core contracts, API, storage or authority.

### Experimental bivariate probability core
The [pure joint module](../../src/mirrormind/domains/retail/census_bivariate.py)
adds bounded exact two-axis PMFs, convolution, marginal projections and
joint scoring without modifying the univariate protocol. No connection
to data ingestion, provider dispatch, learned models or persistence.

### Fictional bivariate study
The [bivariate study](../../examples/m1_census_bivariate_study.py)
uses the exact joint core, fixed counter-hash scenarios, matched
marginals, exact joint scores and full local receipt replay. No new
API, persistence, source or authority.

### Multivariate research observatory
The [offline bivariate report](../../examples/m1_census_bivariate_observatory.py)
renders fixed-study metrics after full replay and regenerates fixed
joint and marginal examples. No new API, storage or authority.

### Experimental paired-state Markov engine
The [joint Markov module](../../src/mirrormind/domains/retail/census_joint_markov.py)
computes bounded conditional cumulative joint distributions from caller
supplied transition schedules. It reuses the bivariate PMF contract,
without changing existing independent-in-time convolution, API,
persistence or authority.

### Fixed temporal estimators
The [temporal model module](../../src/mirrormind/domains/retail/census_temporal_models.py)
fits four bounded candidate matrices from observed paired states and
passes each to exact joint Markov propagation. It neither selects
a model nor changes source ingestion, API, persistence or authority.

### Fictional temporal study
The [temporal study](../../examples/m1_census_temporal_study.py)
combines fixed paired-state estimation, exact Markov propagation and
replayed fictional joint scoring. No ingestion, API, journal or authority.

### Dynamic network observatory
The [offline temporal report](../../examples/m1_census_temporal_observatory.py)
renders a replayed fixed temporal study and conditional transition,
joint and marginal examples. No new API, persistence or authority.

### Experimental three-axis engine
The [network3 module](../../src/mirrormind/domains/retail/census_network3.py)
provides exact bounded joint and bijective-lineage propagation with
a common immutable integer PMF contract. It does not change existing
bivariate modules, API, persistence, ingestion or authority.

### Experimental local parent estimators
The [network structure module](../../src/mirrormind/domains/retail/census_network_structure.py)
estimates local parent posteriors, fixed graph candidates and
one-step predictive averages, reusing the three-axis matrix/PMF
contracts without changing ingestion, API, storage or authority.

### Persistent Bayesian prediction
The [bounded engine](../../src/mirrormind/domains/retail/census_network_bayes.py)
integrates hypothetical paths under persistent uncertain graph/parameter
assumptions. The [fixed study](../../examples/m1_census_network_bayes_study.py)
compares frozen means, MAP and oracle with local replay.
No ingestion, storage, API or authority.

### Modular exact posterior queries
The [modular engine](../../src/mirrormind/domains/retail/census_modular.py)
consolidates bounded exact subset prediction across explicitly
partitioned binary axes and candidate ports. No new API or storage.

### Modular posterior sampling
The [sampling engine](../../src/mirrormind/domains/retail/census_modular_sampling.py)
uses the exact modular query's priors and declared scopes for bounded
empirical subset distributions and finite-look event precision.
No automatic fallback, external API, storage or action authority.

### Modular mechanism replacements
The [intervention engine](../../src/mirrormind/domains/retail/census_modular_interventions.py)
adds explicit model-implied schedules and paired event contrasts to
the bounded modular posterior engines. No API, storage or authority.

### Supplied structural counterfactuals
The [counterfactual engine](../../src/mirrormind/domains/retail/census_counterfactual.py)
computes exact retrospective conditional alternatives and bounded
response-type sensitivity for supplied synthetic graphs. No API,
storage, learned causal mechanism or operational authority.

### Modular candidate port evidence
The [port learning engine](../../src/mirrormind/domains/retail/census_port_learning.py)
shares the exact modular scope and local priors to estimate
candidate dependency inclusion probabilities. No admission or API.

### Experimental modular reset mixture
The [adaptive engine](../../src/mirrormind/domains/retail/census_modular_adaptive.py)
shares the modular candidate scope and local evidence, mixing fixed
reset hypotheses independently per child. Separate experimental
entry point, no default replacement, API, storage or authority.

### Offline synthetic world observatory
The [World Observatory](../../examples/m1_census_world_observatory.py)
is a fixed local example combining the modular engines and a separate
supplied structural SCM into canonical JSON and static HTML. No
new API, storage schema, external data or action authority.

### Configurable synthetic world laboratory
The [World Laboratory](../../examples/m1_census_world_lab.py)
is a separate bounded example with a local JSON mode and optional
loopback-only browser form. It reuses existing exact and sampled
engines, with no core service API or storage schema changes.

### Synthetic temporal observatory
The [temporal example](../../examples/m1_census_world_timeline.py)
combines existing engines across seven fixed origins per path.
Separate prospective issuance and retrospective target scoring.
No core service, persistence or authority changes.

### Matched synthetic hypotheses
The [hypothesis example](../../examples/m1_census_world_hypotheses.py)
combines fixed, sparse, balanced and experimental adaptive hypotheses
in matched one-step synthetic evaluation. Separate privileged oracle,
no production model selection, API or storage change.

### Locked synthetic stress evaluation
The [stress example](../../examples/m1_census_world_validation.py)
evaluates unchanged hypotheses under fresh synthetic independent,
cross, double-shift and common-shock fixtures. No core API or storage.

### Shared-innovation predictive research
The [shared-innovation engine](../../src/mirrormind/domains/retail/census_shared_innovations.py)
mixes one-step joint error laws with exactly preserved marginals.
Separate exploratory entry point; no dynamic SCM or action authority.

### Disjoint innovation partition research
The [partition engine](../../src/mirrormind/domains/retail/census_innovation_partitions.py)
adds a separate one-step joint predictive law with exact
marginal invariance, canonical partitions and pair evidence.
No dynamic SCM, causal or operational authority.

### Joint predictive partition and intensity research
The [intensity engine](../../src/mirrormind/domains/retail/census_innovation_intensity.py)
extends the disjoint partition posterior with one common mixing
intensity. Separate bounded one-step predictive law; no core API,
dynamic SCM or operational authority.

### Structured marginal research
The [structured marginal engine](../../src/mirrormind/domains/retail/census_structured_marginals.py)
is an exploratory exact one-step mixture of context-table and
compact response families. No default model, API, dynamic SCM
or authority changes.

### Joint predictive family and partition
The [joint family engine](../../src/mirrormind/domains/retail/census_joint_family.py)
combines two existing marginal predictors with fixed partition
laws using exact conditional prequential evidence. Separate
one-step exploratory API, no dynamic SCM or authority changes.

### Frozen predictive dynamics
The [frozen engine](../../src/mirrormind/domains/retail/census_frozen_dynamics.py)
extends bounded joint family-partition inference with fixed-evidence
finite-state propagation. Separate research API, no production
or causal authority. The structured marginal helper evaluates
a supplied current state without modifying the training window.

### Issue #118 P3-C joint lag-structure and intensity research
The frozen experiment at
[`scripts/research/issue118_p3c.py`](../../scripts/research/issue118_p3c.py)
is outside `src/` and has no runtime, API, capability-ledger or default-model
consumer. It imports existing estimators from `census_port_learning`,
`census_innovation_partitions`, `census_innovation_intensity` and
`census_shared_innovations` only as matched comparison baselines. Its local
candidate enumerates at most three lagged parents per output axis, compares
context-table and signed-copy/parity families, updates exact Beta-Bernoulli
evidence, then multiplies six conditional marginals into a 64-state one-step
law. That factorization assumes independent same-step residuals.

`generate_path` and `oracle_joint_law` define deterministic synthetic truth;
`forecast_at_origin` exposes only the prefix before each target; `fit_node`
and `fit_joint_family` produce the candidate posterior and PMF; metric helpers
compare each law with the exact conditional oracle; `run_experiment` and
`canonical_json` emit aggregate-only output. Tests pin prior normalization,
exact evidence, temporal cutoffs, PMF invariants, sparse oracle handling and
canonical cyclic parent identity. The [protocol](changes/M1C_04_ISSUE_118_P3C.md)
and [model card](model_cards/ISSUE_118_P3C_SYNTHETIC.md) preserve the complete
scenario tables, invalid runs and failure boundary. This synthetic result is
not a real forecast, causal graph, production capability or promotion.

### Experimental complete joint pool
The [joint pool](../../src/mirrormind/domains/retail/census_joint_pool.py) accepts
four already-issued complete binary joint PMFs, distinct from the existing
[exact two-family predictor](../../src/mirrormind/domains/retail/census_joint_family.py).
`issue_joint_pool` forms a convex pool using an immutable
`JointPoolState`; `observe_joint_pool` validates that issuance and returns
the next state using equal, cumulative or fixed-share weighting. It is not
wired to an API, existing predictor, WorldKernel or decision workflow.
See the [change request](changes/M1C_04_CENSUS_JOINT_POOL.md) for the
48-update bound and caller-owned chronology.

The [four-expert composition](../../src/mirrormind/domains/retail/census_joint_experts.py)
now supplies four ordered joint laws from a bounded 48-state history using
existing exact intensity fitting. Its 24 prequential updates exclude the
next target. It has no persistent ensemble weights; use the separate joint
pool for weighting and keep time binding in a future caller.

The [chronological sequence runner](../../src/mirrormind/domains/retail/census_joint_sequence.py)
fits the four experts once per observed cutoff and shares their laws among
the three pool strategies. It records each issuance before updating on
that index's target, ending with an unscored next-state prediction.
No actual timestamp provenance, persistent state or multi-step simulation.

The [exact PMF-only fit](../../src/mirrormind/domains/retail/census_joint_exact.py)
serves the four experimental experts using integer-scaled likelihoods.
It preserves rational posterior predictive probabilities and omits unused
diagnostic fields. The full intensity diagnostic remains available unchanged.

The existing World Laboratory has a separate offline joint-pool
configuration mode. It uses a generated stable/shift sequence with
0-8 observed updates and reports observed one-step Brier scores,
weights and final unscored PMFs. The browser and original modular
configuration paths are unchanged; no API or deployment.

### Experimental frozen joint trajectories
The [frozen trajectory predictor](../../src/mirrormind/domains/retail/census_joint_trajectory.py)
is an experimental opt-in library path in PR #120. It freezes observed P3
pool weights and partition/intensity posteriors, evaluates the four marginal
experts at hypothetical input states, and enumerates complete paths for up
to five transitions on two or three axes. It returns float64 path, terminal
and projected cumulative laws. Explicit semantics distinguish redrawn,
expert-persistent and full-persistent identity. No simulated outcome is
training evidence. See the [technical and learning walkthrough](CENSUS_JOINT_TRAJECTORY.md)
and [change request](changes/M1C_04_CENSUS_JOINT_TRAJECTORY.md).

A separate offline World Laboratory trajectory mode accepts a bounded
synthetic configuration and reports the complete frozen future law and
projections. It generates only the observed prefix and leaves future
observations and scores null. No browser or API wiring.

### Joint structure/intensity recovery study
The offline [P4-E study runner](../../scripts/research/issue118_p4e.py)
generates six exact three-axis synthetic laws, then calls the existing
`fit_predictions` estimator on fixed 24-transition windows with oracle
marginals. It scores a separate synthetic 24-transition block against exact
generator expectations and compares joint fitting with fixed-strength,
independent and known-law references. The data flow ends in a compact JSON
summary and per-replicate JSONL report under
[`engineering evidence`](evidence/issue118_p4e_synthetic_recovery.json);
it is not imported by the product package and creates no API capability,
default selection or data-source access. See the
[diagnostic card](model_cards/ISSUE118_P4E_SYNTHETIC_RECOVERY.md) for results,
negative findings, reproduction and limitations.

P4-E offline report linkage: the research CLI derives the JSONL sibling
from the selected summary output path and records that sibling's basename
before serializing the summary. No runtime capability or model changes.

Frozen trajectory internals explicitly type the nested kernel rows and
alternative weighted-kernel mixtures; the public contract is unchanged.

## P5-INT-01 isolated experimental component

[Structural residual posterior](CENSUS_STRUCTURAL_RESIDUAL.md): observed binary history -> map/residual counts -> exact family likelihoods -> eight-state PMF and diagnostic masses. No inbound API or existing workflow caller; separate from P3/P4. P5-INT-02/03 compose this component below.

## P5-INT-02 experimental sequence

[Multiscale learner](CENSUS_STRUCTURAL_MULTISCALE.md): validated observed prefix -> four exact suffix fits -> complete joint pool -> actual issued target likelihood -> next weights. Final issuance unscored; no existing caller, API, default or persistence changes.

## P5-INT-03 dictionary pool

[Dictionary sequence](CENSUS_DICTIONARY_POOL.md): observed prefix -> parity/expanded/generic multiscale laws -> four complete-law pools -> issued target likelihood -> next family/hazard weights. Final row unscored. No API/default/persistence changes.

## P6-INT-01 experimental temporal context

[Temporal context posterior](CENSUS_TEMPORAL_CONTEXT.md) is an isolated caller-invoked pure fit: observed prefix -> lag contexts -> exact per-axis posterior -> factorized joint law. No existing runtime consumer or capability promotion.

## P6-INT-02 experimental structured temporal functions

[Structured temporal fit](CENSUS_TEMPORAL_FUNCTIONS.md): observed prefix -> context bitsets -> canonical function match counts -> exact per-axis posterior -> factorized joint law. No existing runtime consumer.

## P6-INT-03 experimental temporal pool

[Temporal pool](CENSUS_TEMPORAL_POOL.md) composes exact context and structured fits over observed suffixes, then convex window and expert mixtures. No API or existing runtime caller.

## Engineering validation path

The [local quality gate](LOCAL_QUALITY_GATE.md) runs ten checks on a
visible clean revision, including two typing checks and lock-input and
installed dependency consistency. Hosted CI retains full public tests
and coverage; repository quality retains typing and packaging/container
checks. Neither path changes runtime capabilities or authority.

## Exact temporal performance internals

[Temporal pool](CENSUS_TEMPORAL_POOL.md) prepares bounded rolling row
masks once per distinct window and shares them across its three experts.
The structured expert uses an exact grouped law-only calculation.
Standalone [context](CENSUS_TEMPORAL_CONTEXT.md) and
[function](CENSUS_TEMPORAL_FUNCTIONS.md) fits retain complete posteriors.
Shared [binary aliases](../../src/mirrormind/core/binary_types.py)
have no runtime validation or authority. No API, persisted schema,
model promotion or domain behavior changes.

## M3-01 local resource composition

[Resource authorization](changes/M3_01_RESOURCE_AUTHORIZATION_AND_JOB_HANDOFF.md) maps the trusted verified principal to an exact operator grant, tenant partition, filtered index and fixed permitted registry. Existing routes and offline CLI remain unchanged. No durable tenant authority or service exposure.

## M3-02 B2 local checkpoint

[M3-02](changes/M3_02_DURABLE_SYNTHETIC_JOBS.md) covers local fixed worker execution, bounded protocol, process-tree cleanup, monotonic deadline and fenced result persistence. The current local schema-v4 continuation validates every row and collection invariant—identity, idempotency, global/per-owner quotas, one-running limit and state/result/fence consistency—before store use, health, backup or restore. It provides a copy-only v3 migration, preserves source files and bounds SQLite backup lock handling to two seconds. No public route, arbitrary handler or operational acceptance is claimed. The prior published head passed the Ubuntu Python API tests, but no hosted run covers this local descendant; static Linux mypy does not execute subprocess cleanup.

The Windows-only native boundary is intentionally small: `_WindowsCtypesApi` exposes only the DLL loader and last-error function; `_WindowsMsvcrtApi` exposes byte-range locking and its two modes. Runtime guards prevent these adapters from being used on the wrong platform. This is a static portability correction; the Linux mypy target checks symbols and branches, not subprocess execution.

## M3-04 local operational boundary

The same internal `JobStore` validates the complete schema-v4 job and optional budget state before exposing aggregate counts through `health_snapshot()`, a bounded no-overwrite SQLite `backup_to()` operation or `restore_from()` to a new local path.
`LocalJobSupervisor` emits one
structured terminal event with a fixed outcome, attempt and bounded elapsed
time. Logs contain no job ID, issuer, subject, tenant, idempotency key,
payload, result, exception or secret. These methods have no HTTP route and do
not make a deployed monitor, distributed trace, encrypted backup or production
recovery guarantee. See [M3-04 operations and recovery](changes/M3_04_REDACTED_OPERATIONS_AND_RECOVERY.md).

## M3-03 budgets and M3-05 measurements

WorldKernel compute limits remain operator-owned and intersect with scenario run/timeout values. Separately, [`local_budgets.py`](../../src/mirrormind/api/local_budgets.py) and `JobStore` implement an opt-in schema-v4 local ledger for synthetic run/transition/time counters and explicitly supplied fake model-call/token usage. Reservations, retries, settlement, forfeiture, release and owner `(issuer, subject, tenant)`/tenant `(issuer, tenant)` lifetime caps share fenced SQLite transactions. The fixed worker makes no provider call; no billing evidence or production quota exists. See the [M3-03 ledger](changes/M3_03_SERVER_ENFORCED_BUDGETS.md).

The [M3-05 measurement protocol](changes/M3_05_LOCAL_SYNTHETIC_JOB_MEASUREMENT.md)
uses synthetic data and an ephemeral SQLite store. Measurement v2 reports concurrent submissions (up to four submitters), sequential worker latency/CPU and available memory, SQLite file/WAL/SHM bytes, exclusive-lock backup refusal, and synthetic lease-recovery elapsed time. The observations have no thresholds or SLO and do not expand approved limits or establish production capacity.

## M4-03 compatibility boundary

The [compatibility acceptance record](changes/M4_03_COMPATIBILITY_ACCEPTANCE.md) verifies the two default synthetic CLI paths independently of the opposite domain and optional engine; shared contracts remain unchanged. Only explicit retail mappings use the pinned worker. M3-05 and release acceptance remain separate.

## B-06 local preparation (unpublished)

The [B-06 preparation module](../../scripts/prepare_b06_qualification.py) composes fictional principals and explicit local ledger policy, and evaluates proposed numeric thresholds. No service or campaign entrypoint is added.

The preparation module now includes a bounded cgroup v2 snapshot decoder and monotonic interval helper. Neither reads the host nor launches a campaign; membership, ACLs, egress and enforced limits remain unverified.

## B-06 offline image preparation

The [B-06 offline image specification](changes/B06_OFFLINE_IMAGE_PREPARATION.md) separates build inputs from runtime evidence; its recipe has no API or campaign entrypoint.

## B-06 context validation (preparation only)

[B-06 context validator](../../scripts/validate_b06_build_context.py) is a read-only local preparation utility; source Git object and ZIP/RECORD checks emit a manifest with no build or campaign authority.

## B-06 builder isolation preparation

The [B-06 builder isolation planner](../../scripts/prepare_b06_builder_isolation.py) is a pure preparation utility. It models exact rule scope and rollback observations; no OS adapter, host settings change or build is available.

The [B-06 fictional journal](../../scripts/prepare_b06_isolation_journal.py) persists plan-bound preparation transitions; it emits no OS mutation or actual watchdog action.

[B-06 fake operation coordinator](../../scripts/prepare_b06_isolation_adapter.py) composes fictional rules and SQLite journal transitions; no privileged adapter or actual watchdog.

The [persistent fictional backend](../../scripts/prepare_b06_isolation_adapter.py) can be reopened by a separate process after the fixture parent reaps the controller. No autonomous timer or actual OS adapter.

The [fictional supervisor](../../scripts/prepare_b06_isolation_supervisor.py) owns a fixed spawned fixture child and reopens temporary fake stores after reaping. It is not a privileged watchdog.

[Windows firewall adapter source](../../scripts/B06WindowsFirewallAdapter.psm1) contains private, unconditionally blocked NetSecurity branches; [watchdog source](../../scripts/B06WindowsIsolationWatchdog.ps1) has no protected-journal dispatch or armed execution.

The [locked B-06 Windows adapter](../../scripts/B06WindowsFirewallAdapter.psm1) authenticates fictional journal bytes and produces nonauthorizing recovery candidates. Private local file/mutex/dispatch branches remain blocked.

The [B-06 Windows adapter](../../scripts/B06WindowsFirewallAdapter.psm1) now binds recovery candidates to authenticated checkpoint generations. The private file and DPAPI paths are unexecuted, and the independent checkpoint advance gate always refuses.

The [direct image protocol](../../scripts/prepare_b06_direct_image.py) is an inert alternative to BuildKit; it freezes reviewed input mapping and proposed command arguments without executing them.

[Direct transfer preparation](../../scripts/prepare_b06_direct_transfer.py) constructs and verifies bounded archive bytes and provides a fictional receipt coordinator with a locked live entrypoint.

[Direct executor preparation](../../scripts/prepare_b06_direct_executor.py) binds inspection expectations to exact acquired OCI config bytes; live Docker dispatch is disabled and daemon-side reconciliation is not implemented.

The locked direct transport can stream fictional bytes to an exclusive bounded output file; no actual image export, writable-layer quota or daemon-side cancellation is verified.

[Direct preparation monitor](../../scripts/prepare_b06_direct_monitor.py) implements preparation-only budget decisions and latched refusal; it does not measure actual storage or dispatch Docker commands.

[Unified direct controller](../../scripts/prepare_b06_direct_controller.py) integrates preflight, monitored preparation, transfer/readback, image configuration and recovery decisions in a nonexecuting fixture path.

[Direct intent journal](../../scripts/prepare_b06_direct_intent.py) optionally precedes fixture controller begin and follows validated finish with FULL-synchronous SQLite events. Read-only reopen identifies interrupted operations but never resumes or authorizes dispatch.

[Local client binding](../../scripts/prepare_b06_direct_client.py) optionally binds the executable/context digest to the intent journal and rechecks it before fictional begin/finish. Extra context runtime metadata blocks binding; daemon identity and protected custody remain unverified.

[Exclusive client profile](../../scripts/prepare_b06_direct_profile.py) creates only new session-specific config/home/temp/work directories, verifies the exact inventory and fixed bytes, and optionally binds their digest to the controller journal. Command proposals are inert; host ACL, daemon identity and egress are unverified.

[B-06 custody survey](../../scripts/observe_b06_direct_custody.ps1) enumerates exact profile/client paths and ancestors and acquires raw owner/DACL observations. The [classifier](../../scripts/prepare_b06_direct_custody.py) rejects unreviewed mutating grants, unreviewed owners and incomplete or uncertain descriptors without granting operational authority.

[Read-only stage admission preparation](../../scripts/prepare_b06_direct_admission.py) pins the historical staging receipt and verifies exact deterministic archive bytes; the future source/destination comparison is nonauthorizing and checks all staged files, including the nontransferred Dockerfile.

[Host storage observation](../../scripts/prepare_b06_direct_host_storage.py) resolves the candidate VHDX and custody directory to Windows volume GUIDs, reads caller-available and total free bytes, and compares two observations under the preparation deadline policy. It never creates an operational preflight or claims guest capacity.

[VHDX observation](../../scripts/prepare_b06_direct_vhdx.py) uses Windows OpenVirtualDisk with GET_INFO access and GetVirtualDiskInformation; validates metadata against the existing file and checks identity before/after. It does not attach a disk, establish guest filesystem space or bind a live daemon.

The preparation-only [generation fence](../../scripts/prepare_b06_direct_generation.py) binds normalized storage observations to the plan, guest/host identities and attachment epoch. It is not yet wired to live dispatch or a trusted collector; an unbroken sequence of accepted normalized windows does not establish operational custody.

The [HCS event reader](../../scripts/observe_b06_hcs_events.ps1) collects a bounded contiguous event window, with anchor and tail readback. The [validator](../../scripts/prepare_b06_direct_hcs.py) binds normalized events to the generation fence. Target-VM events and unknown VM identities refuse continuity; unrelated event payloads are omitted. The caller must independently protect the cursor and establish complete acquisition; no live controller or continuous custody claim.

The preparation-only [cursor journal and observation cycle](../../scripts/prepare_b06_direct_cursor.py) persists acquisition intent and decision, validates normalized HCS events and supplied generation/metrics, and refuses retries after failure. The callback must enforce its own I/O deadline; neither journal nor cycle authenticates metrics or permits Docker dispatch.

The preparation-only [acquisition supervisor](../../scripts/prepare_b06_direct_supervisor.py) brackets supplied metrics with two exact HCS windows, refuses before metrics on a blocking event, and applies a common monotonic deadline. The HCS reader and host-only probe use fixed bounded child processes; guest/daemon metric dispatch remains disabled. This is not operational monitoring or continuous identity proof.

The [daemon/guest adapter](../../scripts/prepare_b06_direct_guest.py) provides a candidate metric callback for the bounded supervisor. It checks the running distribution list, exact isolated client profile, fixed commands and observed generation. Live read-only dispatch is conditional on explicit wake-race acceptance; the boolean is not an authorization system. WSL state checks cannot guarantee no wake between checks. Per-sample endpoint-process attestation, continuous binding and operational authority remain unresolved.

The [endpoint observer](../../scripts/prepare_b06_direct_endpoint.py) binds the fixed Windows Docker pipe to the server PID, creation time, backend path and pinned file identity/hash during a native observation. The guest adapter requires the expected epoch before dispatch and compares it around both info queries and the acquisition. This is point-in-time evidence, not authentication of loaded executable bytes or a continuous lease; independent custody and persistent epoch binding remain open.

The cursor schema-2 header binds the expected endpoint digest to accepted metric evidence; schema 1 stays compatible with historical read-only journals. This is a pin consistency check, not independently authenticated or anti-rollback custody.

The preparation-only [persistent HCS worker](../../scripts/prepare_b06_direct_hcs_worker.py) supplies the existing supervisor collector callback, with fixed VM, pinned source bytes, sequence/cursor response validation, bounded framing and terminal transport refusal. It does not implement a production runtime lease or process-tree containment. Close its context on any supervisor refusal.

On Windows the persistent HCS transport now uses [Job Object containment](../../scripts/prepare_b06_direct_job.py). A fixed isolated base-Python bootstrap waits for release after verified membership, then launches the worker. Normal close and timeout terminate the job and check zero active processes. The shared one-shot transport is unchanged; this is not a guarantee covering interpreter startup, external services, privileged actors or a hard cleanup deadline.

The shared one-shot transport now also uses the gated Windows Job Object launcher, preserving explicit cwd/env and binary input. It refuses unexpected surviving job processes and verifies zero active processes before acceptance. External service work and non-Windows descendants remain outside this containment.

The Windows one-shot transport now attaches bounded diagnostic member snapshots and safe executable basenames to transport refusals. The guest adapter attaches fixed acquisition-stage labels. Diagnostic success or failure cannot replace mandatory refusal and job termination.

The preparation-only [HostWorker](../../scripts/prepare_b06_direct_host_worker.py) reuses the contained persistent transport with fixed plan/backing/export paths and a sequence-bound host-only request. The guest adapter optionally accepts an exact bound worker; the default one-shot path is preserved. Both use the same parent-side host reconciliation. Warm it outside the cycle; no fallback on refusal. Close its context after any cycle refusal.

The preparation guest adapter optionally uses the exact [EndpointWorker](../../scripts/prepare_b06_direct_endpoint_worker.py), bound to one expected epoch and six named source pins. Each request invokes the existing native observation and full backend digest, with per-request pipe/process handle closure and exact parent reconciliation. The passive WSL guard and separate wake-race approval remain required. The one-shot default remains unchanged; close the worker context on refusal.

The preparation guest adapter optionally accepts an exact bound [WslWorker](../../scripts/prepare_b06_direct_wsl_worker.py). Its standard-library base-Python process executes only the fixed passive WSL list, under the existing job. All eleven guards retain fresh listing and pre/post WSL binary hashes. Exactly two active job members are required after each successful request. The caller owns context cleanup; no cache, fallback or atomic running-state lease.

The one-shot Windows refusal diagnostic now uses a bounded native-image fallback when the primary process image lookup fails. It reports numeric lookup/wait errors, the bootstrap PID and verified empty job accounting after mandatory termination. These are point-in-time diagnostics, not executable attestation or proof of the cause of a survivor.

The preparation-only fixed guest query opts into the direct suspended Windows one-shot launcher. The executable is created with explicit stdio inheritance, assigned to the private kill-on-close job, verified as its sole active member, and resumed only within the existing deadline. Other one-shot and persistent callers keep the gated bootstrap. The direct launcher is not atomic job assignment at creation and does not protect against privileged actors or external services.

The fixed direct guest query opts into natural job drain after a successful root exit and complete pipe transfers. The original transport deadline remains the only acceptance budget. Zero active members must be observed before return, with a second cleanup check and final deadline check. Other callers retain immediate survivor refusal. ProcessResult includes diagnostic-only drain count and elapsed time; no operational Sample or capability promotion.

The shared persistent _Transport.close now attempts bounded child reaping and thread/pipe cleanup even if Job.terminate or job accounting verification raises. The transport becomes closed before cleanup, never retries automatically, and only marks job_empty_verified after successful job termination/verification and handle closure. If thread ownership is unresolved, pipes are not closed concurrently.

The fixed guest measure function has opt-in timing diagnostics via an empty caller-owned list. Records are fixed stage labels, monotonic elapsed nanoseconds, and normal-return flags, separate from Metrics and acquisition acceptance. The 26-record success path covers 21 existing acquisition calls and five local verification/decoding stages; repeated WSL labels are distinguished by sequence. The supervisor still enforces the original common deadline and journal checks.

Preparation-only supervisor ProfileSession binds one fresh ObservationCycle, wraps the existing run_cycle and passes a fresh timing list to the metric callback. It separates supervisor return from diagnostic validation, limits attempts to 30 and stops on refusal or inconsistency without rewriting the authoritative cursor journal. The audit module validates ordered stages and aggregates only the audited successful prefix. Records are in memory; no automatic persistence, live adapter, or operational authority.

The preparation-only DurableProfileSession wraps ProfileSession in an exclusive sibling b06-profile directory. Its header pins the cursor header; at most 30 intent/completion pairs bind the exact cursor record count and digest. Writes use exclusive creation, flush/fsync and bounded readback. Cursor acceptance remains authoritative; diagnostic inspection reports pending and cursor state separately and never permits resume. The wrapper is serialized and not a live dispatcher.

The cursor reader now optionally returns validated canonical rows from the same full traversal. The diagnostic binder compares two independently validated snapshots (state, count and every row); it no longer reopens all records in a third traversal. Legacy _read callers retain their two-value interface and no row retention. No cached snapshot is reused across writes.

## B-06 offline platform-preparation boundary

The ALT-02 to ALT-05 candidate is isolated from MirrorMind's runtime/API and from the preserved Windows operational candidate. It turns caller-supplied records into bounded structural evidence, then provides Linux fixture adapters for semantic comparison. No fixture invokes a host collector, changes a limit, launches a process or promotes a capability.

```mermaid
flowchart LR
  F[Caller-supplied fixture records] --> C[ALT-02 typed contracts]
  C --> S[OfflineSession reconciliation]
  S --> J[Schema-2 Journal]
  J --> A[Optional caller-retained anchor comparison]
  LF[Linux identity/event fixtures] --> C
  CF[cgroup v2 snapshot fixture] --> R[Pure cgroup decoder]
  AF[Normalized POSIX ACL fixture] --> P[ACL semantic assessor]
  B[Live enforcer/supervisor/custody] --> X[Fixed fail-closed adapters]
```

The detail map is [B06_PLATFORM_EQUIVALENCE](B06_PLATFORM_EQUIVALENCE.md). Its matrix distinguishes fixture/parser behavior from live observation and operational parity. None of these ALT-02/ALT-03 fixture modules is imported by the API or worker entrypoints.

## B-06 ALT-06 read-only Linux preparation

[`prepare_b06_alt06_linux.py`](../../scripts/prepare_b06_alt06_linux.py) adds
standalone read-only system collectors. `LinuxProcfsIdentityProvider` reads
boot ID, PID start ticks, namespace references and storage mount identity, then
reuses the ALT-03 fixture digest mapping to preserve ALT-02 `Identity` shape.
`LinuxCgroupV2Observer` brackets cgroup v2 files with process start-time,
membership, namespace and mount checks, and records the available controller
set and relative hierarchy depth. `observe_filesystem` reads global
`statvfs` counters; `observe_regular_file` records one file's metadata/size
without reading content. `inspect_posix_custody` walks every directory
component by file descriptor with no-follow opens and hashes
owner/mode/access/default ACL facts. Raw identifiers and ACL data are not
returned or logged.

```mermaid
flowchart LR
  PROC[/proc/PID] --> ID[LinuxProcfsIdentityProvider]
  CG[/sys/fs/cgroup v2] --> OBS[LinuxCgroupV2Observer]
  FS[filesystem descriptor] --> STAT[observe_filesystem]
  FILE[regular journal descriptor] --> SIZE[observe_regular_file]
  ACL[ancestor directory descriptors] --> CUST[inspect_posix_custody]
  ID --> D[bounded identity digests]
  OBS --> M[CPU/memory/PID/OOM snapshot]
  STAT --> S[filesystem-wide bytes]
  SIZE --> BYTES[exact file size]
  CUST --> A[local ACL evidence digest]
  EV[authoritative events] --> BLOCK[blocked pending source and loss proof]
  LIMIT[resource writes] --> BLOCK2[blocked pending target and limits]
  PROCCTL[process control] --> BLOCK3[blocked pending contained supervisor]
  ANCHOR[external anchor] --> BLOCK4[blocked pending independent custodian]
```

[`run_b06_alt06_linux_smoke.py`](../../scripts/run_b06_alt06_linux_smoke.py)
is the standalone read-only CI entry point. `main()` rejects non-Linux and
root execution before launching a helper. On Linux it creates a one-shot
`_LinuxSmokeSession`, which invokes the existing
[`_bounded_process`](../../scripts/prepare_b06_direct_executor.py) transport
with a fixed isolated Python bootstrap, a bounded JSON request and one absolute
monotonic deadline. The worker runs the existing read-only observers and emits
one bounded JSON response containing a random session token, its PID, the
deadline and the sanitized report. The parent accepts only one complete
newline-terminated frame before that same deadline, checks the session token
and direct-child PID, validates the report's fixed key/value vocabulary, and
requires executor-confirmed process and pipe cleanup. On Windows the smoke
entrypoint refuses before execution; the executor's Job Object remains the
owner boundary for its existing non-Linux callers.

The acceptance deadline and supervisor wait share one timestamp. A separate
one-second child wait and three bounded 0.1-second pipe joins are allowed after
refusal to attempt termination and prove cleanup. These bounds do not make
process creation, signal delivery, or an uninterruptible Linux syscall hard
real-time. If the child or pipe cleanup is uncertain, the parent emits
`BLOCKED`, marks host reads as unknown (`null`), requires recovery, and
invalidates the session; it does not retry. No PID, token, boot/namespace ID,
UID/GID, path, ACL bytes or exception text is returned. Helper failure reports
use `host_reads_performed: null` because the child may have read host state
before failing. Only exit 0 means the read-only preflight passed; exit 1 is a
completed but failed observation; exit 2 is blocked or lacks trustworthy
evidence. None of these outcomes verifies operational enforcement.

```mermaid
sequenceDiagram
  participant CLI as Smoke parent
  participant B as Existing bounded executor
  participant H as Fixed helper child
  participant O as Read-only Linux observers
  CLI->>B: bounded JSON request + absolute monotonic deadline
  B->>H: launch fixed isolated Python command
  H->>O: identity, cgroup, filesystem and custody reads
  O-->>H: sanitized bounded report
  H-->>B: one JSON frame with token, PID and deadline
  B-->>CLI: process result + cleanup confirmation
  Note over CLI,O: Late, incomplete or invalid data is refused. Cleanup uncertainty yields BLOCKED and no retry.
```

Controlled-process regressions cover late/silent child, unexpected exit,
partial/invalid/oversized response, semantically incomplete PASS claims,
post-validation deadline expiry, session mismatch and uncertain cleanup.
They do not reproduce a kernel task stuck in uninterruptible sleep or establish
the hosted runner's runtime behavior.

The first official Linux execution on PR #136 head `f4211ab` reported identity
and procfs checks, then failed inside `LinuxCgroupV2Observer.observe` with
`read_only_observer_unavailable` and exit 2. The original report omitted stage
and errno. Later run `26e8c76` safely narrowed the refusal to
`cgroup_cpu_stats_invalid`; a reproduced parser defect for a valid bounded
namespaced key was corrected. Run `554d5cf` then passed the hosted read-only
smoke. The exact `cpu.stat` row remains undisclosed, so the local regression
supports but does not prove byte-level identity with the hosted condition.

These readers are not wired to a qualification executor and do not modify
resources or establish enforcement. The
filesystem snapshot is global; the cgroup snapshot is not ALT-02 `Resources`;
the ACL digest is not independent custody. Event collection, cgroup writes,
process lifecycle, and external anchoring remain separate blocked contracts.
See [ALT-06 readiness](changes/B06_ALT06_OPERATIONAL_READINESS.md) and
[ALT-07 measurement protocol](changes/B06_ALT07_PERFORMANCE_PROTOCOL.md).

## G-02 process interruption

The [G-02 process interruption regression](changes/G02_PROCESS_CRASH_RECOVERY.md) exercises the existing registry transaction across an abrupt child exit before COMMIT and verifies replay of the predecessor before a signed retry. The path is test-only: no new transport, production worker, authorization or external authority is introduced.
