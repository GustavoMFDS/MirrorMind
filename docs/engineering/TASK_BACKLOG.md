# Task backlog - prioritized execution register

## Current integration queue — 2026-12-06

PR #136 is integrated normally at 978cd0fe7d60e7db435d9f1de257f04d841df97a; exact candidate tree 3a9f6d9f4a177d38f4aa2c8ce560d899d821de56 is preserved. Its 2,819-test, zero-skip, 10-check local receipt and official pre/post-merge results are SHA-bound and documented in the current project status and local gate record.

PR #135 remains open/draft at its published decf37bfcd74306f2d5d819c422b5476b7c14119 head. A separate local reconciliation branch preserves the original head and integrates current main. Its change remains test/documentation-only. Read the final candidate exact-head receipt; do not infer a result from the old PR receipt. Publication, hosted checks, independent review and merge are separate decisions.

Preserve G-04, B-06 operational acceptance, M4-03 final acceptance and every external data, privacy, spend and release boundary. Do not create disconnected feature work while this review candidate is unresolved.

## Historical PR #136 REV-136-002 follow-up checkpoint — pre-review

The seven prior findings remain implemented on baseline `1e9ac600c7326f6f91018e479beb5b5f3b8cc735`. The active increment reuses the B-06 bounded process executor for one-shot Linux observation, with a shared monotonic acceptance/wait deadline, strict bounded IPC, direct-child identity binding, no retry, and a terminal failure state when cleanup is uncertain. New adversarial tests and documentation are being consolidated; the final acceptance evidence must come from a Quality Gate bound to the consolidated candidate exact SHA. Do not attribute the earlier 2,801-test receipt to this increment. Operational B-06 blockers and PR #135 remain unchanged.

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

## Historical initial B-06 Linux smoke checkpoint — 2026-12-05

PR #136 is open as a draft at `f4211ab6170c1a7206fce3eca6d5e9e1e65666ff`,
tree `949f87bdd0c6cae85808017a3a4192165edbb88f`, based on main
`39a48d9b31bc14b8616f4e152cdf781ba1bc9443`. Its exact-head local gate passed
2,785 tests, zero skips and 10/10 checks (receipt SHA-256
`46465F81936EC507E1F7145A17AE67C79B23F29984409A1C863EE1985B70B855`).

The initial run #47571947395 failed closed without a safe stage. Diagnostic
run #47580290235 later reported `cgroup_cpu_stats_invalid`. A local regression
reproduced rejection of a valid bounded dotted `cpu.stat` key; the parser fix
was followed by `PASS_READ_ONLY_PREFLIGHT` on run #47581298318. The exact raw
runner row remains unknown. Preserve fail-closed behavior and do not infer
operational equivalence from read-only compatibility.

| Task | State | Next action / acceptance boundary |
| --- | --- | --- |
| ALT-06 read-only identity/resource/custody inspection | Implemented preparation code; first hosted execution reached identity/procfs then blocked in cgroup observer | Validate a new diagnostic candidate on GitHub-hosted Linux. A PASS proves only read-only compatibility/observation. |
| ALT-06 failure diagnosis | Bounded parser defect reproduced locally and corrected; hosted follow-up smoke passed | Exact raw `cpu.stat` row remains unavailable. Keep parser bounds and fail-closed behavior; future incompatible keys remain diagnosable without raw values. |
| ALT-06 event source | Blocked; no source selected | Owner/reviewer must select a kernel-backed source and approve scope, loss/gap monitoring, actor identity, privilege and retention. |
| ALT-06 resource enforcement | Blocked; no admitted writable delegated cgroup | Owner/operator must select numeric ceilings and target; independently verify controller availability and effective inherited limits. |
| ALT-06 process supervisor | Not implemented | Design/review atomic contained start, stable process handles, bounded termination, descendant cleanup and restart fencing after target selection. |
| ALT-06 external anchor | Protocol designed; service/custodian not selected | Owner must identify independent storage/custodian, permissions, CAS/signature/retention and uncertain-write reconciliation; no remote service configured. |
| ALT-06 qualification | Operational acceptance remains blocked before any cycle | Requires exact environment inventory, independent review and separate explicit one-cycle admission; 30-cycle run requires a later separate admission. |
| ALT-07 performance | Method prepared; no measurements or SLO | Use only after ALT-06 admission; one-second sample target and max 30 sequential cycles, no invented thresholds. |
| Infrastructure | Free GitHub-hosted Linux runner is available for this public repository; first cgroup smoke failed closed | Use hosted runner only for unprivileged compatibility/preflight and tests. A dedicated Linux machine or isolated VM remains necessary for operational semantics; no install, paid service, runner registration, or host modification. |

PR #135 remains open and shares ten engineering-document paths with PR #136;
a branch-to-branch merge-tree preview found seven content conflicts. PR #136
has no conflict against current main. Keep both branches intact and reconcile
shared documentation before deciding integration order.

This queue does not close B-06/B-08, replace the Windows candidate, alter
ALT-02, or imply operational acceptance. See [ALT-06](changes/B06_ALT06_OPERATIONAL_READINESS.md)
and [ALT-07](changes/B06_ALT07_PERFORMANCE_PROTOCOL.md).

## Historical B-06 ALT-06/07 readiness preparation before first hosted run — 2026-12-05

The requested starting checkpoint was `agent/b06-alt02-platform-contracts` at
`11cfdf86341535bf6a3b3f9ddfdcf32d0fd81dd1`, tree
`45e768eb03e977b127de4137048151fc334df026`, based on frozen Windows candidate
`f017d48ad37ee8b8b6473998d8dc4078dd44f648`. Its exact-head local gate passed
2,776 tests, zero skips and 10/10 checks; receipt SHA-256 is recorded in
[LOCAL_QUALITY_GATE](LOCAL_QUALITY_GATE.md). The previous `a10a4d15` receipt
remains bound to its 2,744-test tree and is preserved separately. At that checkpoint, the follow-on smoke preparation had a 59-test focused
ALT-03/ALT-06 result and had not yet run on Linux. See the current PR #136 section above. At the starting checkpoint,
current GitHub `main` `39a48d9` was an ancestor (0 behind, 56 ahead) and a
read-only merge-tree preview found no conflict. Recheck `main` before any later
publication.

| Task | State | Next action / acceptance boundary |
| --- | --- | --- |
| ALT-06 read-only identity/resource/custody inspection | Preparation readers passed the hosted read-only smoke on code head `554d5cf`; only read-only compatibility/observation is demonstrated | Preserve exact-head evidence; do not infer enforcement, authoritative events, containment, independent custody or operational parity. |
| ALT-06 event source | Blocked; no source selected | Owner/reviewer must select a kernel-backed source and approve scope, loss/gap monitoring, actor identity, privilege and retention |
| ALT-06 resource enforcement | Blocked; no admitted writable delegated cgroup | Owner/operator must select numeric ceilings and target; independently verify controller availability and effective inherited limits |
| ALT-06 process supervisor | Not implemented | Design/review an atomic contained start, pidfd or equivalent, bounded termination, descendant cleanup and restart fencing after target selection |
| ALT-06 external anchor | Protocol designed; service/custodian not selected | Owner must identify independent storage/custodian, permissions, CAS/signature/retention and uncertain-write reconciliation; no remote service configured |
| ALT-06 qualification | Operational acceptance remains blocked; hosted smoke is not qualification | Requires a dedicated admitted target, effective limits, event continuity, process containment, external anchor, recovery evidence, independent review and separate explicit one-cycle admission; 30-cycle run requires a later separate admission. |
| ALT-07 performance | Method prepared; no measurements or SLO | Use only after ALT-06 admission; one-second sample target and max 30 sequential cycles, no invented thresholds |
| Infrastructure | Public GitHub-hosted Linux runner is available at zero runner cost for public repositories; actual cgroup controllers remain unverified | Use hosted runner only for unprivileged compatibility/preflight and tests. Human must identify an existing dedicated Linux machine or isolated Linux VM for operational semantics; no installation, paid service, runner registration, or host modification |

This queue consolidates current B-06 preparation; it does not close B-06/B-08,
replace the Windows candidate, alter ALT-02, or authorize publication. See
[ALT-06](changes/B06_ALT06_OPERATIONAL_READINESS.md) and
[ALT-07](changes/B06_ALT07_PERFORMANCE_PROTOCOL.md).

## Current PR #134 local correction checkpoint - 2026-12-02

Integrated `main` remains `334dbcbe25a3a48057230f3b29cff0b2228a0bd3`. PR #134 is a draft at published head `90d68352f7e8904134c6520d91407c4f05f9ff73`; its official Repository Quality run failed at Linux whole-package mypy on Windows-only API attributes. The local descendant adds narrow runtime-guarded protocols for `ctypes` and `msvcrt`; the platform-targeted Python 3.11 checks pass on both `linux` and `win32`. The runtime adapter regression and jobs/authorization/API suite pass locally (138 tests, one pre-existing deprecation warning). No hosted rerun or publication occurred; read the exact-SHA local gate receipt for the final candidate. Preserve PR #132 and all external blockers.

M3-02's fixed worker and persistent local store, M3-03's opt-in synthetic ledger, M3-04's validated health/backup/restore and M3-05's descriptive measurement v2 remain experimental local engineering. This typing-only follow-up does not alter accepted limits, execution algorithms or external capabilities. Keep the 16-iteration performance evidence bound to its original SHA; no new performance result is claimed. Historical gate counts below apply only to their recorded candidates.

## Historical integration checkpoint - main #130 / G-03 and M4-02 - 2026-12-01

`main` is `2b2e73f4e5e718c9e8e466e6a3859960da2a5955`, the normal merge of PR #130; parents are main #129 `86c1d88e17dc0f269f89ee8d2c74e7db5359b643` and exact candidate head `36bce883cb4ae33cea41cb7aa71884195b5eecfa`. Integrated tree matches the validated candidate. The owner authorized a scoped exact-head implementation-review exception; do not claim independent review.

The exact-head local gate passed 1,891 tests, zero skips and ten checks. Official pre-merge CI passed 1,888 tests, had three optional skips and 12 successful checks (two expected workflow skips). Four post-merge workflows and nine check runs have since completed successfully. Full receipts and limitations are in [the M4-02 guide](M4_SYNTHETIC_MAINTENANCE.md); G-03 timeout evidence remains in [LOCAL_QUALITY_GATE](LOCAL_QUALITY_GATE.md).

Keep M4-02 as an offline synthetic experiment only. M4-03 compatibility, G-04 operational trust and operational release are separate gates. Preserve frozen protocol/cards, original result and attestation limitation; no empirical accuracy, model promotion, real-data permission or equipment authority is implied. Preserve Census option B, UCI #352 stop, B-01/B-02/B-04/B-05/B-08, zero paid spend and protections. Historical checkpoints below apply only to their stated revisions.

## Historical integration checkpoint - main #128 baseline refresh / G-03 candidate - 2026-12-01

`main` is `29c497158137438938f0f5ba4a0c3ea82c210f89`, the normal merge of PR #128 from documentation head `831e9d452bbd47cdda5dfaa2404ce14815f44d45`; first parent is main #127 `eede530ce3bdf798bbd67047b8c436ed461d8dca`, tree `7d20a63f81d02f89497a3de8ce1d3ce06025436b`. PR #128 refreshes the post-M4-01 documentation baseline without runtime changes. The PR #127 and #122 states below remain historical and scoped to their exact evidence.

G-03 code commit `2a88d09fc16d07924576345b84d74026075e6789` passed the local schema-2 gate with 1,812 tests, zero skips and ten checks (receipt SHA-256 `7519F68DB79A8E22CE345E1E3CA53ED3154702057B225A7CF63945CB8B1C0E41`). Its branch was synchronized with #128 by merge `89b51d8cf75b6775bde1b846cfa4fa9bc134f07f`; the earlier receipt does not validate that descendant. The final exact-head result must be included in the review PR. G-03 is test-only and does not add runtime or trust capability. See the [G-03 change request](changes/G03_LOOPBACK_HTTPS_INTEGRATION.md) for contracts, reproduction and limitations.

| Work item | Status | Next action / boundary |
| --- | --- | --- |
| PR #127 / M4-01 synthetic maintenance | Integrated documentation proposal; separate frozen v4 protocol acceptance is recorded. | Reuse its accepted domain selection; do not duplicate proposal or imply scientific/real-data approval. |
| PR #130 / M4-02 offline synthetic experiment | Integrated normally at `2b2e73f`; exact head `36bce88`; owner-authorized exact-head implementation-review exception. Local gate 1,891/zero skips/10 checks; official pre-merge CI 1,888/three optional skips/12 successful checks; nine post-merge checks succeeded. | Preserve experimental scope and evidence limitations. M4-03 compatibility, G-04 trust and operational release remain separate. No real data, external execution, equipment control or production capability. |
| PR #129 / G-03 loopback HTTPS | Integrated normally at `86c1d88`; exact-head local gate 1,812/zero skips/10 checks; five PR workflows and nine post-merge check runs succeeded. | No new implementation. Keep G-04 operational acceptance separate; preserve the Windows timeout diagnosis as environment-specific evidence. |
| PR #122 / M3-01 OIDC | Integrated normally at `8d6ef6c`; experimental authentication for two sensitive POST routes only. | Complete resource ACL, tool/retrieval/job-boundary authorization, revocation and deployment acceptance before calling M3-01 done. |
| M1 synthetic end-to-end | Integrated experimental path using fictional data; composes evidence, forecast diagnostics, policy comparison, optional WorldKernel parity and DecisionTrace. | Advance only existing M1 acceptance criteria; maintain synthetic scope and evidence distinctions. Do not duplicate existing components or promote models. |
| M2-05 offline decision report / PR #99 | Integrated experimentally; bounded offline composition only. | No live provider, route, persistence, reviewer identity or action authority. |
| PR #125 / G-02 denied-commit regression | Integrated normally at `00c2016`; test demonstrates controlled SQLite rollback/reopen. | Reuse integrated regression. Do not claim process-crash recovery, hardware durability or external authority. |
| PR #126 / exact temporal optimization | Integrated normally at `df2f157`. | Reuse main baseline; do not duplicate optimization commits. |
| G-01 current-head responder | Integrated experimentally through PR #61 and consolidated #66. | Do not duplicate; no HTTP listener, persistence, ACL or independent authority. |
| UCI #352 | Processing stopped at approved 250,000 product-day group ceiling. | No reread, retry, sampling, chunking, reacquisition or cap increase. |
| Census | Archived release prerequisite; owner chose option B. | Wait for a release-specific archived artifact; no acquisition or processing. |
| WorldKernel / B-04 | Exact-pinned local synthetic handler works; selected result and parity source are separately recorded. | Continue only inside the versioned local contract. Broader hostile-code/service isolation remains open; do not modify the separate repository. |
| M2-04 live provider / B-05 | Blocked by credentials, spend and external-evaluation approval. | No credentials, paid service or external transfer; retain local scripted tests. |
| M2-06 applied-AI acceptance | Dependency-blocked. | Requires accepted M1F-03 evidence/forecast/simulation and M2-04 provider acceptance. |
| B-08 Actions | Owner reports included allowance exhausted; PR #130 and its post-merge workflows succeeded, which does not establish remaining quota or explain earlier cancellations. | Preserve protections and all verifiers; use temporary local gate and report it as non-CI. No manual reruns or billing inference. Self-hosted execution remains a separate security design and is not enabled. |

Historical checkpoint details and receipts remain below, scoped to their exact revisions.

## Historical integration checkpoint - main #125 / OIDC reconciliation - 2026-11-30

## Historical integration checkpoint - main #125 / OIDC reconciliation - 2026-11-30

`main` is `00c201645f6529734556f97c51e902f2844e0383`, the normal merge of PR #125, with tree `70b97340346e84439725111f4cbbaf39521b2b20`. All nine post-merge checks succeeded; [Python CI](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46521708086) passed 1,793 tests, three optional WorldKernel skips and 88.89% coverage. The [PR #125 evidence](https://github.com/GustavoMFDS/MirrorMind/pull/125#issuecomment-7292650036) records the local 1,796-test ten-check gate and 12 successful hosted checks. The owner exception was limited to #125, as the prior exception was limited to #126. The G-02 regression covers denied SQLite COMMIT rollback and reopen, not process-crash or hardware durability, remote identity or operational trust.

PR #122 is an open draft at code-bearing head `e228d14cf33d03026f0e78e449285420b4b724bb`, synchronized with #125 by a merge preserving prior PR and main ancestry. OIDC-F01 is fixed; exact-head evidence reports 74 focused tests and 1,810 full-gate passes, zero skips, all ten checks (receipt SHA-256 `e38c0c967dd1c75e13012ad7b8cdc923e39d3123313c43c4113b0ee11d96a3a8`). Five PR workflows succeeded; review and thread queries are empty. Keep the OIDC boundary experimental and the PR draft.

PR #127 / M4-01 is open, non-draft and review-pending at `b668f8ae1b489abf050c710fb52b3d3763af3ca7`; its ten-check local gate passed 1,796 tests/zero skips and its five PR workflow runs report success. No merge or runtime claims; M4-02 waits for independent review and integration.

Next: keep #122 draft for independent review; keep #127 separate and review-pending. G-02 local regression is integrated; G-03 and operational acceptance remain separate. Preserve Census option B, no UCI reread, zero paid spend, all protections and the temporary local-gate procedure. Any new #122 descendant needs exact-head gate evidence.

## Historical integration checkpoint - main #126 / G-02 reconciliation - 2026-11-30

`main` is `df2f157cc03f1bf6527caa4aed364da334ecde02` after the normal merge of PR #126 (MM-OPT). Its tree `0eceec9cdf927477ac92871b2237fb0bdd68562e` matches the validated PR head. The [PR evidence](https://github.com/GustavoMFDS/MirrorMind/pull/126#issuecomment-7288625888) records 12 successful checks and 51/51 differential matches; the [post-merge Python CI](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46493047167) passed 1,792 tests with three optional WorldKernel skips and 88.88% combined coverage. All nine observed post-merge checks succeeded. The owner exception to independent review applied only to #126; it does not extend to other PRs.

PR #125 (G-02) is reconciled locally with this main at merge commit `20f0d4c61c7d4f56521dd6c80d1e115fed09af3c`, preserving original PR head `aa09ab290b738fed99bcb3a5a258866c9444a9d9`. The focused `tests/unit/test_atomic_governed_publisher.py` suite passed 51 tests on that merge commit. This documentation descendant requires its own ten-check local gate before publication. No new hosted result is claimed for it; independent review and integration remain pending. The denied-COMMIT regression is test-only and does not establish crash or hardware durability or operational trust.

PR #122 remains separate and draft at observed head `19c220cdd95e77d36c69b80db6eeed3090cc1219`; reconciliation with the new main is pending. Preserve the existing resource-authorization and deployment boundaries.

Keep zero paid Actions spend and all protections, the B-01/B-02/B-04/B-05 restrictions, Census option B, and the no-reread/no-reacquisition boundary for UCI #352. No production readiness, empirical forecast, causal or action authority is implied.

Next: finish exact-head local validation for #125, publish only after the gate passes, verify official checks and obtain scoped acceptance. Then reconcile #122 separately.

## Historical integration checkpoint - main #126 and review queue - 2026-11-30

`main` is `df2f157cc03f1bf6527caa4aed364da334ecde02`. PRs #119–#126, #99 and earlier #52–#117 work are integrated; do not replay them. PR #66 remains the normal consolidation of #60, #61 and #64. The active queue is limited to reviewing existing work and closing acceptance gaps; do not add disconnected features.

| Work item | Status | Next action / boundary |
| --- | --- | --- |
| PR #122 / M3-01 OIDC | Published draft `58dc13c` now targets current main #126. Exact-head schema-2 local gate passed 1,809 tests, zero skips and all ten checks; receipt SHA-256 `2FD12F2987726FED6C83D93FA98B4665D36B0D069681D1C59839350135C44B53`. No reviews/threads. Hosted diagnostic returned CodeQL and workflow-analysis success only; PR API says `dirty`, while compare and local merge-tree show #126 as ancestor and no tree conflict. | Keep draft. Do not mark ready/merge or bypass checks while GitHub reports `dirty`; investigate this API discrepancy and await normal required-check/review state. Do not infer billing from absent results. |
| PR #125 / G-02 fence regression | Open, non-draft, mergeable at remote `8a892bb` on #126; five official PR workflows succeeded. Separate sibling candidate `8c4fcab` passed 1,796 tests, zero skips and all ten local checks; source/tests match remote, five docs differ. Reviews and threads are empty. | Preserve as a separate review candidate. Local result and hosted checks apply to different exact heads; no merge or approval claimed. |
| PR #127 / M4-01 synthetic maintenance proposal | Open, non-draft, mergeable at `598a9d5`; documentation-only, 1,795 tests/zero skips/all ten local checks; no reviews or threads. | Request independent review through normal repository process. Keep M4-02 implementation blocked until acceptance; no runtime claims. |
| M1 synthetic end-to-end | Integrated experimental path; fictional data only. CLI/API composes evidence, forecast diagnostics, policy comparison, optional WorldKernel parity and DecisionTrace. | Prioritize completion criteria and regression evidence for the existing flow; do not duplicate components or promote models. Real-source and evaluation work stays gated. |
| UCI #352 | Processing stopped at approved 250,000 product-day group ceiling. | No reread, retry, sampling, chunking, reacquisition, or cap increase. |
| Census | Owner selected option B. | Wait for a release-specific archived artifact; no acquisition or processing. |
| WorldKernel / B-04 | Exact-pinned, local synthetic handler only; separate-repository boundary intact. | Use versioned contracts and reject unrepresentable fields. No edits to WorldKernel repository; M4-02 remains behind #127 acceptance. |
| M2-04 live provider / B-05 | Blocked by credentials, spending and external-evaluation approval. | No credentials or paid service; continue independent local work. |
| M2-06 applied-AI acceptance | Dependency-blocked. | Requires approved M1F-03 evidence and M2-04 acceptance. |
| B-08 Actions | Owner reports included allowance exhausted; zero paid spend. #122 and #125 have successful exact-head hosted workflows, which do not reveal current quota or explain older cancellations. | Preserve protections; use temporary local gate. No manual reruns or billing inference. Any ephemeral self-hosted runner requires separate isolated design and authorization. |

Historical checkpoint details and receipts remain below, scoped to their exact revisions.

## Historical integration checkpoint - post-PR #124 - 2026-11-30

`main` is `201e0c89c24d0712afb7e0faaeea67218442a683`, the normal merge of PR #124. PRs #119-#124, #99 and earlier #52-#117 work are integrated; do not replay them. PR #66 consolidated PRs #60, #61 and #64 at merge `4efba1e830f2836b6d4f9c9b4f5ed776126e55cc`, preserving their reviewed heads and ancestry.

| Work item | Status | Next action / boundary |
| --- | --- | --- |
| PR #124 / Issue #118 P6-INT-01-05 | Integrated under an owner-authorized exception specific to this PR. Final candidate `d0af790`: 1,765 tests, zero skips, six local checks; PR records 12 successful checks and two conditional skips | Preserve synthetic limitations and negative evidence; no promotion or duplicate merge |
| PR #66 / M2-01, G-01, ENG-02 | Integrated by normal merge `4efba1e830f2836b6d4f9c9b4f5ed776126e55cc`; reviewed candidate `ed9dc38c3ffc900b1340f762c11c1ae4ecb56e9e` preserves PR #60 `fafdeda`, #61 `f30556e` and #64 `ca97ab6`. Independent post-merge local verification found an identical tree and passed 856 tests, zero skips, six checks plus `ruff check examples` ([PR #66 verification](https://github.com/GustavoMFDS/MirrorMind/pull/66#issuecomment-7225707213)) | Local-only evidence, not official CI. Retrieval scope remains caller-declared; the responder is read-only/in-process; ENG-02 is example lint maintenance. Do not replay or cherry-pick these commits |
| PR #122 / M3-01 OIDC | Published code head at continuation start: `87434e1363a447ec9554d7119687741e9fc500a8`, based on main `201e0c89c24d0712afb7e0faaeea67218442a683`; sync `d5f75d2` preserves both histories. Subsequent docs-only candidate `32af56e` passed 1,779 tests, zero skips and all six checks; receipt SHA-256 `3B0727BD6D70201368015B8583D6A9B69691EE7DB15D914C9474E6ADE33E6476`. The earlier code-head receipt, 89.23% coverage and both mypy results remain separately scoped. | Keep draft and await independent review; do not merge or mark ready. The local docs continuation and its exact gate are recorded in [LOCAL_QUALITY_GATE](LOCAL_QUALITY_GATE.md); use the live PR body for the current published head and hosted checks. The hosted quality check on `87434e1` was cancelled at its 10-minute timeout; no billing evidence was reported |
| M1 synthetic end-to-end | Integrated experimental; CLI smoke showed test-double selection, exact WorldKernel parity and late-publication abstention | Keep fictional-only and non-authorizing; real-source work remains gated |
| UCI #352 | Stopped at the approved 250,000 product-day group cap | No reread, retry, sampling, chunking, reacquisition or cap increase |
| Census | Release-specific archived artifact prerequisite | Option B: wait; do not acquire or process |
| WorldKernel | Exact-pinned local synthetic handler only | B-04 remains open for broader isolation |
| M2-04 live provider | Blocked by B-05 | No credentials, paid service or external transfer |
| M2-06 applied-AI acceptance | Blocked by dependencies | Requires approved M1F-03 and M2-04 acceptance |
| G-02 authenticated head advance | Planned; local CAS and persistence primitives exist, but authenticated service-side mutation and client/server integration are unproven | Keep bounded; do not prioritize over the product path |

PR #124's final candidate passed the full documented gate; receipt SHA-256 is `028FEBFACA9350DF1B55701DB3A793F489533FCCF1A755248CAAC3789C0A4967`. The PR record has 12 successful hosted checks and two conditional skips on that exact head. No post-merge gate or independent approval is claimed. For PR #122, the earlier `a77a9b1` receipt is historical; the exact published `87434e1` local gate and supplemental checks are recorded in [LOCAL_QUALITY_GATE](LOCAL_QUALITY_GATE.md) and the live PR body. Its hosted quality job was cancelled at the declared 10-minute timeout; the log contains no billing evidence. Keep paid Actions spend at zero, preserve protections and distinguish local evidence from CI.

## Historical checkpoint after PR #121 — 2026-11-29

`main` is `e1d8d2ace9a13a1fbd3a21472fae4f7d9484fd85`, the normal PR #121 merge. Its first parent is PR #120 merge `ed21a16a06704f894caa7b241dc698ec0eb32591`; its second parent is exact PR #121 head `281e4937281cd0c37d0006fa75e0f65d3a9e90ea`. PR #119, #120 and #121 are integrated. PR #99 is integrated at `f94296f`; PR #116 and #117 are in the supplied main ancestry. Do not replay or duplicate the previously consolidated #52–#121 work.

PR #121's exact local gate passed 1,656 tests, zero skips and six checks with reviewed WorldKernel `0.0.1` at `9b133ef873f2b6a7206c9c5742d40df4fccdb04a`. Receipt: `results/local-quality-gate-281e4937281cd0c37d0006fa75e0f65d3a9e90ea-p3c-final.json` (SHA-256 `A299FEF5CD87A8EF11E9F87EF9B82AEF4830E96023E16DE7BC1F59AB962038D`). The PR timeline records 12 successful official checks and two expected conditional skips; post-merge runs `46308050793`, `46308050820`, `46308050807` and `46308050815` completed successfully. The receipt and hosted checks are separate evidence.

P3-C is an integrated six-axis synthetic study, not a product forecast or promoted model. It reports worse macro joint error than its adaptive comparator. Keep the unsupported two-axis call and symmetric-prior polarity non-identifiability limitations visible; no P3-F/P4 replay was repeated for #121.

Keep the no-acquisition/no-UCI-reread boundary, existing retention and caps,
zero paid Actions spend, required checks and branch protections. Census
release identity, rights and temporal evaluation remain separate gates.
No production readiness, forecast promotion, causal or action authorization.

| Work item | Status | Next action / boundary |
| --- | --- | --- |
| P3-F / #119 | Integrated | Preserve archive evidence and corrected replay note; no duplicate merge |
| P4-D/E / #120 | Integrated | No duplicate implementation, no promotion |
| Issue #118 P3-C | Integrated by #121 | Keep six-axis synthetic-only, preserve negative result and review limitations; no promotion or duplicate replay |
| PR #99 / M2-05 | Integrated by #99 merge `f94296f` from exact head `f267d1e` | The owner-authorized exception covered six documentation files and five approved workflows; do not transfer its local receipt from an older SHA |
| UCI #352 | Stopped at approved group cap | No reread, retry, sampling, chunking or cap increase |
| Census | Archived release prerequisite | No acquisition or processing absent separate approval |
| WorldKernel | Optional local handler | No hostile-code isolation claim; B-04 open |
| M1 synthetic / M2-05 | Integrated experimental | Preserve offline and human-review boundaries |
| M2-04 live provider | Blocked by B-05 | No provider credentials, paid service or external transfer; retain scripted provider tests |
| M2-06 applied-AI acceptance | Blocked by dependencies | Requires M1F-03 approved evidence/forecast/simulation and M2-04 provider acceptance |
| M3-01 identity/tenant model | In progress; OIDC choice accepted; draft PR #122 exact head `17be3b5` passed its full local gate, review pending | Await independent review; do not mark ready or merge. Any later commit needs a fresh exact-head gate. Retrieval/tool service boundaries, tenant store/resource ACL, real issuer and deployment acceptance remain open |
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
| G-01 | P0 | integrated (experimental) | PR #50 | PR #61, consolidated by PR #66, implements the bounded read-only in-process signed current-head responder and typed store contract with clock/store failure regressions. No route, persistence, authentication, nonce ledger, deployed authority or live deployment is included; see the exact merged-state gate in the current checkpoint above. |
| G-02 | P0 | locally reconciled; receipt is SHA-bound | G-01 | PR #135 preserves the test-only pre-COMMIT process-exit regression and documentation. Read the exact candidate receipt before any publication. No power-loss durability, authenticated service mutation or independent authority is established. |
| G-03 | P0 | integrated normally at `86c1d88` | G-01, G-02 | Test-only HTTPS integration in [G-03](changes/G03_LOOPBACK_HTTPS_INTEGRATION.md) sends the existing urllib client through real loopback TLS to the in-process responder, using generated trust and a hostname-scoped resolver. Positive/adverse selectors cover exact-head equality/no grants, signed mismatch, expiry, HTTP 503/store failure, stopped-server refusal, fresh nonces and unchanged local state. Exact PR head `ba264e5` passed 1,812 tests/zero skips/ten local checks; five PR workflows and nine post-merge check runs succeeded. Owner-authorized exact-head exception; no independent review claim. No production listener, remote persistence or independent authority. |
| G-04 | P1 | blocked | G-03, B-03 | Operational trust review: separately administered storage, key custody, identities, monitoring, authenticated access and restore evidence. Do not deploy or claim independence without approval. |
| ENG-01 | P1 | ready | None | Keep canonical checkout clean; record exact gates, check remote CI and improve reproducibility without lowering protections. Review dependency and warning changes separately. |
| ENG-02 | P2 | integrated (maintenance) | None | PR #64, consolidated by PR #66, resolves five pre-existing Ruff findings in `examples/` while preserving forecast behavior and missing-day failure semantics. Pairwise boundary/gap regressions and `ruff check examples` passed; the exact merged state passed the 856-test, zero-skip, six-check local gate. This is maintenance only, not a product capability or official CI result. |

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
| M2-05 | P1 | integrated (experimental) | M1F-02, M2-03 | PR #99 merged normally at `f94296f` from exact head `f267d1e660369a9d79d9cf576ba714d7479d6b02` under the owner's scoped exception. It adds six documentation files; the five official workflows were approved. Keep the offline preview, review and abstention limits; do not claim that an unrun local gate was run on `f267d1e`. |
| M2-06 | P1 | planned | M1F-03, M2-04, M2-05 | Reviewed applied-AI acceptance with approved data, grounded comparison and explicit human approval. |

Security and budget controls cannot be postponed until after an
untrusted provider/tool is exposed. Build the required narrow controls
with each executable slice; M3 consolidates operational enforcement.

## D. M3 — durable and secure operations

| ID | Priority | Initial status | Dependencies | Deliverable and acceptance |
| --- | --- | --- | --- | --- |
| M3-01 | P1 | integrated experimentally in main PR #133; operational acceptance open | M1F-01 | [OIDC walkthrough](OIDC_API_AUTHENTICATION.md), [change request](changes/M3_01_IDENTITY_TENANT_AUTHORIZATION.md) and [resource authorization handoff](changes/M3_01_RESOURCE_AUTHORIZATION_AND_JOB_HANDOFF.md). Configured OIDC protects the two sensitive POST routes; local exact-grant resource authorization is integrated. Real issuer, provisioning, online revocation, deployed tenant storage and service acceptance remain open. |
| M3-02 | P1 | integrated local synthetic increment via PR #134; post-merge checks passed | M1F-02, M3-01 | [M3-02 walkthrough](changes/M3_02_DURABLE_SYNTHETIC_JOBS.md) covers fixed worker, fencing, schema-v4 invariants, copy migration, bounded backup and platform-typed Windows APIs. Main `996c44b` passed all nine checks; Python 3.11/3.12/3.13 each passed 2011 tests and three optional engine skips. No public job route, arbitrary handler or operational acceptance. |
| M3-03 | P1 | integrated experimental local synthetic ledger via PR #134; production policy blocked | M2-03, M3-02 | [Budget walkthrough](changes/M3_03_SERVER_ENFORCED_BUDGETS.md) documents transaction-bound owner/tenant reservations, caps, fake counters, settlement, forfeiture/release, retries and fencing. No commercial provider, billable tokens, accounting period or production quota. |
| M3-04 | P1 | integrated scoped local operations via PR #134; operational acceptance open | M3-01, M3-02 | [Operations and recovery](changes/M3_04_REDACTED_OPERATIONS_AND_RECOVERY.md) covers allowlisted events, semantic aggregate health, SQLite schema-v4 backup/restore, bounded contention and copy migration. Monitoring, encryption, retention, off-host backup and operational acceptance remain B-06. |
| M3-05 | P2 | local measurement v2 integrated; operational acceptance remains blocked | M3-03, M3-04, B-06 | [Measurement protocol](changes/M3_05_LOCAL_SYNTHETIC_JOB_MEASUREMENT.md) describes SHA-bound local measurements only. No accepted target environment or SLO exists. PR #134 post-merge evidence verifies the local increment, not M3-05 operational acceptance. |

## E. M4 — generalization

| ID | Priority | Initial status | Dependencies | Deliverable and acceptance |
| --- | --- | --- | --- | --- |
| M4-01 | P2 | integrated normally at main `eede530` from PR #127 head `5eb59e9`; documentation-only; independent review not recorded | M1F-02 | Source-based contract comparison and owner-selected domain proposal are recorded in [M4-01](changes/M4_01_SYNTHETIC_MAINTENANCE_SELECTION.md). Exact-head local and hosted evidence are recorded in the merged PR. No runtime behavior or M4 capability is delivered. |
| M4-02 | P2 | integrated at main `2b2e73f` from exact PR #130 head `36bce88`; offline synthetic experiment only | M4-01, M2-05 | [Maintenance workflow and evidence](M4_SYNTHETIC_MAINTENANCE.md). Exact-head local gate: 1,891 passed/zero skips/ten checks; official pre-merge: 1,888 passed/three optional skips/12 checks; nine post-merge checks succeeded. Preserve frozen protocol, original results, post-result correction and pre-run attestation limitation. M4-03, G-04 and operational release remain separate gates; no empirical or operational claim. |
| M4-03 | P2 | preliminary local reconciliation; final acceptance blocked on M3-05 | M4-02, M3-05 | [Compatibility acceptance](changes/M4_03_COMPATIBILITY_ACCEPTANCE.md): reconcile existing test-only scope with integrated M3, rerun exact-head local and package/reproduction checks; publication, official CI, independent review and final release decision remain separate. |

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

## B-06 ALT-02 to ALT-07 status matrix — 2026-12-05

| Slice | State | Evidence and remaining boundary |
| --- | --- | --- |
| ALT-02 contracts and durable journal | Implemented in the local candidate; ALT-R03/R04/R05 regressions cover external-anchor mismatch, uncertain persistence, and evidence/time/cursor binding | [Source walkthrough](changes/B06_ALT02_PLATFORM_CONTRACTS.md). External anchor custody, physical durability and operational recovery remain unimplemented. |
| ALT-03 / ALT-06 Linux adapters | ALT-03 identity/event/cgroup/ACL fixtures remain; ALT-06 read-only procfs identity, cgroup counters/controllers, filesystem, regular-file and POSIX ACL readers passed the hosted smoke on code head `554d5cf`. | [Platform matrix](B06_PLATFORM_EQUIVALENCE.md), [ALT-06 readiness](changes/B06_ALT06_OPERATIONAL_READINESS.md) and [smoke script](../../scripts/run_b06_alt06_linux_smoke.py). The exact runner result is limited to one ephemeral Ubuntu job; live enforcement, process supervision, authoritative events, transport, egress denial and independent custody remain blocked. |
| ALT-04 security equivalence | Partial matrix; semantic differences and state are recorded per protection | No operational-equivalence row is approved from Windows tests or fixtures. Host-specific evidence and independent review remain required. |
| ALT-05 synthetic validation | Adversarial, multi-cycle, thread/process concurrency and abrupt-exit regressions are present | Focused ALT-02/ALT-03 tests passed 125; scoped Ruff and documentation guards passed. A separate restricted composite run hit AppContainer `os.link` error 5 in an existing B-06 backup regression after 140 tests passed. Preserve both results. Any full-gate outcome is scoped to the final SHA-bound receipt; no hosted CI is claimed. |
| ALT-06 operational readiness | Read-only hosted smoke passed on code head `554d5cf`; operational acceptance remains blocked | Existing Ubuntu `ci.yml` job is the integration point. Event source, effective enforcement, process containment, custody, independent anchor, target admission and recovery evidence remain outstanding. |
| ALT-07 performance protocol | Measurement method prepared; no performance result or SLO claimed | [ALT-07 protocol](changes/B06_ALT07_PERFORMANCE_PROTOCOL.md) defines phase timings, CPU/memory/storage samples, reconciliation overhead and recovery measurements. One-second sampling remains a target. Requires admitted target and separate cycle authorization. |
| B-06 operational acceptance | Blocked | Keep the [operational acceptance proposal](changes/B06_OPERATIONAL_ACCEPTANCE_PROPOSAL.md), target environment, owner/operator decisions, measured recovery and independent review as separate requirements. |

This preparation was unpublished at this checkpoint and was later published for review as PR #136. It remains separate from the preserved Windows branch. M3 and M4 work is outside this B-06 task.
