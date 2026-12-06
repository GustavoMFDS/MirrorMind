# MirrorMind master execution plan

## Current execution checkpoint — 2026-12-06

Main is 978cd0fe7d60e7db435d9f1de257f04d841df97a, the normal PR #136 merge, with tree 3a9f6d9f4a177d38f4aa2c8ce560d899d821de56 matching exact candidate f67d5083d84febd47b9159133da38d41f9b927aa. Its exact-head local gate passed 2,819 tests, zero skips and ten checks; receipt SHA-256 baf3174f306b38bd0935963ab7c9c008ff4a90508d7a0f13d6ebdcba3aa97129. The five applicable pre-merge workflows and three post-merge workflows succeeded. Linux evidence is limited to PASS_READ_ONLY_PREFLIGHT, not B-06 operational qualification. The recorded technical opinion was AI-assisted, not independent human review.

PR #135 remains open/draft at published head decf37bfcd74306f2d5d819c422b5476b7c14119. Its separate local reconciliation branch preserves that head and merges current main; its test-only G-02 process-interruption regression and documentation are retained. The reconciled tree preserves all three exclusive paths. Its exact-head local result is recorded in the SHA-bound receipt named in the local gate record. No push, PR update, or merge of #135 is implied here.

Keep B-06 operational controls, G-04 and final M4-03 acceptance blocked as separate gates. Preserve the frozen Windows candidate, all existing source/spend/privacy restrictions, main protections and prior receipts. This plan does not promote any operational capability.

## Historical integrated M3/M4 baseline and local G-02 continuation - 2026-12-02

Main `39a48d9b31bc14b8616f4e152cdf781ba1bc9443` is the normal merge of PR #132 exact head `8be0efe1cda2a06f362351d4ba9d95251692ea26`, with prior main `996c44b223cc4b2b5143cfbca7839388f5c2ca38` as first parent and exact validated tree `a8de6304ca0bbb702033d7c689e6d8bc080a3e04`. All 12 active PR checks and nine post-merge checks passed; hosted Python 3.11/3.12/3.13 each reported 2013 passes, three optional engine skips and one existing warning. Post-merge combined coverage returned to 86.4880059970015%, with the exact three lines and two branches missing from the PR run recovered; the cause of variability is not established. Post-merge receipt SHA-256 `effb114698ed40eb5b08730469681bacf375f509a914eab562629eb40242a0cc`. The local PR gate passed 2016 tests and all ten checks; earlier receipts remain SHA-bound. The scoped owner review exception is not independent review. No open PRs were observed at this checkpoint. M3 engineering and preliminary M4-03 compatibility are integrated, not operational acceptance or release.

Continue locally with [G-02 process interruption regression](changes/G02_PROCESS_CRASH_RECOVERY.md): test-only synthetic signed SQLite registry recovery before COMMIT, with exact predecessor preservation and successful retry. Focused pre-commit suite: 54 passed, no skips. Fresh exact-head local gate and separate publication decision remain pending. No runtime, dependency, workflow or capability changes. Keep M3-05/B-06, G-04/B-03, B-01/B-02, B-04/B-05/B-08 and all existing source, spend and release restrictions. Earlier checkpoints are historical.

This is the cross-milestone execution index, **not** a claim of delivered
capabilities. Read [the agent handoff](CODEX_HANDOFF.md), [current project
status](PROJECT_STATUS.md), [task backlog](TASK_BACKLOG.md), [definition
of done](DEFINITION_OF_DONE.md) and [blockers](BLOCKERS.md) together.
The [accepted decisions](../DECISIONS.md) and [AGENTS.md](../../AGENTS.md)
govern changes; this plan does not silently approve new architecture,
external permissions, financial expenditure or deployment.

## Historical implementation checkpoint — 2026-12-01

The current `main` checkpoint is `334dbcbe25a3a48057230f3b29cff0b2228a0bd3` (PR #133). M3-01's local resource
authorization is integrated as experimental code. M3-02 A1/A2/B1 and the
fixed B2 supervisor/worker are implemented on a local branch at code commit
`2ba24d0e2c1566881e5530d014b714b581a21ce8`; its later exact documentation
checkpoint `b25774ea64df0b68d1ef1696f52be4cfcc325b7b` passed the schema-2
local gate with 1,973 tests and all ten checks. That receipt applies only to
that checkpoint. The owner has authorized continued local M3 work while review,
publication and operational acceptance remain separate; do not publish this
candidate or change PR #132/M4.

M3 code candidate `3ee7bbda2055afb29ff9f12367329d9a61d1a1fb` passed the full
local schema-2 gate with 1,991 tests, zero skips and all ten checks. The
corrected M3-05 sequential sample completed 16/16 synthetic jobs. Both receipts
are exact-SHA local evidence, not Actions, production SLOs or operational
acceptance; details and the superseded first sample are preserved in the
[gate record](LOCAL_QUALITY_GATE.md) and [M3-05 protocol](changes/M3_05_LOCAL_SYNTHETIC_JOB_MEASUREMENT.md).

M3-03 is partial: per-run test-double and operator compute limits exist, but
provider token usage and production quota policy do not. M3-04 now has local
redacted job events, aggregate health and validated SQLite backup/restore;
deployed monitoring and operational acceptance remain open. M3-05 has a
bounded synthetic measurement harness and one corrected local sample; no
performance target or SLO has been accepted.
Linux process evidence remains unavailable locally (WSL exposes only the
Docker utility distribution and the Docker Linux engine is not running); B-08
blocks hosted Actions under the zero-spend rule. B-06 keeps environment,
budget, measured-goal and release acceptance with the owner/operator.

The unpublished B-06 ALT-02 to ALT-05 preparation candidate is tracked
separately on `agent/b06-alt02-platform-contracts`, based on
`f017d48ad37ee8b8b6473998d8dc4078dd44f648`. See the [platform preparation
map](B06_PLATFORM_EQUIVALENCE.md) for fixture-only Linux adapters, the partial
security-equivalence matrix, adversarial tests and the remaining operational
acceptance boundary. This offline work neither resolves B-06 nor changes the
main milestone sequence.

## B-06 ALT-06/07 validation baseline — 2026-12-05

The requested starting candidate at `11cfdf86341535bf6a3b3f9ddfdcf32d0fd81dd1`
(tree `45e768eb03e977b127de4137048151fc334df026`) passed the complete local
gate: 2,776 tests, zero skips, all ten checks. Its receipt and SHA-256 are
recorded in [LOCAL_QUALITY_GATE](LOCAL_QUALITY_GATE.md). The earlier 2,744-test
receipt remains bound to `a10a4d15`; no count is transferred between heads.

The follow-on preparation adds a sanitized read-only adapter smoke to the
existing Ubuntu API CI job, adds `cgroup.controllers` availability and relative
hierarchy depth to the read-only snapshot, and preserves all operational
blocks. The smoke is not an ALT-06 operational cycle. Linux execution and
hosted workflow results remain unverified; current descendants require their
own exact-head receipt. Keep the frozen Windows candidate and the main
milestone sequence unchanged.

## 1. Product goal and scope

MirrorMind is a domain-neutral, evidence-driven decision intelligence
platform. A user poses a decision question, supplies or selects
authorized evidence, evaluates forecasts, compares alternative scenarios
under explicit assumptions and receives a traceable decision report
for human review. The first reference problem is retail inventory:
compare at least three replenishment policies over 28 days, considering
modeled stockout proxies, stock and ordering/cost tradeoffs.

WorldKernel is an optional, independently released simulation engine.
MirrorMind must remain bootable without it. Do not embed WorldKernel
inside the package, make it import MirrorMind, or silently edit its
repository. Statistical/ML models, not generative text, produce numeric
forecasts. Simulation results are conditional on a world model and are
not observations or guarantees.

See [architecture](../ARCHITECTURE.md), [retail MVP](../RETAIL_MVP.md),
[scenario contracts](../CONTRACTS.md), and the detailed
[M1 delivery plan](M1_EXECUTION_PLAN.md).

## 2. Architecture and intended data flow

The following is a **target flow**, not a diagram of today's running API.

```mermaid
flowchart TD
  Q[Decision question and constraints] --> G[Typed API and authorization]
  G --> E[Evidence: source scope, versions, cutoff]
  E --> F[Forecast: locked evaluation, uncertainty]
  G --> O[Bounded orchestration]
  E --> O
  F --> O
  O --> S[Optional versioned simulation gateway]
  F --> S
  S --> W[Independent WorldKernel]
  W --> D[Decision comparison and provenance]
  E --> D
  F --> D
  D --> H[Human review and approval]
```

Cross-cutting governance supplies trust, provenance, budgets, isolation,
audit and recovery. HTTP adapters remain thin; shared contracts belong
in `core/`, domain-neutral logic in `modules/`, source/domain-specific
semantics in `domains/`. Keep the modular monolith until a measured
operational requirement justifies a boundary. Technologies proposed in
the decision log are candidates, not compulsory dependencies.

For **actual** code paths start with the [system map](SYSTEM_MAP.md),
[semantic coverage](SEMANTIC_COVERAGE.md), [repository atlas](REPOSITORY_ATLAS.md)
and [generated symbols](generated/SYMBOLS.md). Read definitions, callers
and tests before changing a contract.

## 3. Delivery sequence and parallel work

| Track | Intended result | Work can proceed now | Gate for closure |
| --- | --- | --- | --- |
| M0 / engineering | Stable scaffold and truthful docs | Reconcile drift, preserve regressions | M0 definition of done |
| G / M1b governance | Bounded checkpoint service experiment with actual client integration | Synthetic signatures, authenticated update tests, recovery | Scoped service acceptance; external trust separately reviewed |
| M1a-b | Validated evidence and authorized acquisition | Synthetic composition, source due diligence, adapter tests | Reviewed actual permission/provenance/availability before real ingestion |
| M1c-d | Evaluated forecasting and uncertainty | Deterministic synthetic baselines, empirical evaluation design | Approved data and predeclared temporal holdout |
| M1e-f | Executable decision workflow | Version mapping, exact-pin local runner for the synthetic inventory demo and one code-owned synthetic policy world, plus the decision trace | Authorized temporal/data evidence, empirical forecast evaluation and any separately required service authentication/isolation |
| M2 | Grounded retrieval, orchestration and usable workflow | Contracts, fake-provider tests, safety controls | End-to-end evaluated RAG/tool workflow and human review |
| M3 | Operational readiness | Isolation, budget, durable job and recovery design/tests | Measured operational and security gates |
| M4 | Generalization | Domain-neutral boundary tests, candidate domain analysis | Second complete reference workflow and optional engine compatibility |

Dependencies are enumerated by ID in [TASK_BACKLOG](TASK_BACKLOG.md).
The governance lane must not become a serial prerequisite for all
synthetic product work. Complete a bounded experimental server/client
slice; then prioritize the runnable vertical decision slice. When a
legal, infrastructure or credential blocker is encountered, mark it in
[BLOCKERS](BLOCKERS.md) and choose an independent unblocked task.
Do not add another speculative authority layer without stating which
concrete acceptance criterion it advances.

### First deliverable to demonstrate

1. A runnable, explicitly synthetic local scenario using existing
   staging and availability-aware backtesting.
2. Two evaluated baseline/model choices and honest uncertainty,
   including missing/late-data abstention.
3. Three conditional replenishment strategies through a verified
   simulation model that represents the declared synthetic inventory/lead-time
   assumptions. The upstream `retail.inventory.demo` proves local SDK
   compatibility only. The M1E-04 MirrorMind-owned handler runs the reviewed
   paired policy rules through the same pinned engine and must exactly match
   the reference transition implementation; it remains experimental and
   does not validate real policies.
4. A decision trace showing observations versus forecasts versus
   simulations, exact assumptions, seeds, versions, cost and review.
5. A simple CLI/API/UI demonstration as appropriate, reproducible by
   a different engineer without privileged credentials.

A synthetic runner does not close the approved-data or actual engine
gates. Do not fabricate empirical performance or simulation results.
Move toward the permitted-data demonstration only once the owner has
reviewed the relevant evidence.

## 4. Source-of-truth ownership

- [Decision log](../DECISIONS.md): accepted architecture and explicit
  changes to design; do not mark proposals accepted automatically.
- [Roadmap](../ROADMAP.md): milestone scope and meaningful release history.
- [Task backlog](TASK_BACKLOG.md): one maintained task ID/status/dependency
  registry; avoid copying the same mutable checklist into other docs.
- [Project status](PROJECT_STATUS.md): dated, commit-pinned synthesis.
- [Blockers](BLOCKERS.md): actual blockers, evidence required to unblock,
  owner and safe workarounds; not a permission grant.
- [Definition of done](DEFINITION_OF_DONE.md): stable acceptance gates.
- [Capability ledger](CAPABILITY_LEDGER.json) plus live
  `GET /v1/capabilities`: reviewed runtime status vocabulary.
- [Evidence map](EVIDENCE_MAP.json): precise source/test-backed claims
  with limitations; existence of a test selector is not a passing run.
- [Engineering hub](README.md): navigation to detailed source walkthroughs.

Update the relevant owner document in each PR, not six duplicative
status reports. Correct stale introductory prose where necessary while
preserving dated historic evidence. If design, docs and code disagree,
record the discrepancy, verify actual behavior and apply the correct
review process; do not resolve it by silently weakening a contract.

## 5. Delivery and review cadence

Each PR implements one coherent bounded slice with a change request,
source-linked guide, positive/adverse regressions, a reproducible
quality receipt, explicit limits and a backlog update. See
[DEFINITION_OF_DONE](DEFINITION_OF_DONE.md) for evidence requirements
and [CODEX_HANDOFF](CODEX_HANDOFF.md) for safe concurrency and the
documentation style. Passing structural guards is necessary but not
sufficient. Do not represent the whole platform as complete while an
essential milestone or human acceptance remains open.
