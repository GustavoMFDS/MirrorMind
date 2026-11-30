# Task backlog — prioritized execution register

## Current integration checkpoint — main #125 merge / PRs #122 and #127 — 2026-11-30

GitHub confirms main `00c201645f6529734556f97c51e902f2844e0383`, the normal merge of #125 from exact head `8a892bb422404f65fac36a86cea96b3017b10353`, preserving #126 main `df2f157cc03f1bf6527caa4aed364da334ecde02`. Five official PR workflows succeeded on the exact #125 head, and nine check runs succeeded on the merge commit. The merged G-02 regression covers controlled SQLite commit denial and reopen rollback only.

| Work item | Status | Next action / boundary |
| --- | --- | --- |
| PR #122 / M3-01 OIDC | Open draft at exact head `a2731512854e8e70a6263254ee043c274328b08a`, based on #126; exact local schema-2 gate passed 1,809 tests, zero skips, ten checks. Current GitHub diagnostics show three successful check runs and no commit-status contexts; API/quality are not evidenced. It is 15 ahead / 5 behind current main, and GitHub reports `dirty` | Merge current `main` normally into the branch, preserve the OIDC lock and fail-closed tests, run the full exact-head gate, then seek independent review. Resource ACL, retrieval/tool authorization and deployment acceptance remain open |
| PR #127 / M4-01 synthetic maintenance | Open documentation proposal; the published baseline head was `598a9d5466464423b3030ed7afd2538d7dcfa94e`. Current exact head, gate receipt, hosted state and review state are recorded in the live PR body | Complete independent review and normal integration of M4-01 before implementing M4-02; preserve the synthetic-only proposal boundaries |
| PR #125 / G-02 denied-commit regression | Integrated normally at `00c2016`; five official PR workflows succeeded on exact head `8a892bb`; post-merge main has nine successful check runs. The separate local candidate `8c4fcab` passed 1,796 tests and ten checks but differs from the published PR head in five documents | Reuse integrated regression. Do not claim process-crash recovery, hardware durability or external authority |
| PR #126 / exact temporal optimization | Integrated normally at `df2f157` | Reuse main baseline; do not duplicate optimization commits |
| M2-05 offline decision report / PR #99 | Integrated experimentally at `f94296f` from final docs-only head `f267d1e` | Reuse for bounded offline composition only; no live provider, route, persistence, reviewer identity or action authority |
| G-01 current-head responder | Integrated experimentally through PR #61 | Do not duplicate; no HTTP listener, persistence, ACL or independent authority |
| M1 synthetic end-to-end | Integrated experimental; test-double, exact-pinned local WorldKernel provenance and late-publication abstention demonstrated | Preserve synthetic-only status; no empirical or production claim |
| M4-02 maintenance workflow | Planned; no source, tests, model card or dataset card | M2-05 satisfies only the offline-report dependency; wait for M4-01 independent acceptance and integration |
| UCI #352 | Stopped at the approved group cap | No reread, retry, sampling, chunking, reacquisition or cap increase |
| Census | Archived release prerequisite | Option B: wait for a release-specific archived artifact; no acquisition or processing |
| WorldKernel | Exact-pinned local synthetic handler works; selected result and parity source are separately recorded | B-04 remains open for broader hostile-code/service isolation |
| M2-04 live provider | Blocked by B-05 | No credentials, paid service or external transfer; retain local scripted tests |
| M2-06 applied-AI acceptance | Blocked by dependencies | Requires approved M1F-03 evidence/forecast/simulation and M2-04 provider acceptance |

Use each live PR body for its exact candidate receipts and hosted status. Local validation is not CI. Keep zero paid Actions spend, existing protections and all verifiers; do not manually rerun workflows or infer a billing cause.

## Historical checkpoint — main #126 before PR #125 merge — 2026-11-30

GitHub confirms main `df2f157cc03f1bf6527caa4aed364da334ecde02`, normal merge of PR #126 from exact head `2955a0429f4da16cd3237b62d92889fd24f91138`. The exact head has 12 successful official checks and two conditional skips; its PR record reports 1,795 tests and ten local checks. This evidence does not transfer to later descendants.

| Work item | Status | Next action / boundary |
| --- | --- | --- |
| PR #122 / M3-01 OIDC | Open draft at `19c220c`, based on prior main `201e0c8`; old six-check local and official receipts are tied to that base | Reconcile to current main; preserve OIDC lock and fail-closed tests; then obtain exact-head validation and independent review. Resource ACL, retrieval/tool authorization and deployment acceptance remain open |
| PR #125 / G-02 fence-abort regression | Open at `aa09ab2`, based on prior main `201e0c8`; hosted quality was cancelled during coverage and remains unsatisfied | Reconcile to current main. Do not bypass or reclassify cancellation, infer billing, or request paid reruns; retain independent review |
| PR #126 / exact temporal optimization | Integrated normally at merge `df2f157` | Reuse as current main baseline; do not duplicate its optimization commits |
| M2-05 offline decision report / PR #99 | Integrated experimentally at `f94296f` from final docs-only head `f267d1e` | Reuse for bounded offline composition only; no live provider, route, persistence, reviewer identity or action authority |
| G-01 current-head responder | Integrated experimentally through #61 merge `eea1145` | Do not duplicate; no HTTP listener, persistence, ACL or independent authority |
| M1 synthetic end-to-end | Integrated experimental; default test-double, explicit local WorldKernel parity provenance and late-publication abstention demonstrated | Preserve synthetic-only status; no empirical or production claim |
| M4-01 synthetic maintenance | Owner-selected documentation proposal reconciled with #126; exact candidate `8a1a80d` passed the ten-check local gate (1,795 tests, zero skips) | Publish a separate documentation review candidate; wait for independent review/integration before M4-02 implementation |
| M4-02 maintenance workflow | Planned; no source, test, model card or dataset card | M2-05 report dependency is met; do not implement until M4-01 review/integration is accepted |
| UCI #352 | Stopped at approved group cap | No reread, retry, sampling, chunking, reacquisition or cap increase |
| Census | Archived release prerequisite | Option B: wait for a release-specific archived artifact; no acquisition or processing |
| WorldKernel | Exact-pinned local synthetic handler works; selected result and parity source are separately recorded | B-04 remains open for broader hostile-code/service isolation |
| M2-04 live provider | Blocked by B-05 | No credentials, paid service or external transfer; retain local scripted tests |
| M2-06 applied-AI acceptance | Blocked by dependencies | Requires approved M1F-03 evidence/forecast/simulation and M2-04 provider acceptance |

The prior #122→#125 isolated analysis tree `6fc94b9a5eeb4c1d0c249f7654c79168e29c9615` passed 1,780 tests, zero skips, six local checks and both mypy commands on base `201e0c8`. It is not the post-#126 integrated tree and is not CI or merge evidence. Revalidate the exact descendant before integration claims. Preserve zero paid Actions spend, required checks and branch protections.

## Historical integration checkpoint — main #123 / PR #124 base — 2026-11-30

Main at reconciliation is `ed21a16a06704f894caa7b241dc698ec0eb32591`, the normal merge of PR #120.
PR #119 merged at `4f42193b20c55c8b408b12d0ab42405e6b9b1e69`.
Both exact PR heads (2de3b73 and 160c52d) passed 12 official checks with
two expected conditional skips. See [integration evidence](https://github.com/GustavoMFDS/MirrorMind/issues/118#issuecomment-7262049546).
The #120 final tree equals the tested PR tree. The owner-side technical
review exception was scoped to those integrations; no independent formal
approval is asserted. Main post-merge CI is separate.

This isolated P3-C reconciliation preserves the committed ancestry at
`d31405a3f3915b211edd9118eeab58a186af2c67` and the integrated main; the original Codex worktree is untouched.
P3-C is an offline synthetic diagnostic, not a promoted estimator. Its
36-path/144-origin replays and prior receipts are recorded in the
[P3-C change request](changes/M1C_04_ISSUE_118_P3C.md) and
[model card](model_cards/ISSUE_118_P3C_SYNTHETIC.md). Earlier receipts
do not attest to this combined descendant. No new full gate is claimed
until a receipt exists for the exact candidate.

Keep the no-acquisition/no-UCI-reread boundary, existing retention and caps,
zero paid Actions spend, required checks and branch protections. Census
release identity, rights and temporal evaluation remain separate gates.
No production readiness, forecast promotion, causal or action authorization.

| Work item | Status | Next action / boundary |
| --- | --- | --- |
| P3-F / #119 | Integrated | Preserve archive evidence and corrected replay note; no duplicate merge |
| P4-D/E / #120 | Integrated | No duplicate implementation, no promotion |
| P3-C | Isolated reconciliation | Exact candidate gate, review and separate PR |
| UCI #352 | Stopped at approved group cap | No reread, retry, sampling, chunking or cap increase |
| Census | Archived release prerequisite | No acquisition or processing absent separate approval |
| WorldKernel | Optional local handler | No hostile-code isolation claim; B-04 open |
| M1 synthetic / M2-05 | Integrated experimental | Preserve offline and human-review boundaries |
| Parallel P4 variant | Preserved | No duplicate publication |

Further experiments require a distinct frozen protocol and concrete question.
Retain negative findings, exact receipt boundaries and historical records.

Historical checkpoint text is preserved in parent commits ed21a16a06704f894caa7b241dc698ec0eb32591 and d31405a3f3915b211edd9118eeab58a186af2c67.

All older checkpoint sections below are historical, including their then-current queue and review instructions; they do not override this record or live GitHub state.

## Historical Current queue checkpoint — 2026-11-29

Main is `843fc5f4ea8310947f2626f486561de56401f3e2`. The synthetic M1C-04
stack is #110 `ce9eb9f` → #111 `0837d80` → #112 `d51378d` → #113 `f93f41e`.
All heads were reconciled after the #110 documentation correction without
conflicts or feature duplication. Their exact local gates passed 1,480,
1,486, 1,497, and 1,508 tests respectively, with zero skips and all six
checks; each applicable synthetic CLI replay matched. They remain open and
draft with no independent reviews or inline threads. Current main-target
workflow filters exclude these parent-target branches, so no CI result is
claimed. Keep the chain review-pending; do not merge before the separate
topological integration decision.

Receipts, hashes and exact commands are in
[LOCAL_QUALITY_GATE](LOCAL_QUALITY_GATE.md) and the live PR descriptions.
No external research data was acquired; these experiments remain synthetic
and unpromoted.

## M2-05 PR #99 previous checkpoint - 2026-11-29

The last reconciled checkpoint was exact published head b07441057a890be078fbf63e7681f9ad911f7ffa, based on main 843fc5f4ea8310947f2626f486561de56401f3e2. It passed 1,032 tests, zero skips and all six local checks with reviewed WorldKernel 0.0.1; receipt SHA-256 932F53F2DF9645C8B62802E18570CD4C7D3A42085BADF0CFDE1B5A2BC25F887D is in [LOCAL_QUALITY_GATE](LOCAL_QUALITY_GATE.md).

Five PR-triggered GitHub Actions runs were observed for this exact head: [Python API CI](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46213515869) (test and Python 3.12/3.13 compatibility succeeded), [repository quality](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46213515892) (package, quality and container-smoke succeeded), [engineering documentation catalog](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46213515893) (symbol-catalog succeeded), [research maintenance](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46213515867) (benchmark succeeded; release-rehearsal skipped), and [public portfolio site](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46213515894) (build-site succeeded; deploy and artifact-upload step skipped). Combined-status query returned no entries; review and thread queries were empty. The current source-metadata documentation follow-up requires its own exact-head gate and GitHub query. Keep #99 review-pending; do not report merge approval.

Docs-only candidate 47bacc6c062649e1b8666be78dd3f86738757a69 reconciles Census source metadata and corrects exact-head Actions evidence. It passed the full local gate with 1,032 tests, zero skips and six checks using the reviewed WorldKernel pin; receipt SHA-256 0B959FAB577AA4BF203913E5B15970CDF1FDB789D481A1976C32EE31BFD58B36. Treat this as a historical local checkpoint and verify the live PR head before acting.

Before this documentation-only refresh, PR #99 was open/non-draft and
mergeable at published head `eb6b7aa490a0a1ed63d5bf481659a1402a0d6238`.
Its exact local
gate passed 1,032 tests, zero skips and all six checks; receipt SHA-256
`810C0B8D45B3FF82DAF737CBF1C71CD1E386F021690AFD1FC8BF7D50A9AF4E87`.
Five exact-head hosted workflows completed successfully on merge ref
`35801cc36b6b65a3981c7385b5a0edf6992c2bc0`, with deploy and release
rehearsal conditionally skipped. No independent review or inline thread was
found. These results apply only to `eb6b7aa`; the live PR body is authoritative
after this checkpoint, and every later head requires its own gate.

Priorities: preserve the M1 synthetic end-to-end path, keep real UCI/Census/
ALFRED acquisition and evaluation behind B-01/B-02 permissions, then advance
M2 after the current review queue is consolidated. B-08 constrains hosted
evidence only; do not infer billing, spend, increase limits, register a
runner, weaken checks, or change protections.

## Historical queue checkpoint before ancestry reconciliation — 2026-11-28

Immediately before this documentation refresh, PR #99 was open, non-draft and
mergeable at exact published head `520db4e57e6a1de4334a8aff5e6a1c299e1ddca5`
against `main`
`843fc5f4ea8310947f2626f486561de56401f3e2`. Its complete temporary local
gate passed 1,032 tests, zero skips and all six checks with reviewed WorldKernel
`0.0.1`; receipt SHA-256 is
`BA0A615DA903273CC3992834EE9BA1EC6BE95D925E6FCA5319028063D7677305`. Six hosted
workflows completed on merge ref `afdf9cc1796fc21b5ef001a696d7dc9fccb71bd1`:
12 check-runs succeeded and two workflow-conditional jobs (`deploy`,
`release-rehearsal`) were skipped. The hosted evidence applies only to this
exact head and merge ref. No independent review or inline thread was found on
#99. Its live body is authoritative for any later published head; this
documentation refresh requires its own exact local gate.

The local documentation candidate `5f22d7e44efc3d7091e060fe200bbc80ee9fcbdf`
then passed the complete gate: 1,032 tests, zero skips and all six checks with
the reviewed WorldKernel pin. Receipt:
`results/local-quality-gate-5f22d7e44efc3d7091e060fe200bbc80ee9fcbdf-workspace.json`
(SHA-256 `B1C2A6C22BE1F1CDF6530192AF434BAE3A94387A074B49CFBBE3A6666F4C30DE`).
An initial restricted-sandbox attempt exceeded 100 seconds without producing
a result or receipt; the unchanged gate then passed with loopback in the
authorized local environment. This is local evidence only. Hosted workflows
above apply only to `1a27786`. The final documentation-inclusive descendant
was gated separately; its exact published head, local receipt and current
GitHub query belong in the live PR body. Any later commit needs a fresh gate.

PR #113's cumulative synthetic head
`e9780bcec355c5bae08952c06bd13361eed6f20b` was independently gated in a
disposable worktree: 1,508 tests, zero skips and all six checks, with the exact
reviewed WorldKernel pin. The fixed CLI report was regenerated and verified
byte-for-byte (`REPLAY MATCH`); its embedded protocol digest is
`b6459e975d29fecd723ced4d45d1baa8d73df835be41308e58112c46291e6dcb`, while
the generated artifact SHA-256 is
`9ADB95820FEDB340DCF07B135C87D747B3CAE5EB63606A2DB2FB4577CB1F127F`. The
report is synthetic-only and does not promote the model or establish causal,
forecast or action authority. The exact GitHub query found no reviews, inline
threads, workflow runs or combined statuses for this feature-branch head; the
PR remains open, draft and review-pending. Full command, receipt, and limits
are in [LOCAL_QUALITY_GATE](LOCAL_QUALITY_GATE.md).

Its parent PR #112 head
`6814ce95ad23bdaaf6f3924cb22be5670bb9fe60` was independently gated in a
detached worktree: 1,497 tests, zero skips and all six checks with reviewed
WorldKernel `0.0.1`. The example separately reproduced protocol digest
`d1ee5add618a8ce97248f0a69c5cff7960a0060626f9bef23e5e38ec6084a1a6` and
passed byte-for-byte `--verify` replay; artifact SHA-256 is
`B95BEF25C88F85CD05F491621FC7F2E51A314B04736E1A44DB954DC01F390A5D`. Exact
GitHub queries found no reviews, threads, workflows, check-runs or statuses.
PR #112 remains open and draft, stacked on #111. Receipt, model scope and
reproduction commands are recorded in [LOCAL_QUALITY_GATE](LOCAL_QUALITY_GATE.md)
and its live PR body.

The ancestor PR #111 head
`d0aa96d12b4fea619592abc71f3eda0ffaaa8987` was independently gated: 1,486
tests, zero skips and all six local checks with the reviewed WorldKernel pin.
Its fixed-seed matched-hypotheses and locked WO-08 reports both returned
`REPLAY MATCH`, with digests
`81007efa825ec95cb1125ee7c19704ce74f7f42264a46013fec69db6ffbaed33` and
`36c3b3aa21b0d67ac545aaadcc435b2bed2ffe8a3e767ee408382aa747f2dc6f`.
Exact GitHub queries found no reviews, threads, workflows, check-runs or
combined statuses. Keep #111 open and draft pending independent review; the
missing workflow runs are expected for the feature-branch target and do not
show a billing cause. Detailed receipts and commands are in
[LOCAL_QUALITY_GATE](LOCAL_QUALITY_GATE.md) and the live PR body.

This checkpoint supersedes older summary claims that #111–#113 gates were not
independently reproduced. Other descendants, including #110, remain subject
to exact-head validation; evidence does not transfer along the stack.

## Historical PR #99 checkpoint before `1a27786` — 2026-11-28

At the last remote query before this documentation-only refresh, PR #99 was
open, non-draft and mergeable at exact head
`5fa49d63c0dcf99b11192ded84feac0a9df35288` against main
`843fc5f4ea8310947f2626f486561de56401f3e2`. Its documentation-only update
passed the full local gate: 1,032 tests, zero skips, six checks and the exact
reviewed WorldKernel pin. Five hosted PR workflows completed successfully on
the corresponding merge ref; two conditional jobs skipped, and hosted pytest
reported 1,029 passed with three optional WorldKernel skips. Run links and the
receipt are in [LOCAL_QUALITY_GATE](LOCAL_QUALITY_GATE.md). No review
submissions or inline threads were found on #93–#113 in the current query.
Treat the research stack as review-pending and retain the topological owner
decision boundary.
This exact-head snapshot is superseded by any later push; the live PR body is
the current record for a newer head.

## Historical checkpoint after PR #92 - 2026-11-28

Remote `main` is `843fc5f4ea8310947f2626f486561de56401f3e2`, merge commit for
PR #92. PRs #87–#92 are integrated; PR #87's corrected
M2-03 implementation is available to downstream work. Earlier gate evidence
remains scoped to its exact recorded SHA. A complete local gate has now passed
on integrated `main` SHA `843fc5f4ea8310947f2626f486561de56401f3e2`: 1,027
tests, zero skips and all six checks with WorldKernel at the reviewed pin.
Receipt: `results/local-quality-gate-main-843fc5f4ea8310947f2626f486561de56401f3e2-workspace.json`.
The current local candidate
`codex/m2-05-usable-decision-workflow-20261128` advances M2-05 with an
abstention-safe offline report and opt-in scripted orchestration preview.
The documentation-inclusive candidate is [PR #99](https://github.com/GustavoMFDS/MirrorMind/pull/99).
Immediately before its latest status refresh, code head
`b8695a37ccb8ec68aebc75003f5d3c0ed3879e5b` passed 1,032 tests, zero skips,
all six local checks and the success/abstention CLI smoke. Status commits
`4fa243b654c96e928ea480bd9ee25b4d5157eddc` and
`34141eba0d4ea6b76b06fdce57a89afddd6743de` and recorded PR #99 head
`82962e06e7d76f901092721a32742f59b261cef7` each passed 1,032 tests, zero skips
and all six local checks. The #829 receipt is historical:
`results/local-quality-gate-82962e06e7d76f901092721a32742f59b261cef7-workspace.json`;
its exact official query returned 12 successes and two conditional skips. A
later exact PR #99 head `94f0850d17a01e76fb1b97ec96cfcdf35c2c05fc` passed
1,032 tests, zero skips and all six checks; GitHub returned 12 successes and
two conditional skips among 14 check-runs. Later status-only commits `53f12b0`
and `1d653ac` also passed the exact local gate with 1,032 tests, zero skips
and all six checks. The `1d653ac` exact-head query returned zero workflow runs
or combined statuses at that time. PR #99 was at head
`7ceda9c5811b8f220f955501478d0539a9be1e56` has five observed pull-request
workflow runs on hosted runners, testing merge ref
`271bcd4d832f48cd5a371a3ef4a0c9bf26a4c2f5`: all executed jobs succeeded,
with `deploy` and `release-rehearsal` conditionally skipped. Its Python API
log reports 1,029 passed and three optional WorldKernel tests skipped because
that dependency was absent in the hosted job. The exact-head local receipt
records all six checks passed with the reviewed WorldKernel installed. The
legacy combined-status query returned no records. These results remain
SHA-specific; gate each later commit. The subsequent documentation-only local
commit `47ac2d6759208998315e1a7554895741e0a898fe` also passed 1,032 tests,
zero skips and all six checks with the reviewed WorldKernel pin. Receipt:
`results/local-quality-gate-47ac2d6759208998315e1a7554895741e0a898fe-workspace.json`.

The prior published PR #99 head was documentation-only SHA
`c194821ccff27d10d569e24b33bb1d9d6a52600e`. Its exact local gate passed
1,032 tests, zero skips and all six checks with the reviewed WorldKernel pin;
the current receipt and hosted-workflow evidence are recorded in
[LOCAL_QUALITY_GATE](LOCAL_QUALITY_GATE.md). Five hosted pull-request
workflows succeeded on merge ref `dafde3a4584b81268d38ce12e4d892bc690c774c`,
with two conditional skips; the hosted suite had three optional WorldKernel
skips. PR #99 remains open, non-draft and mergeable. Current GitHub review and
thread queries returned none for #99 and #93. These are review-pending
candidates, not approved integrations.

The local branch also has documentation-only gate checkpoint
`c48ea7deeda9f29c282b582227a0bd9fea1b3d85`: 1,032 tests, zero skips and all
six checks passed with the exact WorldKernel pin. Its receipt is in
[LOCAL_QUALITY_GATE](LOCAL_QUALITY_GATE.md). No official Actions result is
claimed for this SHA; the observed workflows above remain specific to
`c194821` until a new head is published and queried.

| Work | Current state | Next acceptance gate |
| --- | --- | --- |
| PRs #87–#92 | Integrated normally; #87 fixes nested provider-turn revalidation, and #89–#92 deliver retrieval/search improvements. | Do not replay commits; preserve branches needed by separate work. Do not transfer PR-head gate evidence to merge SHAs. |
| PRs #60/#61 | Merged into main; GitHub reports merge commits `8c871adeef3b7f74e0c30cd20be49c86105dca78` and `eea114554615509d8a0286621b81c323c2779c7a`. | Treat as incorporated; do not replay their commits or refer to them as open. |
| M1C-04 synthetic research stack (#110–#113) | Four open, draft, mergeable PRs form the current validated ancestry chain: #110 `ce9eb9f` → #111 `0837d80` → #112 `d51378d` → #113 `f93f41e`. Exact local gates passed 1,480/1,486/1,497/1,508 tests, zero skips and all six checks. Synthetic CLI reports for #111–#113 replayed exactly; #110 observatory/timeline replayed and its lab default was deterministic. Current review/thread queries found none. The PRs target parent branches and receive no hosted workflows under the repository's `main`-only pull-request filters; this is not CI evidence. | Stop extending the stack. Keep outputs synthetic; obtain independent review and the separate owner integration decision in topological order. Census acquisition and empirical evaluation remain blocked by B-01/B-02; the UCI source attempt is separately stopped by its group cap. |
| M1 synthetic vertical slice | Integrated through PR #62; remains experimental. | Keep M1 empirical and production criteria open until source rights, availability evidence, temporal evaluation and service controls pass. |
| UCI #352 pilot | MM-024 invoice classification is present; 11 dedicated synthetic regressions pass. A focused rerun collected 18 cases across four regression functions and passed. The earlier approved source attempt already excluded unverified prefixes before aggregation but stopped above 250,000 product-day groups, with no projection or metrics. | No retry, chunking, sampling or cap increase; preserve aggregate-only exclusions and delete private snapshot by `2026-12-26`. |
| B-01/B-02 Census lane | Protocol and metadata only; no Census files, FRED/ALFRED responses or credentials acquired. CB26-181's official “Advance Monthly Retail Trade Report Tables” link resolves to `https://www.census.gov/retail/marts/www/marts_current.xlsx`; metadata-only HEAD returned Excel MIME type, `Last-Modified: 2026-11-17 13:30:10 GMT`, no ETag/Content-Length. Current-named URL is not release-pinned; no response body was fetched. Landing-page headline values were viewed incidentally, not copied or used. FRED/ALFRED remains NO-GO under posted terms. | Owner decision: authorize one guarded capture for quarantined notices/provenance/schema inspection only, or wait for a release-specific archive artifact. Guard requires the page still identify CB26-181 and URL/Last-Modified still match; otherwise no fetch. No numeric parsing, evaluation or other-vintage fetch. Then obtain artifact-rights and separate processing approval. Maintain synthetic-only tests. |
| M2-03 | Integrated by PR #87 as local experimental scripted orchestration. | Preserve fixed tools, budgets, untrusted draft and no-action boundary; live provider remains gated by B-05. |
| M2-05 | [PR #99](https://github.com/GustavoMFDS/MirrorMind/pull/99) was open and non-draft at the last recorded head b07441057a890be078fbf63e7681f9ad911f7ffa (verify live head before acting). The exact local gate passed 1,032 tests, zero skips and all six checks with reviewed WorldKernel; receipt SHA-256 932F53F2DF9645C8B62802E18570CD4C7D3A42085BADF0CFDE1B5A2BC25F887D. Five exact-head GitHub Actions workflows ran; all executed jobs succeeded, with deploy, release-rehearsal and one artifact-upload step conditionally skipped. Review and combined-status queries were empty. CLI smoke remains scoped to prior code head b8695a37ccb8ec68aebc75003f5d3c0ed3879e5b. | Await independent review; preserve experimental/offline limits. Do not merge without the separate integration decision. |
| B-08 Actions | The owner reports exhausted included allowance and authorizes zero paid spend. Five PR-triggered workflows ran at exact #99 head b074410; executed jobs succeeded, with deploy, release-rehearsal and artifact-upload step skipped. Combined status was empty. This neither establishes current quota nor explains historical no-run events. #110-#113 target parent branches excluded by the main-only pull_request filter. A persistent shared-workstation runner would expose its host to untrusted code; none was registered. | Keep zero spend and protections. Run local exact-head gates for parent branches; collect hosted annotations/steps on any future failure. Do not alter filters, required checks, protections or verifiers. |

### Newly observed research stack heads — 2026-11-28

| PR | Reported head | Current evidence |
| --- | --- | --- |
| [#110](https://github.com/GustavoMFDS/MirrorMind/pull/110) | `ce9eb9fcb47cf9e00b0cc33c82535c0bacf3d7f1` | Open draft, mergeable, based on #109; 1,480 tests, zero skips, six checks; observatory and timeline replayed, lab default deterministic. No reviews or threads; hosted workflow excluded by base-branch filter. |
| [#111](https://github.com/GustavoMFDS/MirrorMind/pull/111) | `0837d80d783d6cd84d4b39fb5e08e223ffca7941` | Open draft, mergeable, based on #110; 1,486 tests, zero skips, six checks; hypotheses and WO-08 reports returned `REPLAY MATCH`. No reviews or threads; hosted workflow excluded by base-branch filter. |
| [#112](https://github.com/GustavoMFDS/MirrorMind/pull/112) | `d51378dcc4353d91f52cc693f435290873d5f3d7` | Open draft, mergeable, based on #111; 1,497 tests, zero skips, six checks; shared-innovations report returned `REPLAY MATCH`. No reviews or threads; hosted workflow excluded by base-branch filter. |
| [#113](https://github.com/GustavoMFDS/MirrorMind/pull/113) | `f93f41ec2926c864ab9d75a0cb841ca38c5518b8` | Open draft, mergeable, based on #112; 1,508 tests, zero skips, six checks; partition report returned `REPLAY MATCH`. No reviews or threads; hosted workflow excluded by base-branch filter. |

## Historical pre-#87 checkpoint - 2026-11-28

Remote `main` is `00e6cf11ac05a94055242573fd3cfc18086bad10`, merged through
PR #88 as a child of `d41e661`; its exact SHA has 11 successful official check-runs.
At sync start, PR #87 was open and unmerged at published head
`48fc51db949cf5626b50d3f97b5304388a9b1076`. The latest synchronized
published head before the review correction was `b931bbe2279dd0865f535e0f56e5165ed402ef96`.
The local `codex/m2-03-tool-orchestration-20261127` branch preserves that
history and incorporates `main` through merge `66b591317b375a270b5d0ed682c94e161d52a956`.
The exact merge checkpoint passed the full local gate: 1,014 tests, zero
skips, six checks. That earlier receipt used cryptography 46.0.7. The local
venv is now aligned to 50.0.0. Exact `b931bbe` then passed the local gate with
1,014 tests and zero skips; its exact check query returned 12 successes and
two workflow-conditional skips. Independent review found a `model_copy`
validation bypass. The current M2-03 candidate adds strict plain-data
revalidation and regression coverage; use the live PR for its exact commit,
gate receipt and check state. Correction commit `48e7efe` passed 1,019 tests,
zero skips and six local checks. Re-query after each later push.

| Work | Current state | Next acceptance gate |
| --- | --- | --- |
| M1 synthetic vertical slice | Integrated experimentally through PR #62; M1 empirical evaluation and production acceptance remain incomplete. | Keep claims synthetic until approved source rights, availability evidence, empirical evaluation and service controls are satisfied. |
| UCI #352 empirical pilot | Blocked after the approved call exceeded the 250,000 product-day group limit; no complete projection, exclusion counts or metrics. MM-024 invoice classification is already implemented and documented. | Do not reread, chunk, sample or increase limits. Preserve private-snapshot deletion by `2026-12-26`. |
| B-01/B-02 Census lane | Metadata/protocol preparation only; no Census or FRED/ALFRED values acquired. | Continue no-byte diligence. Exact Census artifact rights and owner decisions precede even file-byte inspection; FRED/ALFRED remains NO-GO absent written permission and series rights. |
| [PR #87 / M2-03 bounded orchestration](https://github.com/GustavoMFDS/MirrorMind/pull/87) | Main sync completed at `66b5913`; independent review correction revalidates nested provider turns before dispatch. Regression tests, walkthrough, debug/learning docs and evidence map are updated. | Exact candidate gate/check status is in the live PR. Obtain independent re-review; keep #87 unmerged until normal review and protections approve. |
| M2-05 usable decision workflow | Planned; depends on M1F-02 and M2-03. | After #87 review/integration, advance the local/API/UI workflow: run status, reproducible report, uncertainty and human review across normal/failure paths. Keep M2-04 real-provider work gated on B-05. |

## Historical review reconciliation - 2026-11-27

Current `main` is `d41e661d298255957979779691c2f9f4dbf36461`, following PR #82's
normal merge at `c31ecd6dbf3f68be8726bdba2b23a813226c2618` and the subsequent
typing-debt/public-coverage-floor commit `128c266`, public dependency-lock
commit `c8b93da` and package-typing gate commit `d41e661`. PR #79 merged at `5100ebf42265e01b65856e7ba91b659ff1b487c7`
with the curated portfolio/index update; PR #80 adds bounded synthetic
benchmarks and read-only release preparation. PR #77 merged normally at
`540c474`, preserving reviewed head `df7c450523a8f3475e0a8161936f6ac80e705720`;
nine official contexts passed on that PR head. PR #78's final head
`8c8f8627a7162cb766a70d264569d3fcc2d442c8` passed the exact local gate (968
tests, zero skips, six local checks) and six observed official jobs across
documentation catalog, Python API test/compatibility, and repository
quality/package workflows (runs [46072345590](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46072345590),
[46072345631](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46072345631),
and [46072345603](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46072345603)).
Combined-status queries for `540c474`, the #78 merge and current `main` returned
no entries; do not transfer PR-head results to merge commits. Receipts and
scope notes remain in [LOCAL_QUALITY_GATE](LOCAL_QUALITY_GATE.md) and
[REX_QUALITY_PACKAGING](REX_QUALITY_PACKAGING.md).

PR #79's exact head `b5c1bcc3dff7106e2f370c648c836b3251b17f45` passed its
local gate (970 tests, zero skips, six checks); seven observed workflow jobs
succeeded and the main-only `deploy` job was skipped. PR #80's exact head
`e6a28acd5cf0470c8d8628d6ee5957f3815d3f67` passed 976 tests, zero skips and
six local checks; eight observed jobs succeeded, while only the main-only
deployment and manual release rehearsal jobs were skipped. Their workflow
records are linked in [LOCAL_QUALITY_GATE](LOCAL_QUALITY_GATE.md). Combined
status for current merge `7efced5` returned no entries. The benchmark is
observational, and release preparation does not create or authorize a release.

PR #81's exact head `41e6db8618a00c93f3a00ca6638ed96ab623dcbc` passed 977
tests, zero skips, and six local checks. Nine applicable jobs succeeded across
five workflows: docs catalog, public site build, quality/package/container
smoke, API test and Python 3.12/3.13 compatibility, and synthetic research
benchmark. Main-only deployment and release rehearsal were skipped.
Combined-status queries for the PR head and merge `10b94c9` returned no
entries; preserve official workflow evidence at its exact head in
[LOCAL_QUALITY_GATE](LOCAL_QUALITY_GATE.md).

PR #77 resolves the MM-009 wording follow-up alongside REX-09/10. The active
candidate now records the owner's MM-024 UCI clarification. Its branch
`codex/mm009-mm023-reconcile-20261127` is ancestry-merged with current main
at `ccd74d72b7d30cafaef10d36ac44857c629b6a08`. No parser code is needed:
MM-022 already implements the approved UCI-only classification, with synthetic
regressions for supported and rejected formats, aggregate-only exclusion
counts and redaction. This increment updates the decision, dataset/source
records, status and learning material. It is merged through
[PR #78](https://github.com/GustavoMFDS/MirrorMind/pull/78) at
`291562a`; its final head `8c8f862` passed the local gate and six observed
official jobs. It changed no parser contract and did not reread the workbook.

The UCI #352 source call exceeded the owner-approved 250,000 product-day group
ceiling before returning a complete projection. It produced no complete
exclusion count or metrics. MM-024 reclassifies a subset of rows already
excluded before sales grouping, so accepted rows and cardinality do not change.
Do not retry, chunk, sample or raise the cap under this decision. Preserve
snapshot deletion by `2026-12-26`. M1 synthetic end-to-end is integrated;
M1 empirical and production acceptance remain incomplete.

**Baseline:** main `d41e661d298255957979779691c2f9f4dbf36461`. PR #52–#59 were
incorporated through #62; #60/#61/#64 through #66; Census #63 through #67;
#77–#81 are integrated. The portfolio/index, synthetic benchmark/release
preparation and developer-onboarding updates are present. Merged branches
preserve ancestry and must not be replayed. See [PROJECT_STATUS](PROJECT_STATUS.md),
[MASTER_EXECUTION_PLAN](MASTER_EXECUTION_PLAN.md),
[DEFINITION_OF_DONE](DEFINITION_OF_DONE.md) and [BLOCKERS](BLOCKERS.md).

## Historical follow-up queue before PR #87 integration

| Work | Current state | Next acceptance gate |
| --- | --- | --- |
| PR #78 / MM-024 UCI policy | Merged normally at `291562a`; final head `8c8f862` passed 968 tests, zero skips, six local checks and six observed official jobs. | Preserve the no-reread/no-partition/no-cap-increase stop and snapshot deletion deadline. |
| UCI empirical pilot | Blocked after the approved call stopped above 250,000 product-day groups; no projection, complete exclusion counts or metrics. | Requires a separately reviewed evaluation design and explicit owner/model-review approval before changing the call strategy or bounds. Keep tests synthetic and snapshot deletion deadline. |
| B-01/B-02 Census lane | Metadata/protocol preparation only; no Census or FRED/ALFRED values acquired. | Continue no-byte due diligence; artifact-specific rights review and owner approval are required before acquiring Census bytes. FRED/ALFRED remains NO-GO absent written permission and series rights. |
| M2-02 retrieval evaluation / PR #82 | Merged normally at `c31ecd6` into main `d41e661`. Exact PR head `f6fa2ed` passed 989 local tests, zero skips, six checks and 12 official head checks; two guarded jobs were skipped. | M2-02 slice delivered as fictional/experimental. Preserve exact-head evidence; do not infer a check result for the merge SHA or later main. |
| [PR #87 / M2-03 bounded tool orchestration](https://github.com/GustavoMFDS/MirrorMind/pull/87) | Implemented on `codex/m2-03-tool-orchestration-20261127`, ancestry-synced through main `d41e661`; PR is open and unmerged. Exact local gate at `2d71d39` passed 1,014 tests, zero skips and all six checks. Code-identical `07a6cdc0` passed 86.92% coverage, whole-package/strict-retrieval mypy and package wheel smoke. | At exact PR head `2d71d39`, 12 official check-runs succeeded and deploy/release rehearsal were skipped by conditions; container smoke passed. Re-query any later head. No live provider, route, persistence or action authority. |
| G-02 offline continuity work | Existing fictional/local scope remains available; deployment, live credentials and external services are not authorized. | Continue a bounded implementation slice only where it satisfies an existing backlog criterion; record tests and operational limits. |

## Historical queue reconciliation — 2026-11-26

| Work | Current state | Evidence / next gate |
| --- | --- | --- |
| M1 synthetic vertical slice | Integrated experimentally in main `a456034`; PR #52–#59 are incorporated by #62 and their branches are retained. Independent merged-main gate: 835 tests, zero skips, six checks, exact WorldKernel pin. | M1 real-data, empirical forecast and production acceptance remain incomplete; do not close M1 overall. |
| Census vintage evaluator | Separate PR #63, open/non-draft at `b5e989314bcdcb566df479931794a5f56c07d477`, based on main. Exact local gate: 877 tests, zero skips, six checks. | Await independent review. Synthetic only; no Census/ALFRED bytes or source authorization. |
| M2-01 retrieval | PR #60, open/non-draft at `fafdedae3a76398e0450773065e40384c96d1ed7`, based on main. Exact local gate: 845 tests, zero skips, six checks. | Await independent review. Retrieval remains experimental and caller-scope is not authenticated authorization. |
| G-01 responder | PR #61 remains separate on main; the ancestry-preserving sync commit is `66fc9fa001eaa6bd3adbc8f8d1606f3743239d21`. Documentation baseline gate `20ce86bde740d5b46d7aeba4d13138884e211dba` passed 841 tests, zero skips and all six checks with the exact WorldKernel pin. | PR #61 is open/non-draft and ready for independent review. Its live body records the latest exact head/receipt; every later commit needs a fresh gate. No route or operational authority. |
| M2-02 retrieval evaluation | Planned; depends on M2-01. | Start after M2-01 review/integration settles. Use fictional/authorized fixtures; measure citation support, lineage and abstention. |
| ENG-02 examples lint maintenance | Ready as a separate maintenance item. `ruff check examples` on this branch reports five findings in three example files; none of these files differ from main. | Handle in a separate scoped PR; do not fold cleanup into #60/#61/#63. |
| Real-source pilots | Preparation only under the approved UCI then aggregate Census/ALFRED sequence. | B-01/B-02 remain open; keep automated tests synthetic and wait for source-specific rights, privacy, snapshot and temporal evidence. |

At this 2026-11-26 snapshot, GitHub Actions was unavailable under the
zero-paid-budget decision. The local six-check procedure remained separate
from official CI; no required check or protection was weakened. The PR #62 final comments
[7181452369](https://github.com/GustavoMFDS/MirrorMind/pull/62#issuecomment-7181452369)
and [7181477141](https://github.com/GustavoMFDS/MirrorMind/pull/62#issuecomment-7181477141)
are the review record for the incorporated M1 baseline and PR ordering.

## Historical reconciliation at the PR #51 baseline

| State | Items / evidence | Continuation |
| --- | --- | --- |
| Merged foundations, still experimental | PRs #47–#50 added local/offline signed-fence verification and a nonce-challenged HTTPS reader; PR #51 consolidated the engineering handoff. These do not deliver a deployed trust service or source authorization. | Preserve their existing scope and tests; do not rebuild the governance chain as a substitute for the product path. |
| Partially implemented M1 | M1B-02 now composes separate CSV/XLSX readers, intake metadata and declared temporal checks. M1C-01 already had offline baselines and release backtests; the current stacked branch adds the reproducible evidence-to-evaluation entrypoint. | Keep the two changes reviewable as separate PRs; preserve abstention and per-origin receipts. |
| Ready at the PR #51 baseline | DOC-01 reconciliation; G-01 minimal testable server-side current-head response; M1E-01 simulation contract work; M1F-01 decision trace contract. DOC-01 is now in review below. | Keep M1 evidence-to-evaluation work ahead of further experimental governance unless a dependency requires G-01. |
| Pending by dependency | Remaining M1C/M1D/M1E/M1F, M2, M3 and M4 rows marked `planned`. | Start only when named predecessors and acceptance inputs exist. |
| Blocked by external evidence or approval | M1B-03 and M1C-03 require B-01/B-02 real-source rights, original availability and empirical holdout evidence. G-04 and deployment-related scopes also require B-03/B-06. | Advance synthetic slices independently; preserve blockers and do not claim they are solved by generated fixtures. |

## Historical consolidated review candidate before PR #62 merge — 2026-11-25

`codex/m1-engine-provenance`, published as
[PR #62](https://github.com/GustavoMFDS/MirrorMind/pull/62) to `main`, contains
provenance correction commit `74330d811145f10fcaaddadc56c3f95e7c8b7a85` and
chronology correction `20e7b50f88df046eaf3541c5ea706b2e3b051aad`. It preserves
the exact published ancestry of #52–#59 and excludes #60/#61. The chronology
correction passed 835 tests without skips, plus Ruff, catalog, atlas, evidence
and capability checks, with reviewed WorldKernel pin installed. Receipt:
`results/local-quality-gate-20e7b50f88df046eaf3541c5ea706b2e3b051aad.json`.
The published PR #62 docs-inclusive head is `0bed1269613eb689e84ad971c7d8f1878767d6cf`;
its exact six-check gate passed 835 tests, zero skips. The PR remains open and
mergeable pending final independent review and the owner's integration
decision. PR #59 provenance comment `7174402947` and the #62 chronology finding
are addressed in the published candidate. The separate Census descendant and
its later fixes are not part of #62. No branch was merged and `main` was not
changed. PR #60 remains a separate M2 draft; PR #61 remains a separate G-01
draft.

## Historical queue — 2026-11-26

| ID | Status | Current state / next action | Blockers |
| --- | --- | --- | --- |
| M1 synthetic flow | integrated, experimental | PR #62 is merged at `a456034`; published #52–#59 heads are ancestors. #53–#59 are closed as incorporated and their branches remain available. Synthetic end-to-end integration is complete; empirical/source and production acceptance are not. | B-01, B-02, B-04, B-08 |
| M1B-01 / M1C-03 | prepared, real-data work blocked | Synthetic UCI evaluator is integrated through PR #62. Exact source terms, attribution, snapshot, privacy, retention and publication-availability evidence remain unresolved; keep tests synthetic and do not acquire/process bytes. | B-01, B-02 |
| M1B-04 / M1C-04 | independent review | Separate PR #63 branch `codex/m1-census-vintage-adapter` preserves main `a456034` through merge `55e91f7d73c67867edaf1aa790242f6cdbc611b9`. Chronology correction `00311c6344e8a70bb72315afc10f4fbd02926d26` rejects first estimates and revisions published before reference-month close; boundary and public-evaluator regressions pass. Pre-diagnostic source-policy head `47cdb587b0deab19835acd1435e4bd028ba28519` passed 882 tests, zero skips and all six local checks with reviewed WorldKernel pin; receipt `results/local-quality-gate-47cdb587b0deab19835acd1435e4bd028ba28519.json`, with summary in PR comment [7208332106](https://github.com/GustavoMFDS/MirrorMind/pull/63#issuecomment-7208332106). Four automatic Actions checks on that head failed before jobs ran; their annotation lists payment failure or spending-limit increase as alternatives, but identifies no cause and returns no jobs, steps, logs or combined status. See [B-08](BLOCKERS.md). The source proposal is direct Census MARTS with bounded scope and temporal protocol. Official citation guidance and the Census employee-work copyright policy are documented as general policy context, not file-specific rights clearance. Evaluator remains synthetic; no source parser or real-data processing is included. Independent review remains pending. | B-01, B-02, B-08 |
| M2-01 | ready for independent review | PR #60 is retargeted to `main`, mergeable and ready at `fafdedae3a76398e0450773065e40384c96d1ed7`; its exact local gate passed 845 tests, zero skips and all six checks. No official CI claim. Await independent review and required protections; do not merge locally. | B-08 |
| G-01 | ready for independent review | PR #61 is open/non-draft at `f30556ecb9219c1bc4eb0eb720f9c59c3a729b29`, targets `main`, and preserves its old head plus merge commit `66fc9fa`. Exact gate: 841 tests, zero skips, all six checks; final receipt is in PR body. | B-08 official Actions only |
| M2-02+ | planned | Start after M2-01 review/integration and independent reviews of #61/#63 are complete. Census status reconciliation is complete in PR #63; keep the active review queue stable and do not stack a new feature now. | M2-01 |
| ENG-02 | independent review | Five pre-existing Ruff findings are corrected on PR #64, head `ca97ab61d15347aa271ee9ac8468a0714bdc3402`. Exact local gate: 840 tests, zero skips, six checks; `ruff check examples` passes. The original date-gap exception and no-imputation behavior remain covered. Current Actions attempts stopped before job steps under the alternatives-only account annotation; see [B-08](BLOCKERS.md). | Independent review; B-08 official Actions |

### Pilot due-diligence update — 2026-11-26

Metadata-only review proposes direct original MARTS release files for one
verified national seasonally adjusted Retail and Food Services total. Exact
table, unit, methodology edition and artifact rights remain for owner review.
The annual-revision index exposes January 1992 through August 2026 but does
not prove original first-release completeness; the current advance schedule
states 8:30 a.m. without a timezone in its table. The April 2025 removal of
nonemployers is a population-definition boundary.

FRED/ALFRED is NO-GO for this MirrorMind development/archive route under
currently posted terms: FRED Services terms cover ALFRED and forbid storing,
caching or archiving service content; API terms additionally prohibit use in
connection with software/AI development. The separate Census files still need
artifact-specific rights review. The concrete proposed use is non-commercial
internal research with attribution, no redistribution, access-controlled
local storage and 30-day retention/deletion of value-bearing artifacts. The
temporal proposal fixes a 60/20/20 chronological development/validation/locked
holdout split before scores, first-estimate targets, 1/3/6-month fixed
baselines, strict-before date-only availability, gap abstention, and a
12-month moving-block bootstrap only if each horizon has at least 60 matched
holdout origins. These decisions remain pending; no source file, API response,
account or credential was acquired. B-01/B-02 remain open; see the detailed
[Census/ALFRED protocol](CENSUS_ALFRED_VINTAGE_PROTOCOL.md).

## Merged M1 baseline — 2026-11-26

PR #62 is integrated at `a456034c55ed7634ad4768b26788fec09dab1d08`. Its
ancestry preserves the exact published heads of PRs #52–#59; each head was
verified as an ancestor before the stacked PRs #53–#59 were closed as
incorporated. PR #52 was already merged. Their branches remain available.
The independent exact-main gate passed 835 tests, zero skips and all six local
checks with the reviewed WorldKernel pin. This is not official Actions.

The synthetic M1 evidence-to-decision flow is integrated. M1 remains incomplete
because real-source permission, temporal provenance, empirical evaluation,
broader engine isolation and authenticated human review are open. PRs #60
(M2-01) and #61 (G-01) remain separate. #60 now contains `main` through
ancestry-preserving merge `a5186a6`; its first integrated local gate passed,
and the documentation-inclusive head still needs its exact gate before push
and review. #61 still needs the same sync-and-gate sequence. The Census
selector/evaluator remains a separate descendant and PR.

## Conventions

- `ready`: dependencies for the proposed bounded slice are satisfied.
- `partial`: existing implementation/evidence must be reused; only
  remaining acceptance work is open.
- `planned`: named prerequisite tasks or milestone gates remain.
- `blocked`: an external/owner gate prevents the named acceptance.
- `in_progress`, `review`, `done`: update only after a real claim,
  PR or accepted evidence; do not infer them from file names.
- P0 = unblock the functional MVP or resolve material correctness risk;
  P1 = deliver/strengthen the next functional slice; P2 = later
  hardening or generalization. Within a priority, respect dependencies
  rather than the row order. A prerequisite marked "synthetic" does not
  permit real-data or production claims.

Work item IDs below are stable; subdivide with suffixes when necessary.
A blocker applies to the stated scope, not automatically the whole
repository. Do not work on the same files/branch simultaneously without
coordination.

## A. Engineering and bounded checkpoint governance

| ID | Priority | Current status | Dependencies | Deliverable and acceptance |
| --- | --- | --- | --- | --- |
| DOC-01 | P0 | ready | None | Reconcile stale introductory status, semantic map and current source/ledger; preserve dated evidence, resolve conflicting instructions, verify linked atlas. |
| G-01 | P0 | integrated (experimental in-process responder) | PR #50 | PR #61 integrates the bounded in-process signed current-head responder and read-only store protocol. Existing tests cover wire/nonce/scope/key errors and a response verified by the client. No HTTP listener, persistence, ACL, or independently operated authority. |
| G-02 | P0 | integrated regression; underlying local registry remains experimental | G-01 | PR #125 integrates a deterministic SQLite `COMMIT`-denial-after-`INSERT` regression and learning walkthrough. It proves rollback/reopen for the controlled failure only; no process-crash, hardware-durability or external-authority claim. The writer itself was unchanged. |
| G-03 | P0 | planned | G-01, G-02 | Actual client/server integration with fictional data, isolated test trust, outages, expiry and failure cases; verify signed remote head mismatch and no permission grants; audit recovery and supplied forks. |
| G-04 | P1 | blocked | G-03, B-03 | Operational trust review: separately administered storage, key custody, identities, monitoring, authenticated access and restore evidence. Do not deploy or claim independence without approval. |
| ENG-01 | P1 | ready | None | Keep canonical checkout clean; record exact gates, check remote CI and improve reproducibility without lowering protections. Review dependency and warning changes separately. |
| ENG-02 | P2 | review | None | Resolve five pre-existing Ruff findings in `examples/` as separate maintenance. Preserve behavior; review RUF007 semantics and add boundary regression coverage. PR #64 is open on `codex/eng-02-examples-ruff`; exact-head local gate passed on `ca97ab6` (840 tests, zero skips, six checks); independent review remains. |

Use the existing [publisher](ATOMIC_GOVERNED_PUBLISHER.md),
[dual-witness transcript](INTEGRATED_FENCE_TRANSCRIPT.md),
[registry](LOCAL_INTEGRATED_FENCE_REGISTRY.md) and
[HTTPS contract](REMOTE_FENCE_HEAD_CLIENT.md). G-01–03 are a bounded
experimental target, not permission to invent another authority hierarchy.
Complete a tested client/server slice, then spend the main effort on
the vertical product path.

## B. M1 — evidence, forecasts and runnable decision comparison

| ID | Priority | Current status | Dependencies | Deliverable and acceptance |
| --- | --- | --- | --- | --- |
| M1B-01 | P0 | integrated (synthetic protocol) | None | PR #62 integrates the UCI #352 event-time evaluator, fixed validation/holdout protocol, privacy-minimized outputs and synthetic aggregate Census/ALFRED vintage protocol. No complete real UCI projection or Census/FRED/ALFRED values exist; B-01/B-02 still gate empirical claims. |
| M1B-02 | P0 | integrated (synthetic) | None | PR #62 composes bounded CSV/workbook staging, review metadata, calendar/release checks and as-of selection into a deterministic synthetic evidence flow with rejection and abstention coverage. Real-source permission, availability and retention remain separate gates. |
| M1B-03 | P0 | blocked | M1B-01, M1B-02, B-01, B-02 | Approved real-source adapter with reviewed dataset card, actual source snapshot, permission enforcement, data minimization and provenance; verify temporal availability rather than inventing it. |
| M1B-04 | P1 | integrated (synthetic) | M1B-01 | PR #67 integrates the immutable aggregate-vintage contract and bounded synthetic as-of selector. It enforces strict date-only publication cutoffs, latest eligible revisions, retained release metadata, fail-closed ambiguity and no zero filling. It is not a Census/ALFRED parser or real-data permission. |
| M1C-01 | P0 | integrated (synthetic) | M1B-02 | PR #62 provides the reproducible retail evaluation entrypoint with shared eligible targets, fixed splits, per-origin receipts, offline baselines and release backtests. Empirical scores remain blocked by B-01/B-02. |
| M1C-02 | P0 | covered_by_existing_code | M1C-01 | Existing seasonal-naive and trailing-mean baselines already share eligible targets; do not add a third candidate without a justified need. Final acceptance remains synthetic until M1C-03 is approved. |
| M1C-03 | P0 | blocked | M1B-03, M1C-02, B-02 | Run approved empirical holdout, record actual MAE/RMSE/zero-safe metrics, coverage, abstention and model card; no invented accuracy. |
| M1C-04 | P1 | integrated (synthetic) | M1B-04 | PR #67 integrates fixed lag-12 and trailing-12-month baselines over synthetic publication vintages at horizons 1, 3 and 6. It uses strict as-of selection, first-estimate targets, disjoint validation/holdout origins, 12 visible months, matched metrics, abstention and replay receipts. This validates temporal mechanics only; B-01/B-02 still block empirical evaluation. |
| M1D-01 | P1 | integrated (experimental) | M1C-01 | PR #62 integrates the residual envelope, drift/sensitivity diagnostics and disjoint synthetic calibration/holdout mechanics with explicit uncalibrated limits. No empirical coverage claim is made. |
| M1D-02 | P1 | blocked | M1C-03, M1D-01, B-02 | Evaluate uncertainty on approved held-out observations, document empirical coverage or explicitly uncalibrated limits and sensitivity. No approved empirical holdout is currently available. |
| M1E-01 | P0 | integrated (experimental) | None | PR #62 integrates the versioned gateway and strict allowlisted WorldKernel request mapping. It rejects unrepresentable state/interventions/references and bounds mapped runs; mapping alone is not execution or production acceptance. |
| M1E-02 | P0 | integrated (experimental) | M1E-01 | PR #62 integrates the optional exact-pin local worker with timeout/output/result checks for the registered inventory demo. This proves local compatibility for that demo, not hostile-code isolation or a production lead-time model. |
| M1E-03 | P0 | integrated (synthetic) | M1C-01 | PR #62 integrates the paired fictional three-policy test double and shared deterministic day transition as the reference semantics. No external engine is required for this test-double path. |
| M1E-04 | P0 | integrated (experimental) | M1E-02, M1E-03 | PR #62 integrates the code-owned WorldKernel policy world using the shared transition, strict versioned mapping, bounded fan-out, parent-side state/stream checks, exact synthetic parity and explicit local CLI opt-in. HTTP/default CLI remain on the test double; B-04 still gates broader isolation and production acceptance. |
| M1F-01 | P0 | integrated (experimental contract) | None | PR #62 integrates the versioned decision trace/result contract separating facts, forecasts, simulated outcomes, assumptions, missing evidence, costs and human review. No authenticated producer or approval authority is included. |
| M1F-02 | P0 | integrated (synthetic) | M1B-02, M1C-01, M1D-01, M1E-03, M1F-01 | PR #62 composes synthetic evidence, fixed-baseline evaluation, residual diagnostics, policy simulation and typed trace through reproducible CLI/API paths. API/default CLI use the test double; the local CLI may opt into the fixed WorldKernel policy world. Empirical forecast, source and production transport gates remain open. |
| M1F-02a | P0 | integrated (synthetic provenance) | M1F-02, M1E-04 | PR #62 resolves the #59 engine-provenance finding: selected engine contract/result source, parity-oracle invocation and exact WorldKernel provenance are independently recorded and validated. Exact replay and adverse reference/digest regressions pass. B-04 production isolation remains outside this contract. |
| M1F-03 | P0 | blocked | M1B-03, M1C-03, M1D-02, M1F-02 | Complete reviewed retail MVP user story using approved observations and evaluated forecasts, actual simulation and documented conditional assumptions; independent replay and review. B-01/B-02/B-04 block this path. |

Read [M1 delivery plan](M1_EXECUTION_PLAN.md), [retail MVP](../RETAIL_MVP.md),
[forecast walkthrough](M1_STAGED_ROLLING_BASELINES.md),
[retail backtest](RETAIL_RELEASE_BACKTEST.md), [uncertainty guide](RETAIL_RESIDUAL_ENVELOPE.md),
[WorldKernel gateway gate](WORLDKERNEL_GATEWAY_GATE.md) and
[decision trace](DECISION_TRACE_TEMPLATE.md). Do not discard existing
coverage/selection diagnostic modules merely because they are local.

## C. M2 — grounded AI and usable workflow

| ID | Priority | Current status | Dependencies | Deliverable and acceptance |
| --- | --- | --- | --- | --- |
| M2-01 | P1 | integrated (experimental) | M1F-01 | PR #60 capability merged through PR #66: strict typed query/result contracts and bounded in-memory fictional retrieval, filters caller-declared scope before ranking, binds exact excerpts to digests and labels all retrieved text untrusted. No route, identity or real-source permission. |
| M2-02 | P1 | integrated (experimental) | M2-01 | PR #82 merged at `c31ecd6`: bounded synthetic evaluation with citation support, abstention, lineage and scope regressions; no real-corpus quality claim. |
| M2-03 | P1 | integrated (experimental) | M1F-02, M2-01 | PR #87 merged normally at `45a84d2`. Typed local orchestration uses fixed fictional retrieval and decision tools. Nested provider turns are rebuilt from plain data and strictly revalidated before use; regression coverage is in `tests/unit/test_bounded_tool_orchestration.py`. No live provider, route, persistence or action authority. |
| M2-04 | P1 | planned | M2-02, M2-03 | Real provider evaluation only with B-05 approval; trace tool calls, model/call budgets, evidence refs, limitations and human confirmation; no unsupported numeric claims. |
| M2-05 | P1 | integrated (experimental) | M1F-02, M2-03 | PR #99 merged normally at `f94296f` from exact final head `f267d1e`; the PR diff against `f72deb5` contains six documentation files and five official workflows succeeded. The owner authorized the final docs-only integration without a new local gate or independent review. The code-bearing implementation head `62912e1` separately passed 1,032 tests, zero skips and all six local checks. Reuse only as bounded offline report composition; no live provider/API route/persistence/approval authority. |
| M2-06 | P1 | planned | M1F-03, M2-04, M2-05 | Reviewed applied-AI acceptance with approved data, grounded comparison and explicit human approval. |

Security and budget controls cannot be postponed until after an
untrusted provider/tool is exposed. Build the required narrow controls
with each executable slice; M3 consolidates operational enforcement.

## D. M3 — durable and secure operations

| ID | Priority | Initial status | Dependencies | Deliverable and acceptance |
| --- | --- | --- | --- | --- |
| M3-01 | P1 | planned | M1F-01 | Reviewed identity/tenant model, authenticated authorization at data/tool/job boundaries and cross-tenant deny tests. |
| M3-02 | P1 | planned | M1F-02, M3-01 | Durable bounded job execution, idempotency, cancellation, timeout, crash recovery and versioned persisted outcomes. |
| M3-03 | P1 | planned | M2-03, M3-02 | Enforced server budgets for model calls/tokens and separate compute/simulation work; concurrency, overspend and denial tests. |
| M3-04 | P1 | planned | M3-01, M3-02 | Redacted logs/tracing, secret handling, health, operational metrics, recovery runbook and backup validation. |
| M3-05 | P2 | planned | M3-03, M3-04, B-06 | Measured performance/load and failure/recovery, documented target environment, reviewed threat model and release readiness; no production guarantee from unit tests. |

## E. M4 — generalization

| ID | Priority | Initial status | Dependencies | Deliverable and acceptance |
| --- | --- | --- | --- | --- |
| M4-01 | P2 | open documentation proposal PR #127; owner selected synthetic maintenance; independent review pending | M1F-02 | Source-based contract comparison and owner-selected domain proposal are recorded in [M4-01](changes/M4_01_SYNTHETIC_MAINTENANCE_SELECTION.md). Initial published head `598a9d5` was based on #126; the current head and validation are in the live PR body. No runtime behavior or M4 capability is delivered. |
| M4-02 | P2 | planned; implementation not started | M4-01, M2-05 | Add a strict synthetic maintenance adapter, temporal risk evaluation, paired policy test double and reproducible trace/report only after independent review and integration of M4-01. M2-05 is integrated experimental and satisfies the offline-report dependency only. Proposed scope and tests are in [M4-01](changes/M4_01_SYNTHETIC_MAINTENANCE_SELECTION.md). |
| M4-03 | P2 | planned | M4-02, M3-05 | Verify version compatibility, optional-engine separation, regression across domains and reproducible release acceptance; owner release decision remains separate. |

### Historical M4-01 preparation checkpoint — pre-PR head `8a1a80d` — 2026-11-30

- Owner/agent: Codex; owner-selected domain: synthetic maintenance.
- Branch/worktree: codex/m4-02-synthetic-maintenance, reconciling against
  exact origin/main `df2f157cc03f1bf6527caa4aed364da334ecde02`; no runtime edits.
- Surfaces: M4 proposal, decision record, backlog, status, handoff, debugging,
  learning, system map, semantic coverage, atlas and local gate record.
- Status: documentation-only reconciliation is gated on exact candidate
  `8a1a80db5aa0d46552027ea26466f8f2d203b143`; no maintenance runtime capability
  exists and no review PR has been published yet.
- Evidence: 1,795 tests, zero skips and all ten local checks passed; receipt
  and restricted attempt are recorded in [LOCAL_QUALITY_GATE](LOCAL_QUALITY_GATE.md).
  The local script did not query GitHub.
- Next action: publish the reconciled documentation candidate for independent
  review. Re-gate any descendant. Do not start M4-02 until M4-01 review and
  integration are complete.
- Blocker IDs: none for M4-01 analysis. M2-05 is integrated experimental and
  satisfies the local offline-report dependency; review is the remaining gate.

### M4-01 current status — PR #127

- Owner-selected domain: synthetic maintenance; scope remains documentation-only until the proposal is independently reviewed and integrated.
- The branch was reconciled from its #126 base with current main containing PR #125. The exact current head, local gate receipt, hosted check set and review state are maintained in the live [PR #127](https://github.com/GustavoMFDS/MirrorMind/pull/127) body; older receipts above apply only to their named commits.
- No M4 runtime behavior, real maintenance data, equipment connection, model promotion or action authority is claimed. M4-02 remains blocked on M4-01 acceptance and integration.

## Task claim and update format

For each active task, add a short row/note below (or link its scoped
change request) with owner/agent, branch or worktree, expected touched
surfaces, current status, exact PR/commit, evidence, next action and
blocker IDs. Change status only when supported. Keep temporary details
in the task PR instead of accumulating duplicated logs here.

Example (**format only, not an actual claimed task**):
`M1B-02 | in_progress | agent / feat/... | source staging, tests | PR pending | next: negative cutoff test`.

To mark a task `done`, link reviewed implementation and actual test
results satisfying the relevant [definition of done](DEFINITION_OF_DONE.md).
If a gate fails, preserve the failure and choose the next safe
independent slice. A blocker resolved for a synthetic fixture does
not automatically resolve real-source, deployment or product gates.

## Historical queue — 2026-11-26

| ID | Status | Current state / next action | Blockers |
| --- | --- | --- | --- |
| M1B-02 / M1C-01 / M1D-01 / M1E-01–04 / M1F-01–02 | integrated, synthetic scope | PR #62 merged the end-to-end experimental M1 workflow at `a456034`; this completes the synthetic integration slice, not the licensed/empirical M1 acceptance. | B-01, B-02, B-04, B-08 |
| M1B-01 / M1C-03 | partial / blocked for real evidence | A+B pilot protocols and adapters are prepared; UCI remains event-time retrospective and Census is vintage-based. Do not acquire/process bytes until the source-specific license, privacy, retention and temporal evidence are approved. | B-01, B-02 |
| M1B-04 / M1C-04 | in_progress | Census descendant `codex/m1-census-vintage-adapter` passed its pre-sync gate at `da540a2`; merge commit `55e91f7` includes `a456034`. Re-run the complete gate on this exact reconciled head, then publish it as a separate PR. | B-01, B-02, B-08 |
| M2-01 | review preparation | PR #60 includes `main` via `a5186a680b307c4ecd9d56321321a5b27048731d`. Exact sync head and docs candidate `26e45b4620e9e13e12a745db3c99ead196c656d0` each passed 845 tests, zero skips and all six checks with pinned WorldKernel; the latter receipt is `results/local-quality-gate-26e45b4620e9e13e12a745db3c99ead196c656d0.json`. This status/evidence refresh needs its exact gate before push, retarget to `main`, and independent review. Keep caller-declared scope and fictional-only limits explicit. | B-08 |
| G-01 | ready for sync | PR #61 remains independent on its prior base. Merge `a456034` preserving typed clock-failure behavior and M1 contracts, then run the exact full gate before retargeting and preparing independent review. | B-08 |
| PR queue #52–#59 | reconciled | Exact published heads are ancestors of `a456034`; #52 is merged and #53–#59 are closed as incorporated. All branches are retained. | None for duplicate integration |
| M2-02+ | planned | Start only after M2-01 review/integration; do not grow the feature queue while #60/#61 and Census remain under consolidation. | M2-01 |
| ENG-02 | separately tracked | A scoped `ruff check examples` found 5 diagnostics in `m1_asof_rolling_backtest.py` (I001, RUF007), `m1_observation_preflight.py` (I001) and `m1_temporal_backtest.py` (I001, F401). They are outside the local gate's `src`/`tests` Ruff scope and are not failures of the integrated gate. Handle after PR consolidation in a distinct maintenance change. | None |

The older row-level branch claims below are preserved as historical evidence;
they are not live task ownership or current PR states.

## Historical active claims before PR #62 merge — 2026-11-25

| ID | Status | Owner / branch | Surfaces | PR / commit | Evidence and next action | Blockers |
| --- | --- | --- | --- | --- | --- | --- |
| M1C-04 | in_progress | Codex / local Census pilot branch | Fixed synthetic vintage backtest, chronology validation, exact bounded metrics, disjoint validation/holdout example, unit/CLI regressions, data/model cards and learning documentation | Local-only continuation on descendant of PR #62; no push or separate PR while consolidated candidate awaits review | Independent review findings on Decimal-context dependence, first-release/revision chronology, unanchored revisions and non-finite metrics are corrected in `3c7603677a9ca7fb9f00bc0e959986e5fbb5a3f6`. Output schema is v2 with an explicit unanchored-revision count. The focused Census suite passed 42 tests. Exact code-head gate passed 877 tests, zero skips and all six checks with WorldKernel `0.0.1` at reviewed source `9b133ef873f2b6a7206c9c5742d40df4fccdb04a`; receipt `results/local-quality-gate-3c7603677a9ca7fb9f00bc0e959986e5fbb5a3f6.json`. The status/backlog/handoff/gate-doc commit `a6e3ed3355a1e52712542e6ae0d80d908885a82b` also passed the exact gate with 877 tests and zero skips; receipt `results/local-quality-gate-a6e3ed3355a1e52712542e6ae0d80d908885a82b.json`. Both are local-only. No parser, real-data bytes, API or capability promotion is included. | B-01/B-02 block real-source and empirical validation; B-08 blocks official Actions |
| DOC-01 | review | Codex / `codex/m1b-02-synthetic-evidence-flow` | Baseline reconciliation, semantic map, source/learning/docs navigation | [PR #52 draft](https://github.com/GustavoMFDS/MirrorMind/pull/52) | PR #51 remains the merged baseline; published PR #52 head `b431d11` has exact local gate evidence and its review response is recorded. | No separate docs blocker; official Actions remains unresolved under B-08 |
| M1B-01 / M1C-03 source decision | owner review pending | Codex / `codex/m1-engine-provenance` for integration; source lane remains separate | Synthetic UCI event-time evaluator, data/privacy card, Census aggregate vintage protocol | [PR #57 draft](https://github.com/GustavoMFDS/MirrorMind/pull/57); consolidated ancestry in [PR #62](https://github.com/GustavoMFDS/MirrorMind/pull/62); [UCI source review](datasets/UCI_ONLINE_RETAIL_SOURCE_REVIEW.md) | Owner approved the A+B research sequence: UCI #352 retrospective by product/event-time first, followed separately by aggregate Census/ALFRED release-vintage evaluation. The synthetic evaluator, fixed protocol and privacy controls are present in integrated candidate `74330d811145f10fcaaddadc56c3f95e7c8b7a85`; its exact six-check local gate passed 832 tests with no skips and all five non-pytest checks, including the pinned WorldKernel path. No real source bytes, API key or credential were acquired. Adapter/protocol preparation may continue synthetically; real download/processing remains blocked pending source-specific rights, attribution, snapshot, minimization and retention approval. PR #57 Actions stopped before repository steps under B-08. | B-01/B-02/B-08 |
| M1B-04 | in_progress | Codex / `codex/m1-census-vintage-adapter` | Normalized Census vintage selector, synthetic fixture card, contract, chronology regressions, evaluator v2, and learning docs | Separate open PR #63; preserves PR #62 ancestry via merge `8560ad6` and main via merge `55e91f7` | Existing correction `3c76036` covers Decimal-context independence, first-estimate/revision ordering, unanchored-revision exclusion/counting and finite bounded metrics. Follow-up `00311c6` adds the period-close lower bound with selector and public-evaluator regressions; exact code-head gate passed 882 tests, zero skips, all six checks, with the reviewed WorldKernel pin. The final documentation-inclusive head is gated before publication, with its exact receipt in PR #63. Selector/evaluator use normalized fictional records only; no source parser, file/network access, credential or real data. UCI pilot remains covered by merged PR #62 and its synthetic evaluator/protocol; no real UCI ingestion is authorized. | B-01/B-02 still gate source rights, retention and empirical evaluation; B-08 gates official Actions |
| M1B-02 | in_progress | Codex / `codex/m1b-02-synthetic-evidence-flow` | CSV/XLSX local composition, review packet, calendar/release/as-of checks, tests and docs | [PR #52 draft](https://github.com/GustavoMFDS/MirrorMind/pull/52), exact tested commit `b431d11bf0ac841ff30353a06263d23fb901307c` | Full exact-head local gate passed 696 tests plus Ruff, catalog, atlas, evidence and capability checks at 2026-11-25 03:51:25 UTC. Review reply is recorded; B-01/B-02 remain open. | B-01/B-02 still block real-source rights and availability; B-08 blocks official check evidence; review/integration decision remains open |
| M1C-01 | in_progress | Codex / `codex/m1c-01-synthetic-retail-evaluation` | Prepared UCI-shaped evidence flow, fixed matched-origin baselines, deterministic fictional CLI, per-origin receipts and model/data docs | [PR #53 draft](https://github.com/GustavoMFDS/MirrorMind/pull/53), published exact tested head `79d3679013576c6a209bed9fa031b7f0fabd0d8d`, stacked on PR #52 | Full gate passed 700 tests plus Ruff, catalog, atlas, evidence and capability checks at 2026-11-25 04:08:00 UTC. The API suite ran; one existing deprecation warning remains. Current Actions fail without steps/logs; cause is not established. | Depends on M1B-02 in draft PR #52; B-01/B-02 block real-source claims and B-08 blocks official check evidence |
| M1F-01 | in_progress | Codex / `codex/m1f-01-decision-trace-contract` | Versioned immutable result schema, exact-result review binding, synthetic example, tests and learning docs | [PR #54 draft](https://github.com/GustavoMFDS/MirrorMind/pull/54), review correction `f02459d977fd263b03ddf60264b9069ae08b189b`, stacked on PR #53 | Correction reproduced pre-creation review and Decimal-context collision; 28 focused decision-trace tests pass. Merge commit `e493b4c` synchronizes the local branch with PR #53 head `79d3679`, retaining its nested-receipt regressions. Published integrated head `4d22006` passed all 728 tests plus Ruff, catalog, atlas, evidence and capability checks at 2026-11-25 04:25:37 UTC. Contract remains interface-only, with no producer or execution. | B-08 remains unresolved on published heads; source rights, empirical forecasts and actual engine outputs remain separate gates |
| M1E-01 | in_progress | Codex / `codex/m1e-01-worldkernel-mapping` | Strict source-version allowlist, unit/state/parameter validation, mutation-safe scenario revalidation, effective scenario/operator run ceilings and walkthrough | [PR #55 draft](https://github.com/GustavoMFDS/MirrorMind/pull/55), implementation `8769241`, review correction `07c405b`, sync merge `b9eba02` with PR #54 head `4d22006`, published head `56aa92a` | Published exact head `56aa92a` passed all 756 tests plus Ruff, catalog, atlas, evidence and capability checks at 2026-11-25 04:39:14 UTC. PR #53's nested-receipt regressions remain in the merged state. Actions failed before job steps under B-08. The mapper only builds a request; no WorldKernel import or execution is claimed. | B-04 blocks actual engine acceptance; B-08 blocks official CI evidence |
| M1E-02 | in_progress | Codex / `codex/m1e-02-worldkernel-local-runtime` | Optional exact-SHA local worker, bounded process protocol, strict result validation and synthetic engine example | [PR #55 draft](https://github.com/GustavoMFDS/MirrorMind/pull/55), local runtime implementation `ac52ec9`, exact gate recorded at `f503fcc` | The pinned `retail.inventory.demo@demo-1` engine and failure paths passed on the M1E-02 branch. Consolidated candidate `74330d811145f10fcaaddadc56c3f95e7c8b7a85` passed 832 tests and all five non-pytest checks with exact-pin synthetic engine regressions and no skips. The PR #57 branch receipt is separate. This is local compatibility evidence for the registered demo, not a hostile-code sandbox or production lead-time model. | B-04 broad service acceptance and production isolation; B-08 official Actions evidence |
| M1D-01 | in_progress | Codex / `codex/m1d-01-disjoint-residual-calibration` | Fixed pre-holdout calibration/holdout target split, origin-specific release checks, uncertainty semantics, dependent tests and engineering docs | [PR #56 draft](https://github.com/GustavoMFDS/MirrorMind/pull/56), merge with PR #53 `b9bb86d`, published head `e993391` | PR #56 exact head `e993391a61a99d63008bc970cb19af673be4c18c` passed 700 tests plus Ruff, catalog, atlas, evidence and capability checks; it is an ancestor of consolidated candidate `74330d811145f10fcaaddadc56c3f95e7c8b7a85`, whose six-check local gate passed 832 tests. The result remains experimental and does not establish empirical calibration; no approved real observations were used. Actions did not start repository steps under B-08. | B-08 blocks official CI evidence; B-02 blocks empirical evaluation |
| M1E-04 | review | Codex / `codex/m1-engine-provenance` | MirrorMind-owned fixed policy world, versioned mapper, gateway, exact-pin worker, parity tests and learning documentation | [Consolidated PR #62](https://github.com/GustavoMFDS/MirrorMind/pull/62); implementation ancestry includes PR #55 and #58 | Published candidate head `0bed1269613eb689e84ad971c7d8f1878767d6cf` passed 835 tests with no skips plus all five non-pytest local checks while WorldKernel `9b133ef873f2b6a7206c9c5742d40df4fccdb04a` was installed. Selected WorldKernel output and test-double parity execution are separately represented in DecisionTrace v2. No WorldKernel-repository change was made; HTTP/default CLI remain on the test double. | B-04 broader service acceptance and hostile-code isolation; B-08 official Actions; final candidate review |
| M1E-03 | in_progress | Codex / `codex/m1e-03-synthetic-policy-simulation` | Fictional retail policy comparison, paired demand streams, deterministic inventory transitions, cost summaries and modeling caveats | [PR #58 draft](https://github.com/GustavoMFDS/MirrorMind/pull/58), published head `37737c2`, dependency sync merge `5544bc0` with PR #55 head `56aa92a` | Exact published head `37737c2ab329309fffb7dc3c8d8cdc6eee6c89a8` passed 768 tests plus Ruff, catalog, atlas, evidence and capability checks at 2026-11-25 05:18:58 UTC. Arrival-day exclusion remains a documented toy rule. The shared day transition is reused by M1E-04; the test double remains the parity reference. | B-08 blocks official CI evidence; source/model gates remain separate |
| M1F-02 | review | Codex / `codex/m1-engine-provenance` | Compose synthetic evidence, fixed-baseline evaluation, residual diagnostics, policy outcomes and versioned decision trace into one bounded flow | [Consolidated PR #62](https://github.com/GustavoMFDS/MirrorMind/pull/62), provenance correction commit `74330d811145f10fcaaddadc56c3f95e7c8b7a85`, preserving exact #52–#59 ancestry | The integrated workflow, #57 evaluator, aggregate Census protocol, pinned local engine and M1F-02a provenance correction are present in published head `0bed1269613eb689e84ad971c7d8f1878767d6cf`. Exact six-check local gate passed 835 tests, zero skips and all checks with reviewed WorldKernel installed. `DecisionTrace` v1 remains; workflow v2 binds selected output source separately from parity execution. HTTP remains unauthenticated and does not invoke WorldKernel. No real-source evidence or empirical forecast claim is made. | B-01/B-02 block real-source claims; B-04 broader service isolation; B-08 official Actions; final candidate review |
| M1F-02a | review | Codex / `codex/m1-engine-provenance` | Bind actual selected engine, parity-oracle execution and exact engine provenance to conditional outcomes | [Consolidated PR #62](https://github.com/GustavoMFDS/MirrorMind/pull/62), commits `74330d811145f10fcaaddadc56c3f95e7c8b7a85` and `20e7b50f88df046eaf3541c5ea706b2e3b051aad`; resolves PR #59 comment `7174402947` and #62 chronology finding | Regression tests cover both engines, provenance replay, mismatched/dangling references, parity digest mismatch and v2 execution chronology. Published docs-inclusive #62 head `0bed1269613eb689e84ad971c7d8f1878767d6cf` passed 835 tests, zero skips and all six local checks with reviewed WorldKernel installed. Census decimal/chronology/metric corrections are in separate descendant commit `3c76036`, not #62. | Final independent review of PR #62; B-04 production isolation and B-08 official Actions remain separate |
| M2-01 | in_progress | Codex / codex/m2-01-permission-filtered-retrieval | Bounded lexical retrieval with caller-declared scope, deterministic excerpt spans and integrity-checked results | [PR #60 draft](https://github.com/GustavoMFDS/MirrorMind/pull/60), correction `73c1910`, published head `59deef2a780d7802d8b8d29b66dd0189e96365ea` | Regression tests reject same-length excerpt tampering and a different valid-looking digest. Exact PR #60 head `6fe64dd572991e905aae60358890c4255081abac` passed 738 tests plus Ruff, catalog, atlas, evidence and capability checks. GitHub metadata inspected 2026-11-25 reports the reviewed base #54 head `4d220066c3e9ab83a321ac9517bbabc8fc22e293` and `mergeable=true`. It remains a separate M2 draft outside the M1 candidate. Scope is caller-declared, not authenticated RBAC; source authenticity and absolute offsets remain unproven. | B-08 official CI; separate M2 review/integration decision |
| G-01 | in_progress | Codex / codex/g01-current-head-service | Read-only in-process current-head responder with typed clock/store failure boundaries | [PR #61 draft](https://github.com/GustavoMFDS/MirrorMind/pull/61), correction `1847e81`, published head `8101bc78dfa6a0f96bdfabe3dd8c9dc46d19a93e` | Clock regression distinguishes typed operational failures (generic bodyless 503) from unexpected programming errors. Exact head passed 697 tests plus Ruff, catalog, atlas, evidence and capability checks. Review response is recorded; Actions failed before steps. No route, persistence, authentication or deployed authority. | B-08 blocks official CI; service/transport deployment remains outside the reviewed slice |

### Issue #118 - experimental joint pooling increment
P3-F synthetic replication supports reviewing an opt-in pool, not changing
the default. The [bounded first implementation slice](changes/M1C_04_CENSUS_JOINT_POOL.md)
contains the four-law numerical kernel only. Expert composition, locked
prototype parity and multi-step evaluation are separate outstanding work.
No empirical data or production capability approval.

INT-02 in the same experimental PR adds the four frozen marginal experts
and exact partition-intensity composition. A bounded chronological runner,
full P3-F parity/replay and World Laboratory wiring remain separate.

INT-03 adds the bounded chronological three-strategy runner to the same
experimental PR. The full prototype replay and laboratory integration
remain outstanding; no default promotion.

INT-04A adds the exact PMF-only optimization and a single-path locked
maximum-history replay. Full 72-path score reproduction remains open.

INT-05 candidate adds an offline-only World Laboratory joint report.
Publish only after disposition of full P3-F replay; no default promotion.

### P4 experimental integration
P4-D is implemented and published as [PR #120](https://github.com/GustavoMFDS/MirrorMind/pull/120), stacked on [PR #119](https://github.com/GustavoMFDS/MirrorMind/pull/119). It freezes observed P3 pool weights and partition/intensity posteriors, preserves redrawn, expert-persistent and full-persistent semantics, and exposes an opt-in offline synthetic lab mode. The complete P4-B native replay passed on core `4aa0e18`; guard code `6cd8ea8` adds malformed-history validation, and documentation status-refresh head `36aedb6` passed 1,633 tests, zero skips and all six local checks. The replay was not repeated on the guard-only descendant. PR #120 remains draft pending independent review and the #119 integration decision. Do not promote a winner or repeat the bounded experiment without a new frozen protocol.
