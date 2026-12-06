# Living Engineering Knowledge

## Current baseline — 2026-12-06

Main 978cd0fe7d60e7db435d9f1de257f04d841df97a integrates PR #136 normally; its tree matches reviewed candidate f67d5083d84febd47b9159133da38d41f9b927aa. The exact local gate passed 2,819 tests, zero skips and ten checks. The applicable hosted checks succeeded, including a read-only Ubuntu preflight. These results do not establish B-06 operational acceptance.

PR #135 remains open/draft at its original published head while a separate local reconciliation preserves its test and documentation additions. See the [G-02 process interruption walkthrough](changes/G02_PROCESS_CRASH_RECOVERY.md). Its synthetic SQLite result is process-exit evidence only, not power-loss durability or external trust.

## Historical PR #136 REV-136-002 follow-up checkpoint — pre-review

The prior audit fixes are recorded in the [audit walkthrough](changes/PR136_AUDIT_CORRECTIONS.md); baseline is `1e9ac600c7326f6f91018e479beb5b5f3b8cc735`. The Linux smoke now runs read-only observers in a fixed one-shot helper using the existing bounded process transport. The parent enforces one monotonic acceptance/wait deadline, validates a bounded session-bound response, and refuses reuse after any result. Cleanup has a separate one-second child wait and up to three 0.1-second pipe joins. These are best-effort process bounds, not hard real-time or syscall-cancellation guarantees. The final review must use a receipt bound to the corrected candidate exact SHA; prior receipts remain bound to their own SHAs. B-06 enforcement, event continuity, containment, independent custody and operational acceptance remain blocked. PR #135 and the frozen Windows candidate are preserved; no publication or merge is implied.

## Historical B-06 ALT-06 Linux validation checkpoint — exact code head `554d5cf`

PR #136 remains a draft on `agent/b06-alt02-platform-contracts`, based on
`main` `39a48d9b31bc14b8616f4e152cdf781ba1bc9443`. The code-changing
candidate evaluated by the local gate and hosted Linux CI is
`554d5cfbeabf1d0cfceca54bda049afc534c9723`, tree
`b7a75df4833c1713250c2c65af7bca1421c468d9`. The documentation-only checkpoint
on this branch is a descendant; read the final PR head from GitHub and do not
attribute the 554 receipt to that later SHA. Frozen Windows candidate
`f017d48ad37ee8b8b6473998d8dc4078dd44f648` remains an ancestor. At 554, GitHub
reported 60 commits, 102 changed paths, mergeable against main, zero reviews
and draft state. PR #135 remains open and unchanged; its ten overlapping
engineering-document paths and seven branch-to-branch content conflicts are
tracked separately.

The exact-head local schema-2 Quality Gate passed **2,789 tests, zero skips,
and 10/10 checks** on Python 3.13.5. It reported two existing warnings and
installation provenance is not verified. Receipt
`results/local-quality-gate-554d5cfbeabf1d0cfceca54bda049afc534c9723-b06-alt06-cgroup-cpustat.json`
has SHA-256
`0DE836997458C0D6BBA4EA41C7102E2967024A74D304EDD42BD2749C3C944B99`.
This is local evidence and applies only to that exact SHA/tree.

The official PR run [#47581298318](https://github.com/GustavoMFDS/MirrorMind/actions/runs/47581298318)
passed on hosted Ubuntu 26.04.1 / Python 3.11.18. Its read-only smoke returned
`PASS_READ_ONLY_PREFLIGHT`: identity and procfs were observed; cgroup-v2
membership stayed stable; `cpu`, `memory` and `pids` were available; filesystem
and path-permission metadata readers completed. Python 3.11, 3.12 and 3.13 CI
jobs each passed 2,759 tests with 30 platform-specific Windows Job Object skips
and one warning. The other applicable checks succeeded; deploy and
release-rehearsal jobs were conditionally skipped. No skip was added to obtain
this result.

The previous diagnostic run on `26e8c76` reported only
`cgroup_cpu_stats_invalid` at `cgroup_v2_observation`. The exact hosted `cpu.stat`
row was not exposed. Locally, the parser rejection was reproduced with the
bounded kernel statistic name `core_sched.force_idle_usec`; the parser now
accepts one bounded dotted namespace segment while still rejecting malformed
names and preserving duplicate/counter bounds. The new hosted smoke passed on
that correction. This supports compatibility for this runner; it does not prove
that the exact raw row matched the local fixture or that all Linux kernels are
covered. See the [ALT-06 walkthrough](changes/B06_ALT06_OPERATIONAL_READINESS.md)
and [debugging note](DEBUGGING.md).

This PR does not establish resource enforcement, event continuity, process
containment, independent custody, operational equivalence or B-06 acceptance.
The documentation-only descendant requires its own exact-head local gate
and official workflows; its SHA-bound receipt belongs to the final PR
description. No merge, operational cycle, paid service, persistent runner,
host change or release has occurred.

## Historical initial PR #136 candidate and first Linux run — 2026-12-05

PR #136 is open as a draft from `agent/b06-alt02-platform-contracts`, based on
`main` `39a48d9b31bc14b8616f4e152cdf781ba1bc9443`. Published head
`f4211ab6170c1a7206fce3eca6d5e9e1e65666ff` has tree
`949f87bdd0c6cae85808017a3a4192165edbb88f`; it preserves frozen Windows
candidate `f017d48ad37ee8b8b6473998d8dc4078dd44f648` as an ancestor. Its exact
local schema-2 gate passed 2,785 tests, zero skips and 10/10 checks with two
existing warnings. Receipt
`results/local-quality-gate-f4211ab6170c1a7206fce3eca6d5e9e1e65666ff-b06-alt06-linux-smoke.json`
has SHA-256
`46465F81936EC507E1F7145A17AE67C79B23F29984409A1C863EE1985B70B855`.
That receipt validates only the stated SHA.

The first hosted Linux execution was [Python API CI run
47571947395](https://github.com/GustavoMFDS/MirrorMind/actions/runs/47571947395),
test job `145836559582`, on GitHub-hosted Ubuntu 26.04.1 / Python 3.11.18.
Locked dependency installation and `pip check` passed; the read-only smoke
returned exit 2 / `BLOCKED` inside `LinuxCgroupV2Observer.observe` after
identity and procfs checks. Its output exposed only
`read_only_observer_unavailable`, with no errno or safe failure stage. This is
a reproduced hosted cgroup-observer refusal, but the exact OS-level cause is
not yet established. The run is not a billing failure: the runner started,
setup and installation completed, and the failing step was the smoke. Ruff
and coverage steps were skipped downstream of that required-step failure;
the Python 3.12/3.13 compatibility jobs and the other observed workflows
succeeded.

A local diagnostic follow-up adds an allow-listed `failure_stage` and
`failure_code`, plus redaction regressions. The original `f4211ab` receipt and
run remain historical. The diagnostic descendant still requires its own full
local gate and hosted exact-head run; do not infer a Linux PASS or merge
readiness from the original local gate. PR #135 remains open and overlaps
ten documentation paths; branch-to-branch merge-tree preview reports seven
content conflicts, while PR #136 is currently mergeable against its `main`
base. Preserve both PRs and reconcile shared docs before any integration
decision.

B-06 operational acceptance remains blocked. No cgroup writes, process
control, event collection, independent anchor, qualification cycle, host
change, paid service, merge, or release occurred.

## Current integrated M3 baseline and preliminary M4-03 reconciliation - 2026-12-02

Main `996c44b223cc4b2b5143cfbca7839388f5c2ca38` is the normal merge of PR #134 exact head `26872c8ce16239c12fa11e59faa887b1d08a8977`; tree `1cf03de5fcbf821665bfe278cefec1ccb2864985` matches the validated PR tree. All 9 post-merge checks and 4 workflows passed. Hosted Python 3.11/3.12/3.13 each passed 2011 tests, with 3 optional WorldKernel skips and one existing warning. Global coverage 86.4880059970015% and per-file summaries exactly match the PR. Post-merge receipt SHA-256 `f646bf79f137447e5ec2ca63029862b94f2f088700343e3860da8bafc5823bbc`. The scoped owner review exception is not independent review. M3 local synthetic engineering is integrated; M3-05 operational acceptance and B-06 remain open. Prior checkpoints are historical, not current remote state.

PR #132 remains a separate preliminary [M4-03 compatibility candidate](changes/M4_03_COMPATIBILITY_ACCEPTANCE.md). This local reconciliation preserves both histories, retains M3 runtime and all limits, and adds no new public route, capability, mapping, release or deployment. Fresh exact-head local, package/reproduction and official evidence are required; old receipts stay bound to old SHAs. G-04 and all existing blockers remain unchanged.

## Historical local M3 consolidation checkpoint

Integrated `main` is `334dbcbe25a3a48057230f3b29cff0b2228a0bd3`; PR #134 remains a draft at published head `90d68352f7e8904134c6520d91407c4f05f9ff73`. This local descendant corrects the Linux mypy failure by isolating Windows-only `ctypes` and `msvcrt` exports behind narrow runtime-guarded protocols. The new adapter regression and the jobs/authorization/API focused suite pass locally; whole-package mypy passes for Python 3.11 targets `linux` and `win32`. These checks do not validate hosted CI for the local descendant, and mypy does not execute Linux process behavior. The final SHA-bound local gate receipt is the source for exact candidate counts. No push, hosted workflow retry, merge, paid spend or operational acceptance is included. Preserve PR #132 and all blockers. See the [dated project status](PROJECT_STATUS.md), [handoff](CODEX_HANDOFF.md), [M3-02 walkthrough](changes/M3_02_DURABLE_SYNTHETIC_JOBS.md) and [local gate record](LOCAL_QUALITY_GATE.md).

## Integrated M4-02 synthetic maintenance experiment

[Second-domain synthetic maintenance workflow](M4_SYNTHETIC_MAINTENANCE.md) documents the frozen protocol, local evidence and limitations integrated through PR #130. It remains offline and synthetic; no empirical performance, public service or production capability is implied.


This is the entry point for **understanding, changing, testing and maintaining** this repository. It is documentation for both engineers and AI coding agents, not a substitute for reading and validating the source.

## Delegated execution and current priorities

- [Agent handoff](CODEX_HANDOFF.md) — onboarding, safe parallel work,
  source walkthrough and learning documentation standard.
- [Master execution plan](MASTER_EXECUTION_PLAN.md) — target architecture,
  dependency ordering and first runnable product slice.
- [Project status](PROJECT_STATUS.md) — dated, commit-pinned baseline,
  actual implemented/experimental boundaries and verification.
- [Task backlog](TASK_BACKLOG.md) — stable task IDs, priority, dependencies
  and concrete deliverables; reconcile concurrent work before claiming tasks.
- [Definition of done](DEFINITION_OF_DONE.md) — work-item and milestone
  acceptance, tests, truthful capability status and owner review.
- [Blocker register](BLOCKERS.md) — explicit external approval gates,
  safe independent work and evidence required to resolve blockers.
- [B-06 cross-platform preparation and equivalence map](B06_PLATFORM_EQUIVALENCE.md) — ALT-02 contracts/journal, ALT-03 Linux fixtures, ALT-04 parity matrix, ALT-05 adversarial tests and ALT-06 read-only adapter status; not operational acceptance.

## Start here
- [System map](SYSTEM_MAP.md) — what runs, key modules, entrypoints, boundaries and cross-project relationships.
- [Repository atlas](REPOSITORY_ATLAS.md) — human-reviewed links to **every tracked code, test, config and document file**; a CI guard fails on missing files/links.
- [Semantic learning map](SEMANTIC_COVERAGE.md) — current implemented, interface-only and planned capability boundaries, source by source.
- [Contracts walkthrough](CONTRACT_WALKTHROUGH.md) — stepwise Pydantic validation and its limits: input shape is not authorized evidence or simulation.
- [Decision trace result contract](DECISION_TRACE_RESULT.md) — v1 general result envelope plus v2 selected-engine and parity execution evidence for the M1F-02 synthetic workflow; no real-source or action authority.
- [M2 fictional evidence retrieval](M2_EVIDENCE_RETRIEVAL.md) — PR #60 is integrated through PR #66: experimental scope-first local BM25 over generated text, strict citation/digest contracts and regression walkthrough; no authenticated RAG service.
- [M2 bounded tool orchestration](M2_TOOL_ORCHESTRATION.md) — local experimental M2-03 composition of fictional retrieval and the M1F-02 synthetic decision workflow through two fixed typed tools and a scripted provider; no live model, API route, source ingestion or action authority.
- [Issue #118 P3-C synthetic research protocol](changes/M1C_04_ISSUE_118_P3C.md) and [model card](model_cards/ISSUE_118_P3C_SYNTHETIC.md) — deterministic joint lag-structure/intensity comparison, paired diagnostics, corrected replay evidence and explicit no-promotion boundary.
- [M1 synthetic retail decision workflow](M1_RETAIL_SYNTHETIC_DECISION_WORKFLOW.md) — joins release-aware evidence, historical baseline/uncertainty diagnostics, a fixed 28-day profile, either the default policy test double or an explicit local WorldKernel policy handler, and a referenced trace through the same service.
- [M1E-04 WorldKernel policy world](WORLDKERNEL_POLICY_WORLD.md) — explains the code-owned fixed handler, versioned mapping, paired demand stream, local worker, parent validation, parity tests and limits.
- [Synthetic forecast model card](model_cards/SYNTHETIC_RETAIL_DECISION_WORKFLOW.md) — fixed seasonal-naive profile, split dates, baselines, uncertainty limits and upgrade gates.
- [API walkthrough](API_WALKTHROUGH.md) — health, capability, validation and synthetic decision routes plus the interface-only simulation gateway.
- [OIDC API authentication](OIDC_API_AUTHENTICATION.md) — experimental RFC 9068-style access-token verification, route scopes, tenant claim checks, generated-key regressions and production limits.
- [Curated evidence map](EVIDENCE_MAP.json) — human-reviewed claim IDs mapped to cited pytest functions and explicit limitations.
- [Capability truth ledger](CAPABILITY_LEDGER.json) and [promotion gates](CAPABILITY_GATES.md) — distinguish implemented/experimental/interface-only/planned capabilities; CI and API regressions detect drift.
- [M1 synthetic observation preflight](M1_DATA_PREFLIGHT.md) — source-reviewed local demo of bounded date/cutoff validation, **not** authorized ingestion or forecasting.
- [M1 synthetic rolling backtest](M1_TEMPORAL_BACKTEST.md) — two fixed one-step baselines, true rolling-prefix tests, an independent exercise and honest synthetic [data](datasets/SYNTHETIC_WEEKLY_CARD.md)/[model](model_cards/SYNTHETIC_WEEKLY_BASELINES.md) cards.
- [M1 synthetic as-of availability](M1_AVAILABILITY_PRECHECK.md) — independently test observation date versus declared publication date, with a [toy dataset card](datasets/SYNTHETIC_AVAILABILITY_CARD.md).
- [M1 availability-aware rolling evaluation](M1_ASOF_ROLLING_EVALUATION.md) — join both synthetic exercises, abstain when historical lag data was unpublished, and report coverage alongside metrics.
- [M1 local CSV snapshot staging](M1_LOCAL_CSV_STAGING.md) — reusable source-module parser with content integrity, immutable observations, as-of selection, a **bounded caller-opened binary stream reader** and non-imputing **aggregate quality diagnostics**; **not** source authorization. Includes a [synthetic fixture card](datasets/LOCAL_CSV_STAGING_FIXTURE.md).
- [M1 synthetic retail evidence flow](M1_SYNTHETIC_EVIDENCE_FLOW.md) — composes bounded CSV/XLSX staging, review-only metadata, declared calendar/release checks and CSV as-of selection; aggregate receipts omit raw IDs and retain false authorization/forecast flags. See the [M1B-02 change request](changes/M1B_02_SYNTHETIC_EVIDENCE_FLOW.md).
- [M1 retail evidence-to-evaluation flow](M1_RETAIL_SYNTHETIC_EVALUATION.md) — composes the reviewed UCI-shaped evidence flow with fixed release-aware baselines, matched origins and per-target receipts; the runnable CLI uses a deterministic fictional workbook. See the [M1C-01 change request](changes/M1C_01_SYNTHETIC_RETAIL_EVALUATION.md), [dataset card](datasets/SYNTHETIC_RETAIL_RELEASE_EVALUATION.md) and [model card](model_cards/SYNTHETIC_RETAIL_RELEASE_EVALUATION.md).
- [M1 synthetic retail policy comparison](M1_RETAIL_POLICY_SIMULATION.md) — compares three 28-day inventory rules on paired seeded demand streams with explicit item/day/cost assumptions and lead-time sensitivity. It is a local test double, not a forecast, recommendation or WorldKernel result; see the [M1E-03 change request](changes/M1E_03_SYNTHETIC_POLICY_TEST_DOUBLE.md).
- [M1 offline staged rolling baselines](M1_STAGED_ROLLING_BASELINES.md) — reusable source module with as-of lag-7/mean comparisons, abstention, matched metrics and **per-origin audit statuses**; review [synthetic data](datasets/STAGED_WEEKLY_AVAILABILITY_CARD.md)/[model](model_cards/STAGED_WEEKLY_BASELINES.md) cards.
- [M1 delivery plan](M1_EXECUTION_PLAN.md) — evidence-before-model dependency order and independent gates.
- [Dataset card](DATASET_CARD_TEMPLATE.md), [forecast model card](FORECAST_MODEL_CARD_TEMPLATE.md), [decision trace](DECISION_TRACE_TEMPLATE.md) — mandatory future provenance, evaluation and human-review templates.
- [M5 source permission review](datasets/M5_ACCESS_REVIEW.md) — **not approved** for actual ingestion; requires verification of original competition rights and intended research/commercial use.
- [UCI Online Retail source review](datasets/UCI_ONLINE_RETAIL_SOURCE_REVIEW.md) — one owner-approved, private local #352 attempt was made; the reader stopped above 250,000 product-day groups without a projection or metrics. Preserve attribution, privacy and deletion controls; event time is not historical availability.
- [UCI event-time research](M1_UCI_EVENT_TIME_RESEARCH.md) — fixed product-level retrospective evaluator using synthetic fixtures, frozen cohorts, matched baselines and explicit coverage abstention; the one approved workbook attempt stopped at the group cap, so no empirical score exists.
- [UCI event-time dataset card](datasets/UCI_ONLINE_RETAIL_EVENT_TIME_CARD.md) — approved local scope, field minimization, deletion deadline and temporal protocol; source run stopped before projection and no metrics are available.
- [Census/ALFRED vintage protocol](CENSUS_ALFRED_VINTAGE_PROTOCOL.md) — separate aggregate-only temporal study; free authorized source access, archived vintages and source terms remain conditional.
- [Synthetic Census vintage adapter](CENSUS_VINTAGE_ADAPTER.md) — pure date-cutoff and revision selection over invented normalized records; no Census/FRED parser, network or authorization.
- [Synthetic Census vintage evaluation](CENSUS_VINTAGE_EVALUATION.md) — fixed lag-12/trailing-12 baselines on disjoint fictional origins, first-estimate labels and as-of abstention; no empirical accuracy claim.
- [Synthetic Census vintage model card](model_cards/SYNTHETIC_CENSUS_VINTAGE_EVALUATION.md) — documents synthetic splits, baseline/metric semantics, uncertainty limits and real-source gates.
- [Synthetic Census vintage fixture card](datasets/SYNTHETIC_CENSUS_VINTAGES.md) — invented aggregate records and explicit source-rights, digest and retention limits.
- [Experimental Census joint trajectories](CENSUS_JOINT_TRAJECTORY.md) — P3 experts, partition/intensity posteriors, three trajectory-persistence semantics, component construction, tests and synthetic evidence limits.
- [Issue #118 P4-E synthetic recovery](model_cards/ISSUE118_P4E_SYNTHETIC_RECOVERY.md) — deterministic joint partition/intensity recovery study, paired baselines, negative evidence and explicit no-promotion boundary.
- [UCI-shaped retail transaction projection](UCI_RETAIL_PROJECTION.md) — experimental **offline** product-day aggregation from invented transaction mappings with cancellation/returns rules, privacy-minimized output and **unknown** publication time; [fictional data card](datasets/SYNTHETIC_UCI_ROWS_CARD.md).
- [Atomic policy-gated checkpoint publication](ATOMIC_GOVERNED_PUBLISHER.md) — experimental new single-file SQLite policy+publication transaction, legacy bypass guard; [change record](changes/M1B_ATOMIC_GOVERNED_PUBLISHER.md) and [policy-bound v2 change](changes/M1B_POLICY_BOUND_PUBLICATION.md). New integrated writes require a separately signed policy revision/head; not production authorization or real ingestion.
- [Dual-admin operator-key governance](OPERATOR_GOVERNANCE.md) — experimental local signed enrollment/revocation and replacement, not coupled to publication; [change record](changes/M1B_OPERATOR_GOVERNANCE.md). No identities or permission grant.
- [Local signer-gated checkpoint publisher](LOCAL_CHECKPOINT_PUBLISHER.md) — experimental SQLite metadata journal with separate operator signatures and CAS; [change request](changes/M1B_LOCAL_CHECKPOINT_PUBLISHER.md). Not a live independent authority or legal data-use grant.
- [Witnessed checkpoint transcript](AUTHORITY_TRANSCRIPT.md) — experimental offline linked receipts and dual-signed rotation under caller-supplied fences; [change request](changes/M1B_AUTHORITY_TRANSCRIPT.md). No live external authority or ingestion.
- [Signed review-head checkpoints](SIGNED_HEAD_CHECKPOINTS.md) — experimental offline signature+SQLite equality check against externally supplied sequence minimum; [change request](changes/M1B_SIGNED_HEAD_CHECKPOINTS.md). No independent freshness source or authorization.
- [SQLite signed-review registry](SQLITE_REVIEW_REGISTRY.md) — experimental persistent local transactions and restart/cross-process checks, not independently authenticated authorization; [change request](changes/M1B_SQLITE_REVIEW_REGISTRY.md).
- [Local signed-review registry](LOCAL_REVIEW_REGISTRY.md) — bounded in-process compare-and-swap history with race/replay tests; **not** durable or trusted authorization; [change record](changes/M1B_LOCAL_REVIEW_REGISTRY.md).
- [Signed source review and revocation](SIGNED_SOURCE_REVIEW.md) — experimental Ed25519 metadata check with permanent same-packet revocation and external trust-root dependency; [change request](changes/M1B_SIGNED_REVIEW_REVOCATION.md). No legal authorization or ingestion.
- [Source intake review packet](SOURCE_INTAKE_REVIEW.md) — binds previously staged CSV/XLSX digests to sanitized caller-declared rights/privacy/retention metadata without granting ingestion or verifying historical availability; [change record](changes/M1B_SOURCE_REVIEW_PACKET.md).
- [UCI-shaped local XLSX reader](UCI_WORKBOOK_READER.md) — optional, **bounded and offline**. Synthetic regressions cover duplicate coordinates and scalar values, mixed scalar/inline payloads, field types, numeric bounds, rich-text compatibility and `Description` privacy. The approved source attempt stopped above 250,000 groups; tests do not imply source completeness or empirical metrics.
- [WorldKernel gateway gate](WORLDKERNEL_GATEWAY_GATE.md) — strict versioned mappings plus experimental exact-pin local execution for the synthetic inventory demo and one code-owned policy world; no HTTP simulation route or hostile-code sandbox.
- [WorldKernel mapping and runtime walkthrough](WORLDKERNEL_MAPPING_WALKTHROUGH.md) — mapping, subprocess protocol, version checks, result validation, resource bounds, tests, learning exercises and limits.
- [M1E-02 local runtime change request](changes/M1E_02_WORLDKERNEL_LOCAL_RUNTIME.md) — scoped acceptance, impact map, compatibility review and exact-head evidence record.
- [M1E-04 policy-world change request](changes/M1E_04_WORLDKERNEL_POLICY_WORLD.md) — fixed registered handler scope, acceptance, impact map, compatibility review and local evidence.
- [WorldKernel policy-world walkthrough](WORLDKERNEL_POLICY_WORLD.md) — handler architecture, state transition, versioned contract, parity oracle, failure behavior, exact-pin tests and remaining isolation limits.
- [M1F-03 engine-provenance change request](changes/M1F_03_ENGINE_EXECUTION_PROVENANCE.md) — versioned trace behavior, selected-output and parity evidence, regressions, impact map and exact-pin validation.
- [Change request template](CHANGE_REQUEST_TEMPLATE.md) — required scope, acceptance and impact-map structure for meaningful engineering changes.
- [Debugging playbook](DEBUGGING.md) — reproduce a failure, trace behavior, identify evidence, patch and add regression tests.
- [Learning guide](LEARNING.md) — guided source reading and independent practice.
- [Generated symbol catalog](generated/SYMBOLS.md) — AST-based index of Python functions, classes, methods, signatures, locations and local imports. Run the generator if the file is not checked in.
- [Agent instructions](../../AGENTS.md) — mandatory change/documentation protocol.
- Existing canonical architecture and roadmap documents live in the parent [docs](../) directory.

## Two types of documentation
**Generated facts:** syntax-level structure such as function signatures, classes, file paths and static imports. Recreate from code with `python scripts/docs/catalog.py --write`. Static analysis does not prove live call graphs, side effects or correctness.

**Reviewed explanations:** responsibilities, design rationale, contracts, state transitions, recovery behavior, failure modes and worked examples. Maintain these alongside code changes, backed by tests and explicit decisions.

## Routine
1. Write the desired behavior and acceptance criteria in a copy of [the change request template](CHANGE_REQUEST_TEMPLATE.md).
2. Follow [the system map](SYSTEM_MAP.md), symbol index, tests and related design records to determine the actual impact.
3. Implement and test. Keep new behavior and old behavior separate in the change description.
4. Update related documents and regenerate the code index in the same PR.
5. Ask an engineer to explain the change without an agent and make a small independent test or modification.

### Commands
```bash
python scripts/docs/catalog.py --write
python scripts/docs/catalog.py --check
python scripts/docs/coverage.py --check
python scripts/docs/evidence.py --check
python scripts/docs/capabilities.py --check
python -m pytest -q
python -m ruff check src tests
```

Documentation CI requires the **committed** symbol catalog to be current, regenerates it for inspection, and verifies every tracked file has a resolving link in the reviewed atlas and local Markdown links exist. This structural check is intentionally stricter than a filename mention. A separate curated claim-to-test checker requires matching guide claim IDs, cited test paths/functions and explicit limitations. Neither guard executes tests or validates prose semantics, statistical models, privacy or execution safety; these require independent review and actual tests.

## Scope and independence
These conventions are shared across WorldKernel, MirrorMind and NeuroShift, but the repositories remain independent. Shared documentation layout does not create shared runtime dependencies. Changes to the *contracts* between projects require separate, coordinated reviews.

## Experimental signed-fence verification

- [Supplied signed integrated-head fence](INTEGRATED_HEAD_FENCE.md) —
  read-only comparison of a signed policy+publication state to one local
  SQLite snapshot using caller-pinned exact current sequence/digest;
  [scoped change request](changes/M1B_INTEGRATED_HEAD_FENCE.md).
  No independent current-head service, live admission or source rights.

## Experimental dual-witness integrated-head continuation

- [Dual-witness integrated-fence transcript](INTEGRATED_FENCE_TRANSCRIPT.md) —
  bounded read-only forward chain of authority-signed combined heads
  with two witness signatures, conditional offline equality and
  classification of *supplied* competing successors.
  [Change request](changes/M1B_DUAL_WITNESS_FENCE_CONTINUITY.md).
  No trusted independent latest state, key custody, real-source rights,
  live publication admission or source ingestion.

## Experimental locally persisted signed combined-state head

- [Separate local integrated-fence registry](LOCAL_INTEGRATED_FENCE_REGISTRY.md):
  opt-in second SQLite file storing fully signed dual-witness forward
  transitions, bounded history replay and registry-only CAS.
  [Change request](changes/M1B_SEPARATE_DURABLE_FENCE_REGISTRY.md).
  Detects publisher-only rollback **conditionally** with an intact
  registry; it is not an external trusted current-head service, a
  cross-file transaction or an authorization/ingestion feature.

## Challenged external-head reads (experimental, no deployed service)

- [Nonce-bound signed HTTPS head client](REMOTE_FENCE_HEAD_CLIENT.md) —
  optional outbound-only comparison of a signed, short-lived remote
  current-head *claim* against the local fully verified registry.
  [Scoped change request](changes/M1B_CHALLENGED_HTTPS_HEAD_READER.md).
  The [G-01 in-process responder](REMOTE_FENCE_HEAD_SERVICE.md) can
  produce the same signed response through a read-only store contract;
  it has no HTTP server, persistence, authentication or separate custody.
  No independently trusted currentness or real ingestion permission is
  provided by this repository. See its [change request](changes/G01_CURRENT_HEAD_SERVICE_RESPONSE.md).

- [Offline interactive report](PORTFOLIO_DEMO.md): exact M1 snapshot with an optional bounded M2-03 scripted preview and explicit abstention rendering; not a hosted UI.

- [Experimental P5 structural residual posterior](CENSUS_STRUCTURAL_RESIDUAL.md) - isolated exact three-axis research estimator; no default or API change.

- [Experimental P5 multiscale learning](CENSUS_STRUCTURAL_MULTISCALE.md) - bounded chronological complete-law pooling, local only.

- [Experimental P5 dictionary pooling](CENSUS_DICTIONARY_POOL.md) - bounded chronological adaptive complete-law combination, local only.

- [Experimental P6 temporal context posterior](CENSUS_TEMPORAL_CONTEXT.md) - exact bounded synthetic lag-context learning, no API/default change.

- [Experimental P6 structured temporal functions](CENSUS_TEMPORAL_FUNCTIONS.md) - exact Boolean lag dictionary, local synthetic scope.

- [Experimental P6 temporal pooling](CENSUS_TEMPORAL_POOL.md) - bounded chronological complete-law combination, local only.

- [M4-01 synthetic maintenance domain selection](changes/M4_01_SYNTHETIC_MAINTENANCE_SELECTION.md) — owner-selected second-domain proposal and explicit M4-02 synthetic-only scope; no maintenance runtime capability is implemented.

## B-06 decision preparation (proposal only)

[B-06 operational acceptance proposal](changes/B06_OPERATIONAL_ACCEPTANCE_PROPOSAL.md) separates a proposed bounded synthetic qualification from actual production acceptance. All values remain unapproved; no deployment or release.

## B-06 offline image preparation

[B-06 offline image specification](changes/B06_OFFLINE_IMAGE_PREPARATION.md) defines the unapproved dedicated Linux preparation image and exact-input offline construction protocol. No image is built or authorized.

## B-06 ALT-06/07 operational readiness preparation

[ALT-06 Linux readiness and admission protocol](changes/B06_ALT06_OPERATIONAL_READINESS.md) compares infrastructure choices, maps all six adapters, defines independent anchor custody, and specifies preflight, smoke, recovery, evidence, and PASS/FAIL/BLOCKED rules. A sanitized read-only smoke runs in the existing `ci.yml` Ubuntu test job. Run #47581298318 passed the read-only identity, procfs, cgroup-v2, filesystem and permission observers on hosted Ubuntu; enforcement, events, containment, external custody and operational acceptance remain unverified. No qualification target is admitted.

[ALT-07 performance protocol](changes/B06_ALT07_PERFORMANCE_PROTOCOL.md) defines phase timings, one-second target sampling, resource metrics, contention, concurrency and recovery measurements. The interval is a target, not a result; no SLO is set.

## B-06 builder isolation preparation

[B-06 builder isolation preparation](changes/B06_BUILDER_ISOLATION_PREPARATION.md) documents the inert plan, recovery requirements and unresolved daemon-level isolation.
