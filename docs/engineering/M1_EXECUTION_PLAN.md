# MirrorMind M1 delivery plan — evidence before intelligence claims

**Goal:** demonstrate one honest, reproducible retail replenishment
decision workflow while keeping MirrorMind domain-neutral.
An accepted architecture is not equivalent to implemented AI.

Current state (2026-11-29): `main` is `7b159bbbfcf605e02194e603f6f7f97608bfc87e`, the normal PR #123 merge on PR #121 merge `e1d8d2ace9a13a1fbd3a21472fae4f7d9484fd85`. PR #123 integrates synthetic Issue #118 P5-F diagnostic comparators; they do not change the M1 workflow or promote a forecast. PRs #119–#123 and #99 are integrated. The M1 synthetic CLI/API composes generated evidence, historical diagnostics, a 28-day profile, policy comparison and a versioned trace. The default API/CLI use the test double; explicit local CLI selection uses the pinned MirrorMind-owned WorldKernel policy handler. These behaviors are demonstrable end to end on generated evidence but remain experimental. Approved-source evidence and empirical forecast/uncertainty remain blocked by B-01/B-02; broader engine isolation remains under B-04. OIDC identity is in draft PR #122 and has not been accepted or merged; authenticated human review, persistent results and production controls remain open. M2 live-provider work is separately gated by B-05. See [blockers](BLOCKERS.md), [status](PROJECT_STATUS.md) and [backlog](TASK_BACKLOG.md).

## 1. Dependency-ordered milestones

| Slice | Deliverable | Independent gate | Capability claim |
| --- | --- | --- | --- |
| **M1a — existing teaching slice** | Pure synthetic count/daily cutoff preflight, missing day summary and safe CLI | Unit/CLI regressions; no real source or model evaluation | `experimental`, not ingestion |
| **M1b — authorized observation input** | Read a bounded, approved dataset snapshot with explicit entity/time/units, license, provenance, availability date and no silent imputation | Data card, permission evidence, duplicate/late publication/leakage tests, deterministic sanitized fixture | Do not call it `implemented` until tested and reviewed |
| **M1c — forecast baselines** | Seasonal-naive benchmark and a second honest baseline, both with fixed temporal splits | Rolling-origin test, documented MAE/RMSE and zero-safe metrics, comparison on the same holdout, model cards | Experimental forecasts **only** with scope and empirical backtest |
| **M1d — uncertainty and sensitivity** | Calibrated or explicitly uncalibrated interval procedure and robustness across missing days/lead times | Interval-coverage tests, drift/abstention cases, forecast card update | Do not present intervals as guaranteed |
| **M1e — first simulation gateway** | Concrete, optional WorldKernel adapter over explicit version mapping and trusted worlds | SDK contract tests, unsupported input rejections, server-owned budgets, real fixture E2E without fabricating stock | `worldkernel_adapter` may become experimental after tests |
| **M1f — reviewable decision comparison** | Trace observations, forecasts and conditional scenario outcomes without automatic business writes | Decision trace, approval gates, cost budgets and independent replay | No agentic automation or operational promise until implemented |

## Historical baseline after PR #62 merge — 2026-11-26 (superseded)

PR #62 integrates the synthetic M1 flow from PRs #52–#59. Its
post-merge `main` baseline passed 835 tests with zero skips and all six local
checks at reviewed WorldKernel source revision
`9b133ef873f2b6a7206c9c5742d40df4fccdb04a`; this is local evidence, not official
Actions. M1 is functionally demonstrable on generated data but does not satisfy
the approved-source, empirical forecast, calibrated uncertainty, human identity
or production-service gates below.

The separately published Census candidate in PR #63 preserves `main` as the
second parent of ancestry merge `55e91f7d73c67867edaf1aa790242f6cdbc611b9`.
Its synthetic selector/evaluator and four review corrections passed the exact
local gate on published head `bb0d8dbbbc71c174d4c2a3d1ad180a74160cfaaf`:
877 tests, zero skips, six checks, and reviewed WorldKernel pin. The current
PR body is the source for any later documentation-only head and receipt.
PR #60 and #61 stay
separate and await review. Do not stack M2-02 while this review queue remains
unsettled.

The research order remains UCI Online Retail #352 event-time retrospective,
then an aggregate Census release-vintage study. This authorizes preparation,
not source acquisition. UCI transaction dates do not prove publication
availability; aggregate Census sales do not validate SKU or inventory policy.
B-01/B-02 keep real-source use and empirical acceptance open. See the
[source review](datasets/UCI_ONLINE_RETAIL_SOURCE_REVIEW.md) and
[Census protocol](CENSUS_ALFRED_VINTAGE_PROTOCOL.md).

### Local CLI smoke on the reconciled candidate

At branch head `fa1faf64c5af8a08a4939798a2c37e1469299839`, the M1 CLI,
runtime and test paths were unchanged from PR #121's merged tree. These
deterministic fictional-input runs were executed locally with WorldKernel
installed from the reviewed pin:

```bash
python -m examples.m1_retail_decision_workflow --as-of 2011-01-26 --replications 12 --seed 317 --engine test-double
python -m examples.m1_retail_decision_workflow --as-of 2011-01-26 --replications 12 --seed 317 --engine worldkernel
python -m examples.m1_retail_decision_workflow --as-of 2011-01-27 --replications 12 --seed 317 --engine test-double
```

The first two returned `synthetic_comparison_ready_experimental`; the selected
source was respectively `policy_test_double` and `worldkernel_policy_world`,
with one selected execution receipt versus a selected plus parity receipt.
Both kept `action_authorized=false` and `writes_performed=false`. The third
returned `abstained_required_history_unavailable`, with `trace=null`, the
policy not invoked, and no authorization or writes. These are local runtime
smokes, not CI or empirical/source acceptance. The exact PR #121 head
separately passed the documented full local gate; the smoke output itself
was generated on `fa1faf6`, whose M1 source/test paths match the merged
candidate. Regressions are in
[`test_retail_synthetic_decision_workflow_cli.py`](../../tests/integration/test_retail_synthetic_decision_workflow_cli.py),
[`test_synthetic_decision_workflow.py`](../../tests/unit/test_synthetic_decision_workflow.py),
and [`test_worldkernel_policy_world_engine.py`](../../tests/integration/test_worldkernel_policy_world_engine.py).

## Historical branch snapshots before PR #62 merge — 2026-11-25 (superseded)

The owner-approved research sequence is A then B: prepare the UCI Online
Retail #352 event-time retrospective and then an independent aggregate Census
release-vintage pilot. The UCI card and Census protocol are decision-ready
proposals only; no source bytes or credentials were acquired. Keep both
B-01/B-02 open, preserve synthetic-only automation, and retain M5 NO-GO. The
owner also authorized use of the exact-clean-head local six-check gate while
Actions remains unavailable under the no-paid-spend decision; this does not
stand in for CI.

The M1B-02 [evidence flow](M1_SYNTHETIC_EVIDENCE_FLOW.md) composes local
CSV/XLSX staging, review-only metadata, declared calendar/release checks and
as-of selection. Its implementation is proposed in draft PR #52. The M1C-01
[retail evidence-to-evaluation flow](M1_RETAIL_SYNTHETIC_EVALUATION.md) now
composes the UCI-shaped evidence flow with the existing fixed baselines and
per-origin release abstentions; its generated CLI uses only fictional bytes.
Both remain experimental. The exact PR #52 implementation SHA passed its
canonical local gate with 696 tests; exact PR #53 head
`210f0f382938a67e518df688cc4e19c03d3d7af6` passed with 700 tests, including
the API integration module. Official Actions is separately blocked before
jobs by [B-08](BLOCKERS.md). M1E-03 now has a partial local test-double
proposal; it does not satisfy M1E-02 or the actual-engine gate. These
synthetic slices do not satisfy M1b's real-source rights and availability
gate, M1c's empirical holdout or M1d's calibrated uncertainty requirements.

M1F-01 adds a versioned local decision-result contract on its stacked
branch. It keeps facts, estimates, modeled outcomes, assumptions, gaps, costs
and human review separate, with local reference/cutoff checks and an
exact-result digest. PR #54 keeps the contract interface-only on its own
branch; the current M1F-02 continuation adds one experimental synthetic
producer and a bounded API/CLI path. Its walkthrough records the fixture,
cutoff, trace, abstention and test boundaries. The result remains partial:
there is no authorized-source workflow, empirical forecast, calibrated
uncertainty, WorldKernel execution, reviewer identity, persistence, ranking
or action permission. Actual engine integration and named M1 predecessors
remain separate gates.

M1E-01 now has a pure, fail-closed request mapping for the inspected
`retail.inventory` `0.1` to WorldKernel `retail.inventory.demo` `demo-1`
contract. It requires explicit item/day/order units and operator-configured
limits, and rejects unresolved evidence/forecast refs, interventions and
unknown state or parameters. It constructs JSON only. M1E-02 remains blocked
on B-04 for a pinned compatible engine and actual SDK execution; no simulation
capability is promoted. The current docs head passed the canonical local gate
with 737 tests, including API; official checks remain blocked by B-08.

M1E-03 retains the local synthetic policy test double. M1E-04 adds a separate
exact-pin execution path for the same policies through one code-owned
WorldKernel handler. The [policy-world guide](WORLDKERNEL_POLICY_WORLD.md)
explains the common transition function, strict mapping, deterministic shared
demand draw, result checks, test-double parity oracle, explicit local CLI opt-in
and API boundary. This demonstrates local engine compatibility on fictional
inputs; it does not validate policy quality or resolve source/forecast gates.

M1b should use only a **permitted subset** of M5 or another
authorized source. Historical product-store *sales* are not
proof of current stock, stockouts or true latent demand.
Lead time and inventory starting points require separately
sourced evidence or explicit synthetic assumptions.

## Owner-approved research and local-engine sequence — 2026-11-25

The source sequence is approved for **preparation** as UCI Online Retail #352
event-time retrospective (A), followed by an independent aggregate Census
release-vintage evaluation (B). Automated tests remain synthetic. A
source-specific reviewer must verify rights, attribution/change notice,
privacy minimization, private storage, retention/deletion and the exact
snapshot manifest before the actual UCI workbook can be acquired or
processed. The UCI pilot cannot satisfy point-in-time acceptance because
`InvoiceDate` does not prove historical publication. The Census pilot must use
verified original direct Census releases and explicit vintage gaps. The
2026-11-26 terms review marks FRED/ALFRED NO-GO for the current
development/archive route: posted FRED Services terms apply to ALFRED and
prohibit storage/cache/archive, while API terms also prohibit software/AI-
development use. Reconsider only after St. Louis Fed written authorization or
changed terms, plus separate source-owner rights clearance. The direct Census
artifacts still require exact rights and retention review. M5 remains NO-GO.

The A preparation now includes a bounded local reader/evaluator, fixed
event-time validation/holdout protocol, synthetic-only CLI regressions and
data/model cards. All such results remain experimental and
`event_time_retrospective_unverified_availability`; the source terms,
privacy/storage manifest and original-file compatibility gates remain open.
The B protocol names official original Census archives as preferred. `RSAFS`
remains discovery metadata only; FRED/ALFRED is not a current data route under
the posted terms. Date-granular vintages are handled conservatively. No Census
or ALFRED data or key has been acquired.

The local synthetic Census lane now includes an immutable normalized-vintage
selector and fixed lag-12/trailing-12 evaluation at 1-, 3- and 6-month
horizons. It uses disjoint fictional validation/holdout origins and first
estimates, preserving later revisions as origin-specific history only when
their publication dates precede the issue boundary. These checks exercise the
method, not the empirical holdout or archive-coverage gates; B-01/B-02 remain
open for source acquisition and scoring.

No Census release file, FRED API response, or credential has been downloaded
or processed. A metadata-search preview incidentally showed a few published
aggregate values; none was copied into repository artifacts or used for
evaluation. The disclosure and current source evidence are recorded in the
[Census protocol](CENSUS_ALFRED_VINTAGE_PROTOCOL.md).

The optional local WorldKernel adapter and code-owned M1 policy world were
implemented and merged through PR #62 using reviewed WorldKernel commit
`9b133ef873f2b6a7206c9c5742d40df4fccdb04a`. This resolves only the narrow
local compatibility slice of B-04. It does not authorize HTTP execution,
untrusted code, production deployment or a real retail recommendation. See
the [gateway gate](WORLDKERNEL_GATEWAY_GATE.md),
[policy-world walkthrough](WORLDKERNEL_POLICY_WORLD.md) and B-04.

## 2. Risk and quality gates that cannot be skipped

**Data:** source rights, privacy, immutable snapshot identity,
observation and *availability* time, reporting delay,
revision history, missingness and entity constraints.

**Forecasting:** temporal holdout locked before tuning,
sane baseline, a second evaluated model, calibrated or
honestly uncalibrated uncertainty, negative controls
and reproducibility in a named environment.

**Simulation:** model assumption register, scenario
feasibility/units, versioned WorldKernel exchange,
paired exogenous conditions where appropriate,
runtime resource caps and error/timeout paths.

**Decision:** separated facts, estimates and conditional
outcomes, measurable objective, risk tradeoffs,
review ownership, abstention and independent human
authorization before sensitive writes.

Use the review templates:
[dataset card](DATASET_CARD_TEMPLATE.md),
[model card](FORECAST_MODEL_CARD_TEMPLATE.md),
[WorldKernel gateway gate](WORLDKERNEL_GATEWAY_GATE.md),
[decision trace](DECISION_TRACE_TEMPLATE.md) and
[capability promotion](CAPABILITY_GATES.md).

## 3. Minimum demonstrable first user story (partially built)

A user asks, *"Among three inventory replenishment
policies, what is the tradeoff between lost-sales proxy,
remaining stock and ordering frequency over 28 days?"*

A conforming eventual response must show:
1. Which **authorized** historical data existed at the
   forecast cutoff and what it could not measure.
2. The baseline and second model's held-out scores.
3. The source and calibration of uncertainty assumptions.
4. How each policy was mapped into a trusted, versioned
   simulation world with reproducible random seeds.
5. The conditional comparison, costs and unknowns.
6. Why a human should review before any operational action.

`POST /v1/decision-workflows/retail/synthetic` now demonstrates one bounded,
fictional path through evidence checks, a fixed seasonal-naive profile, the
local policy test double and a decision trace. It is experimental and does
not deliver the authorized retail user story above: it has no permitted data,
empirical forecast, calibrated uncertainty or WorldKernel result. The older
`POST /v1/scenarios/validate` remains `validated_not_executed`; neither route
approves a human or writes business state.

## 4. Developer and learner acceptance

For every slice, add one source walkthrough, an
independent exercise, a normal path, at least one
adversarial regression, explicit CI evidence and
a known-limitation note. Update the
[semantic matrix](SEMANTIC_COVERAGE.md),
[capability ledger](CAPABILITY_LEDGER.json),
[reviewed atlas](REPOSITORY_ATLAS.md),
and [roadmap](../ROADMAP.md) in the same PR.

Before shipping any capability, an engineer should
be able to answer:
**What data is this based on? What was knowable then?
Which assumptions and costs govern it? What test
would disprove this conclusion? What does the
system still not know?**

## Synthetic as-of training slice (does not complete M1b)

The [M1 availability preflight](M1_AVAILABILITY_PRECHECK.md)
now tests claimed observation versus publication dates
on a **generated** fixture. This is useful groundwork
for preventing a simple form of temporal leakage, but
the M1b acceptance gate remains unchanged: real
dataset rights, provenance, availability proof,
revision history, privacy and retention checks.

## New experimental local staging primitive — M1b remains open

The reusable [local CSV staging module](M1_LOCAL_CSV_STAGING.md)
now validates strict daily CSV bytes, a declared content digest,
duplicate per-series dates, chronological publication order and
two-timestamp as-of queries. It does not download or persist
data and always describes its receipt as **not authorized**.

This closes a narrow **structural** preflight dependency,
not the M1b authorized-ingestion milestone. A real-data
release still requires documented legal source rights,
independent trusted snapshot hash/provenance, publisher
availability and revision history, privacy/retention controls,
source-specific bounded I/O and approval before modeling.

## Reusable offline baseline experiment (MM-M1c still open)

The [staged rolling evaluator](M1_STAGED_ROLLING_BASELINES.md)
now composes the experimental local CSV
stage with two fixed one-step baselines, per-origin
publication-date filtering, abstention and
aligned MAE/RMSE/bias/WAPE. Its 35-day repeating
sample is [invented](datasets/STAGED_WEEKLY_AVAILABILITY_CARD.md)
and its [model card](model_cards/STAGED_WEEKLY_BASELINES.md)
records 4/7 coverage. This validates an offline
algorithmic slice, **not** the full M1c requirement
for independently approved data, locked empirical
holdout and real predictive quality.

## M5 source review — permission decision still pending

A preliminary [source due-diligence record](datasets/M5_ACCESS_REVIEW.md)
links the original Kaggle competition data/rules
and the Zenodo copy. This review **did not establish**
a verifiable grant allowing the future MirrorMind
use case, so no real M5 data were ingested, copied
into Git or used for benchmark scores. M1b remains
blocked on independently reviewed source rights,
distribution scope, snapshot lineage and data
availability assumptions. A mirror's availability
is not a rights approval; consider another source
if M5 terms cannot be confirmed.

## Minimum-history invariant, independent of model accuracy

The offline staged evaluator now interprets
`min_history_days` as a **minimum number of
recorded pre-holdout event dates**, not as
elapsed age from one old row. See
[negative history regressions](M1_STAGED_ROLLING_BASELINES.md).
Even a complete pre-holdout row count is not
proof that a publisher had released those values
at each forecast origin; the separate as-of
seven-day checks still determine which
individual predictions may be scored.

## Bounded stream entrypoint for a future approved local source

The [local CSV staging module](M1_LOCAL_CSV_STAGING.md)
now accepts a caller-opened binary stream
via `read_staged_csv` and reads no more than
1 MiB+1 bytes before strict parsing. This is
a useful resource boundary for a **future**
source-specific adapter and reduces the risk
of reading an entire oversized file first.
It still does not open, authenticate, approve,
retain or govern real datasets. M1b permission
and availability verification remain open.

## An officially licensed alternate candidate — no data collected yet

The [UCI Online Retail source review](datasets/UCI_ONLINE_RETAIL_SOURCE_REVIEW.md)
identifies an official 541,909-transaction UK retail
dataset with a CC BY 4.0 license statement at
the original UCI source (ID 352). This is
more actionable than M5's currently unresolved
competition-specific grant, but it is **not
a source-adapter acceptance**: attribution,
customer-identifying fields, retention, signed
capture, cancellation/quantity conventions
and the absence of verified original
publication-time vintages all require review.
There are no real source bytes in the repository
and no empirical model scores from this dataset.

## Staged-quality review is not an ingestion approval

The [local evidence staging guide](M1_LOCAL_CSV_STAGING.md)
now includes a source-level aggregate quality
report of observed calendar gaps, declared
publication delays and recorded zeros, with
strict tests and no imputation. This is
additional engineering readiness for a
**future approved-source** adapter, not
verification of publisher rights, snapshots,
actual opening schedules, returns, lost
sales or real historical availability.

## UCI-shaped retail product/day projection — M1b remains open

A bounded, reusable [retail-domain projection](UCI_RETAIL_PROJECTION.md)
now validates invented UCI-shaped transaction
rows, counts cancellation/negative/zero
entries separately and emits sorted
product-day positive invoice-line units,
**without** copying customer or invoice IDs.
It never invents `available_on` from
`InvoiceDate`, and does not open the
original XLSX or establish source approval.
A [fictional fixture card](datasets/SYNTHETIC_UCI_ROWS_CARD.md)
records test-only semantics. Licensed real-data
ingestion, privacy signoff, attribution and
publisher availability remain independent,
unfulfilled acceptance gates.

## Optional local XLSX edge — rights/availability gates remain open

The [bounded UCI-shaped XLSX reader](UCI_WORKBOOK_READER.md)
now accepts a caller-opened, locally selected
stream using an optional `openpyxl` extra,
strict ZIP and SHA-256 checks and an exact
synthetic workbook sheet/header before
using the existing product/day projection.
Its [invented-fixture card](datasets/SYNTHETIC_UCI_XLSX_CARD.md)
records tests without real source files.
The original 541,909-row dataset exceeds
the present 10k-row acceptance budget.
This does **not** complete the M1b real
data-source gate, solve cancellations,
grant source rights, certify customer privacy
or establish historical publication times.
