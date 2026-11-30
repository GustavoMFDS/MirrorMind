# Agent handoff — continuous engineering and documentation standard

## Current integration checkpoint — main #125 merge / open PRs #122 and #127 — 2026-11-30

GitHub reports `main` at `00c201645f6529734556f97c51e902f2844e0383`, the normal merge of PR #125 from exact PR head `8a892bb422404f65fac36a86cea96b3017b10353`, with prior main `df2f157cc03f1bf6527caa4aed364da334ecde02` as its other parent. Five PR workflows succeeded on #125's exact head; nine check runs succeeded on the merge commit. The regression proves rollback/reopen behavior after a controlled SQLite `COMMIT` denial; it does not prove OS crash recovery, hardware durability or an external authority.

PR #127 carries the owner-selected synthetic-maintenance M4-01 proposal. Published head `598a9d5466464423b3030ed7afd2538d7dcfa94e` passed its ten-check local gate and has 12 official check successes plus two conditional skips; review and thread queries are empty. The proposal has now been reconciled with current main `00c2016` while preserving ancestry and the synthetic-only M4-01 scope. The new exact candidate gate and publication state are recorded in the live PR #127 body. M4-02 source implementation remains gated on independent review and integration of M4-01.

PR #122 remains draft at `a2731512854e8e70a6263254ee043c274328b08a`, based on `df2f157`. Its exact-head local schema-2 gate passed 1,809 tests, zero skips and ten checks. GitHub reports three successful check runs (CodeQL, Analyze Python and Analyze Actions) and no commit-status contexts; official API/quality results are not established. It compares as 15 commits ahead and five behind current main, and the PR API reports `dirty`. It needs normal reconciliation and a new exact-head gate before independent review readiness.

The M1 decision path remains fictional and experimental. PR #61's G-01 and PR #99's M2-05 are integrated but retain their local/offline and authority limits. Census stays option B; do not acquire Census data or reread UCI #352. B-01/B-02 gate source rights, privacy and temporal evaluation; B-04 limits WorldKernel to the reviewed exact-pinned local handler; B-05 blocks live providers and credentials. These blockers do not stop independent work already authorized by the backlog.

B-08 preserves zero paid Actions spend, current protections and all verifiers. Do not manually rerun workflows or infer a billing cause. The temporary local gate is not CI and must be reported separately. The Graphify launcher targets unavailable Python 3.11 and Python 3.12 has no Graphify module; no package installation or network retrieval was performed. The owner-selected `docs/engineering/changes` mapping could not run in this environment; use source-linked documents and repository checks without treating Graphify as behavioral evidence.

## Historical checkpoint — main #126 before PR #125 merge — 2026-11-30

GitHub reports main at `df2f157cc03f1bf6527caa4aed364da334ecde02`, the normal #126 merge from exact candidate `2955a0429f4da16cd3237b62d92889fd24f91138` (prior main parent `201e0c89c24d0712afb7e0faaeea67218442a683`). Exact-head diagnostics report 12 successful official checks and two conditional skips (`deploy`, `release-rehearsal`). The #126 PR record separately reports 1,795 tests and ten local checks on that SHA. Neither status transfers to a later descendant.

PR #122 remains draft at `19c220c` and #125 remains open at `aa09ab2`; both receipts were based on old main `201e0c8`. #125's hosted quality check remains unsatisfied after cancellation near its ten-minute limit; no billing cause is established. Reconcile both branches to current main and preserve independent review and required checks. The former #122→#125 tree passed its local gate and typing checks before #126, but is not evidence for today's combined tree.

PR #61 G-01 and PR #99 M2-05 are integrated experimental implementations with their documented limits. The M1 end-to-end path remains synthetic and non-authorizing. Census option B and no UCI reread remain in force; B-04/B-05/B-08 are not whole-project stops. M4-01 has owner-selected synthetic maintenance, remains a documentation-only proposal pending independent review/integration, and uses current base `df2f157`. M2-05 satisfies only the offline-report dependency; do not implement M4-02 before M4-01 acceptance.

The earlier merge of #126 with M4 documentation had five append-only conflicts, with both sides retained. Exact candidate `8a1a80db5aa0d46552027ea26466f8f2d203b143` passed the full ten-check local gate with 1,795 tests and zero skips; its receipt is in [LOCAL_QUALITY_GATE](LOCAL_QUALITY_GATE.md). A restricted attempt timed out at pytest and is retained as incomplete. The #125 reconciliation also had documentation conflicts; they were resolved while preserving both the M4 proposal and G-02 integration history. A full schema-2 gate is required for this reconciliation; its exact receipt and publication state are maintained in the live PR #127 body. Local validation is not official CI.

## Reproduce the M1 synthetic workflow

These commands were first recorded against the #124 code-bearing workflow. To reproduce from any checkout, run them from that checkout root, use the reviewed Python 3.13.5 environment, and set `PYTHONPATH` to that checkout’s `src` directory. `D:\MirrorMind\.venv` below names the environment only; it does not identify the source branch currently checked out at `D:\MirrorMind`.

```powershell
$env:PYTHONPATH = (Resolve-Path src).Path
& D:\MirrorMind\.venv\Scripts\python.exe -m examples.m1_retail_decision_workflow --as-of 2011-01-26 --replications 12 --seed 317
& D:\MirrorMind\.venv\Scripts\python.exe -m examples.m1_retail_decision_workflow --as-of 2011-01-26 --replications 12 --seed 317 --engine worldkernel
& D:\MirrorMind\.venv\Scripts\python.exe -m examples.m1_retail_decision_workflow --as-of 2011-01-27 --replications 12 --seed 317
```

The default path selects the policy test double; explicit WorldKernel mode selects the pinned local handler and matches its reference simulator exactly; the late-publication case abstains before forecast/simulation. These fictional in-memory smoke results are not empirical evidence or an additional gate.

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

Next: gate the exact reconciled P3-C candidate, including both hosted
mypy commands, and publish one separate PR only if validated. Do not
repeat completed P3-F/P4 replays or modify the parallel Codex checkout.
The stale P3-F replay-pending change note is corrected by this merge.

Historical checkpoint text is preserved in parent commits ed21a16a06704f894caa7b241dc698ec0eb32591 and d31405a3f3915b211edd9118eeab58a186af2c67.

All older checkpoint sections below are historical, including their then-current queue and review instructions; they do not override this record or live GitHub state.

## Historical Current handoff — reconciled queue — 2026-11-29

Main is `843fc5f4ea8310947f2626f486561de56401f3e2`. The active M1C-04
stack is #110 `ce9eb9f` → #111 `0837d80` → #112 `d51378d` → #113 `f93f41e`.
Ancestry is preserved after the #110 table correction; no conflicts, duplicate
feature commits, or lost changes were found. Exact local gates passed 1,480,
1,486, 1,497, and 1,508 tests, zero skips, and six checks. Synthetic reports
for #111–#113 independently returned `REPLAY MATCH`; #110 observatory/timeline
replayed and its lab default was deterministic. Detailed receipts, hashes and
commands are in [LOCAL_QUALITY_GATE](LOCAL_QUALITY_GATE.md).

The four PRs remain open, draft and review-pending. No exact-head independent
reviews or threads were found. Their absent hosted workflows follow the
`main` base filter; do not claim CI or infer billing. Do not merge or mark
ready before independent reviews and the separate topological decision.

The recorded M2-05 PR #99 gate checkpoint was exact published head b07441057a890be078fbf63e7681f9ad911f7ffa, based on main 843fc5f4ea8310947f2626f486561de56401f3e2. Code-fix commit e8a9fd5 adds a private UTC clock seam for the existing fake-HTTPS regression; production still reads the local UTC wall clock and rejects expired local fences. The docs-only follow-up reconciled Census source metadata and the engineering baseline. The local gate passed 1,032 tests, zero skips and all six checks with reviewed WorldKernel 0.0.1; receipt SHA-256 is 932F53F2DF9645C8B62802E18570CD4C7D3A42085BADF0CFDE1B5A2BC25F887D.

Five PR-triggered GitHub Actions runs were observed for this exact head: [Python API CI](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46213515869) (test and Python 3.12/3.13 compatibility succeeded), [repository quality](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46213515892) (package, quality and container-smoke succeeded), [engineering documentation catalog](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46213515893) (symbol-catalog succeeded), [research maintenance](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46213515867) (benchmark succeeded; release-rehearsal skipped), and [public portfolio site](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46213515894) (build-site succeeded; deploy and artifact-upload step skipped). Combined-status query returned no entries; reviews and inline threads were empty. This evidence applies only to b074410. Query each later head independently, preserve the open review state, and do not equate local validation with merge approval.

Docs-only descendant 47bacc6c062649e1b8666be78dd3f86738757a69 was independently gated before publication: 1,032 tests, zero skips and all six checks, with reviewed WorldKernel 0.0.1. Pytest took 43.58 seconds; one existing Starlette/httpx warning remains. Receipt SHA-256 0B959FAB577AA4BF203913E5B15970CDF1FDB789D481A1976C32EE31BFD58B36. Verify current PR head and hosted runs live; this local receipt is not official CI.

At the pre-refresh checkpoint, PR #99 was open, non-draft and mergeable at
exact published head `eb6b7aa490a0a1ed63d5bf481659a1402a0d6238` against main
`843fc5f4ea8310947f2626f486561de56401f3e2`. Its exact local gate passed
1,032 tests, zero skips and all six checks; receipt SHA-256 is
`810C0B8D45B3FF82DAF737CBF1C71CD1E386F021690AFD1FC8BF7D50A9AF4E87`.
Five official workflows completed on merge ref
`35801cc36b6b65a3981c7385b5a0edf6992c2bc0`; executed jobs succeeded, and
deploy/release rehearsal were conditionally skipped. No independent review
or thread was found. These facts apply only to `eb6b7aa`; the live PR body is
authoritative after this checkpoint. Any next commit requires its own gate and
exact-head status query.

## Next actions

1. Keep #122 a draft pending independent review. Keep #125 open until its
   cancelled required quality check is resolved through the normal workflow.
2. Finish and gate this M4-01 documentation reconciliation; publish it as a
   separate review candidate after resolving overlap with active PR docs.
3. Do not start M4-02 until M4-01 review/integration is accepted. M2-05 is
   integrated experimental and satisfies only the local report dependency.
4. Continue independent work that respects B-01/B-02; do not reread UCI,
   acquire Census data, spend on Actions, or weaken checks/protections.
5. Keep local integrated-tree analysis, exact PR gates, official CI,
   permissions, empirical evidence and action authority distinct.

## Historical pre-reconciliation checkpoint — PR #113 — 2026-11-28

PR #113 head `e9780bcec355c5bae08952c06bd13361eed6f20b` was independently
validated in a detached worktree. The complete local gate passed 1,508 tests,
zero skips and all six checks with WorldKernel `0.0.1` installed from reviewed
commit `9b133ef873f2b6a7206c9c5742d40df4fccdb04a`; receipt SHA-256 is
`441D3D19F14DE4E787797AC0E03F32C193CECF2F93153080D99E0A03C57A19F8`.
The fixed-seed synthetic report was separately regenerated and `--verify`
returned `REPLAY MATCH`. Embedded protocol digest:
`b6459e975d29fecd723ced4d45d1baa8d73df835be41308e58112c46291e6dcb`;
artifact SHA-256:
`9ADB95820FEDB340DCF07B135C87D747B3CAE5EB63606A2DB2FB4577CB1F127F`.
The experiment remains conditional, synthetic and unpromoted. The exact GitHub
query found no review, thread, workflow run or combined status. Keep #113 open
and draft; do not merge before independent review and the separate topological
owner decision. PR #113's live body holds reproduction commands and candidate
scope. Its parent #112 also passed an independent six-check gate with 1,497
tests and zero skips; its fixed-seed report passed `--verify` with
`REPLAY MATCH`. Exact receipt, report digest and reproduction steps are in
[LOCAL_QUALITY_GATE](LOCAL_QUALITY_GATE.md) and #112's live PR body. Both PRs
remain draft and await independent review. Ancestor PR #111 was also
independently gated at `d0aa96d12b4fea619592abc71f3eda0ffaaa8987`: 1,486 tests,
zero skips and all six checks. Its matched-hypotheses and WO-08 reports both
returned `REPLAY MATCH` with digests
`81007efa825ec95cb1125ee7c19704ce74f7f42264a46013fec69db6ffbaed33` and
`36c3b3aa21b0d67ac545aaadcc435b2bed2ffe8a3e767ee408382aa747f2dc6f`. PR #111
has no independent review or official checks and remains draft. These exact
results do not validate sibling or descendant heads; #110 and earlier
descendants still need their own evidence.

PR #99's previous published head was
`1a27786ae9a23228b25060713c3eca04dc13a1dd` against main
`843fc5f4ea8310947f2626f486561de56401f3e2`; its exact local gate passed 1,032
tests, zero skips and six checks, and five hosted workflows passed all executed
jobs with two conditional skips. Those hosted results apply only to `1a27786`.
The final documentation-only descendant passed its separate local gate; the
live PR body records its exact published head, receipt and current GitHub
query. No independent review was found.

Local docs checkpoint `5f22d7e44efc3d7091e060fe200bbc80ee9fcbdf` also passed
1,032 tests, zero skips and all six checks; receipt SHA-256 is
`B1C2A6C22BE1F1CDF6530192AF434BAE3A94387A074B49CFBBE3A6666F4C30DE`. The
restricted-sandbox attempt was interrupted after 100 seconds without a result;
the unchanged command passed with loopback in the authorized local environment.
Hosted results above do not transfer to this SHA. Gate any later documentation
head and use the live PR body for its exact receipt and hosted-check state.

## Historical continuation snapshot — PR #99 head `5fa49d6` - 2026-11-28

Remote `main` remains `843fc5f4ea8310947f2626f486561de56401f3e2`. PR #99 is
open, non-draft and mergeable at exact head
`5fa49d63c0dcf99b11192ded84feac0a9df35288` on merge ref
`b7fea3aa1993cbe697263f7e8e3458af5aaf6e98`. Two documentation-only commits
follow the previously published `c194821`; M2-05 code is unchanged. The exact
local six-check gate passed 1,032 tests with zero skips and the reviewed
WorldKernel `0.0.1` pin. Receipt:
`results/local-quality-gate-5fa49d63c0dcf99b11192ded84feac0a9df35288-workspace.json`
(SHA-256 `30DA1B1E5F7EC1776F47EA3ACAC2C654AED75309B3890FBB16DF9345620EF85`).
Five hosted pull-request workflows completed all executed jobs successfully;
`deploy` and `release-rehearsal` were conditionally skipped. Hosted pytest
reports 1,029 passed and three optional WorldKernel tests skipped because that
package was absent on the runner. Exact run links and job outcomes are in
[LOCAL_QUALITY_GATE](LOCAL_QUALITY_GATE.md). These results apply only to
`5fa49d6` and do not identify billing state or historical pre-start causes.

At the current query, reviews and inline threads remain absent across PRs
#93–#113. Keep #99 open for independent review. The #93–#98/#100–#113 synthetic
chain awaits review and the separate topological integration decision; #111–#113
have independently reproduced exact local gates and synthetic report replays,
while #110 and earlier descendants remain individually unverified here. Do not
extend or merge the chain. The owner’s zero-paid-spend limit and all
branch protections remain in force. The section below records the earlier
`c194821` snapshot and other historical evidence. Use each exact SHA's record
only for that revision; the latest PR #99 state is summarized above and in its
live body.

## Historical continuation — PR #99 head `c194821` - 2026-11-28

Latest verified state: `main` remains `843fc5f4ea8310947f2626f486561de56401f3e2`;
PR #99 is open, non-draft and mergeable at documentation-only head
`c194821ccff27d10d569e24b33bb1d9d6a52600e`. Its exact-head local gate passed
1,032 tests with zero skips and all six checks, with WorldKernel `0.0.1` from
reviewed commit `9b133ef873f2b6a7206c9c5742d40df4fccdb04a`. Five hosted PR
workflows completed their executed jobs successfully on merge ref
`dafde3a4584b81268d38ce12e4d892bc690c774c`; `deploy` and `release-rehearsal`
were conditional skips. Hosted pytest reports 1,029 passed and three optional
WorldKernel tests skipped because the package was absent from that runner.
The local receipt and exact workflow links are in
[LOCAL_QUALITY_GATE](LOCAL_QUALITY_GATE.md); this is not a claim that the
local gate is official CI. The live review and thread queries found no
independent review on #99; current queries also found no review submission or
thread on #93. Keep both open and do not merge or extend the research stack
until independent review and the separate topological integration decision.
Earlier SHA-specific entries below are history; never transfer their evidence
to `c194821` or a later head.

The local branch then advanced with documentation-only checkpoint
`c48ea7deeda9f29c282b582227a0bd9fea1b3d85` to record the live review state.
The complete local gate passed on that exact SHA: 1,032 tests, zero skips and
all six checks with the same reviewed WorldKernel pin. The ignored receipt is
`results/local-quality-gate-c48ea7deeda9f29c282b582227a0bd9fea1b3d85-workspace.json`
(SHA-256 `FC148E6FE9C51A4F04708C56432D5391C606430D9329D327A7C7545E6A31EA47`).
An initial restricted-sandbox run was stopped after remaining silent for over
100 seconds; it produced no receipt and is not a failed test result. The
unchanged full command then passed in the authorized local environment in
43.40 seconds. No code, tests, timeouts or verifiers changed. No official
workflow query is claimed for `c48ea7d`; the prior `c194821` workflow results
do not transfer. Use the live PR body for the exact published head and its
newer validation.

- Current remote `main` is `843fc5f4ea8310947f2626f486561de56401f3e2` (PR #92
  merge). PRs #87–#92 are integrated. M2-03 is available at merge
  commit `45a84d2a4528755a88fccf8d766b5ef18518b9d8`; never replay its commits.
  The complete local gate has passed on this exact integrated main SHA: 1,027
  tests, zero skips and all six checks with WorldKernel at reviewed commit
  `9b133ef873f2b6a7206c9c5742d40df4fccdb04a`. Receipt:
  `results/local-quality-gate-main-843fc5f4ea8310947f2626f486561de56401f3e2-workspace.json`.
  This is local evidence, not official Actions.
- Current branch `codex/m2-05-usable-decision-workflow-20261128` carries
  M2-05 work on top of current `main`. It keeps default M1 report payload
  unchanged, adds opt-in `--agent-preview` using existing fixed M2-03 tools,
  displays digest-linked untrusted drafts and receipts, and handles missing
  history as abstention plus fixed `tool_failed`. Feature commit
  `2d592bd50b15c3b0d463c94e58a70be78553e8a6` passed 1,032 tests, zero skips
  and all six local checks with the pinned WorldKernel; its receipt is recorded
  in [LOCAL_QUALITY_GATE](LOCAL_QUALITY_GATE.md). The restricted sandbox
  blocked the Windows Proactor loopback socketpair at `test_health`; the same
  test and complete gate passed outside that restriction with no code changes.
  Published as [PR #99](https://github.com/GustavoMFDS/MirrorMind/pull/99).
  Immediately before the documentation status refresh, its code head was
  `b8695a37ccb8ec68aebc75003f5d3c0ed3879e5b`; that SHA passed 1,032 tests,
  zero skips, all six local checks and the CLI smoke. Status commits
  `4fa243b654c96e928ea480bd9ee25b4d5157eddc`,
  `34141eba0d4ea6b76b06fdce57a89afddd6743de` and then-published head
  `82962e06e7d76f901092721a32742f59b261cef7` each passed 1,032 tests, zero
  skips and all six local checks; its receipt and official check-runs are
  historical evidence in [LOCAL_QUALITY_GATE](LOCAL_QUALITY_GATE.md). The later
  exact head `94f0850d17a01e76fb1b97ec96cfcdf35c2c05fc` also passed 1,032 tests,
  zero skips and all six checks; 14 official check-runs returned 12 successes
  and two conditional skips. Later status-only commits `53f12b0` and `1d653ac`
  each passed the complete local gate (1,032 tests, zero skips, six checks).
  The exact `1d653ac` query returned no workflow runs or combined statuses at
  that time. Published feature head at query time
  `7ceda9c5811b8f220f955501478d0539a9be1e56` has five
  observed hosted pull-request workflows on merge ref
  `271bcd4d832f48cd5a371a3ef4a0c9bf26a4c2f5`; all executed jobs succeeded,
  with two conditional skips. Its hosted pytest log reports 1,029 passed and
  three optional WorldKernel tests skipped because the package was not
  installed there. The exact-head local gate passed with the reviewed
  WorldKernel pin. The subsequent status-only documentation commit
  `47ac2d6759208998315e1a7554895741e0a898fe` also passed 1,032 tests, zero
  skips and all six local checks; its receipt is in
  [LOCAL_QUALITY_GATE](LOCAL_QUALITY_GATE.md). Run links and limits are in
  [B-08](BLOCKERS.md). Do not infer a billing cause.
  A manual CLI smoke on code head `b8695a3` parsed both the completed experimental
  report and history-unavailable abstention, with no action authority. Results
  apply only to named SHAs. The live PR body is authoritative for current head
  and evidence; re-run the full local gate after any commit.
  See [change request](changes/M2_05_LOCAL_DECISION_REPORT.md).
- PRs #60 and #61 have since merged into main at
  `8c871adeef3b7f74e0c30cd20be49c86105dca78` and
  `eea114554615509d8a0286621b81c323c2779c7a`; do not replay them. The
  synthetic research stack now has twenty open PRs (#93–#98 and #100–#113) in
  one ancestry chain. #93 is ready for independent review; its descendants
  await review. PR #99 remains a separate M2-05 candidate, ready for review;
  its live body carries the exact head, gate receipt and hosted-check state.
  The previous timeline query for #93–#109 and current queries for #110–#113
  found no comments or submissions. Earlier
  exact tree gates passed on #98 and #100 (1,116 and 1,162 tests, zero skips);
  PR bodies for #101–#111 report local gates not independently reproduced
  here; #112 and #113 have since had exact local gates and synthetic replays
  independently reproduced as recorded above.
  #93 and #99 target `main`; #93 has 12 official successes and two conditional
  skips. Descendants target parent feature branches. Exact #104–#109 queries
  returned no workflow runs; current #110–#113 queries returned no runs or
  combined statuses.
  All current `pull_request` workflows filter target branch `main`, while
  those descendants target parent feature branches; the filter explains their
  missing runs. This does not explain historical pre-start failures or reveal
  account allowance. Keep local gates for the stack; don't treat absent checks
  as passing CI or change workflow filters without an explicit decision.
  Keep the stack synthetic, stop adding to it, and wait for independent review
  plus the separate topological integration decision.
  B-01/B-02 still block real-source bytes and empirical
  claims pending source-specific rights and temporal-evidence decisions.
- No public API, capability status, live provider, persistence, data source or
  authorization contract changes. Keep M2-03 and M1F-02 experimental. Keep
  generated fixtures in automated tests.
- The approved UCI #352 local attempt exceeded the 250,000 group ceiling; no
  complete projection or metrics exist. MM-024 is implemented and 11 synthetic
  regressions pass: only uppercase `C`+six digits is cancellation, other
  single ASCII-letter prefixes are excluded under one aggregate count, and
  other formats fail closed. The stopped attempt already excluded these rows
  before aggregation, so the clarification does not change its group count.
  A focused rerun of four synthetic regression functions collected 18 cases
  and passed; no private source was reread. Do not retry, chunk, sample or
  raise the cap; retain snapshot deletion deadline `2026-12-26`. Census/ALFRED
  bytes remain gated by B-01/B-02; WorldKernel service isolation remains B-04.
- Census metadata identifies CB26-181, the October 2026 Advance MARTS
  release published November 17. Its “Advance Monthly Retail Trade Report
  Tables” link resolves to `https://www.census.gov/retail/marts/www/marts_current.xlsx`.
  A HEAD-only request returned Excel MIME type and Last-Modified
  `2026-11-17 13:30:10 GMT`, with no ETag or Content-Length. No file body was
  requested or received. The current-named URL is not an immutable release
  pin. Owner must choose one guarded schema-only capture or wait for a
  release-specific archive artifact. No Census/FRED/ALFRED files or API values
  were acquired; landing-page headline values were viewed incidentally, not
  transcribed, copied or used. Numeric parsing and evaluation require separate
  approval. FRED Services/API terms still block the proposed development and
  archive route; see [Census vintage protocol](CENSUS_ALFRED_VINTAGE_PROTOCOL.md).

- Owner reports GitHub Actions included allowance exhausted; zero paid spend
  remains. Historical exact PR #99 head (`4e07b33`) ran 14 check-runs on the
  public repository: 12 succeeded and two were conditionally skipped. Current
  head evidence is recorded above; neither historical nor current workflow
  observations explain historical pre-start failures or establish account
  state. Public PR code is untrusted, so GitHub's security guidance
  makes a persistent self-hosted runner an unsafe substitute. Keep the local
  gate for stacked PRs. Do not spend, change filters/protections, register a
  runner or weaken/skip checks. See [B-08](BLOCKERS.md).

## Historical pre-#87 continuation - 2026-11-28

- Remote `main` is `00e6cf11ac05a94055242573fd3cfc18086bad10`, merged through
  PR #88. Its cryptography 50 constraint and lock update has 11 successful
  official check-runs on that exact SHA. This does not explain historical
  pre-start failures or disclose billing state; keep paid-service spend at
  zero and preserve all protections.
- PR #87 / M2-03 was open and unmerged at published head
  `48fc51db949cf5626b50d3f97b5304388a9b1076` when synchronization began. An
  independent review later reproduced nested Pydantic `model_copy(update=...)`
  validation bypasses on published head
  `b931bbe2279dd0865f535e0f56e5165ed402ef96`; its exact run had 12 successful
  check-runs and two conditional skips. Correction commit
  `48e7efe98aae2df3811302fbf7875a2bd8a48dc4` reconstructs provider turns from
  plain data before dispatch, with regressions for invalid nested drafts/tool
  calls and missing payloads. That exact commit passed the local six-check
  gate with 1,019 tests and zero skips. Review remains pending; use the live PR
  body for current candidate SHA, local receipt and exact check
  status. Do not transfer earlier gate results. The local
  branch includes latest `main` through ancestry-preserving merge
  `66b591317b375a270b5d0ed682c94e161d52a956`.
  That exact merge checkpoint passed 1,014 tests, zero skips and all six local
  checks, with one existing Starlette/httpx deprecation warning. The final
  review-correction candidate's exact gate and check status are recorded in
  the live PR. The first restricted sandbox attempt
  stalled in `test_health`, was interrupted before timeout, and produced no
  receipt. The unchanged gate passed on the same SHA with loopback permitted;
  see [B-07](BLOCKERS.md) and [LOCAL_QUALITY_GATE](LOCAL_QUALITY_GATE.md).
- The exact `66b5913` local gate ran before the venv update and used
  `cryptography 46.0.7`. The local venv is now aligned to `50.0.0`, matching
  PR #88's project constraint. Do not reuse that checkpoint receipt as
  evidence for the new runtime; use the live PR body for the final
  documentation-inclusive gate and current exact-head checks. PR #88's
  exact-main official checks remain separate evidence. Re-query after any
  later publication.
- M2-03 remains a local-only orchestration experiment: fixed fictional
  retrieval and M1F-02 decision tools, immutable registry, strict contracts,
  scripted provider test double and minimized digest receipts. Provider turns
  are rebuilt from plain data so nested Pydantic validators run before use.
  Drafts are untrusted and require human review. No live model, route, persistence,
  authenticated identity, semantic-entailment check, write tool or business
  action authority exists. Keep this PR bounded and reviewable.
- PR #82 / M2-02 is already incorporated; do not replay its commits. Keep
  retrieval and evaluation fictional and experimental.
- The owner's MM-024 UCI policy is implemented: six-digit transaction numbers
  are accepted, uppercase `C` plus six digits means cancellation, other
  single-ASCII-letter prefixes plus six digits are excluded under an
  aggregate-only unverified class, and other formats fail closed. The approved
  source call stopped above 250,000 product-day groups; there is no complete
  projection or metric. Do not reread, chunk, sample or raise the cap. Preserve
  deletion by `2026-12-26`.
- M1's synthetic vertical slice remains integrated. Real-source evaluation
  remains gated by B-01/B-02 and service acceptance by B-04. After PR #87 is
  reviewed and integrated, prioritize M2-05's usable local/API/UI decision
  workflow. M2-04 live-provider work remains gated on B-05. Keep fixtures
  synthetic, paid spend at zero, and all main protections/checks intact.


## Historical review reconciliation - 2026-11-27

Main `4efba1e830f2836b6d4f9c9b4f5ed776126e55cc` incorporates #60, #61 and
#64 through #66. The independent post-merge gate passed 856 tests, zero skips
and all six checks plus examples Ruff. See [PR #66](https://github.com/GustavoMFDS/MirrorMind/pull/66).
M2-01, G-01 and ENG-02 are integrated within their experimental scopes.
The Census review candidate preserves the exact #63 head and adds the
uppercase Decimal fingerprint fix with a failing-before/passing-after
regression. The candidate is not accepted until the combined gate and
merge decision recorded in the integration PR. No actual Census data or
FRED/ALFRED access is authorized; the direct original Census artifact
proposal requires separate owner decisions under B-01/B-02.

PR #65 was independently accepted and integrated at `51c90d2`. The UCI source
was privately acquired under MM-017 through MM-020; the call stopped above
250,000 product-day groups without a complete projection or score. Parser
review findings have synthetic regressions, and the exact integrated tree
passed its local and official checks as recorded above. MM-024 now confirms
that only exact uppercase `C` plus six digits indicates cancellation; other
single-letter ASCII prefixes are excluded as unverified, with aggregate-only
counts. Existing code and tests already satisfy this rule. Because the
stopped call had already excluded those rows before grouping, the new
classification does not change accepted rows or the group-limit failure.
Preserve the `2026-12-26` deletion deadline; do not chunk, sample or increase
the cap, and do not report empirical metrics without a full projection.
Historical pre-start check diagnostics remain unexplained despite current
green public checks; the zero-paid budget remains. The dated branch and status
records below are historical where inconsistent with this reconciliation and
live PRs.

## Historical integration candidate - 2026-11-27

The separately reviewed heads of PRs #64 (example maintenance), #60
(experimental scoped BM25 retrieval), and #61 (in-process current-head
responder) are included by normal merges, preserving their ancestry. This
candidate is intended for a single ancestry-preserving PR to main; the
independent combined gate and merge decision are recorded in its PR.
Do not infer approval from this document alone. Once integrated, begin M2-02
against the retrieval interface and continue G-02 only within its scoped
offline contract. No authenticated RBAC, deployed authority, empirical
forecast or production readiness is implied.

PR #63 (synthetic Census) and #65 (UCI reader) remain separate. The latter
records the owner's narrow UCI approval MM-017 through MM-022, a source
snapshot held privately, and a fail-closed stop above 250,000 product-day
groups without metrics. No new source processing, partitioning, cap increase
or Census acquisition is authorized by this integration. Preserve the
2026-12-26 deletion deadline and see the live PR #65 and its manifest for the
latest source-specific evidence. B-01/B-02 and B-08 remain open. The
following dated records retain historical gate and branch information;
where they differ from this queue, use the live PRs and current evidence.

## 1. Mission and safe starting point

Continue MirrorMind as a modular, domain-neutral evidence-driven
decision intelligence platform, not just a growing collection of
experimental primitives. Deliver a reproducible functional retail MVP,
then applied AI, operational hardening and domain generalization.

Canonical Windows checkout: `D:\MirrorMind`. GitHub:
`https://github.com/GustavoMFDS/MirrorMind`. Use the existing checkout
when appropriate, not an obsolete temporary copy. Another agent may
be working simultaneously. Read [AGENTS.md](../../AGENTS.md) before
any edits; the owner controls approvals. This document supplies
execution guidance and does not broaden the agent's permissions.

## Historical owner-approved continuation — 2026-11-27

- `main` is `a456034c55ed7634ad4768b26788fec09dab1d08`, the
  ancestry-preserving PR #62 merge. Independent post-merge gate passed 835
  tests, zero skips and six checks with the exact WorldKernel source pin. PR
  #52 is merged; #53–#59 are closed as incorporated and their branches remain
  available. Do not duplicate their integration.
- PR #60 is separate and ready for independent review at
  `fafdedae3a76398e0450773065e40384c96d1ed7`; its local gate passed 845 tests,
  zero skips and six checks. PR #61 is separate and ready at
  `f30556ecb9219c1bc4eb0eb720f9c59c3a729b29`; its gate passed 841 tests, zero
  skips and six checks. Exact #61 receipt, time and pin are in the live PR body.
- Census remains separate as open PR #63 and preserves merge `55e91f7` from
  `main` plus the PR #62 ancestry. Follow-up commit
  `00311c6344e8a70bb72315afc10f4fbd02926d26` rejects first estimates and
  revisions published inside their reference month; selector-boundary and
  public-evaluator regressions cover the original false-scoring case. The
  pre-diagnostic source-policy head
  `47cdb587b0deab19835acd1435e4bd028ba28519` passed the exact clean-head gate
  at `2026-11-27T02:38:46.324939Z`: 882 tests, zero skips and all six checks,
  with WorldKernel `0.0.1` at reviewed source pin
  `9b133ef873f2b6a7206c9c5742d40df4fccdb04a`. Receipt:
  `results/local-quality-gate-47cdb587b0deab19835acd1435e4bd028ba28519.json`;
  PR comment [7208332106](https://github.com/GustavoMFDS/MirrorMind/pull/63#issuecomment-7208332106)
  records it. Four automatic Actions checks on that head failed before jobs
  ran. The annotation lists payment failure or a spending-limit increase as
  alternatives; diagnostics expose no jobs, steps, logs or combined status, so
  no cause is inferred. [B-08](BLOCKERS.md) records exact run/check IDs. Keep
  #63 separate from #60/#61/#64 pending independent review; no integration
  decision is implied.
- PR #62 integrated the synthetic UCI event-time evaluator into main. PR #63
  contains only a synthetic Census vintage evaluator. The UCI then aggregate
  Census/ALFRED pilot sequence remains preparation-only; no source file, FRED
  API response or credential was downloaded into the workspace or pilot store.
  Search previews of public Census release summaries incidentally displayed
  published aggregate values; none was retained or used in evaluation. No pilot run
  occurred. B-01/B-02 still require source rights, privacy, retention and
  time-availability evidence before any real run; see the
  [Census protocol](CENSUS_ALFRED_VINTAGE_PROTOCOL.md).
- Metadata-first due diligence on 2026-11-27 confirms the direct Census MARTS
  archive as the preferred no-credential candidate for national retail and
  food-services sales. Current release text says seasonally adjusted but not
  price-adjusted; its nominal/current-dollar interpretation still needs exact
  table verification. The 2026 annual revision index reaches August 2026 but
  does not establish first-release completeness. The April 2025 removal of
  nonemployers is a documented definition boundary and must be carried in any
  reviewed source manifest. The current FRED Services terms apply to ALFRED
  and the API, forbid storing/caching/archiving FRED content, and the API
  terms additionally prohibit software/AI-development use. FRED/ALFRED is
  therefore NO-GO for the current development and archive route absent
  St. Louis Fed written authorization or changed terms plus separate
  series-owner rights clearance; this does not decide rights for original
  Census files. Census citation guidance and its general employee-created-work
  copyright statement inform the proposal but do not establish rights for a
  specific MARTS file or embedded third-party content; see the [Census
  protocol](CENSUS_ALFRED_VINTAGE_PROTOCOL.md). The proposed source is direct
  original MARTS release files, subject to project-scope approval, attribution,
  storage, retention and output review. Proposed retention is 30 days for local
  value-bearing artifacts, followed by deletion. The proposed fixed evaluation
  uses a frozen 60/20/20 chronological split, first estimates, 1/3/6-month
  lag-12 and trailing-mean baselines, strict-before date cutoffs, preserved
  gaps, and a 12-month moving-block bootstrap only with 60 matched holdout
  origins per horizon. These are not yet approved. No archive file, API
  response, key, account or workbook was acquired; keep B-01/B-02 open and
  tests synthetic. The complete proposal and owner decision checklist are in
  [the Census vintage protocol](CENSUS_ALFRED_VINTAGE_PROTOCOL.md).
- The owner confirms Actions quota exhaustion and zero paid budget. Use the
  exact-clean-head local gate, distinguish receipts from CI, and do not
  register a runner, modify workflows/protections or retry prior start failures.
- ENG-02 is separate maintenance in [PR #64](https://github.com/GustavoMFDS/MirrorMind/pull/64),
  head `ca97ab61d15347aa271ee9ac8468a0714bdc3402`; its exact local gate passed
  840 tests, zero skips and all six checks. Two Actions attempts on this head
  failed before job steps; the annotation does not identify a specific cause.
  See [B-08](BLOCKERS.md). M2-02 follows M2-01 (#60) review/integration and
  independent review of #61/#63. Keep the review queue stable before adding
  feature work.

## 1.1 Historical owner-approved continuation decisions — 2026-11-25

## Historical independent maintenance — 2026-11-26

- ENG-02 is separate maintenance in [PR #64](https://github.com/GustavoMFDS/MirrorMind/pull/64),
  branch `codex/eng-02-examples-ruff`, based on post-#62 `main` at `a456034`.
  The five original `ruff check examples` findings were reproduced. RUF007's
  `itertools.pairwise` correction has direct empty/singleton/consecutive/gap
  regressions; no forecast or authorization behavior changed. Exact-head local
  gate passed on `271f01cae5aacf274d3fa9f9ff2ede34796471ef` with 840 tests,
  zero skips and six checks; receipt is
  `results/local-quality-gate-271f01cae5aacf274d3fa9f9ff2ede34796471ef-venv.json`.
  Actions run `45769344631` has no job steps or retrievable logs, so the cause
  is unknown. Keep #64 separate from #60/#61/#63.

## Historical owner-approved continuation — 2026-11-26

- Current `main` is `a456034c55ed7634ad4768b26788fec09dab1d08`, the
  ancestry-preserving PR #62 merge. Independent post-merge verification ran
  the complete temporary local gate: 835 tests, zero skips, six checks and
  the exact WorldKernel source pin. The reviewer recommends preserving this
  merge ancestry. PRs #52–#59 are reconciled as incorporated by #62; retain
  their branches where useful and do not repeat their merges.
- The M1 path on main is a synthetic experimental workflow, not a real-data,
  empirical-forecast or production acceptance. Census remains a separate open
  PR #63. PR #60 is open/non-draft for independent review. PR #61 has been
  synchronized with main through ancestry-preserving merge
  `66fc9fa001eaa6bd3adbc8f8d1606f3743239d21`; its merge-head gate passed 841
  tests, zero skips and six checks. Documentation refresh commit
  `47fdceb58a2c3802f8e66e5aea51318a698ffe62` also passed 841 tests, zero skips
  and all six checks. The documentation baseline
  `20ce86bde740d5b46d7aeba4d13138884e211dba` passed the exact gate again with
  841 tests, zero skips and all six checks. PR #61 is now open/non-draft and
  ready for independent review. Its live PR body carries the current exact
  SHA and receipt; any subsequent commit needs a fresh gate. Keep #60, #61 and
  #63 separate.
- PR #62's final independent comments are
  [7181452369](https://github.com/GustavoMFDS/MirrorMind/pull/62#issuecomment-7181452369)
  and [7181477141](https://github.com/GustavoMFDS/MirrorMind/pull/62#issuecomment-7181477141).
  The former approves the experimental synthetic M1 scope and recommends a
  merge commit; the latter verifies `a456034` and the separate Census
  descendant. Neither grants production, scientific-data or official-CI
  approval.
- The owner confirms Actions quota exhaustion, a zero-paid budget and no limit
  increase. Follow [LOCAL_QUALITY_GATE.md](LOCAL_QUALITY_GATE.md) on exact
  clean heads. Local receipts are not CI. Do not register a runner, change a
  workflow, alter protections, or retry known pre-job failures. No new paid
  infrastructure is approved.
- Continue UCI #352 then aggregate Census/ALFRED preparation under B-01/B-02.
  Automated tests stay synthetic. No source bytes, keys or credentials may be
  acquired or processed until source-specific rights, privacy, retention,
  snapshot and temporal-availability conditions are separately satisfied.
- After the remaining PR review queue is prepared, M2-02 retrieval evaluation
  is the next M2 slice and depends on M2-01 (#60) review/integration. Do not
  open disconnected feature work while this queue remains unsettled. ENG-02
  tracks five pre-existing Ruff findings in `examples/` as separate
  maintenance; leave those files out of #60/#61/#63.

## Historical continuation decisions — 2026-11-25 (superseded)

- Research preparation proceeds A then B: UCI Online Retail #352 event-time
  retrospective first, then an aggregate Census release-vintage study.
  This historical decision did not approve acquisition or processing of real
  data. The 2026-11-26 terms review supersedes ALFRED as an active data route:
  current FRED terms block the proposed software-development and local archive
  use absent St. Louis Fed written authorization or changed terms plus
  separate series-owner rights clearance. The direct Census candidate
  also needs source-specific approval. Keep raw data out of Git, CI, logs,
  prompts and external services; automated tests remain synthetic.
- Before processing the original UCI workbook, verify original terms,
  attribution/change notice, minimal product/day/positive-quantity projection
  after cancellation classification, private local storage,
  retention/deletion and the exact source manifest. Do not derive availability
  from `InvoiceDate`; preserve the event-time retrospective label.
- GitHub Actions allowance is exhausted. No paid usage, paid runner or
  spending-limit increase is approved. The no-cost self-hosted option is
  evaluated in [B-08](BLOCKERS.md); no isolated ephemeral host is selected,
  and existing job annotations do not prove that runner substitution would
  bypass the pre-start account gate. Do not register a runner or change a
  workflow. Use [the temporary local gate](LOCAL_QUALITY_GATE.md) on exact
  clean heads, keep local and official evidence separate, and gate the exact
  reconciled candidate. Do not retry identical pre-job failures.
- Continue M1E-02 using the existing M1E-01 WorldKernel request mapper. Inspect
  the separate WorldKernel repository read-only, pin a reviewed revision,
  validate the actual local `worldkernel.result.v1` exchange, and keep the
  optional dependency and project boundary intact. No changes to WorldKernel
  or production deployment are authorized.

The self-hosted option was checked against current official GitHub
documentation: runner usage itself is free, but that does not prove it bypasses
the observed pre-start account gate or eliminate the cost of its host. GitHub
recommends ephemeral runners for autoscaling and warns that workflow code can
compromise a self-hosted machine. No dedicated, clean, zero-cost ephemeral host
is approved; do not use the shared workstation, register a runner or change
workflow labels. See [billing and usage](https://docs.github.com/en/actions/concepts/billing-and-usage),
[self-hosted runner reference](https://docs.github.com/en/actions/reference/runners/self-hosted-runners)
and [secure use](https://docs.github.com/en/actions/reference/security/secure-use).

The latest owner-recovered PR #57 comment records that the test and
symbol-catalog job records on published head 678755e had no steps and
runner_id=0; the exact annotations remain unavailable, so do not infer their
individual start cause. The exact-head local gate on that PR head passed 712
tests and all six checks, which is not official CI. See
[comment 7167002881](https://github.com/GustavoMFDS/MirrorMind/pull/57#issuecomment-7167002881).

The separate, unsubmitted M1E-02 branch has a pinned synthetic engine run and
a passing exact-head local gate. Its restricted-sandbox timeout was traced to
local asyncio socket-pair creation; the same test and full gate passed outside
that restriction. This does not retroactively explain the historical 8f906b8
timeout. Preserve both the scope and limits in the blocker register.

## 1.2 Historical resumed state before PR #62 merge — 2026-11-25 (superseded)

GitHub review metadata confirms PR #62 remains open, mergeable and directed at
`main`, at published head
`0bed1269613eb689e84ad971c7d8f1878767d6cf`. The branch preserves published
PR #52–#59 ancestry; #60/#61 remain excluded. The exact docs-inclusive head
passed all six checks with 835 tests and zero skips under the reviewed optional
WorldKernel pin. This is local validation, not GitHub Actions or integration
approval.

The independent branch `codex/m1-census-vintage-adapter` is a local descendant
of that head via merge `8560ad6`. Independent review comment `7179081819`
identified four defects across DecisionTrace V2 chronology and the separate
Census evaluator. The DecisionTrace fix is already included in PR #62. Census
fixes are kept outside that PR in commit
`3c7603677a9ca7fb9f00bc0e959986e5fbb5a3f6`: exact Decimal-context-independent
metrics, first-estimate/revision chronology, exclusion and counting of
unanchored revisions, and fail-closed overflow/underflow. Public regressions
and technical/learning documentation are included. Its exact clean
implementation-head gate passed 877 tests with zero skips and all six checks;
WorldKernel `0.0.1` was installed from
`9b133ef873f2b6a7206c9c5742d40df4fccdb04a`. Receipt:
`results/local-quality-gate-3c7603677a9ca7fb9f00bc0e959986e5fbb5a3f6.json`.
One existing Starlette/httpx TestClient deprecation warning appeared. The
status/backlog/handoff/gate-documentation commit
`a6e3ed3355a1e52712542e6ae0d80d908885a82b` then passed that exact six-check
gate with 877 tests and zero skips; receipt:
`results/local-quality-gate-a6e3ed3355a1e52712542e6ae0d80d908885a82b.json`.
Any later tracked change requires its own exact-clean-head gate. Do not claim
Actions passed.

Do not push or open a separate Census PR while #62 awaits final independent
review. Preserve the zero-cost Actions decision and synthetic-only tests. B-01
and B-02 still gate acquisition or processing of real UCI/Census records; B-08
still gates official Actions evidence. Continue only no-cost work that directly
advances the M1 acceptance path without duplicating this stack.

## 1.3 Historical resumed state before #61 sync and PR #63 publication — 2026-11-26 (superseded)

PR #62 is merged at `a456034c55ed7634ad4768b26788fec09dab1d08`. The exact
published heads of #52–#59 are its ancestors; #53–#59 are closed as
incorporated and all branches remain available. Independent post-merge
validation passed 835 tests, zero skips and six checks with the reviewed
WorldKernel pin; this is local evidence, not Actions.

PR #60 is now open against `main`, ready for review and mergeable at
`fafdedae3a76398e0450773065e40384c96d1ed7`. Its ancestry-preserving merge
includes the new main, and its exact local gate passed 845 tests, zero skips
and all six checks. Receipt and review finding response are on PR #60 and in
`LOCAL_QUALITY_GATE.md`. Keep it separate from Census and #61; do not merge or
bypass required checks.

The Census branch `codex/m1-census-vintage-adapter` includes `a456034` through
merge `55e91f7d73c67867edaf1aa790242f6cdbc611b9`. Its exact reconciled gate
passed 877 tests, zero skips and all six checks with reviewed WorldKernel;
receipt is in `LOCAL_QUALITY_GATE.md`. The current status/receipt updates need
their own exact gate before the branch is pushed as a separate PR (#63).

PR #61 remains a separate G-01 slice on its prior base. Synchronize it with
`a456034` using an ancestry-preserving merge, preserve clock/store failure
contracts, review conflicts and gate its exact clean head before review. Do not
fold it into PR #60 or the Census branch.

The owner approved preparation for A+B pilots only: UCI #352 event-time
retrospective, then aggregate Census publication-vintage evaluation. Do not
acquire or process real bytes or credentials until exact source rights,
privacy, retention and temporal evidence are approved under B-01/B-02. Keep
automated tests synthetic. GitHub Actions is unavailable within the zero-paid
budget (B-08); do not buy usage, change limits, register a runner or alter
protections.

ENG-02 tracks five pre-existing Ruff findings in three M1 examples separately
from the review queue. Do not auto-apply the unsafe RUF007 suggestion.
Consolidate #60, Census and #61 before expanding M2 beyond M2-01.

## 1.2 Historical resumed state — 2026-11-26

PR #62 is merged into `main` at
`a456034c55ed7634ad4768b26788fec09dab1d08`. Independent post-merge local
validation passed 835 tests, zero skips and all six checks with the exact
reviewed WorldKernel pin. This is local evidence only; GitHub Actions remain
unavailable under the owner's zero-paid-use decision.

The exact published heads of PRs #52–#59 are ancestors of `a456034`. PR #52
was already merged, and #53–#59 were closed as incorporated after those
ancestry checks. Their remote branches remain intact; do not merge or delete
them. PRs #60 and #61 stay separate. PR #60 now includes the new main via
ancestry-preserving merge `a5186a680b307c4ecd9d56321321a5b27048731d`; its
exact sync-head gate passed 845 tests, zero skips and all six checks with the
reviewed WorldKernel pin. Docs candidate `26e45b4620e9e13e12a745db3c99ead196c656d0`
also passed 845 tests, zero skips and all six checks; its receipt is in
`LOCAL_QUALITY_GATE.md`. Rerun the gate after this status refresh, then push
and prepare #60 for independent review. #61 still needs its
ancestry-preserving sync and exact gate. Report local evidence separately
from Actions; keep required protections unchanged.

The local Census branch passed its pre-sync gate at `da540a2` (877 tests,
zero skips and six checks, plus 64 focused tests). Merge commit `55e91f7`
includes `a456034` without discarding Census history. Re-run the exact local
gate on that reconciled state, publish it as a separate PR, and do not add it
to #60 or #61. #60's sync preserved its excerpt-integrity regressions and the
newer M1 contracts; #61 remains an independent G-01 slice.

The local `ruff check examples` inspection found five existing findings in
three M1 example files. ENG-02 tracks that cleanup separately; do not silently
fold it into the queued PRs or apply Ruff's unsafe RUF007 fix without semantic
review.

The approved A+B pilot order permits preparation only: UCI #352 retrospective
by event time, then aggregate Census publication-vintage evaluation. No real
bytes, credentials or source records are authorized until B-01/B-02 are
resolved. Keep automated fixtures synthetic and preserve privacy, licensing,
availability-time and retention boundaries. Do not claim empirical forecast
quality from synthetic results.

M1's synthetic end-to-end flow is now integrated, but M1 is not complete:
source rights, empirical evaluation, broader engine isolation, authenticated
review and production controls remain open. M2-01 retrieval is a local
fictional slice without authentication or an HTTP route. Continue with
reviewable increments; do not broaden M2 while #60/#61 and Census are still
being consolidated.

Read in order:

1. [Master plan](MASTER_EXECUTION_PLAN.md) — desired architecture,
   dependency order and functional priorities.
2. [Project status](PROJECT_STATUS.md) — commit-pinned baseline;
   reconcile with actual main/PRs before use.
3. [Task backlog](TASK_BACKLOG.md) — stable IDs, dependencies and
   bounded deliverables.
4. [Definition of done](DEFINITION_OF_DONE.md) and
   [blockers](BLOCKERS.md) — acceptance evidence and owner gates.
5. [Architecture](../ARCHITECTURE.md), [accepted decisions](../DECISIONS.md),
   [contracts](../CONTRACTS.md), [security](../SECURITY.md),
   [roadmap](../ROADMAP.md), [M1 plan](M1_EXECUTION_PLAN.md).
6. [Engineering hub](README.md), [system map](SYSTEM_MAP.md),
   [semantic map](SEMANTIC_COVERAGE.md), [atlas](REPOSITORY_ATLAS.md),
   [symbols](generated/SYMBOLS.md) and related source guides.
7. [Capability ledger](CAPABILITY_LEDGER.json),
   [capability gates](CAPABILITY_GATES.md), [evidence map](EVIDENCE_MAP.json),
   tests, actual source, CI workflows and recent history.

Use the actual implementation and tests to resolve stale prose. An
accepted architecture is design intent, an interface is not an
implementation, and a local synthetic regression is not a production
or empirical validation. Correct stale summaries in a reviewed change;
do not silently weaken accepted requirements.

## 2. Concurrent work and git safety

Before changing files, inspect `git status --short --branch`,
`git worktree list`, current HEAD, remote main and open PRs. Check
whether the task or files are already being changed by another agent.
Prefer separate task branches and worktrees. Do not switch, reset,
stash, clean, overwrite or force-push another agent's working tree,
uncommitted changes or shared branches. Never delete worktrees that
may contain another person's work. Avoid a second concurrent
environment install in the canonical checkout.

Each worktree needs its own properly bound Python environment;
verify the interpreter and imported source path. An editable install
from another worktree can make passing tests misleading. Keep
generated caches, credentials, datasets and local receipts out of
commits unless explicitly reviewed. Use explicit Git staging paths.
Fetch and reconcile current main before PR creation or merge; do not
auto-resolve substantive contract or security conflicts by dropping
changes. Follow actual branch protections and required human review.

If a handoff document is modified by another agent, reconcile its
task IDs, evidence and status before updating it. Claim the task
in the backlog or PR before large overlapping changes. When a blocker
affects one lane, continue independent tasks instead of repeatedly
asking permission for routine reversible decisions.

## 3. Execution cycle and autonomy

- Pick the highest-priority ready bounded task that advances an
  acceptance gate; reuse existing implementation before adding more
  abstraction. Identify dependencies, impacted source and consumers.
- Fill in [change request template](CHANGE_REQUEST_TEMPLATE.md)
  for meaningful behavior/contract/state/architecture changes.
  Include task ID, constraints, non-goals, acceptance, code impact,
  test plan and recovery/compatibility.
- Implement incrementally. Add real normal/adverse regression tests,
  then update the required learning/documentation surfaces.
- Run the applicable [quality checks](DEFINITION_OF_DONE.md);
  report actual SHA and outcome. Open a reviewable PR, respecting
  owner instructions on merge authority and repository protections.
- Update task state/evidence and residual blockers. A proposed or
  open PR is not a merged-main delivery. Continue unblocked tasks
  within the approved execution scope.

The default delegation is routine implementation, testing, docs,
branch/commit/PR creation and conflict diagnosis. Do not assume
permission to merge, deploy externally, spend money, access secrets
or real datasets, modify other repos, change approved architecture,
perform destructive operations or relax gates. Ask the owner for
only the decision or permission needed. Do not manufacture approvals
or official CI results.

### Historical owner decisions and evidence through 2026-11-25

Owner comments on [PR #57](https://github.com/GustavoMFDS/MirrorMind/pull/57)
approve preparing two independent research lanes in sequence: A, the narrow
UCI Online Retail #352 event-time retrospective, then B, aggregate Census
release-vintage evaluation. This approves preparation of adapters, protocols,
dataset/privacy documentation and synthetic tests; it does **not** authorize
acquiring or processing the real workbook or Census vintages. Before UCI bytes
are handled, verify original terms, attribution/change notice, minimized fields
(product/day/positive quantity after cancellation classification), secure
local storage, retention/deletion and a source manifest. Do not put raw or
identifying rows in Git, CI, logs, prompts or external services. Never infer
publication availability from `InvoiceDate`; retain
`event_time_retrospective_unverified_availability`. For Census, prefer direct
official archived releases subject to artifact-level review. Current FRED
Services terms apply to ALFRED and prohibit storing/caching/archiving; API
terms also prohibit software/AI-development use, so FRED/ALFRED is NO-GO for
this development/archive route absent St. Louis Fed written authorization or
changed terms plus separate series-owner rights clearance. Do not claim SKU-level
demand or inventory validation. M5 remains
NO-GO; B-01/B-02 remain open.

Owner confirms GitHub Actions allowance is exhausted, with no paid usage or
spending-limit increase authorized. Follow
[`LOCAL_QUALITY_GATE.md`](LOCAL_QUALITY_GATE.md) on a clean exact head; report
all six local checks as local evidence, not CI. Require independent review and
a separate final gate on the integrated candidate before any integration
decision. The owner's exact-head retest at `1bf178b` passed; the older
`8f906b8` timeout cause remains unknown. On the separate M1E-02 commit
`ac52ec9`, a restricted Windows sandbox reproduced a `test_health` wait in
asyncio loopback socket-pair creation; a five-second event-loop probe
reproduced the wait, and the same test plus full six-check gate passed outside
that socket restriction. Do not generalize this diagnosis to the older
`8f906b8` event. The latest `678755e` owner-recovered job records show
`steps=[]` and `runner_id=0` for the `test` and `symbol-catalog` jobs, but the
exact annotation remains unavailable; do not infer its per-check cause. Do
not disable checks, change protections, or start a self-hosted runner without
separate zero-cost isolated infrastructure approval. See comments
[7164856818](https://github.com/GustavoMFDS/MirrorMind/pull/57#issuecomment-7164856818),
[7164870326](https://github.com/GustavoMFDS/MirrorMind/pull/57#issuecomment-7164870326),
[7164895449](https://github.com/GustavoMFDS/MirrorMind/pull/57#issuecomment-7164895449)
and [7167002881](https://github.com/GustavoMFDS/MirrorMind/pull/57#issuecomment-7167002881).

The later PR #57 update on exact head `1cff92c` reports a complete six-check
local gate: 712 pytest tests, Ruff, catalog, atlas, evidence and capability
checks passed; Actions failed before repository steps with the same
payment-or-spending-limit alternative. The independent retest at `1bf178b`
passed 700 tests and the same six local checks. The integrated candidate at
`42560e441f5020a5b4319a0f7b56474ef0485681` subsequently passed its own exact
six-check gate with 828 tests; receipt and limitations are in
[`LOCAL_QUALITY_GATE.md`](LOCAL_QUALITY_GATE.md). This remains local evidence,
not CI. See comment
[7169397485](https://github.com/GustavoMFDS/MirrorMind/pull/57#issuecomment-7169397485).

The consolidated candidate is `codex/m1-engine-provenance`, published as
[PR #62](https://github.com/GustavoMFDS/MirrorMind/pull/62) against
`main`. Commit `74330d811145f10fcaaddadc56c3f95e7c8b7a85` preserves the exact
published ancestry of #52–#59; #60/#61 are excluded. It fixes PR #59 review
comment
[7174402947](https://github.com/GustavoMFDS/MirrorMind/pull/59#issuecomment-7174402947):
WorldKernel is named as the selected source when it supplies metrics, while
the invoked Python test double is recorded separately as parity oracle. V1
trace remains supported; composed workflow uses v2 typed execution evidence.
Commit `20e7b50f88df046eaf3541c5ea706b2e3b051aad` addresses the new #62
DecisionTrace V2 chronology finding: later execution instants fail, earlier
instants and timezone-equivalent equality pass. V1 remains unchanged. Its
exact-head gate passed 835 tests, zero skips and all six checks with
WorldKernel source pin `9b133ef873f2b6a7206c9c5742d40df4fccdb04a` installed.
The code-head receipt is
`results/local-quality-gate-20e7b50f88df046eaf3541c5ea706b2e3b051aad.json`.
After tracked status/backlog/handoff updates, repeat the full gate on the clean
documentation-inclusive SHA and report that exact receipt on PR #62. All such
results remain local evidence, not official Actions or merge approval.

The package remains SHA-pinned and optional; API startup and HTTP workflow
remain independent. The inventory demo's `demo-1` registry label is not
artifact attestation. The policy world preserves the M1E-03 transition and
exact parity on synthetic inputs. Do not edit WorldKernel, claim real demand
or calibrated outcomes, or describe the subprocess as a hostile-code sandbox.
No real UCI/Census bytes were accessed. PR #60/#61 remain separate, and no
remote branch or `main` was changed.

The separate local branch `codex/m1-census-vintage-adapter` prepares a pure
synthetic aggregate-vintage selector on top of PR #62. Its source/docs commit
passed the exact local gate with the reviewed WorldKernel pin installed; a
documentation-only evidence follow-up is gated on its own exact head. Keep it
separate from the consolidated candidate and do not publish it until the
candidate's review state supports a reviewable follow-on. It consumes only caller-supplied normalized records in memory;
source parsing, downloads, credentials, real values, permissions and forecasts
remain outside this slice. The selector's evidence must never be presented as
resolution of B-01/B-02.

The same local Census pilot branch now also contains an experimental fixed
baseline evaluator and generated validation/holdout example. It uses the
normalized selector, records an exact input fingerprint, keeps first-estimate
targets separate from later revisions, and abstains on incomplete history.
The focused evaluator, selector and CLI suite passed 28 tests. Implementation
commit `ce446496616d20a782e0ebcb7e7b0f42cec49e83` passed the exact six-check
local gate with 860 tests, zero skips and the reviewed WorldKernel pin
installed; the receipt is recorded in the change request. This is not official
Actions. The branch remains unpushed, separate from PR #62 and unable to
resolve real-source blockers. Re-run the exact-head gate after later changes.

## 4. Mandatory documentation standard

MirrorMind documentation is both **engineering knowledge and a
learning resource**. Every substantive capability change must retain
the explanatory standard in the existing source-reviewed guides,
not merely append a changelog sentence or generated symbol list.
Technical prose, code comments and docs are in English. Report to
the project owner in Brazilian Portuguese.

### Required shape for a source-reviewed capability guide

Adapt the following structure to the change. Small changes may
extend the relevant existing guide rather than create a redundant
document. A new module/capability needs a clear guide and real links.

| Section | Content required |
| --- | --- |
| Purpose / status | What problem the feature solves; actual implemented, experimental, interface-only or planned scope; explicit non-goals |
| Architecture and dependency flow | Where it belongs, entrypoint, callers, downstream consumers, module boundaries, external dependencies; diagram or sequence when it materially clarifies flow |
| Source walkthrough | Real relative paths, exact classes/functions and responsibility; trace input through validation, computation/state mutation, output and failure. Explain **why** decisions exist, not line-by-line paraphrase |
| Contracts and semantics | Field meaning/types, units, versioning, canonical representations, state invariants, date/availability semantics, error handling, resource limits and compatibility |
| Worked example | Reproducible small example with commands/inputs/expected output based on actual implementation; clearly label invented fixtures, real vs simulated behavior and assumptions |
| Safety and failure modes | Trust boundaries, permissions, privacy, budgets, concurrency, rollback/recovery, timeouts, abuse and uncertainty as relevant; what a successful check does not prove |
| Testing and evidence | Exact test file and top-level selectors, what each normal/adverse test demonstrates, commands, actual observed results/SHA and limitations; do not label unexecuted examples as passed |
| Learner exercise | A small independent exercise that changes inputs, traces a symbol, predicts a failure and verifies behavior against actual code; include reasoning or expected observations |
| Evolution / recovery | Impact of compatibility changes, migration/rollback, troubleshooting, remaining work and linked scoped change request |

A walkthrough should answer: What does the code actually do? Why is
it structured this way? Which upstream inputs can it trust? Which
invariants must be preserved? What happens on failure? Which test
would falsify a claim? How can a new engineer reproduce the behavior?
Do not write textbook filler or copy entire source files into prose;
link relevant code and explain the non-obvious decisions.

### Required cross-reference updates

- [SYSTEM_MAP](SYSTEM_MAP.md): current data/control flow and boundaries.
- [SEMANTIC_COVERAGE](SEMANTIC_COVERAGE.md): actual guided/interface
  coverage for changed and new source modules. Do not confuse guided
  prose with tested or deployed functionality.
- [DEBUGGING](DEBUGGING.md): concrete symptoms, safe diagnostic
  steps, error/recovery paths; preserve failed evidence.
- [LEARNING](LEARNING.md): independent exercise or update an existing
  relevant lesson, with source/tests and expected observation.
- [REPOSITORY_ATLAS](REPOSITORY_ATLAS.md): a resolving relative link
  for every new tracked file, including tests and docs.
- [generated/SYMBOLS](generated/SYMBOLS.md): regenerate with
  `python scripts/docs/catalog.py --write` after source changes;
  never manually edit the generated catalog.
- [EVIDENCE_MAP](EVIDENCE_MAP.json): unique reviewed claim IDs, actual
  guide paths, exact top-level pytest function selectors and explicit
  limitations for relevant new claims.
- [CAPABILITY_LEDGER](CAPABILITY_LEDGER.json) and
  [system capability route](../../src/mirrormind/api/routes/system.py):
  truthful status parity for externally visible capabilities.
- [Engineering hub](README.md): add useful navigation to new guides.
  Update [roadmap](../ROADMAP.md), backlog and relevant status/blocker
  entries for actual progress, not speculative claims.
- [DECISIONS](../DECISIONS.md): record architectural decisions only
  after genuine approval; mark proposals honestly.

Use existing [atomic publisher guide](ATOMIC_GOVERNED_PUBLISHER.md),
[remote head client guide](REMOTE_FENCE_HEAD_CLIENT.md) and
[staged rolling baselines guide](M1_STAGED_ROLLING_BASELINES.md) as
examples of actual source contracts, worked methods, tests, threat
boundaries and limitations. Preserve their style, not necessarily
their length. Keep one source of truth for each mutable claim.

For real data, complete the [dataset card](DATASET_CARD_TEMPLATE.md).
For forecasting, complete the [model card](FORECAST_MODEL_CARD_TEMPLATE.md)
with temporal evaluation and uncertainty. For decision results,
complete a [decision trace](DECISION_TRACE_TEMPLATE.md). These are
substantive reviews, not a checkbox or synthetic permission token.

### Documentation review checks

A reviewer must be able to navigate from a product claim to the
actual function, find its callers, trace the state or value through
the system, locate the matching test, reproduce an example, and
identify which parts remain hypothetical. If that is impossible,
documentation is incomplete even if Markdown links and AST guards
pass. Replace stale summary claims rather than endlessly appending
contradictory notes. Never erase relevant historic evidence or
rewrite a planned feature as if it already executes.

## 5. Reporting format for each delivery

- Task ID and scoped goal; baseline and final SHA; branch/PR and merge
  state.
- Actual implementation, impacted modules/functions and how the
  architectural flow changed; existing interfaces preserved or
  explicit reviewed migration.
- Test commands, exact outcomes, environment, local receipt and
  separately observed official CI status.
- Documentation walkthrough/learning/evidence updates and links.
- Security, scientific and operational limitations, outstanding
  dependencies, owner decisions and next safe task.
- Reproduction instructions another engineer can run independently.

Never count files, tests, documents or PRs as a percentage of product
completion. Continue towards the next functional gate, especially
the M1 runnable decision workflow, and preserve truthful status.

## 6. Resume prompt

When a new agent starts or loses context, give it the following
short instruction instead of repeating the entire product specification:

> Continue MirrorMind in the authorized local checkout at
> D:\MirrorMind. Read AGENTS.md and docs/engineering/CODEX_HANDOFF.md,
> then the master plan, project status, backlog, definition of done
> and blockers linked there. Reconcile the current Git state and
> concurrent work; select the highest-priority unblocked bounded task
> that advances the functional MVP, follow the source walkthrough
> and evidence/documentation requirements, run the actual gates and
> open a reviewable PR. Preserve all existing protections, report
> limitations and continue independent tasks when an external decision
> is required. Do not invent acceptance or deployment approvals.

If the owner provides newer or narrower instructions, follow those
within the repository's safeguards.
