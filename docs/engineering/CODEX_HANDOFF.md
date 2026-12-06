# Agent handoff - continuous engineering and documentation standard

## Current handoff — 2026-12-06

Main is 978cd0fe7d60e7db435d9f1de257f04d841df97a, normal PR #136 merge, tree 3a9f6d9f4a177d38f4aa2c8ce560d899d821de56. The merged head matches the reviewed candidate. Its local gate passed 2,819 tests, zero skips and 10/10 checks (receipt SHA-256 baf3174f306b38bd0935963ab7c9c008ff4a90508d7a0f13d6ebdcba3aa97129). Official pre-merge workflows and all three post-merge workflows succeeded; the actual Ubuntu smoke was PASS_READ_ONLY_PREFLIGHT. It did not validate enforcement or qualify B-06 operations. The technical opinion was AI-assisted only; no human review was fabricated.

Continue the separately authorized PR #135 reconciliation on codex/pr135-reconcile-136-20261206 in D:\MirrorMind\results\worktrees\g02-crash-recovery-20261202. Published PR #135 remains at decf37bfcd74306f2d5d819c422b5476b7c14119 and draft. Preserve all B-06 additions from main and the three PR #135 exclusive paths: G-02 change record, M4-03 note, and atomic publisher regression. The reconciled candidate exact-head receipt is authoritative; do not transfer results from the old PR SHA. Do not push, update the PR, or merge it without applicable authorization.

Preserve the old Windows candidate, all SHA-bound receipts, the operational blockers and zero-spend constraints. G-04, B-06 operational acceptance, and final M4-03 acceptance remain separate.

## Historical PR #136 REV-136-002 follow-up handoff — pre-review

Continue from baseline `1e9ac600c7326f6f91018e479beb5b5f3b8cc735` on `agent/b06-alt02-platform-contracts`; preserve frozen Windows candidate `f017d48ad37ee8b8b6473998d8dc4078dd44f648` and PR #135. The [audit walkthrough](changes/PR136_AUDIT_CORRECTIONS.md) now records the supervised Linux smoke contract. Read-only observation runs in a fixed helper over the existing bounded process transport. Parent acceptance and supervisor wait share one monotonic deadline; cleanup wait/pipe drain are separate. No hard syscall or hard real-time guarantee is made. Unverified cleanup must remain BLOCKED, recovery-required and non-reusable. A prior receipt or hosted run cannot validate this candidate; only evidence bound to its own exact SHA applies. Do not publish or merge before final review.

## Historical B-06 PR #136 Linux checkpoint — exact code head `554d5cf`

Owner authorized ordinary publication, PR creation and standard free GitHub
Actions. Branch `agent/b06-alt02-platform-contracts` contains code-changing candidate
`554d5cfbeabf1d0cfceca54bda049afc534c9723`, tree
`b7a75df4833c1713250c2c65af7bca1421c468d9`, based on current fetched main
`39a48d9b31bc14b8616f4e152cdf781ba1bc9443`. Frozen Windows candidate
`f017d48ad37ee8b8b6473998d8dc4078dd44f648` remains an ancestor. PR #136 is open
as draft and mergeable against main; review submissions are empty. PR #135 is
preserved separately with known documentation overlap/conflicts.

The exact-head local Quality Gate passed 2,789 tests, zero skips and 10/10
checks. Receipt
`results/local-quality-gate-554d5cfbeabf1d0cfceca54bda049afc534c9723-b06-alt06-cgroup-cpustat.json`
has SHA-256
`0DE836997458C0D6BBA4EA41C7102E2967024A74D304EDD42BD2749C3C944B99`.
GitHub run #47581298318 passed its read-only smoke on Ubuntu 26.04.1 / Python
3.11.18 with `PASS_READ_ONLY_PREFLIGHT`. The Python 3.11/3.12/3.13 suites each
passed 2,759 tests; 30 platform-specific Windows Job Object tests were skipped
and one warning was reported per job. All applicable workflows/checks passed;
conditional deploy and release-rehearsal jobs skipped.

The previous safe failure code was `cgroup_cpu_stats_invalid`. The exact raw
runner value remains unknown; a local regression reproduced rejection of a
bounded dotted `cpu.stat` name, and the corrected smoke now passes. Keep this
claim limited to the observed runner and the reproduced parser behavior.

The exact PR head is a documentation-only descendant of 554; its local and
official receipts are recorded in the live PR description. Keep PR #136 draft
pending technical review. Do not merge unless normal protection requirements,
required checks, no-conflict status and review conditions are satisfied. PR #135 remains intact. B-06 operational acceptance,
G-04 and M4-03 are separate. No paid spend, host changes, persistent runner,
operational cycle, release or protection change is authorized.

## Historical initial PR #136 hosted Linux smoke checkpoint — 2026-12-05

Owner authorized ordinary publication, draft PR, and official workflows on
standard free GitHub-hosted runners for branch `agent/b06-alt02-platform-contracts`.
PR #136 is open at exact head `f4211ab6170c1a7206fce3eca6d5e9e1e65666ff`,
tree `949f87bdd0c6cae85808017a3a4192165edbb88f`, based on main
`39a48d9b31bc14b8616f4e152cdf781ba1bc9443`. The frozen Windows candidate
`f017d48ad37ee8b8b6473998d8dc4078dd44f648` remains an ancestor.

The full local schema-2 gate for `f4211ab` passed 2,785 tests, zero skips and
10/10 checks with two existing warnings. Receipt
`results/local-quality-gate-f4211ab6170c1a7206fce3eca6d5e9e1e65666ff-b06-alt06-linux-smoke.json`
has SHA-256
`46465F81936EC507E1F7145A17AE67C79B23F29984409A1C863EE1985B70B855`.
Do not attribute this receipt to a later candidate.

Official Python API CI run [47571947395](https://github.com/GustavoMFDS/MirrorMind/actions/runs/47571947395),
test job `145836559582`, ran on GitHub-hosted Ubuntu 26.04.1 with Python
3.11.18. Setup, locked installs and `pip check` passed. The read-only smoke
returned `BLOCKED`/exit 2 after reporting identity and procfs success; code
order locates the failure in cgroup observation. The emitted
`read_only_observer_unavailable` did not include errno/stage, so exact OS-level
cause is unknown. This was a failed workload step, not evidence of billing
exhaustion. Compatibility jobs on Python 3.12 and 3.13 and the other observed
workflows succeeded; downstream Ruff/coverage steps in the failed test job
were skipped.

At this checkpoint, local changes added fixed, allow-listed failure-stage/error
codes and two synthetic regressions. Run the unchanged full gate on the
committed diagnostic descendant, preserve a SHA-bound receipt, then push
normally and inspect the next hosted Linux output. Keep the smoke fail-closed;
do not convert missing controllers or unavailable observers to success. Do
not merge until required checks and technical review are satisfactory and the
overlapping PR #135 documents are reconciled. B-06 operational acceptance is
separate and remains blocked. No paid spend, host changes, persistent runner,
qualification cycle, merge or release occurred.

## Historical B-06 ALT-06/07 smoke preparation before PR #136 — 2026-12-05

The continuation began from clean branch `agent/b06-alt02-platform-contracts`,
HEAD `11cfdf86341535bf6a3b3f9ddfdcf32d0fd81dd1`, tree
`45e768eb03e977b127de4137048151fc334df026`, based on frozen Windows candidate
`f017d48ad37ee8b8b6473998d8dc4078dd44f648`. The exact starting-head gate
passed 2,776 tests, zero skips, all 10 checks; receipt
`results/local-quality-gate-11cfdf86341535bf6a3b3f9ddfdcf32d0fd81dd1-b06-alt06-prep.json`
has SHA-256 `E05CF24825F1D72EFF209569F4F51E7809904BDC0BCD301E31E4C881F3D3CCFF`.
The older `a10a4d15` receipt remains separate. This is local validation, not
official CI or Linux behavior.

The current continuation prepares a sanitized, unprivileged, read-only smoke
for the existing Ubuntu API CI job and adds controller availability to the
cgroup observation. Its focused ALT-03/ALT-06 suite passed 59 tests, zero
skips; Ruff, Linux-targeted Mypy, win32-targeted Mypy, and all four document
guards passed after the latest doc/test edits.
`test_linux_smoke_blocks_other_platforms_before_host_probes` proves the Windows
path exits `BLOCKED` before identity/procfs reads;
`test_linux_smoke_root_guard_records_identity_probe_only` proves root stops
after the caller UID check and before adapters. Neither validates Linux
behavior. GitHub `main` at `39a48d9` was an ancestor of the starting
candidate, 56 commits ahead with no merge-tree conflict. The existing public
repository `ci.yml` workflow was active and already used an Ubuntu job; the
candidate added the smoke there without another workflow. At this historical
checkpoint no Linux host or remote workflow had run. The owner later
authorized PR #136 and its hosted smoke; see the current handoff section above.
Read every gate receipt only by exact SHA. Keep B-06 operationally blocked and
preserve the Windows candidate and every external blocker.

## Historical initial B-06 ALT-02 to ALT-05 checkpoint — 2026-12-05

Mission is scoped to `D:\MirrorMind\results\worktrees\b06-alt02-platform-contracts`, branch `agent/b06-alt02-platform-contracts`, base `f017d48ad37ee8b8b6473998d8dc4078dd44f648`. Do not resume the already accepted PR #134 / M3 task. The frozen Windows candidate at `D:\MirrorMind\results\worktrees\b06-cleanup-recovery-20261204` remains untouched; never transfer its 2,619-test / 10-check evidence to this branch.

ALT-02 contains typed offline records, `OfflineSession`, and a bounded schema-2 `Journal`/`DurableSession`. `JournalAnchor` binds directory identity, header digest, record count and chain tail. Detection of rollback across restart requires the caller to retain and supply the anchor outside the journal. Failed or unconfirmed writes keep the last acknowledged state separate, poison the writer and deny resume. ALT-03 has fixture-only Linux identity, event, cgroup and ACL analysis; live resource enforcement, process supervision and custody remain fail-closed. ALT-04 is a semantic matrix, not parity approval. ALT-05 uses synthetic tests, thread/process contention and a real local child-process exit; it does not test a Linux kernel or power loss. See [ALT-02 walkthrough](changes/B06_ALT02_PLATFORM_CONTRACTS.md), [matrix](B06_PLATFORM_EQUIVALENCE.md), [system map](SYSTEM_MAP.md), [debugging](DEBUGGING.md), [learning exercises](LEARNING.md) and [evidence map](EVIDENCE_MAP.json).

The restricted composite test attempt returned 140 passed and one failure in the existing qualification backup test when Windows `os.link` returned `PermissionError(13), winerror 5` in the AppContainer temp root. A separate hard-link probe reproduced the denial in both default and permitted temp directories. No test, timeout or backup protection was changed. The separate focused ALT-02/ALT-03 suite passed 125 tests, and scoped Ruff plus catalog, atlas coverage, evidence and capability guards passed. Preserve the negative environment result separately from any exact-head gate receipt in `results/`. Use only the repository's unchanged gate; do not alter host configuration or tests.

No source download, real data, Docker/WSL/Hyper-V configuration, OS ACL/service change, spend, host workload, push, PR update, merge or operational acceptance is in scope. Preserve B-01 through B-09, Census option B, the UCI #352 no-reread boundary, G-04 and every external blocker. After the exact candidate is committed and gated, store its SHA, tree, test outcomes, receipt path/hash and remaining limitations in an ignored `results/b06-alt02-alt05-checkpoint-<head>.json`; do not modify tracked files after that exact-head gate.

## Current integrated M3 baseline and preliminary M4-03 reconciliation - 2026-12-02

Main `996c44b223cc4b2b5143cfbca7839388f5c2ca38` is the normal merge of PR #134 exact head `26872c8ce16239c12fa11e59faa887b1d08a8977`; tree `1cf03de5fcbf821665bfe278cefec1ccb2864985` matches the validated PR tree. All 9 post-merge checks and 4 workflows passed. Hosted Python 3.11/3.12/3.13 each passed 2011 tests, with 3 optional WorldKernel skips and one existing warning. Global coverage 86.4880059970015% and per-file summaries exactly match the PR. Post-merge receipt SHA-256 `f646bf79f137447e5ec2ca63029862b94f2f088700343e3860da8bafc5823bbc`. The scoped owner review exception is not independent review. M3 local synthetic engineering is integrated; M3-05 operational acceptance and B-06 remain open. Prior checkpoints are historical, not current remote state.

PR #132 remains a separate preliminary [M4-03 compatibility candidate](changes/M4_03_COMPATIBILITY_ACCEPTANCE.md). This local reconciliation preserves both histories, retains M3 runtime and all limits, and adds no new public route, capability, mapping, release or deployment. Fresh exact-head local, package/reproduction and official evidence are required; old receipts stay bound to old SHAs. G-04 and all existing blockers remain unchanged.

## Historical PR #134 CI correction checkpoint - 2026-12-02

Integrated main remains 334dbcbe25a3a48057230f3b29cff0b2228a0bd3 after PR #133. Continue on agent/m3-02-jobs-design-20261201. PR #134's published head remains 90d68352f7e8904134c6520d91407c4f05f9ff73; this worktree contains an unpublished local descendant. Do not push, edit the PR, retry hosted workflows, merge, or touch PR #132. Preserve M4-02/G-03 evidence and every external blocker.

Repository Quality run 46799110467, job 143180673916, failed at python -m mypy --warn-unused-ignores src/mirrormind with eight Linux-stub attr-defined errors in job_supervisor.py. The Python API run 46799110599 passed on the prior published head, including its Python 3.11 Ubuntu test job; it is not validation of this correction. Two narrow runtime-guarded protocols now describe the Windows-only ctypes and msvcrt APIs. On this Windows host, the adapter regression and composed jobs/authorization/API suite passed; whole-package mypy passed Python 3.11 linux and win32 targets. These static checks do not execute Linux subprocess behavior. The final SHA-bound local-gate receipt records exact local validation; no hosted result is claimed for the descendant.

No execution algorithm, quota, worker protocol, database schema, measurement method or external capability changed. Preserve the prior M3-05 measurement receipt at its original SHA; no benchmark is reattributed. Preserve PR #132, all M3 operational gates, the previous pytest-timeout evidence, M4-02 evidence and every blocker.

For implementation details, read the [M3-02 storage walkthrough](changes/M3_02_DURABLE_SYNTHETIC_JOBS.md), [M3-03 budget ledger](changes/M3_03_SERVER_ENFORCED_BUDGETS.md), [M3-04 operations walkthrough](changes/M3_04_REDACTED_OPERATIONS_AND_RECOVERY.md), [M3-05 measurement protocol](changes/M3_05_LOCAL_SYNTHETIC_JOB_MEASUREMENT.md), and the local [change request](changes/M3_03_LOCAL_SYNTHETIC_BUDGET_AND_STORAGE_INVARIANTS.md).

## Historical integration checkpoint - main #130 / G-03 and M4-02 - 2026-12-01

`main` is `2b2e73f4e5e718c9e8e466e6a3859960da2a5955`, the normal merge of PR #130. Its parents are prior main #129 `86c1d88e17dc0f269f89ee8d2c74e7db5359b643` and exact PR head `36bce883cb4ae33cea41cb7aa71884195b5eecfa`; tree `e4f4248c8d1eeab5adb89d1216195c4a14bf9528` matches the validated candidate. The owner authorized a scoped exact-head implementation-review exception; this does not represent an independent review.

PR #130 local gate: 1,891 passed, zero skips, ten checks. Official pre-merge CI: 1,888 passed, three optional skips, 12 successful checks and two expected conditional skips. Four post-merge workflows and nine checks then completed successfully. See [the M4-02 guide](M4_SYNTHETIC_MAINTENANCE.md) for exact evidence and [local gate history](LOCAL_QUALITY_GATE.md) for the separate G-03 timeout diagnosis.

G-03 is integrated as a test-only loopback HTTPS regression; its runtime API and capability ledger remain unchanged. The local Windows Proactor/loopback stall was reproduced before OIDC authentication code; the prior timeout and process diagnosis remain documented, with the full-gate attribution explicitly limited to a supported hypothesis.

M4-02 remains strictly an offline synthetic experiment. Keep its immutable protocol/cards and original report evidence; the post-result correction is not model tuning. No empirical model claim, real-data permission, external execution, equipment control, production readiness or business-action authority follows. M4-03 compatibility, G-04 operational trust and operational release remain separate gates.

Preserve B-01/B-02/B-04/B-05/B-08, Census option B, UCI #352 no-reread/no-reacquisition, zero paid spend, all checks and branch protections. G-02 demonstrates controlled SQLite rollback/reopen only. Do not change runtime code in this documentation reconciliation.

## Historical integration checkpoint - main #128 baseline refresh / G-03 candidate - 2026-12-01

`main` is `29c497158137438938f0f5ba4a0c3ea82c210f89`, the normal merge of PR #128, with first parent PR #127 main `eede530ce3bdf798bbd67047b8c436ed461d8dca` and second parent documentation head `831e9d452bbd47cdda5dfaa2404ce14815f44d45`; tree `7d20a63f81d02f89497a3de8ce1d3ce06025436b`. PR #128 refreshed post-M4-01 documentation and made no runtime change.

G-03 code commit `2a88d09fc16d07924576345b84d74026075e6789` adds the [test-only loopback HTTPS round trip](changes/G03_LOOPBACK_HTTPS_INTEGRATION.md) for the existing client and in-process responder; merge `89b51d8cf75b6775bde1b846cfa4fa9bc134f07f` preserves both the code commit and #128 ancestry. The code commit's exact local gate passed 1,812 tests, zero skips and all ten checks (receipt SHA-256 `7519F68DB79A8E22CE345E1E3CA53ED3154702057B225A7CF63945CB8B1C0E41`). This receipt applies only to that pre-sync source commit. Every later publication head must pass a fresh exact-head gate, with the current receipt recorded in its PR description. No official Actions check is claimed.

M4-01 is now integrated as a documentation-only proposal for synthetic maintenance. Review and inline-thread queries returned no independent review entries. Do not treat integration as independent scientific/technical review. M4-02 source work remains gated on independent review and its acceptance criteria. No maintenance adapter, tests, model card, dataset card, runtime capability, real-source permission or actuation exists.

PR #122 is integrated at `8d6ef6c3e5b038a40e117f977e7bfcedd4fb670a`; OIDC remains experimental on two sensitive POST routes only. Resource ACL, retrieval/tool and job authorization, revocation, real issuer and deployment acceptance remain open. M1's fictional-data vertical path remains experimental; it does not establish empirical forecast quality, production readiness or action authority.

Preserve B-01/B-02/B-04/B-05/B-08, Census option B, UCI #352 no-reread/no-reacquisition, zero paid spend, all checks and branch protections. G-02 demonstrates controlled SQLite rollback/reopen only. G-03 adds no deployed service or trust acceptance; G-04 remains blocked by B-03.

Graphify mapped the selected `docs/engineering/changes` corpus (102 documents, 66,218 words) using the preinstalled module under Python 3.12 because the launcher targets unavailable Python 3.11. No package installation or network retrieval occurred. The local ignored navigation graph contains 446 nodes, 520 unique edges and 25 communities at `results/graphify-docs-changes-20261130/graphify-out/`. Token-reduction figures are heuristic; agent/API token telemetry was unavailable. Treat this graph as an index, never as proof of runtime behavior.

## Historical integration checkpoint - main #125 / OIDC reconciliation - 2026-11-30

## Historical integration checkpoint - main #125 / OIDC reconciliation - 2026-11-30

`main` is `00c201645f6529734556f97c51e902f2844e0383`, the normal merge of PR #125, with tree `70b97340346e84439725111f4cbbaf39521b2b20`. All nine post-merge checks succeeded; [Python CI](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46521708086) passed 1,793 tests, three optional WorldKernel skips and 88.89% coverage. The [PR #125 evidence](https://github.com/GustavoMFDS/MirrorMind/pull/125#issuecomment-7292650036) records the local 1,796-test ten-check gate and 12 successful hosted checks. The owner exception was limited to #125, as the prior exception was limited to #126. The G-02 regression covers denied SQLite COMMIT rollback and reopen, not process-crash or hardware durability, remote identity or operational trust.

PR #122 remains an open draft at code-bearing head `e228d14cf33d03026f0e78e449285420b4b724bb`. Its normal sync merge `0aa81d2` preserves prior head `a273151` and main #125 as parents. OIDC-F01 adds post-signature validation for optional `nbf`, with generated-key regressions and no route-scope change. The exact-head record reports 74 focused tests and 1,810 full-gate passes, zero skips, ten checks, integrity preserved (receipt SHA-256 `e38c0c967dd1c75e13012ad7b8cdc923e39d3123313c43c4113b0ee11d96a3a8`; [PR evidence](https://github.com/GustavoMFDS/MirrorMind/pull/122#issuecomment-7295027628)). Five hosted PR workflows completed successfully; deploy and release-rehearsal were conditionally skipped. Reviews and inline threads are empty. Keep draft; no tenant resource ACL, real issuer, revocation, job identity or deployment acceptance is implied.

PR #127 remains separate, open and review-pending at `b668f8ae1b489abf050c710fb52b3d3763af3ca7`; its exact-head local gate passed 1,796 tests/zero skips/all ten checks and its five PR workflow runs now report success. Keep M4-02 source work gated on independent review and integration of M4-01.

For any descendant of e228d14, require its own exact-head local gate and query hosted checks normally. Keep those evidence types separate and the draft open pending independent review. Do not manually rerun workflows or mark ready before review requirements are satisfied.

## Historical integration checkpoint - main #126 / G-02 reconciliation - 2026-11-30

`main` is `df2f157cc03f1bf6527caa4aed364da334ecde02` after the normal merge of PR #126 (MM-OPT). Its tree `0eceec9cdf927477ac92871b2237fb0bdd68562e` matches the validated PR head. The [PR evidence](https://github.com/GustavoMFDS/MirrorMind/pull/126#issuecomment-7288625888) records 12 successful checks and 51/51 differential matches; the [post-merge Python CI](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46493047167) passed 1,792 tests with three optional WorldKernel skips and 88.88% combined coverage. All nine observed post-merge checks succeeded. The owner exception to independent review applied only to #126; it does not extend to other PRs.

PR #125 (G-02) is reconciled locally with this main at merge commit `20f0d4c61c7d4f56521dd6c80d1e115fed09af3c`, preserving original PR head `aa09ab290b738fed99bcb3a5a258866c9444a9d9`. The focused `tests/unit/test_atomic_governed_publisher.py` suite passed 51 tests on that merge commit. This documentation descendant requires its own ten-check local gate before publication. No new hosted result is claimed for it; independent review and integration remain pending. The denied-COMMIT regression is test-only and does not establish crash or hardware durability or operational trust.

PR #122 remains separate and draft at observed head `19c220cdd95e77d36c69b80db6eeed3090cc1219`; reconciliation with the new main is pending. Preserve the existing resource-authorization and deployment boundaries.

Keep zero paid Actions spend and all protections, the B-01/B-02/B-04/B-05 restrictions, Census option B, and the no-reread/no-reacquisition boundary for UCI #352. No production readiness, empirical forecast, causal or action authority is implied.

Use the ten-check schema-2 [local quality gate](LOCAL_QUALITY_GATE.md). Preserve earlier receipts as historical; current exact-head evidence belongs in the live PR.

## Historical handoff checkpoint - main #126 and review queue - 2026-11-30

Current `main` is `df2f157cc03f1bf6527caa4aed364da334ecde02` (PR #126). PR #122 update is published at `58dc13ce33da05997b5e1c31a0c8f75a2b7322d2`, with merge commit `b2485f1` preserving prior PR head `19c220c` and main #126 as parents. The full schema-2 local gate passed 1,809 tests, zero skips and all ten checks; receipt SHA-256 `2FD12F2987726FED6C83D93FA98B4665D36B0D069681D1C59839350135C44B53`. Hosted diagnostics currently show CodeQL and workflow-analysis success only. GitHub reports the PR `dirty`, despite commit comparison and local `merge-tree` showing #126 as ancestor and no tree conflict. Keep draft; do not bypass or alter protections. No reviews or inline threads are recorded.

## Historical resume sequence (superseded by main #125 checkpoint)

1. The auto-merged tree review and conflict resolution are complete; check the committed merge ancestry before any publication.
2. Update human-written baseline records in this same PR: project status, task backlog, blockers, this handoff and local-gate evidence. Keep receipts tied to exact heads. The temporary schema-2 local gate is ten checks, not the older six-check procedure.
3. Regenerate source symbols with `python scripts/docs/catalog.py --write`; do not hand-edit. Atlas links, evidence and capability guards passed before merge; rerun them in the final exact-head gate.
4. The merge candidate `b2485f1` passed the complete ten-check gate with reviewed WorldKernel `0.0.1` at `9b133ef873f2b6a7206c9c5742d40df4fccdb04a`. Receipt is local/non-CI. After the docs-only follow-up, rerun the full gate on that new exact head.
5. Current exact head `58dc13c` is published. Refresh status/reviews normally without rerunning workflows; resolve the GitHub `dirty` discrepancy through normal GitHub state or owner follow-up. Keep draft and do not bypass required checks or change protections.
6. Keep #125 G-02 separate (remote `8a892bb`; integrated sibling `8c4fcab` passed 1,796/0/10) and #127 M4-01 separate (head `598a9d5`, 1,795/0/10); both await independent review. Do not start M4-02 source work before #127 is accepted.
7. Continue only unlocked tasks: preserve experimental synthetic M1, do not reacquire/re-read UCI #352, wait for owner-approved Census archive option B, and keep WorldKernel changes inside the versioned local gateway boundary.

## Current boundaries

PR #122 (`19c220c`) is based on pre-#126 main and is currently unmergeable; its prior 1,779-test local pass and hosted checks do not transfer to the new base. Review/thread queries were empty. PR #125's five workflows and PR #127's local gate apply only to their cited heads. No review/merge/approval is implied.

B-01/B-02 require rights, privacy, availability-time and temporal-evaluation evidence before real-source claims. Census remains option B; do not acquire it or reread UCI #352. B-04 limits WorldKernel to a trusted pinned local handler and requires contract-versioned reject-on-loss behavior; never edit its separate repository. B-05 forbids live-provider credentials and paid spend. B-08 preserves zero paid Actions spending and all protections; successful runs on #122/#125 do not establish current allowance or explain older cancellation causes. Do not infer billing. Use the full temporary local gate and report it as local validation only. Do not register a shared persistent runner; an isolated ephemeral runner needs a separate design and authorization.

M1's synthetic retail CLI/API remains experimental and non-authorizing. Prioritize its real acceptance gaps and evidence boundaries after resolving the existing review queue; do not create disconnected features or promote models. Report all tests/results exactly and retain the technical/educational walkthrough standard below.

## Historical integration checkpoint - post-PR #124 - 2026-11-30

`main` is `201e0c89c24d0712afb7e0faaeea67218442a683`, the normal merge of PR #124. Its parents preserve pre-merge main `7b159bbbfcf605e02194e603f6f7f97608bfc87e` and exact candidate `d0af790aeb1109a035330539411cf2312b7df86b`. The candidate contains code-bearing P6 revision `707bcd6cb437f2ea1ae251e25a3c934399f2dcfb`.

P6-INT-01 through INT-05 add isolated synthetic temporal-context, function and pooled estimators for Issue #118. They have no production caller, API, default, persisted output or authorization change. The final PR candidate passed 1,765 tests, zero skips and all six local checks; receipt SHA-256: `028FEBFACA9350DF1B55701DB3A793F489533FCCF1A755248CAAC3789C0A4967`. The PR reports 12 successful official checks and two conditional skips on that exact head. The owner authorized a PR-specific exception to independent review; no independent review is claimed. These are candidate-scoped results, not a post-merge gate or empirical evidence. See [context](CENSUS_TEMPORAL_CONTEXT.md), [functions](CENSUS_TEMPORAL_FUNCTIONS.md), [pooling](CENSUS_TEMPORAL_POOL.md) and their evidence entries.

P5-F remains synthetic research with no universal winner; tested lag-2 structure was unsupported. P3-C remains a negative synthetic comparison with support and identifiability caveats. Preserve these findings; do not promote models. M1's synthetic vertical workflow is runnable and experimental: it composes evidence, forecasts, policy comparison, optional WorldKernel parity and DecisionTrace, and abstains on late publication. It authorizes no actions or writes.

PR #66 consolidated reviewed PRs #60 (M2-01), #61 (G-01) and #64 (ENG-02) into `main` at `4efba1e830f2836b6d4f9c9b4f5ed776126e55cc`, preserving the exact feature heads. The independent post-merge local gate confirmed an identical tree to reviewed candidate `ed9dc38c3ffc900b1340f762c11c1ae4ecb56e9e` and passed 856 tests, zero skips, six checks and `ruff check examples` ([PR #66 verification](https://github.com/GustavoMFDS/MirrorMind/pull/66#issuecomment-7225707213)). This is not official CI evidence. Keep retrieval experimental/caller-scoped, the responder read-only/in-process, and ENG-02 limited to lint maintenance.

PR #122 remains a separate open draft for the owner-selected OIDC boundary. At the start of this documentation continuation, its published head was `87434e1363a447ec9554d7119687741e9fc500a8`, based on integrated main `201e0c89c24d0712afb7e0faaeea67218442a683`; sync commit `d5f75d2` preserves the former PR head and main as parents. That published code head passed 1,779 tests, zero skips and six local checks; same-head coverage was 89.23%, whole-package mypy passed 106 files and strict retrieval mypy passed five. GitHub reported 11 successful checks, two conditional skips and one cancelled repository-quality check; the quality log ended during coverage at its declared 10-minute timeout after 1,776 passed and three optional WorldKernel skips, with no billing evidence. Its review/thread queries were empty.

The docs-only local continuation through `32af56eede7a60276fc868480f6af03e3904a85b` passed the exact six-check gate: 1,779 tests, zero skips, Ruff, catalog, atlas, evidence and capabilities. Receipt SHA-256 is `3B0727BD6D70201368015B8583D6A9B69691EE7DB15D914C9474E6ADE33E6476`. An earlier attempt on that same SHA failed only because a generated Graphify index under `docs/engineering/changes/graphify-out/` entered the live atlas inventory; the index was moved intact under ignored `results/`, then the unchanged gate passed. The full attempt record is in [LOCAL_QUALITY_GATE](LOCAL_QUALITY_GATE.md). This is local evidence, not CI. Keep the PR draft pending independent review. The live PR body is authoritative for any later published head and exact-head checks. No retrieval/tool authorization, tenant resource ACL, durable job identity, real issuer/deployment acceptance or production readiness is implied.

B-01/B-02 gate approved sources and empirical temporal evaluation. Census remains option B; do not acquire data or reread UCI #352. B-04 limits WorldKernel to the trusted pinned local handler; B-05 blocks live providers. B-08 keeps paid spend at zero and the temporary local gate; preserve protections and distinguish local results from CI.

The OIDC sync candidate is published and its exact-head local receipt is in the PR. The remaining PR gate is independent review; any future commit needs a new exact-head gate, and any publication must preserve the zero-spend B-08 boundary. Do not manually rerun the cancelled workflow or change its timeout without a separately approved cost and runner plan. Avoid duplicate research and disconnected infrastructure while the queue settles.

## Historical checkpoint after PR #121 — 2026-11-29

`main` is `e1d8d2ace9a13a1fbd3a21472fae4f7d9484fd85`, the normal merge of PR #121. It has first parent `ed21a16a06704f894caa7b241dc698ec0eb32591` (PR #120) and second parent `281e4937281cd0c37d0006fa75e0f65d3a9e90ea` (the reconciled P3-C candidate). PR #119, #120 and #121 are incorporated; PR #99 is also in main at merge `f94296f`. The earlier #52–#117 integration queue is already represented in this baseline. Do not replay or duplicate those merges.

PR #121's exact head passed the documented local gate: 1,656 tests, zero skips and all six checks, with reviewed WorldKernel `0.0.1` at `9b133ef873f2b6a7206c9c5742d40df4fccdb04a`. The receipt is `results/local-quality-gate-281e4937281cd0c37d0006fa75e0f65d3a9e90ea-p3c-final.json` (SHA-256 `A299FEF5CD87A8EF11E9F87EF9B82AEF4830E96023E16DE7BC1F59AB962038D`). The PR record reports 12 official checks successful and two expected conditional skips. The four post-merge workflow runs `46308050793`, `46308050820`, `46308050807` and `46308050815` have also completed successfully. These hosted results are separate from the local receipt.

The owner authorized the #121 integration under a scoped exception after author-side technical review. The formal independent-review list was empty; do not describe that exception as an independent approval.

P3-C is integrated six-axis synthetic research only. Its comparative result is negative against the adaptive comparator; it is not a promoted estimator or empirical validation. The review also records that the frozen prior cannot represent a two-axis call and that opposite signed polarity is not separately identifiable under symmetric `Beta(1,1)` evidence. See the [P3-C protocol](changes/M1C_04_ISSUE_118_P3C.md) and [model card](model_cards/ISSUE_118_P3C_SYNTHETIC.md). No P3-F/P4 replay was repeated for #121.

Keep Census option B (wait for an artifact archived under a named release), do not acquire data or reread UCI #352, preserve the approved UCI caps/retention, and keep paid Actions spend at zero. Preserve main protections. B-01/B-02 block real-source and empirical acceptance; B-04 limits broader WorldKernel service isolation; B-05 gates live-provider work; B-08 does not justify attributing old failures to billing. No production readiness, forecast promotion, causal claim or business-action authorization follows from these integrations.

The prior PR queue is consolidated. Keep M1 synthetic behavior experimental; M2-04 remains gated by B-05 and M2-06 by its M1F-03/M2-04 dependencies. The owner selected OIDC validation inside MirrorMind and authenticated-only behavior for the sensitive POST routes. Draft PR #122 implements the experimental API boundary. Its published head `17be3b5c0c0049f68f6b2eb45b6b4a6a0a3f646d` passed the documented local gate (1,670 tests, zero skips, six checks); the PR record reports 12 successful official checks and two conditional skips. Current review and inline-thread queries found no submissions, so keep the PR in draft and do not treat validation as approval. Any later commit needs a new exact-head gate. Read the [OIDC walkthrough](OIDC_API_AUTHENTICATION.md) and [change request](changes/M3_01_IDENTITY_TENANT_AUTHORIZATION.md); keep M3-01 open for future retrieval/tool authorization, tenant resource ACLs and real issuer/deployment acceptance. Continue independent work without provider credentials or paid services. Do not start a new Issue #118 experiment without its own frozen question/protocol or duplicate integrated P3-C/P4 work.

Historical checkpoint text is preserved in parent commits `ed21a16a06704f894caa7b241dc698ec0eb32591`, `d31405a3f3915b211edd9118eeab58a186af2c67` and the PR #121 candidate.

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

## Historical next actions - superseded on 2026-11-30

The following actions are retained as dated history; use the current checkpoint above.

1. Keep #99 open for independent review; keep #110–#113 open and draft
   pending review and topological integration.
2. Continue only independent backlog work that respects B-01/B-02; acquire no
   real data and add no unrelated feature.
3. Gate each later code or docs commit on its exact clean SHA; reproduce
   applicable CLI output and update the live PR with scoped evidence.
4. Keep local results, official CI, data rights, model quality and action
   authority distinct.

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

## Reproduce the M1 synthetic workflow

These commands were first recorded against the #124 code-bearing workflow. To reproduce from any checkout, run them from that checkout root, use the reviewed Python 3.13.5 environment, and set `PYTHONPATH` to that checkout’s `src` directory. `D:\MirrorMind\.venv` below names the environment only; it does not identify the source branch currently checked out at `D:\MirrorMind`.

```powershell
$env:PYTHONPATH = (Resolve-Path src).Path
& D:\MirrorMind\.venv\Scripts\python.exe -m examples.m1_retail_decision_workflow --as-of 2011-01-26 --replications 12 --seed 317
& D:\MirrorMind\.venv\Scripts\python.exe -m examples.m1_retail_decision_workflow --as-of 2011-01-26 --replications 12 --seed 317 --engine worldkernel
& D:\MirrorMind\.venv\Scripts\python.exe -m examples.m1_retail_decision_workflow --as-of 2011-01-27 --replications 12 --seed 317
```

The default path selects the policy test double; explicit WorldKernel mode selects the pinned local handler and matches its reference simulator exactly; the late-publication case abstains before forecast/simulation. These fictional in-memory smoke results are not empirical evidence or an additional gate.

## Historical M3-01 local resource checkpoint - 2026-12-01

Owner-approved [resource authorization](changes/M3_01_RESOURCE_AUTHORIZATION_AND_JOB_HANDOFF.md) exists on a separate local branch based on `68e7ce5`. Targeted 99 tests passed; full gate and publication/integration remain separate. PR #132 candidate untouched. At that checkpoint, M3-02 durable jobs still required design.

## Historical M3-02 A1 checkpoint

[M3-02 A1](changes/M3_02_DURABLE_SYNTHETIC_JOBS.md) is owner-approved local admission only; 105 targeted tests passed. M3-01 postmerge 9/9 passed. Next A2/B implement fenced transitions and fresh dispatch authority before enabling execution.

## Historical M3-02 A2 checkpoint

[Local fenced reservation](changes/M3_02_DURABLE_SYNTHETIC_JOBS.md) passed 118 targeted regressions. Schema 2 refuses unreleased schema 1. No worker launch or successful result transition; B must enforce actual process concurrency/reaping and final authority check before enabling execution.

## Historical M3-02 B1 checkpoint

[Local fenced result persistence](changes/M3_02_DURABLE_SYNTHETIC_JOBS.md) passes 131 targeted regressions. Schema 3 rejects prior unreleased schemas; completion and owner read validate canonical versioned result. No actual worker launch; next B2 must implement the supervisor and process lifecycle with bounded output and real cancellation/reaping.

## B-06 local preparation (unpublished)

Owner approved B-06 local preparation only. See [proposal and evidence](changes/B06_OPERATIONAL_ACCEPTANCE_PROPOSAL.md). Preparation module has no campaign executor; target selection, isolation instrumentation and protocol approval remain pending. Do not publish, run cohorts or change blockers. PR #135 remains separate.

## B-06 offline image preparation

B-06 owner authorized image specification only. [Offline image protocol](changes/B06_OFFLINE_IMAGE_PREPARATION.md) is not build authorization. Preserve exact input review and all blockers; do not download, build or execute containers.

## B-06 context validation (preparation only)

B-06 static context and wheel-byte validation prepared. No real artifacts admitted, no downloads, builds, container execution or campaigns. See [offline image protocol](changes/B06_OFFLINE_IMAGE_PREPARATION.md) for remaining independent review and explicit approvals.

Exact image and all 38 wheels acquired under separate owner authority, no install/build/run. Literal-parentheses archive compatibility fixed and 38/38 structural checks passed. Preserve the frozen receipts and require provenance, license, startup and ABI review before any build authorization.

## B-06 builder isolation preparation

B-06 owner authorized preparation only. [Reversible isolation planner and protocol](changes/B06_BUILDER_ISOLATION_PREPARATION.md) are inert; no rule executor or watchdog is implemented. Do not apply rules, change host settings, run probes/builds or promote REV-05.

B-06 fictional SQLite journal and watchdog decision model prepared; actual privileged adapter and independent watchdog remain unimplemented. No live rule or probe authorization. See [isolation preparation](changes/B06_BUILDER_ISOLATION_PREPARATION.md).

B-06 fixed fake adapter and recovery coordination prepared; 46 cumulative isolation tests pass. Actual privileged operations and process-independent recovery remain unimplemented and unauthorized.

B-06 sequential cross-process fictional recovery validated (53 cumulative isolation tests, six new process-exit cases). Actual watchdog, privileged adapter, independent review and local operator remain prerequisites. No rule/build/probe authority.

B-06 synthetic isolation preparation exit: 59 cumulative targeted tests. Do not extend simulations indefinitely. Require exact privileged implementation/recovery review and local operator before live work; no host mutation, probes or build approved.

B-06 owner approved operational source preparation only. Locked adapter and partial watchdog source passed 34 static/fictional PowerShell checks and 59 existing isolation regressions. Protected journal/dispatch, actual baseline equivalence, fencing and independently reviewed recovery remain incomplete. No live execution, settings changes, service/task registration, build or probe.

B-06 locked journal representation and recovery plan source: 65 static/fictional PowerShell checks, 59 Python regressions. Protected file source is unexecuted; external checkpoint/key custody, shared controller/watchdog fencing and actual recovery dispatch remain open. No operational activation.

B-06 authenticated checkpoint source and guarded pair persistence prepared, 88 PowerShell checks. Independent checkpoint CAS/custody is not provisioned; live recovery remains blocked. Do not equate same-host DPAPI with independent administration. Decide custody and isolation target before activation.

B-06 owner authorized direct-image protocol implementation only. Planner and static/fictional tests passed (35 new, 94 cumulative); real stage mapping 167 inputs to 166 destinations verified. Executor, independent revised REV-05, artifact admission and execution authorization remain open. No new VM or Docker mutations.

B-06 bounded transfer prepared: 28 new tests, 122 cumulative. Real stage generated identical in-memory TAR twice (166 files); no Docker transport. Actual executor and resource enforcement, independent revised REV-05 and artifact admission remain open.

B-06 locked transport and inspection increment: 37 new tests, 159 cumulative; real acquired OCI config digest verified. Do not expand fictional tests indefinitely. Resolve writable-layer quota, streamed export, daemon reconciliation and revised independent review; no live Docker authorization.

B-06 streamed fixture export implemented (6 new, 165 cumulative). Engine 29.10.1 uses containerd overlayfs; individual hard writable-layer quota NOT_VERIFIED. Resolve preparation-only storage budget versus hard quota before further implementation; independent REV-05/artifact review, daemon reconciliation and exact execution approval still required.

B-06 owner approved option A design direction only. Monitor/ID recovery proposals prepared; 36 new tests, 201 cumulative. Actual measurement and daemon reconciliation, independent REV-05/artifact review, full local gate and explicit execution approval remain open. No live Docker actions.

B-06 unified fictional controller passed 16 new tests, 217 cumulative. Parser and hash validators integrated; live execution and admission remain false. Consolidate candidate, resolve actual measurement/transport/custody and independent review; no further scope expansion.
