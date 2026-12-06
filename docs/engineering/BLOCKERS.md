# Blocker and decision register

## Current integration and operational blockers — 2026-12-06

PR #136 merged normally at 978cd0fe7d60e7db435d9f1de257f04d841df97a; its integrated tree matches the reviewed candidate. Local exact-head evidence was 2,819 passed, zero skips and ten checks. Applicable hosted checks, including the read-only Ubuntu preflight and all three post-merge workflows, succeeded. The AI-assisted technical assessment was explicitly not an independent human review.

PR #135 remains open/draft at published head decf37bfcd74306f2d5d819c422b5476b7c14119; its separate local reconciliation branch preserves the published head and current main ancestry. The candidate is local only. Its SHA-bound receipt records local validation; independent review, publication and integration decisions remain separate. No remote PR state has been changed.

B-06 operational acceptance remains blocked on effective resource enforcement, authoritative event continuity, verified process containment/recovery, independent anchor custody, an admitted target and operational review. The hosted smoke proves read-only Linux compatibility only. G-04 and final M4-03 acceptance remain separate. No operational capability, deployment, paid resource or protection change is authorized.

## Historical PR #136 REV-136-002 follow-up checkpoint — pre-review

The fixed Linux smoke now isolates potentially blocking read-only observations in a supervised helper. The parent applies a shared monotonic evidence/wait deadline, rejects late or malformed responses, and attempts to terminate only the child it launched. Cleanup confirmation is separate: a child that cannot be reaped, an unclosed pipe reader, or another uncertain state produces BLOCKED, recovery-required status, and no retry. The OS may leave a SIGKILLed task in uninterruptible kernel sleep; this design does not claim a hard syscall deadline. B-06 still lacks effective enforcement, authoritative event continuity, approved process containment, independent anchor custody, an admitted target, recovery campaign, and operational review. Image digest syntax does not prove provenance; wheel hashes do not prove publisher or executable safety. PR #135 remains untouched.

## Historical B-06 Linux smoke and integration evidence — exact code head `554d5cf`

PR #136 code head `554d5cfbeabf1d0cfceca54bda049afc534c9723` passed its
exact-head local gate and all applicable official workflow checks. The hosted
Ubuntu 26.04.1 / Python 3.11.18 read-only smoke returned
`PASS_READ_ONLY_PREFLIGHT`; the Python 3.11/3.12/3.13 suites each passed 2,759
tests with 30 Windows Job Object skips. These checks validate only bounded
read-only Linux observation. The local gate receipt and hosted runs are bound
to their own SHAs; any documentation-only descendant needs its own local gate
and exact-head CI; read that descendant receipt from the live PR before integration.

B-06 operational acceptance remains blocked: no admitted dedicated target,
effective resource enforcement, authoritative event continuity, contained
process lifecycle, independent external anchor, recovery campaign or
operational review exists. PR #136 is still draft with no review submissions.
The live PR is mergeable against current main, but PR #135 remains separately
open and overlaps ten engineering-document paths with seven branch-to-branch
content conflicts. Preserve both branches; do not infer operational acceptance
from the read-only smoke.

## Historical initial B-06 Linux smoke and integration state — 2026-12-05

PR #136's first hosted run (#47571947395) started on a standard GitHub-hosted
Ubuntu 26.04.1 runner, installed locked dependencies and passed `pip check`,
then failed at the read-only smoke. The report was `BLOCKED` with
`read_only_observer_unavailable` and exit 2. The code order places failure
inside cgroup observation after identity/procfs checks; the original logs do
not identify the exact errno. This evidence does not support a billing
attribution. A local follow-up adds sanitized stage/code reporting and
regression tests; its full gate and exact-head CI remain pending.

B-06 operational acceptance stays blocked: no admitted dedicated target,
event continuity source, effective enforcement, process containment,
independent anchor, recovery campaign, or operational review exists. A passing
hosted smoke would prove only read-only Linux compatibility. PR #135 remains
open with overlapping engineering docs; seven branch-to-branch content
conflicts require reconciliation before integration. Preserve all existing
external gates and the frozen Windows candidate.

## Current local M3 consolidation checkpoint - 2026-12-01

Integrated `main` remains `334dbcbe25a3a48057230f3b29cff0b2228a0bd3`. The local continuation starts from preserved `c6a4542`; the current consolidation is unpublished, and PR #132 remains untouched. The first focused M3 job/measurement run passed 81 tests and the final focused rerun passed 82 after adding the SQLite uniqueness regression. The exact-SHA local Quality Gate receipt records full validation; this note does not close, replace or weaken any blocker below.

M3-03's local synthetic transactional ledger is an engineering experiment only. It supplies no provider, live token telemetry, commercial contract, production scope/period/limits, cross-host accounting or release evidence. M3-04's schema-v4 validation and two-second backup contention bound do not establish encrypted/off-host backup, RPO/RTO, or operations. M3-05 measurements are descriptive and have no accepted SLO. Keep B-01/B-02, B-04/B-05/B-06/B-08, Linux validation, G-04 and operational acceptance unchanged; no push, merge, spend, runner registration or protection change is authorized by this work.

## Historical integration checkpoint - main #130 / G-03 and M4-02 - 2026-12-01

`main` is `2b2e73f4e5e718c9e8e466e6a3859960da2a5955`, the normal merge of PR #130. Its parents are prior main #129 `86c1d88e17dc0f269f89ee8d2c74e7db5359b643` and exact PR head `36bce883cb4ae33cea41cb7aa71884195b5eecfa`; merged tree `e4f4248c8d1eeab5adb89d1216195c4a14bf9528` matches the validated candidate. The owner authorized a scoped exact-head implementation-review exception; do not call it independent review.

G-03's test-only HTTPS client/server integration is integrated through [PR #129](https://github.com/GustavoMFDS/MirrorMind/pull/129). Its exact-head local gate passed 1,812 tests, zero skips and all ten checks; five PR workflows and all nine post-merge checks succeeded. This validates the test-only socket path, not a production listener, independent authority or permission grant. The Windows Proactor timeout diagnosis remains environment-specific; its evidence and qualification are preserved in [LOCAL_QUALITY_GATE](LOCAL_QUALITY_GATE.md).

PR #127 integrates M4-01 as a documentation-only synthetic-maintenance proposal. PR #130 now integrates the M4-02 offline synthetic experiment under the scoped owner exception. Its local gate passed 1,891 tests/ten checks; official pre-merge CI passed 1,888 tests, three optional skips and 12 checks; nine post-merge check runs succeeded. No independent implementation review is claimed. Preserve the original result, protocol and cards plus the pre-run attestation limitation; see [M4-02 guide](M4_SYNTHETIC_MAINTENANCE.md). M4-03 compatibility, G-04 operational trust and operational release remain separate gates. No real-data, production, equipment-control or business-action authority is delivered.

PR #122 is also integrated at `8d6ef6c3e5b038a40e117f977e7bfcedd4fb670a`. Its post-merge Python CI passed 1,807 tests, three optional WorldKernel skips and 88.88% coverage. OIDC remains experimental and protects only two existing sensitive POST routes; resource ACLs, retrieval/tool and job authorization, revocation, live issuer and deployment acceptance remain open.

Preserve B-01/B-02/B-04/B-05/B-08, Census option B, the UCI #352 no-reread/no-reacquisition boundary, zero paid spend, every verifier and all branch protections. G-02 demonstrates controlled SQLite rollback/reopen only. No production readiness, empirical forecast, causal claim, model promotion or action authority follows from current integrations.

## Historical integration checkpoint - main #125 / OIDC reconciliation - 2026-11-30

## Historical integration checkpoint - main #125 / OIDC reconciliation - 2026-11-30

`main` is `00c201645f6529734556f97c51e902f2844e0383`, the normal merge of PR #125, with tree `70b97340346e84439725111f4cbbaf39521b2b20`. All nine post-merge checks succeeded; [Python CI](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46521708086) passed 1,793 tests, three optional WorldKernel skips and 88.89% coverage. The [PR #125 evidence](https://github.com/GustavoMFDS/MirrorMind/pull/125#issuecomment-7292650036) records the local 1,796-test ten-check gate and 12 successful hosted checks. The owner exception was limited to #125, as the prior exception was limited to #126. The G-02 regression covers denied SQLite COMMIT rollback and reopen, not process-crash or hardware durability, remote identity or operational trust.

PR #122 remains an open draft at code-bearing head `e228d14cf33d03026f0e78e449285420b4b724bb`, based on main #125. Sync merge `0aa81d2` preserves prior head `a273151` and main `00c2016` as parents. OIDC-F01 validates optional `nbf` shape after signature verification; malformed/out-of-profile and future values fail with generic 401, while valid past values and omission remain accepted. Generated-key regression tests cover the behavior. The exact-head report records 74 focused tests and a full local schema-2 gate of 1,810 passed, zero skips, ten checks and preserved integrity (receipt SHA-256 `e38c0c967dd1c75e13012ad7b8cdc923e39d3123313c43c4113b0ee11d96a3a8`; [PR evidence](https://github.com/GustavoMFDS/MirrorMind/pull/122#issuecomment-7295027628)). Five exact-head PR workflows completed successfully; deploy and release-rehearsal jobs were conditional skips. Review and inline-thread queries are empty. Keep draft and experimental scope; no tenant resource ACL, live issuer, revocation, job identity or deployment acceptance is implied. Any later docs-only descendant needs its own exact-head local gate.

PR #127 remains separate at `b668f8ae1b489abf050c710fb52b3d3763af3ca7`; its exact-head local schema-2 gate passed 1,796 tests, zero skips and ten checks, and its five PR workflow runs now report success. The proposal is documentation-only; keep M4-02 implementation gated on independent review and integration. No acceptance or runtime capability is implied.

**B-01/B-02 — approved sources and temporal evaluation.** Census option B is approved: wait for a release-specific archived artifact. Do not acquire Census data or reread UCI #352. UCI processing stopped at the approved 250,000 product-day cap; no retry, sampling, chunking, reacquisition or limit increase. Rights, privacy, retention, availability-time and temporal holdout criteria remain required before any real-source or empirical claim.

**B-04 — WorldKernel boundary.** Keep the exact-pinned local handler and versioned gateway contract. Reject unrepresentable fields; do not edit the separate WorldKernel repository or claim hostile-code isolation.

**B-05 — live-provider evaluation.** Credentials, paid-provider spend and external evaluation remain unauthorized. Continue independent offline and synthetic work only.

**B-08 — Actions allowance and local gate.** The owner reports exhausted included allowance and prohibits paid spend. Nine successful post-merge check runs do not establish restored quota or explain earlier cancellations. Preserve every verifier and repository protection; use the temporary local gate and label it non-CI evidence. Do not infer billing without direct evidence or manually rerun workflows. A dedicated ephemeral self-hosted runner remains a separate security design/authorization decision.

The previous local pytest timeout is reproduced as a Windows restricted-loopback stall in the asyncio Proactor socketpair fallback while Starlette/AnyIO starts `TestClient`; the focused OIDC request does not reach authentication code. A stale isolated OIDC pytest process was also identified and only that pytest child was stopped after command/parent verification. No evidence shows system-wide resource exhaustion. The full-gate timeout did not emit per-test progress, so attribution of its complete duration to the focused OIDC case remains a supported hypothesis, not a proven exclusive cause. See [the local gate record](LOCAL_QUALITY_GATE.md).

These blockers do not stop independent synthetic M1 work, documentation or review preparation. No production readiness, empirical forecast claim, model promotion, causal claim or business-action authorization follows from the current integrations.

## Historical integration checkpoint - main #126 / G-02 reconciliation - 2026-11-30

`main` is `df2f157cc03f1bf6527caa4aed364da334ecde02` after the normal merge of PR #126 (MM-OPT). Its tree `0eceec9cdf927477ac92871b2237fb0bdd68562e` matches the validated PR head. The [PR evidence](https://github.com/GustavoMFDS/MirrorMind/pull/126#issuecomment-7288625888) records 12 successful checks and 51/51 differential matches; the [post-merge Python CI](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46493047167) passed 1,792 tests with three optional WorldKernel skips and 88.88% combined coverage. All nine observed post-merge checks succeeded. The owner exception to independent review applied only to #126; it does not extend to other PRs.

PR #125 (G-02) is reconciled locally with this main at merge commit `20f0d4c61c7d4f56521dd6c80d1e115fed09af3c`, preserving original PR head `aa09ab290b738fed99bcb3a5a258866c9444a9d9`. The focused `tests/unit/test_atomic_governed_publisher.py` suite passed 51 tests on that merge commit. This documentation descendant requires its own ten-check local gate before publication. No new hosted result is claimed for it; independent review and integration remain pending. The denied-COMMIT regression is test-only and does not establish crash or hardware durability or operational trust.

PR #122 remains separate and draft at observed head `19c220cdd95e77d36c69b80db6eeed3090cc1219`; reconciliation with the new main is pending. Preserve the existing resource-authorization and deployment boundaries.

Keep zero paid Actions spend and all protections, the B-01/B-02/B-04/B-05 restrictions, Census option B, and the no-reread/no-reacquisition boundary for UCI #352. No production readiness, empirical forecast, causal or action authority is implied.

## Historical integration checkpoint - main #126 and review queue - 2026-11-30

`main` is `df2f157cc03f1bf6527caa4aed364da334ecde02`. PR #122 is published as draft at `58dc13c`, based on this main, and passed the full ten-check local gate (1,809 tests, zero skips); receipt SHA-256 `2FD12F2987726FED6C83D93FA98B4665D36B0D069681D1C59839350135C44B53`. Review and thread queries are empty. Hosted diagnostics for this exact head currently show CodeQL and workflow-analysis success only; no API/quality result or failure cause is established. GitHub reports `mergeable_state=dirty`; compare and local `merge-tree` show main as ancestor with no tree conflict. Keep draft and do not bypass checks or protections.

PR #125 is open at `8a892bb` with five successful exact-head workflows; a separate integrated candidate `8c4fcab` passed all ten local checks (1,796 tests, zero skips). PR #127 is open at `598a9d5`, documentation-only M4-01 maintenance proposal; its ten-check local gate passed 1,795 tests with zero skips. Both PRs have no submitted reviews or inline threads. Keep them separate and review-pending; M4-02 source implementation awaits independent review and acceptance of #127.

**B-01/B-02 — approved-source and temporal-evaluation evidence.** Census option B is approved: wait for a release-specific archived artifact. Do not acquire Census data or reread UCI #352. The UCI attempt stopped at the authorized 250,000 product-day cap; no retry, sampling, chunking, reacquisition or limit increase. Rights, privacy, retention and availability-time criteria remain required before any real-source result can be claimed.

**B-04 — WorldKernel boundary.** Current support is a trusted, exact-pinned local handler. Any broader adapter must use the versioned gateway contract, reject unrepresentable fields and remain testable without changing the separate WorldKernel repository. M4-01 proposes synthetic maintenance only; M4-02 source work is gated on independent review and acceptance of #127.

**B-05 — live-provider evaluation.** Credentials, paid-provider spend and external evaluation remain unauthorized. Continue independent offline and synthetic work only.

**B-08 — GitHub Actions allowance and local fallback.** The owner reports exhausted included allowance and prohibits paid spend. PR #122's earlier exact head `19c220c` and PR #125 had successful hosted workflows; the current #122 head `58dc13c` currently shows only CodeQL and two workflow-analysis successes in diagnostics, with no API/quality results. These facts do not establish current quota or explain the missing results. No inspected log supports a billing attribution. Continue the temporary local gate and label it non-CI evidence. Do not manually rerun workflows, weaken checks, alter protections, register a shared persistent runner or spend money. A dedicated ephemeral self-hosted runner remains a separate security design/authorization decision, not a current project-wide blocker.

These blockers do not halt synthetic M1 work, documentation, review preparation or other independent local tasks. No production readiness, empirical forecast claim, model promotion, causal claim or business-action authorization follows from the current integrations.

## Historical integration checkpoint - post-PR #124 - 2026-11-30

`main` is `201e0c89c24d0712afb7e0faaeea67218442a683`, the normal merge of PR #124 with first parent `7b159bbbfcf605e02194e603f6f7f97608bfc87e` and second parent `d0af790aeb1109a035330539411cf2312b7df86b`. PR #124 integrated the isolated P6-INT-01 through INT-05 synthetic temporal estimators and pooling. The owner explicitly authorized the PR-specific exception to independent review; no independent review is claimed. The exact final candidate passed 1,765 tests, zero skips and all six local checks. Its receipt SHA-256 is `028FEBFACA9350DF1B55701DB3A793F489533FCCF1A755248CAAC3789C0A4967`. The PR reports 12 successful official checks and two conditional skips on that candidate. These are candidate-scoped results, not a separate post-merge gate or empirical evidence.

PR #122 remains a separate open draft for the owner-selected experimental OIDC boundary. Its published head at the start of this continuation was `87434e1363a447ec9554d7119687741e9fc500a8`, based on integrated main `201e0c89c24d0712afb7e0faaeea67218442a683`; sync commit `d5f75d2` preserves both histories. That code head passed 1,779 tests, zero skips and six local checks; same-head coverage was 89.23%, and both typing checks passed. The docs-only continuation at `32af56e` also passed 1,779 tests, zero skips and all six checks after moving a generated Graphify index out of the documentation inventory; its receipt SHA-256 is `3B0727BD6D70201368015B8583D6A9B69691EE7DB15D914C9474E6ADE33E6476`. GitHub review and inline-thread queries were empty at the published head. Use the live PR body for any later published head and exact check state. Keep the draft separate; do not merge or mark reviewed without independent review.

B-01/B-02 remain external source-rights, privacy and temporal-evaluation gates. Census stays option B; do not acquire Census data or reread UCI #352. B-04 limits WorldKernel to the trusted, exact-pinned local handler and does not establish hostile-code or service isolation. B-05 gates live-provider credentials, spending and external evaluation. These blockers do not invalidate synthetic M1 execution or prevent unrelated approved local work.

B-08: the owner reports exhausted included Actions allowance and zero authorized paid spend. On exact PR #122 head `87434e1`, GitHub reported 11 successful checks, two conditional skips and one cancelled repository-quality check. The [quality run](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46356763413) finished package and container-smoke jobs successfully; its quality job reached the configured 10-minute timeout during coverage after 1,776 passed, three optional WorldKernel skips and 594.57 seconds. No billing message or annotation appears in the inspected log. This supports timeout/cancellation as the observed reason for this run and does not establish billing as a cause. The same-head temporary local gate, coverage threshold and both typing checks passed; their receipts are separate from hosted CI. Do not manually rerun workflows, change timeouts, install/register a shared runner or weaken protections. Continue the temporary local gate and label it non-CI evidence; any dedicated ephemeral self-hosted runner requires a separate design and owner decision.

No production readiness, empirical forecast claim, model promotion, causal claim or business-action authorization follows from these integrations.

## Historical checkpoint after PR #121 — 2026-11-29

`main` is `e1d8d2ace9a13a1fbd3a21472fae4f7d9484fd85`, the normal merge of PR #121; its second parent is exact candidate `281e4937281cd0c37d0006fa75e0f65d3a9e90ea`. PR #119–#121 and PR #99 are integrated. PR #121 passed 1,656 local tests, zero skips and six checks; its PR record reports 12 successful official checks and two expected conditional skips. The four post-merge workflow runs subsequently completed successfully. See [the gate receipt](LOCAL_QUALITY_GATE.md) for exact hashes and evidence boundaries.

P3-C is integrated as six-axis synthetic research only. Its negative comparison and review limitations remain documented; this does not resolve source, empirical, service-isolation, live-provider or deployment blockers.

Keep the no-acquisition/no-UCI-reread boundary, existing retention and caps,
zero paid Actions spend, required checks and branch protections. Census
release identity, rights and temporal evaluation remain separate gates.
No production readiness, forecast promotion, causal or action authorization.

B-01/B-02 remain external evidence gates; B-04 remains limited to
the reviewed local fixed handler, not hostile-code isolation. B-05
still gates live-provider evaluation. B-08 keeps zero paid spend and
all repository protections. Do not acquire Census data, reread UCI,
reopen integrated PRs, or publish duplicate P3-C/P4 work.

Historical checkpoint text is preserved in parent commits ed21a16a06704f894caa7b241dc698ec0eb32591 and d31405a3f3915b211edd9118eeab58a186af2c67.

All older checkpoint sections below are historical, including their then-current queue and review instructions; they do not override this record or live GitHub state.

## Historical B-08 last exact-head query - PR #99 head b074410 - 2026-11-29

At the recorded query, PR #99 was open, non-draft and based on main 843fc5f4ea8310947f2626f486561de56401f3e2, at exact head b07441057a890be078fbf63e7681f9ad911f7ffa. Its local gate passed 1,032 tests, zero skips and all six checks with reviewed WorldKernel 0.0.1; receipt SHA-256 is 932F53F2DF9645C8B62802E18570CD4C7D3A42085BADF0CFDE1B5A2BC25F887D. Five PR-triggered GitHub Actions runs were observed for this exact head: [Python API CI](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46213515869) (test and Python 3.12/3.13 compatibility succeeded), [repository quality](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46213515892) (package, quality and container-smoke succeeded), [engineering documentation catalog](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46213515893) (symbol-catalog succeeded), [research maintenance](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46213515867) (benchmark succeeded; release-rehearsal skipped), and [public portfolio site](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46213515894) (build-site succeeded; deploy and artifact-upload step skipped). The combined-status query returned no entries, and review/thread queries were empty. The owner reports zero paid spend and exhausted included Actions allowance; these observed runs do not establish current quota or explain earlier no-run incidents. This is not a statement about a later head; consult the live PR for current status.

PRs #110–#113 had no hosted workflow runs, check-runs or combined statuses on
their queried heads. The repository `pull_request` workflows filter base
branch `main`, while those PRs target parent features. This is expected
trigger filtering, not billing evidence or CI success. Exact local receipts
are recorded in [LOCAL_QUALITY_GATE](LOCAL_QUALITY_GATE.md).

A persistent self-hosted runner on the shared workstation is unsafe for
untrusted PR code; no dedicated isolated ephemeral host is selected or
authorized. Preserve all checks and protections. Do not spend, increase
limits, register a runner, alter workflow filters, or attribute old failures
to billing without direct evidence. Historical cause remains unresolved.

## Historical B-08 observation — PR #99 head `520db4e` — 2026-11-28

Before the current documentation refresh, PR #99 was open, non-draft and
mergeable at exact head `520db4e57e6a1de4334a8aff5e6a1c299e1ddca5`, based on
main `843fc5f4ea8310947f2626f486561de56401f3e2`. Its exact six-check local
gate passed 1,032 tests, zero skips and the reviewed WorldKernel pin; receipt
SHA-256 is
`BA0A615DA903273CC3992834EE9BA1EC6BE95D925E6FCA5319028063D7677305`. Six
official workflows executed on merge ref
`afdf9cc1796fc21b5ef001a696d7dc9fccb71bd1`; 12 check-runs succeeded and two
workflow-conditional jobs (`deploy`, `release-rehearsal`) skipped. No failure
or pending run was observed. These results apply only to this candidate.
They do not identify account allowance or explain prior pre-start failures.
Use the live PR body for any later published SHA; do not attribute historical
failures to billing without direct evidence or replace the hosted runner with
a persistent self-hosted runner for untrusted pull-request code.

## B-08 observation — PR #99 head `5fa49d6` — 2026-11-28

PR #99 is open, non-draft and mergeable at exact head
`5fa49d63c0dcf99b11192ded84feac0a9df35288`, based on main
`843fc5f4ea8310947f2626f486561de56401f3e2`. The exact local six-check gate
passed 1,032 tests with zero skips and the reviewed WorldKernel pin. Five
hosted PR workflows completed successfully on merge ref
`b7fea3aa1993cbe697263f7e8e3458af5aaf6e98`; `deploy` and
`release-rehearsal` were conditionally skipped. Hosted pytest reports 1,029
passed and three optional WorldKernel skips. Current review/thread queries
found no submissions across #93–#113. Full SHA-scoped evidence is in
[LOCAL_QUALITY_GATE](LOCAL_QUALITY_GATE.md).

These observations establish execution only for the named PR candidate. They
do not explain historical pre-start failures or establish account allowance.
Keep B-08's historical cause unresolved, preserve zero paid spend and all
repository protections, and do not register a self-hosted runner.
This observation is scoped to `5fa49d6`; use the live PR body for any later
published candidate and its exact-head checks.

## Historical B-07/B-08 reconciliation; PR #99 head `c194821` - 2026-11-28

Current PR #99 is open, non-draft and mergeable at exact head
`c194821ccff27d10d569e24b33bb1d9d6a52600e`, based on main
`843fc5f4ea8310947f2626f486561de56401f3e2`. Its exact local gate passed
1,032 tests, zero skips and all six checks with WorldKernel `0.0.1` from the
reviewed pin. Five hosted workflows completed all executed jobs successfully
on merge ref `dafde3a4584b81268d38ce12e4d892bc690c774c`; `deploy` and
`release-rehearsal` were conditional skips. Hosted pytest reports 1,029
passed and three optional WorldKernel skips. The live review and thread queries
found no independent review on #99 or #93. Full local receipt and workflow
links are in [LOCAL_QUALITY_GATE](LOCAL_QUALITY_GATE.md). These results do not
explain historical pre-start failures or establish account allowance. Keep
zero paid spend, local validation and repository protections unchanged.

The local documentation follow-up `c48ea7deeda9f29c282b582227a0bd9fea1b3d85`
also passed the complete six-check gate: 1,032 tests, zero skips and all
checks with the exact reviewed WorldKernel pin. The initial sandbox attempt
was stopped without a receipt after remaining silent; the unchanged retry
passed in the authorized local environment. No official Actions status is
claimed for `c48ea7d`, and the `c194821` runs do not transfer. Keep B-08's
historical pre-start cause unresolved; do not attribute it to billing or
change runners, checks or protections.

Current `main` is `843fc5f4ea8310947f2626f486561de56401f3e2`; PRs #87–#92 are
merged. The complete local gate on this exact integrated SHA passed 1,027
tests, zero skips and all six checks with the reviewed WorldKernel pin; the
receipt is recorded in [LOCAL_QUALITY_GATE](LOCAL_QUALITY_GATE.md). This is
local validation, not official Actions. The owner reports GitHub Actions'
included allowance exhausted; no paid spend, purchased capacity or limit
increase is authorized. Historical exact-head queries found workflows on #93
(`76f0402`) and prior PR #99 head (`4e07b33`), with 12 successes and two
conditional skips each. Those #99 check-runs executed on GitHub-hosted runners.
The exact query for later PR #99 head `1d653ac8081bb1086e96c94eb9175729dc431cef`
returned zero workflow runs and combined statuses; no official CI pass is
claimed for that head. GitHub documents standard hosted runners as free for
public repositories
([billing](https://docs.github.com/en/actions/concepts/billing-and-usage),
[runner selection](https://docs.github.com/en/actions/how-tos/write-workflows/choose-where-workflows-run/choose-the-runner-for-a-job?apiVersion=2022-11-28)).
Historical runs confirm execution for those SHAs, not current account
allowance or the cause of historical pre-start failures. The missing
runs on #94–#98 and #100–#113 have a separate, source-confirmed explanation: every
repository `pull_request` workflow currently filters `branches: [main]` in
[`ci.yml`](../../.github/workflows/ci.yml),
[`docs.yml`](../../.github/workflows/docs.yml),
[`quality.yml`](../../.github/workflows/quality.yml),
[`pages.yml`](../../.github/workflows/pages.yml), and
[`research-maintenance.yml`](../../.github/workflows/research-maintenance.yml).
GitHub evaluates that filter against the PR target/base branch, and #94–#98
and #100–#113 target parent feature branches. Exact #104–#109 head queries
returned no workflow runs; #110–#113 queries returned no runs or combined
statuses. Their missing checks are therefore
expected from the configured filter; they are not evidence of billing failure
or successful validation. This does not explain historical pre-start failures
or establish current account allowance. Preserve the local gate for the
stacked PRs; do not alter workflow filters, spend, runners, checks or
protections without a separate decision.

The PR #99 head observed by this query was
`7ceda9c5811b8f220f955501478d0539a9be1e56`; it has
five observed pull-request workflow runs: [Python API CI](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46179601424),
[repository quality](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46179601282),
[engineering documentation catalog](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46179601245),
[public portfolio site](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46179601318),
and [research maintenance](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46179601273).
Their workflows checked PR merge ref `271bcd4d832f48cd5a371a3ef4a0c9bf26a4c2f5`
(base `843fc5f` plus the current head). All executed jobs completed
successfully; `deploy` and `release-rehearsal` were conditionally skipped.
The Python API job log reports 1,029 passed, three optional WorldKernel tests
skipped because that package was not installed in the hosted job, and one
existing Starlette deprecation warning. Separately, the exact-head local gate
receipt records all six checks passed; the reviewed WorldKernel was installed
for that local run. The legacy combined-status endpoint returned no status
records, which does not negate the Actions workflow records. These newer
runs establish execution for this PR candidate only. They do not explain
historical pre-start failures or identify account allowance. No paid capacity,
runner, workflow, verifier or protection change is authorized or needed for
this observation. The later documentation-only continuation
`47ac2d6759208998315e1a7554895741e0a898fe` also passed the full local gate:
1,032 tests, zero skips and all six checks, with WorldKernel `0.0.1` installed
from reviewed source commit `9b133ef873f2b6a7206c9c5742d40df4fccdb04a`.
Its receipt is
`results/local-quality-gate-47ac2d6759208998315e1a7554895741e0a898fe-workspace.json`.

Use the temporary complete local gate in
[LOCAL_QUALITY_GATE.md](LOCAL_QUALITY_GATE.md). No check, verifier, branch
protection or workflow was disabled. This is a public repository, and public
pull-request workflows execute candidate code. GitHub warns that untrusted
workflow code may persistently compromise self-hosted runners and advises
against exposing them to public-repository pull requests
([secure use](https://docs.github.com/en/actions/reference/security/secure-use),
[runner access](https://docs.github.com/en/actions/how-tos/manage-runners/self-hosted-runners/manage-access),
[runner reference](https://docs.github.com/en/actions/reference/runners/self-hosted-runners)).
An ephemeral VM can reduce persistence, but still executes untrusted code and
requires isolated provisioning, teardown and secret/egress controls; no such
zero-cost trusted environment is established here. Do not register a runner or
change workflows. The prior exact PR #99 head `4e07b33` ran on hosted runners;
the later `1d653ac` query found no runs. Neither observation identifies the
cause of historical pre-start failures.

B-07 now has a reproduced local boundary: on exact candidate SHA
`2d592bd50b15c3b0d463c94e58a70be78553e8a6`, pytest stalled in the first
`TestClient` request while Python 3.13's Windows Proactor created its local
socketpair (`socket.accept`). The same isolated `test_health` passed in 1.38s
outside the restricted sandbox, and the unchanged complete gate passed
1,032 tests, zero skips and all six checks in 45.01s with loopback available.
The sandbox timeout is not attributed to product behavior. The permanent
local gate remains fail-closed and unchanged; see the exact receipt in
[LOCAL_QUALITY_GATE](LOCAL_QUALITY_GATE.md). Preserve zero paid spend and do
not infer official Actions state from this local result.

The previously published PR #99 documentation head was
`82962e06e7d76f901092721a32742f59b261cef7`. Its local six-check gate passed
1,032 tests, zero skips and all six checks; receipt:
`results/local-quality-gate-82962e06e7d76f901092721a32742f59b261cef7-workspace.json`.
The later exact head `4e07b3318a9a2efd9d26353221c61e14f4d92a71` passed the
local six-check gate with 1,032 tests and zero skips. Its exact official query
returned 14 check-runs: 12 completed successes and two workflow-conditional
skips (`deploy`, `release-rehearsal`). Subsequent status-only commits
`53f12b0` and `1d653ac` each passed the full local gate with the same 1,032
tests, zero skips and six successful checks; the exact `1d653ac` query returned
no workflow runs or combined statuses. The CLI smoke
is separately scoped to earlier code head `b8695a3`; it parsed the success and
history-abstention reports and confirmed action authority remained false.
These results apply only to their named SHAs. The live PR body holds current
evidence:
[PR #99](https://github.com/GustavoMFDS/MirrorMind/pull/99).

## Historical pre-#87 B-07/B-08 reconciliation - 2026-11-28

PR #88 merged the cryptography 50 lock update at exact `main` commit
`00e6cf11ac05a94055242573fd3cfc18086bad10`. Its exact-SHA query returned 11
completed official check-runs, all successful: [test and Python compatibility](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46094517994),
[quality, package and container smoke](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46094518014),
[symbol catalog](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46094517959),
[CodeQL analyses](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46094517866),
[dependency graph](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46094523742),
and [Dependabot](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46094626219).
This is evidence for that exact main SHA only. It does not establish billing
state or explain earlier pre-start failures. Preserve the owner's zero-paid-
spend limit and do not change protections, workflow checks or runners.

PR #87 is open at published head
`c69f93b5428b0b1bb265c7039e38d1d99ea90d10`, which includes the latest `main`
through merge `66b591317b375a270b5d0ed682c94e161d52a956`, the provider-turn
correction and its documentation. Its exact local gate passed 1,019 tests,
zero skips and all six checks. Its exact official query returned 12 successful
check-runs and two workflow-conditional skips (`deploy`, `release-rehearsal`).
The independent review thread remains unresolved. These results do not
constitute reviewer approval or merge authorization; never transfer evidence
between SHAs.

On exact local SHA `66b5913`, the restricted sandbox attempt produced no
output and was interrupted before the local gate's 900-second limit; no
receipt was emitted, so this attempt is not a pass or a test failure. The
unchanged full gate then passed on the same clean SHA with loopback permitted
in the authorized local environment in 34.21 seconds. This is consistent
with the known `TestClient`/Windows loopback limitation for this run; it does
not resolve the separate historical `8f906b8` incident. See [B-07 below](#b-07-pr-65-restricted-sandbox-diagnostic---c6c1326)
and [the gate record](LOCAL_QUALITY_GATE.md).

## Historical B-08 reconciliation before #87 merge - 2026-11-28

The exact published M2-03 head `c69f93b5428b0b1bb265c7039e38d1d99ea90d10`
received 12 successful official check-runs and two conditional skips on
2026-11-28. These runs show Actions executed on that SHA but do not explain
historical pre-start failures or identify an account billing cause. B-08's
historical cause remains unresolved; the current M2-03 review correction is
not blocked on hosted checks. Do not spend, change spending limits, alter
protections or infer a remedy from this observation.

GitHub-hosted Actions are operational on reviewed PR head
`df7c450523a8f3475e0a8161936f6ac80e705720` for PR #77: all nine observed
contexts succeeded, including the new `quality` and `package` jobs. See the
[exact-head run record](LOCAL_QUALITY_GATE.md). PR #77 merged normally as
`540c47411898cc820ac651c19430017ecd8c20fe`; the combined-status query for
that merge SHA returned no individual entries, so the PR-head result is not
presented as exact-merge CI. PR #78's final docs-only head
`8c8f8627a7162cb766a70d264569d3fcc2d442c8` later passed six observed jobs
across documentation catalog, Python API test/compatibility and repository
quality/package workflows (runs `46072345590`, `46072345631` and
`46072345603`) before merging at `291562a`. Combined-status queries for its
merge SHA and current `main` returned no entries; keep that evidence scoped to
the PR head. PR #79's exact head also ran the public site build, docs catalog,
Python API and quality workflows; all applicable jobs succeeded and the
main-only deployment was skipped. PR #80's exact head ran docs catalog,
research benchmark, public site, Python API and quality workflows; all
observed applicable jobs succeeded, while main-only deployment and manual
release rehearsal were skipped by their conditions. Exact run links and local
receipts are in [LOCAL_QUALITY_GATE](LOCAL_QUALITY_GATE.md). PR #81's exact
head `41e6db8618a00c93f3a00ca6638ed96ab623dcbc` ran five workflows: all nine
applicable jobs passed, including repository quality, strict retrieval typing,
package smoke, container smoke and Python 3.12/3.13 suites. Its main-only
deployment and release rehearsal were skipped. PR #81 merged normally as
`10b94c9d7b01bc7072a18d8124cbc8090a6b1925`; the combined-status query for that
merge SHA returned no entries. Earlier pre-start failures remain unexplained;
their alternative account annotations do not establish a cause.
PR #82's initial exact head `d542e5e129e091dc649e1a187c96e18c59ccc695` then
completed 12 successful official checks, including strict retrieval typing;
deployment and release-rehearsal jobs were skipped by their conditions. One
Node.js 20 deprecation annotation was non-blocking. These results are scoped to
that PR head, not later commits or `main`.
PR #82 later merged normally at `c31ecd6dbf3f68be8726bdba2b23a813226c2618`;
its 12-check result remains scoped to exact PR head
`f6fa2edd80b38b42c3374813816929c2c9d8b2cc`, not the merge commit or current
`main` `d41e661d298255957979779691c2f9f4dbf36461`. Historical pre-start
failures remain unexplained; no billing cause is established.

The owner-reported included-allowance exhaustion and zero-paid-budget decision
remain constraints, and no spending setting, paid service, self-hosted runner,
protection or verifier was changed. However, the exact PR #87 head
`2d71d3931cff494ddf0788f663de89efc2bc649f` did run on GitHub Actions: 12 of 14
check-runs succeeded; `deploy` and `release-rehearsal` were skipped by their
workflow conditions. The successful checks include test, Python 3.12/3.13
compatibility, repository quality/package, container smoke, symbol catalog,
site build, benchmark, CodeQL and both CodeQL language analyses. Its workflows
use public `ubuntu-latest` standard runners; GitHub documents those runners as
free for public repositories ([billing and usage](https://docs.github.com/en/actions/concepts/billing-and-usage),
[runner selection](https://docs.github.com/en/actions/how-tos/write-workflows/choose-where-workflows-run/choose-the-runner-for-a-job?apiVersion=2022-11-28)).
This observed run does not reveal account billing state and does not explain
the historical pre-start failures. The local host still has no Docker engine
pipe, although the official container-smoke check passed for this exact PR
head. The exact-head links and local receipts are in
[LOCAL_QUALITY_GATE](LOCAL_QUALITY_GATE.md). Keep local validation separate
from check-run evidence; query the exact PR head before recording new status.
No self-hosted runner or protection change is needed for the observed PR run.
Preserve the local six-check gate and pinned WorldKernel validation.

This register identifies **specific acceptance dependencies**, not
reasons to suspend all development. Baseline is
[PROJECT_STATUS](PROJECT_STATUS.md). Task dependencies live in
[TASK_BACKLOG](TASK_BACKLOG.md). Verify new evidence before changing a
status; never record permission, secret material or deployment approval
that has not actually been granted.

| ID | Scope / current state | Evidence required to resolve | Decision owner | Safe work while blocked |
| --- | --- | --- | --- | --- |
| B-01 | UCI #352 local non-commercial attempt is authorized only within MM-017–MM-024, with CC BY 4.0 attribution, local-only retention and deletion by 2026-12-26. The attempt stopped above the unchanged 250,000 product-day-group ceiling before a complete projection, so no complete metrics exist. Do not reread, retry, chunk, sample or increase any UCI limit. The owner selected Census option B: wait for a release-specific archived artifact. No Census bytes may be acquired from the current-named workbook URL, and no Census numeric parsing/processing begins until the archive is identified, its notice/provenance/rights are reviewed, and a separate processing go/no-go is recorded. FRED/ALFRED and M5 remain NO-GO under their separate source terms. | Owner-provided release-specific archive plus artifact-scoped provenance/rights review and a later processing decision. | Project owner / appropriate rights reviewer | Maintain synthetic manifests, archive-completeness tests, privacy controls and deletion procedures without acquiring or rereading real source data |
| B-02 | Point-in-time availability and empirical evaluation remain open. UCI `InvoiceDate` is event time with no verified first-publication field; all UCI output stays `event_time_retrospective_unverified_availability`. Census's annual-revision index spans January 1992 through August 2026 but does not prove first-release completeness. The current Census sales page identifies the October 2026 advance release dated November 17, while the historical release page explicitly omits current data and presently lists September as its newest month; neither establishes a complete first-release vintage set. The schedule says 8:30 a.m. but does not identify a timezone; until an authoritative per-vintage notice establishes the full boundary, use date-only strict-before cutoffs. Historical same-day corrections may remain ambiguous. The April 2025 annual revision removed nonemployers, creating a source-definition boundary. | For UCI, retain event-time labeling and never derive `available_on` from `InvoiceDate`. Before Census acquisition, approve and inventory original first-release artifacts and exact publication boundaries, methodology edition, and a pre-registered chronological 60/20/20 development/validation/locked-holdout split. Use date-only strict-before cutoffs where timestamps/timezones cannot be authenticated; preserve gaps and abstain. Compare first estimates against fixed lag-12 and trailing-12-month baselines at 1/3/6 horizons; keep later revisions separate. Require 60 matched holdout origins per horizon for proposed 12-month block-bootstrap uncertainty, or report descriptive metrics only. Same-day corrections without orderable timestamps/original bytes remain ambiguous. | Project owner with evidence/model reviewer | Maintain synthetic delay, missingness, leakage and holdout regressions; refine the Census release inventory and versioned manifest without fabricating vintages |
| B-03 | Independent checkpoint authority operation | G-01–03 implementation evidence, actual separately protected storage, signer key custody, operator identity/access policy, monitoring, recovery and audit review | Owner / infrastructure and security operator | Local test service, generated keys, fake/loopback transport, bounded CAS, restore and fork tests; no external deployment |
| B-04 | The narrow local M1 runtime is implemented against reviewed WorldKernel commit `9b133ef873f2b6a7206c9c5742d40df4fccdb04a`: M1E-02 runs its synthetic inventory demo and M1E-04 adds a fixed MirrorMind-owned policy world through the same optional worker. PR #62 was independently approved and merged at `a456034`; its post-merge exact-main gate passed 835 tests, zero skips and six checks with the reviewed pin (final review evidence: [comment 7181452369](https://github.com/GustavoMFDS/MirrorMind/pull/62#issuecomment-7181452369)). Broader service acceptance remains open: local process bounds do not provide hostile-code isolation, CPU/memory quotas, deployment controls or a general plugin contract. No WorldKernel repository edit is in scope. | Broader service acceptance needs its own contract, admission, authentication and operational isolation review; any external-repository change needs separate authorization. | Project owner / engine maintainer | Keep the dependency optional and policy world code-owned; use synthetic tests and document broader service limitations |
| B-05 | Live LLM/provider use and spend | Explicit credentials, permitted provider/data transfer, price/budget approval, evaluation and safe tool access; keep secrets out of Git | Project owner | Local M2-03 scripted provider, fixed synthetic retrieval/decision tools, strict contracts, refusal and prompt-injection regressions; no live provider or provider-data transfer |
| B-06 | Production environment and release | Approved hosting, identities/tenancy, security and privacy review, budget, operational targets, measured load/failure/backup/restore evidence and license/release decision. M3-03 additionally needs an owner-selected budget scope, accounting period, usage source, reservation/settlement semantics and numeric production limits; current model tests use only test doubles and have no billing/token telemetry. M3-04 needs accepted log destination/redaction/retention, filesystem ACLs, encryption and off-host backup policy plus RPO/RTO. M3-05 needs target hardware/deployment, load and concurrency distribution, latency/throughput goals, resource limits and failure/recovery acceptance targets. | Project owner / deployment operator | Local integration, reproducibility, auth/isolation, job/monitoring/recovery tests and one 16-job synthetic sample; concrete budget and acceptance proposal remain. Do not present these as production acceptance. |
| B-07 | The historical timeout on `8f906b8` remains unexplained. On integrated candidate `e3e55d4635a2ee0dd355de995ff704cca4afe0e3`, the sandboxed gate timed out in `pytest` at its 900-second limit (receipt `results/local-quality-gate-e3e55d4635a2ee0dd355de995ff704cca4afe0e3.json`). A diagnostic faulthandler trace on `tests/integration/test_api.py::test_health` stopped in Starlette TestClient -> AnyIO -> Windows asyncio Proactor self-pipe initialization at `socket.accept`; an isolated `socketpair()` probe also failed to return within five seconds in the sandbox. Without source or test changes, that exact test passed outside the sandbox (one existing Starlette deprecation warning), and the complete exact-head gate passed 989 tests, zero skips and all six checks (receipt `results/local-quality-gate-e3e55d4635a2ee0dd355de995ff704cca4afe0e3-workspace.json`). This reproduced again on docs-only head `892a46c13e73426d1b9a24161dcd42724603fb76`: restricted pytest timed out at 900 seconds; a bounded `test_health` dump again stopped at `socket.accept` during `_fallback_socketpair`. The diagnostic used Python 3.13.5, pytest 9.2.0, Starlette 1.10.0 and httpx 0.29.0. The API suite uses in-process `TestClient` and mocked outbound openers. Without source/test changes, the exact six-check gate passed with loopback enabled (1,779 tests, zero skips; details and receipts in [LOCAL_QUALITY_GATE](LOCAL_QUALITY_GATE.md)). This reproduces an environment-specific loopback boundary for these executions; it does not explain the earlier `8f906b8` incident or establish an application defect. | Preserve exact receipts and bounded traceback. Run the unchanged gate with local loopback only after confirming tests use no external services; do not raise its 900-second check timeout or skip health tests. | Codex execution sandbox / project maintainer | Preserve both incomplete and successful receipts, use the documented six-check gate, and distinguish environment timeouts from code failures. |
| B-08 | The owner reports exhausted included Actions allowance and authorizes zero paid spend. PR #121 head `281e493` had 12 successful official checks and two expected conditional skips; post-merge runs `46308050793`, `46308050820`, `46308050807` and `46308050815` later completed successfully. These exact results do not establish that allowance was restored and do not explain historical pre-start failures. No shared-workstation runner is authorized or safe for untrusted PR code; no isolated ephemeral runner is selected. | Preserve exact-SHA hosted/local receipts and query each new head independently. If a failure recurs, retain the run annotations and job steps as evidence. | GitHub account owner / repository administrator | Use the documented local gate where needed. Keep zero spend, all verifiers, required checks and protections. Do not change workflow filters or register a workstation runner. |
| B-09 | **Decision resolved; implementation in progress.** On 2026-11-29 the owner selected OIDC tokens validated inside MirrorMind and approved authenticated-only access for existing sensitive POST routes. Draft PR #122 adds the experimental verifier and generated-key/JWKS regressions. No real issuer/provider is configured. M2 retrieval/tool contexts remain caller-declared because no such HTTP service routes or tenant resource store exist. | Review PR #122 together with its exact-head local receipt. Before any service exposure, separately review a real issuer/configuration, tenant provisioning/resource ACLs, retrieval/tool principal propagation and operational key/network controls. | Project owner / security reviewer | Continue using synthetic local fixtures only; keep absent/partial configuration fail-closed, do not add credentials or deploy, and keep M3-01 open for unimplemented data/tool boundaries. See the [OIDC walkthrough](OIDC_API_AUTHENTICATION.md) and [change request](changes/M3_01_IDENTITY_TENANT_AUTHORIZATION.md). |

## PR #65 parser-review reconciliation - 2026-11-27

The latest independent synthetic review reproduced two structural cases after
the first correction: a repeated `<v>` inside one selected quantity cell could
overwrite the earlier value, and a selected cell could mix scalar `<v>` and
inline `<is>` payloads. Commit `6df8af1` rejects repeated scalar values and
ambiguous mixed payloads in both worksheet passes, while preserving valid
ordered rich-text runs. It does not change the UCI-only invoice policy, generic
projection contracts, bounds, or excluded `Description` handling.

The 9 targeted structural regressions failed on the pre-fix parser; the 10
focused cases passed after correction, including the rich-text compatibility
control. The UCI workbook unit and integration suites passed 75 tests; Ruff
passed on the changed Python files. These are synthetic parser tests. The
source stopped above 250,000 groups and has no complete projection, exclusion
count or empirical score. The later MM-024 owner clarification matches the
existing parser policy and does not reduce group cardinality; the independent
review accepted the bounded result and PR #65 merged normally at `51c90d2`.
The complete local
gate on code head `35bff7824970ebc511e05add240088b2ffd74057` and documented
head `d454b48477af4691a363622ecf8b2fd85a7e5a60` passed
(968 tests, zero skips, six checks, reviewed WorldKernel pin), and all seven
observed GitHub checks succeeded. Comment `7227559961` records the correction
and evidence for review finding `7226309300`; independent acceptance is in
comment `7227890501`. Any later tracked change needs its own exact-head gate and check
observation. See the [reader walkthrough](UCI_WORKBOOK_READER.md),
[change request](changes/M1B_01_UCI_REAL_SOURCE_PILOT.md) and
[PR #65](https://github.com/GustavoMFDS/MirrorMind/pull/65).

### B-07 PR #65 restricted-sandbox diagnostic - `c6c1326`

A restricted-sandbox full-gate attempt on exact code head
`c6c1326be9332e51b160931de4dd994d54868793` timed out in
`tests/integration/test_api.py::test_health`. An isolated run of that test
waited in the restricted executor and passed in 1.27 seconds with loopback
permitted. The unchanged exact SHA then passed its full 881-test, zero-skip
six-check gate; see the two receipts in
[LOCAL_QUALITY_GATE](LOCAL_QUALITY_GATE.md). This supports a loopback
restriction for this reproduction only. It does not explain the historical
`8f906b8` timeout, GitHub Actions or the newer parser candidate.

### PR #63 pre-start checks — head `2764e60` — 2026-11-26

Two automatic workflow attempts created four failed checks on exact head
`2764e60e445281d4dbe56715a5f71fd4640c0f1d`:

| Check | Run | Job | Result |
| --- | --- | --- | --- |
| `test` | [45876594693](https://github.com/GustavoMFDS/MirrorMind/actions/runs/45876594693) | `140105112634` | Failed before repository steps |
| `symbol-catalog` | [45876594601](https://github.com/GustavoMFDS/MirrorMind/actions/runs/45876594601) | `140105111098` | Failed before repository steps |
| `test` | [45876583141](https://github.com/GustavoMFDS/MirrorMind/actions/runs/45876583141) | `140105071567` | Failed before repository steps |
| `symbol-catalog` | [45876583156](https://github.com/GustavoMFDS/MirrorMind/actions/runs/45876583156) | `140105071542` | Failed before repository steps |

All four check annotations contain the same message: “The job was not started
because recent account payments have failed or your spending limit needs to be
increased. Please check the 'Billing & plans' section in your settings”. This
states alternatives, not a diagnosis. The owner separately reported exhausted
Actions quota and a zero-paid budget; do not infer a payment failure or a
specific account setting from the annotation. Job records have no executed
steps or log URLs; the commit has no combined status entries. Therefore these
checks provide no test or catalog execution evidence. The local exact-head
gate is separate: it passed 882 tests, zero skips and six checks at
`2026-11-26T18:30:26.772586Z` with WorldKernel at the reviewed source pin;
receipt `results/local-quality-gate-2764e60e445281d4dbe56715a5f71fd4640c0f1d.json`.
No manual rerun, paid usage, workflow/protection change or runner registration
was made.

### PR #63 exact-head Actions diagnostics — 2026-11-26

On head `42a9746d7925e023a97445a6fe6cd4db324173fa`, GitHub returned failed
test and catalog check-runs in two attempts: [45764104638](https://github.com/GustavoMFDS/MirrorMind/actions/runs/45764104638),
[45764104610](https://github.com/GustavoMFDS/MirrorMind/actions/runs/45764104610),
[45764097863](https://github.com/GustavoMFDS/MirrorMind/actions/runs/45764097863),
and [45764097859](https://github.com/GustavoMFDS/MirrorMind/actions/runs/45764097859).
The four job records (`139720744840`, `139720745028`, `139720723424`,
`139720723296`) each have one pre-start annotation with the alternatives quoted
above, no executed steps, and no retrievable log (`BlobNotFound`). The combined
status has no entries. This is direct evidence of an account-level pre-start
gate, but it does not determine whether recent payments or the spending limit
caused it. Do not claim that repository tests ran or assign one alternative as
the specific cause. The exact-head local receipt is separate evidence.

### PR #63 documentation-status head Actions diagnostics — 2026-11-26

On exact head `3bc7162d54ad3ed8a9bdeb158abdb07ccb5b1f66`, GitHub reported two
attempts for the `Python API CI` and `Engineering documentation catalog`
workflows:
[45849519063](https://github.com/GustavoMFDS/MirrorMind/actions/runs/45849519063),
[45849519064](https://github.com/GustavoMFDS/MirrorMind/actions/runs/45849519064),
[45849506095](https://github.com/GustavoMFDS/MirrorMind/actions/runs/45849506095), and
[45849506083](https://github.com/GustavoMFDS/MirrorMind/actions/runs/45849506083).
The associated `test` and `symbol-catalog` check runs were `140011906243`,
`140011905569`, `140011859186` and `140011859295`. All failed before job
steps. Each annotation says: “The job was not started because recent account
payments have failed or your spending limit needs to be increased. Please
check the 'Billing & plans' section in your settings.” The records contain no
executed steps, no retrievable logs and no combined status entries. This is
direct evidence of an account-level pre-start gate, but it does not determine
which stated alternative applies. The owner separately confirms quota
exhaustion and zero paid budget; do not attribute these runs to a specific
payment or spending-limit cause.

### PR #63 latest published-head Actions diagnostics — 2026-11-26

On published head
`5ec904dc0be6555d3651f947ef1f02fdd6ce20f7`, GitHub returned two attempts
covering the `Python API CI` and `Engineering documentation catalog`
workflows: [45851811554](https://github.com/GustavoMFDS/MirrorMind/actions/runs/45851811554),
[45851811257](https://github.com/GustavoMFDS/MirrorMind/actions/runs/45851811257),
[45851800821](https://github.com/GustavoMFDS/MirrorMind/actions/runs/45851800821),
and [45851800917](https://github.com/GustavoMFDS/MirrorMind/actions/runs/45851800917).
The check runs were `140019827805`, `140019828418`, `140019790347` and
`140019789961`. All four failed before job steps with the annotation: “The job
was not started because recent account payments have failed or your spending
limit needs to be increased. Please check the 'Billing & plans' section in your
settings.” Their records have no executed steps, no retrievable logs and no
combined status entries. This does not identify which stated alternative
applies; the owner's separate report confirms quota exhaustion and a zero-paid
budget. No repository checks ran in these attempts. The exact-head local gate
receipt is separate evidence.

### PR #63 Actions diagnostics — head `44b128c` — 2026-11-27 UTC

On documentation commit `44b128c4f7768117148dc23f7c71b3e2e9cd86a4`, two
automatic workflow attempts produced four failed checks. Runs
[45921268652](https://github.com/GustavoMFDS/MirrorMind/actions/runs/45921268652),
[45921268535](https://github.com/GustavoMFDS/MirrorMind/actions/runs/45921268535),
[45921262108](https://github.com/GustavoMFDS/MirrorMind/actions/runs/45921262108)
and [45921262111](https://github.com/GustavoMFDS/MirrorMind/actions/runs/45921262111)
reported check runs `140252309005` (`test`), `140252308963` (`symbol-catalog`),
`140252287687` (`symbol-catalog`) and `140252287561` (`test`). Each annotation
says the job was not started because recent account payments failed **or**
the spending limit needed to increase. The annotation does not distinguish
those alternatives. The diagnostics show no jobs, steps, logs or combined
status entries; no repository test/catalog command ran. Owner-reported quota
exhaustion and zero paid budget remain separate evidence. The exact-head local
gate passed 882 tests, zero skips and all six checks at
`2026-11-27T01:12:07.694019Z` with WorldKernel `0.0.1` at reviewed source
commit `9b133ef873f2b6a7206c9c5742d40df4fccdb04a`; receipt
`results/local-quality-gate-44b128c4f7768117148dc23f7c71b3e2e9cd86a4.json`.
This is local evidence, not official Actions success. No manual rerun, paid
use, runner registration, spending-limit change or workflow/protection change
was made.

### PR #63 Actions diagnostics — pre-source-policy head `0a24c` — 2026-11-27 UTC

On published head `0a24c01c914592a718380a350dc35f56ce59d9ef`, two automatic
workflow attempts produced four failed checks: test runs
[45921856066](https://github.com/GustavoMFDS/MirrorMind/actions/runs/45921856066)
and [45921861735](https://github.com/GustavoMFDS/MirrorMind/actions/runs/45921861735),
and symbol-catalog runs
[45921856041](https://github.com/GustavoMFDS/MirrorMind/actions/runs/45921856041)
and [45921861784](https://github.com/GustavoMFDS/MirrorMind/actions/runs/45921861784).
Their check runs (`140254188569`, `140254205500`, `140254188611`,
`140254205791`) each report one annotation. The connected diagnostics could
not retrieve annotation text. All four jobs returned empty step lists and log
downloads returned 404; the combined-status endpoint returned no statuses.
This establishes failed checks without retrievable execution evidence, not a
specific cause. The owner's allowance report remains separate evidence. No
manual rerun, paid use, runner registration or workflow/protection change was
made. PR #63 exact local gate on this head passed 882 tests, zero skips and all
six checks; its receipt is `results/local-quality-gate-0a24c01c914592a718380a350dc35f56ce59d9ef.json`.
Local evidence is not official Actions success.

### PR #63 source-policy head Actions diagnostics — `47cdb58` — 2026-11-27 UTC

Two automatic workflow attempts on exact head
`47cdb587b0deab19835acd1435e4bd028ba28519` produced four failed pre-start
checks:

| Check | Run | Check run |
| --- | --- | --- |
| `test` | [45929648150](https://github.com/GustavoMFDS/MirrorMind/actions/runs/45929648150) | `140279056393` |
| `symbol-catalog` | [45929648298](https://github.com/GustavoMFDS/MirrorMind/actions/runs/45929648298) | `140279056864` |
| `test` | [45929642603](https://github.com/GustavoMFDS/MirrorMind/actions/runs/45929642603) | `140279038223` |
| `symbol-catalog` | [45929642649](https://github.com/GustavoMFDS/MirrorMind/actions/runs/45929642649) | `140279039566` |

Each check annotation says the job was not started because recent account
payments had failed **or** the spending limit needed to increase. It does not
identify which alternative applies. Diagnostic responses returned no jobs,
steps, logs or combined status; no repository tests or catalog checks ran.
The owner separately confirms Actions allowance exhaustion and zero paid
budget. That is separate evidence, not proof of which annotation condition
triggered. No cause is inferred. The exact local gate on this SHA passed 882
tests, zero skips and six checks at `2026-11-27T02:38:46.324939Z`; receipt:
`results/local-quality-gate-47cdb587b0deab19835acd1435e4bd028ba28519.json`.
It is local evidence, not official Actions success. No manual rerun, paid use,
runner registration or workflow/protection change was made.

### PR #64 exact-head Actions diagnostics — 2026-11-26

On exact head `ca97ab61d15347aa271ee9ac8468a0714bdc3402`, GitHub reported two
attempts for the `Python API CI` and `Engineering documentation catalog`
workflows:
[45769634991](https://github.com/GustavoMFDS/MirrorMind/actions/runs/45769634991),
[45769634949](https://github.com/GustavoMFDS/MirrorMind/actions/runs/45769634949),
[45769627687](https://github.com/GustavoMFDS/MirrorMind/actions/runs/45769627687), and
[45769627689](https://github.com/GustavoMFDS/MirrorMind/actions/runs/45769627689).
The `test` and `symbol-catalog` check runs were `139738897979`,
`139738898075`, `139738873183` and `139738873424`. All failed before job
steps. Each annotation says: “The job was not started because recent account
payments have failed or your spending limit needs to be increased. Please
check the 'Billing & plans' section in your settings.” Job records have no
steps, no retrievable logs and no combined status entries. This is an
account-level pre-start annotation; it does not establish which stated
alternative applies. No specific payment or spending-limit cause is inferred.

Metadata-only review of the official Census archives on 2026-11-26 found a
2022 annual-revision notice that its sales spreadsheet was updated at 12:45
p.m. after the 10:00 a.m. release. This confirms that a same-day corrected file
cannot be ordered safely by date alone. Preserve original and corrected file
versions separately and abstain when timestamps cannot distinguish them. No
Census release file was downloaded; see the [Census vintage protocol](CENSUS_ALFRED_VINTAGE_PROTOCOL.md).

### B-01/B-02 current source decision — 2026-11-29

The approved research order remains the UCI #352 event-time retrospective,
then aggregate Census publication-vintage evaluation. UCI processing stopped
above the approved 250,000 product-day-group ceiling before a complete
projection. The owner has since selected option B for Census: wait for an
artifact archived under a specific release. This supersedes the earlier
current-endpoint-versus-archive proposal. Do not fetch `marts_current.xlsx`,
acquire Census bytes, or reread UCI while waiting. No source body or UCI
snapshot was read as part of this status refresh.

When the owner supplies a release-specific archive, first verify that its
release identity and provenance can be tied to immutable bytes, preserve its
license/notice and temporal-availability evidence, and record a source-scoped
review. A separate processing go/no-go remains necessary before parsing or
evaluation. If the artifact is not complete, rights are ambiguous, or its
publication boundary cannot be established, abstain and record the gap. Keep
FRED/ALFRED and M5 NO-GO under their separate terms.

For B-02, retain date-only strict-before publication boundaries until an
authoritative per-vintage source establishes a full timestamp and timezone.
Use only first-advance estimates as primary targets, latest strictly prior
verified original releases as history, and later revisions separately. Freeze
the chronological 60/20/20 split, compare lag-12 and trailing-12-month
baselines at 1/3/6 months, preserve gaps, and abstain on ambiguous same-day
corrections. Require 60 matched holdout origins per horizon for the proposed
12-month moving-block bootstrap; otherwise report descriptive metrics only.
The April 2025 nonemployer scope change remains a versioned comparability
boundary.

Proposed target after rights and processing approvals: one national
seasonally adjusted “Retail and Food Services” total-sales row per verified
original release. Exact row, dollar unit/scale, methodology edition and
first-release completeness remain unverified. Attribute Census as the source
for any permitted derived estimate, state that conclusions are MirrorMind's,
and publish no source file or row-level values. Citation guidance is not a
file-specific license. Store any later-approved source only in a named,
access-controlled local path outside Git, CI, logs, prompts and external
services. Delete the inspection copy immediately after review; any later
source/value-bearing retention remains a separate owner decision with the
proposed 30-day maximum and tested deletion procedure.

For B-02, the official schedule gives 8:30 a.m. but no timezone. Use
`published_on < issue_date` with date-only boundaries unless an authoritative
per-vintage notice establishes a full timestamp and timezone. Evaluate only
first-advance estimates as primary targets and the latest strictly prior
verified original release as history; keep later revisions separate. Freeze a
chronological 60/20/20 development/validation/locked-holdout split before
scoring; compare fixed lag-12 and trailing-12-month baselines at 1/3/6-month
horizons; preserve gaps and abstain on ambiguous same-day corrections. Require
60 matched holdout origins per horizon for the proposed 12-month moving-block
bootstrap; otherwise report descriptive metrics without a winner claim. The
April 2025 removal of nonemployers is a source-definition boundary requiring
versioning or a reviewed comparability analysis.

FRED/ALFRED remains NO-GO for this software-development and archive route
under posted St. Louis Fed terms. Do not request an API key, fetch service
values or retain content unless the Fed authorizes the intended use in writing
or revises its terms, and separate series-owner rights are cleared. These
proposals are not source approval or empirical evidence.

## Historical B-08 diagnostics and runner assessment — 2026-11-25

This point-in-time table records the inspected published heads for
#52–#61 before the local PR #58 sync. Detail calls for both required checks on
each head returned the same pre-job annotation and no job or log records. The
message says recent account payments failed **or** the spending limit needs to
be increased, and directs the owner to Billing & plans. It does not distinguish
the alternatives. No code-test result or specific account cause is inferred.

| PR | Published head | `test` run | `symbol-catalog` run |
| --- | --- | --- | --- |
| #52 | `b431d11bf0ac841ff30353a06263d23fb901307c` | [45542863564](https://github.com/GustavoMFDS/MirrorMind/actions/runs/45542863564) | [45542863839](https://github.com/GustavoMFDS/MirrorMind/actions/runs/45542863839) |
| #53 | `79d3679013576c6a209bed9fa031b7f0fabd0d8d` | [45544705354](https://github.com/GustavoMFDS/MirrorMind/actions/runs/45544705354) | [45544705397](https://github.com/GustavoMFDS/MirrorMind/actions/runs/45544705397) |
| #54 | `4d220066c3e9ab83a321ac9517bbabc8fc22e293` | [45546742718](https://github.com/GustavoMFDS/MirrorMind/actions/runs/45546742718) | [45546742695](https://github.com/GustavoMFDS/MirrorMind/actions/runs/45546742695) |
| #55 | `56aa92a6920a429b83458380231642fe59feaf08` | [45548299466](https://github.com/GustavoMFDS/MirrorMind/actions/runs/45548299466) | [45548299391](https://github.com/GustavoMFDS/MirrorMind/actions/runs/45548299391) |
| #56 | `e993391a61a99d63008bc970cb19af673be4c18c` | [45550857405](https://github.com/GustavoMFDS/MirrorMind/actions/runs/45550857405) | [45550857276](https://github.com/GustavoMFDS/MirrorMind/actions/runs/45550857276) |
| #57 | `646e4db6991b1769c922cf87a0b85630039915da` | [45339076005](https://github.com/GustavoMFDS/MirrorMind/actions/runs/45339076005) | [45339075950](https://github.com/GustavoMFDS/MirrorMind/actions/runs/45339075950) |
| #58 | `46b07a0337bbf449d2fd72a90ba240d0e9c9a063` (pre-sync snapshot) | [45522848614](https://github.com/GustavoMFDS/MirrorMind/actions/runs/45522848614) | [45522848658](https://github.com/GustavoMFDS/MirrorMind/actions/runs/45522848658) |
| #59 (pre-integration snapshot) | `afce53a8ebc24261ea33ab705394eecb86459781` | [45529860767](https://github.com/GustavoMFDS/MirrorMind/actions/runs/45529860767) | [45529860606](https://github.com/GustavoMFDS/MirrorMind/actions/runs/45529860606) |
| #60 | `59deef2a780d7802d8b8d29b66dd0189e96365ea` | [45538613621](https://github.com/GustavoMFDS/MirrorMind/actions/runs/45538613621) | [45538613716](https://github.com/GustavoMFDS/MirrorMind/actions/runs/45538613716) |
| #61 | `8101bc78dfa6a0f96bdfabe3dd8c9dc46d19a93e` | [45539810679](https://github.com/GustavoMFDS/MirrorMind/actions/runs/45539810679) | [45539810723](https://github.com/GustavoMFDS/MirrorMind/actions/runs/45539810723) |

Local merge commit `5544bc0c2116d825a37d49a3ec75960e9896dd23` integrates #58
with #55 and passed the complete local gate at 2026-11-25 05:12:21 UTC: 768
tests plus Ruff, catalog, atlas, evidence and capability checks. That candidate
was not yet published when the diagnostics above were collected, so its
official checks remain unobserved here. None of the listed failures is a
repository test result.

After PR #58 published exact head `37737c2ab329309fffb7dc3c8d8cdc6eee6c89a8`,
its test run [45552758621](https://github.com/GustavoMFDS/MirrorMind/actions/runs/45552758621)
and symbol-catalog run
[45552758221](https://github.com/GustavoMFDS/MirrorMind/actions/runs/45552758221)
failed before repository steps. The exact diagnostics list recent account
payment failure **or** a spending-limit increase as alternatives; detail calls
show a completed failed job with no steps or logs. The condition is unresolved.
The PR #56/#58 integration-base merge
`eb6601ddfec7f021a8377b32abda8934fed02640` separately passed the full local gate
outside the restricted sandbox: 768 tests plus Ruff, catalog, atlas, evidence
and capability checks. These local checks do not count as official Actions.

The current PR #59 integrated head is
`c000ebd3484e1d9a83f1a440a12369361f4a52b1`. Its test run
[45616226536](https://github.com/GustavoMFDS/MirrorMind/actions/runs/45616226536)
and symbol-catalog run
[45616226367](https://github.com/GustavoMFDS/MirrorMind/actions/runs/45616226367)
completed as failures before repository steps; job details contain no steps or
logs. Each check-run record has one annotation, but its text was not available
through the current connector. Do not infer that these exact runs carry the
same alternative account annotation recovered for earlier heads. No remote
tests are evidenced for `c000ebd`.

### PR #64 exact-head CI observations — 2026-11-26

For head `aec18f6f8a21be7069fab3ed2409fe68540c45a0`, GitHub reported the
`test` run [45768693223](https://github.com/GustavoMFDS/MirrorMind/actions/runs/45768693223)
and `symbol-catalog` run
[45768693542](https://github.com/GustavoMFDS/MirrorMind/actions/runs/45768693542)
as failed. The job records `139735795282` and `139735795951` have no steps;
the connector returned no log artifact (`BlobNotFound`). Therefore no
repository tests or catalog check are evidenced remotely, and this observation
does not establish a specific failure cause. The owner's separate quota
decision remains in force, but it is not attributed as the cause of these
exact runs. No workflow, required check, protection, runner or spending limit
was changed.

The documentation-only head `271f01cae5aacf274d3fa9f9ff2ede34796471ef`
also has a failed `Python API CI` run
[45769344631](https://github.com/GustavoMFDS/MirrorMind/actions/runs/45769344631).
Its `test` job `139737946303` returned no steps, and the log endpoint returned
`BlobNotFound`; the combined commit status contained no status entries. This
second observation likewise exposes no repository test output or specific
cause. The exact-head local gate passed separately; it is not official CI.

### Self-hosted runner option — public-repository reassessment, 2026-11-28

The current repository API reports this repository as public; the earlier
private-repository premise in this assessment is stale. All current
`pull_request` workflows target `main` and execute candidate code on
`ubuntu-latest`. For example, `ci.yml` installs dependencies and runs pytest
and Ruff, while `quality.yml` runs pytest, mypy, package builds and a container
smoke. Checkout disables persisted Git credentials and the PR jobs have
read-only repository permissions, but this does not protect a self-hosted host
from malicious code executed by a public pull request. The manual `main` Pages
deployment job also requests `pages: write` and `id-token: write`; a persistent
shared runner could carry compromise from an untrusted PR job into a later
privileged job.

GitHub recommends using self-hosted runners only with private repositories
because public forks can submit workflows that execute dangerous code. Its
security reference says self-hosted runners are not guaranteed to use clean,
ephemeral VMs and can be persistently compromised. See [runner-group guidance](https://docs.github.com/en/actions/how-tos/manage-runners/self-hosted-runners/manage-access)
and [secure-use guidance](https://docs.github.com/en/actions/reference/security/secure-use).

Therefore, do **not** register a self-hosted runner as a zero-cost workaround
for this public repository. A just-in-time single-job runner in a disposable
VM, with no secrets, a short-lived read-only token, restricted egress and
verified destruction, could reduce cross-job persistence; it would still run
untrusted PR code and would require a trusted VM provisioner, registration
credentials, patching, logs, teardown and compute. No such zero-cost isolated
host or account-level runner policy has been verified. Changing runner type
also has no evidence of clearing a GitHub account-level start gate. Continue
the owner-authorized local six-check gate. No workflow, check, protection,
runner or spending setting was changed and no runner was registered. See the
[self-hosted runner reference](https://docs.github.com/en/actions/reference/runners/self-hosted-runners)
for its one-job ephemeral option and limits.

### PR #57 owner continuation and exact-head evidence

The owner’s current decision is to stay within the existing free allowance
and use the repository's temporary local gate. PR #57 comment
[7164856818](https://github.com/GustavoMFDS/MirrorMind/pull/57#issuecomment-7164856818)
records the UCI #352 event-time protocol followed by an independent aggregate
Census release-vintage protocol. Follow-up comments
[7167002881](https://github.com/GustavoMFDS/MirrorMind/pull/57#issuecomment-7167002881)
and [7169397485](https://github.com/GustavoMFDS/MirrorMind/pull/57#issuecomment-7169397485)
report synthetic-only implementation and the latest local gate. On exact
head `1cff92c1345ab20c0533281809502a33025cff10`, all 712 tests and five
documentation/style checks passed; receipt status was
`local_gate_passed_not_official_ci`. The four latest recorded check IDs were
`139378962637`, `139378898990`, `139378961707` and `139378900784`; their
annotations say the job was not started because recent payments failed or a
spending limit needs to increase. The wording does not identify which
alternative applies. No paid usage, manual rerun or workflow/protection change
was made. The exact earlier checks at `1bf178b` and the independently passing
head-specific gate are recorded in the same comments; the older `8f906b8`
timeout cause remains unknown.

The owner-controlled GitHub CLI diagnostic recorded in comment
[7164870326](https://github.com/GustavoMFDS/MirrorMind/pull/57#issuecomment-7164870326)
found the repository unprotected and no applicable branch rules at that
inspection time. No protection was changed. Do not infer that the repository
has required checks configured; verify current rules before any future
integration request. The owner has separately directed that existing
protections must be preserved and no required check bypassed.

## Source references and precise restrictions

- [M5 review](datasets/M5_ACCESS_REVIEW.md) documents an unresolved
  permission grant. Public accessibility is not permission.
- [UCI source review](datasets/UCI_ONLINE_RETAIL_SOURCE_REVIEW.md)
  records the official license statement and unresolved privacy,
  historical availability, scope and source snapshot issues. Its B-01/B-02
  section compares UCI retrospective research with a no-download
  Census/ALFRED temporal-method proposal; owner approval remains pending.
- [Data card](DATASET_CARD_TEMPLATE.md) and [model card](FORECAST_MODEL_CARD_TEMPLATE.md)
  require evidence before empirical or licensed-ingestion claims.
- [Remote head reader](REMOTE_FENCE_HEAD_CLIENT.md) authenticates a
  configured signer's reply, not independent truth. A service can
  freshly sign stale state; separately protected storage/keys and
  operational review are distinct from local code acceptance.
- [Gateway gate](WORLDKERNEL_GATEWAY_GATE.md) rejects unrepresentable
  fields; a simulated result must actually come from the named engine.
- [Security expectations](../SECURITY.md) and [decision log](../DECISIONS.md)
  preserve explicit human approval and separate release decisions.

## Reporting and escalation

When a blocker is encountered:

1. Identify the blocked task ID, exact failed precondition and
   observed evidence. Distinguish a reproducible failure from a
   hypothesis, a missing credential or an unreviewed assumption.
2. Record what is needed, the responsible decision-maker and
   the next safe independent task. Do not copy credentials or
   private records into issues, docs or logs.
3. Escalate only the decision that genuinely requires the owner.
   No approval requests for routine reversible implementation.
4. Continue on unblocked work; do not weaken verification, fabricate
   evidence, expand permissions or change the acceptance gate.
5. On resolution, link the actual review/decision, version and
   date, and rerun the affected acceptance checks. Record whether
   resolution applies only to synthetic/test use or also real use.

Local gate receipts and official CI are separate. A transient CI
outage is an additional task-specific verification blocker, not
permission to mark remote checks green. Record such cases with the
actual PR/SHA and observed check state.

## Decision record template

- Blocker / task ID:
- Current condition and evidence:
- Proposed safe resolution and alternatives:
- Required reviewer / external dependency:
- Scope explicitly allowed or denied:
- Remaining independent work:
- Actual reviewed decision / commit / PR / date:
- Revalidation and status:

Keep approved architectural decisions in [DECISIONS](../DECISIONS.md);
do not duplicate or prematurely approve them here.

## B-06 decision preparation (proposal only)

[B-06 operational acceptance proposal](changes/B06_OPERATIONAL_ACCEPTANCE_PROPOSAL.md) records candidate targets and required owner/operator/reviewer decisions. It does not change blocker status, authorize a campaign or establish a production SLO.

### ALT-06/07 readiness dependencies — 2026-12-05

Read-only Linux identity, cgroup-v2, filesystem, and POSIX ACL inspectors,
manual ALT-06/ALT-07 protocols, and a sanitized smoke are prepared in the local
B-06 worktree. The requested starting HEAD `11cfdf86341535bf6a3b3f9ddfdcf32d0fd81dd1`
passed 2,776 tests and 10/10 local checks; the prior 2,744-test receipt for
`a10a4d15` remains bound to its original SHA. The follow-on focused suite passed
59 tests, including Windows and root refusal guards. Neither result establishes
Linux runtime behavior. Public repository metadata and the active existing
`ci.yml` Ubuntu job make GitHub-hosted Linux a viable zero-runner-cost path for
read-only compatibility checks under GitHub's current public-runner policy;
no workflow was triggered and account-level eligibility was not tested. No
dedicated Linux host or VM was identified, selected, or inspected. B-06 remains
blocked and B-08 remains under the existing zero-spend restriction.

Human/external prerequisites: identify an already-provisioned dedicated Linux
machine or isolated Linux VM; approve target owner/operator and exact kernel,
image, cgroup delegation and filesystem policy; review and accept or reject the
proposed Linux Audit event source and its privileged ruleset/loss handling (or
select another source with measurable loss/gap semantics); approve numeric resource ceilings;
implement/review atomic process containment and cleanup; designate an
independent anchor custodian/storage with append/CAS/retention/uncertain-write
rules; independently review target evidence; and admit the one-cycle smoke
test in writing. The optional campaign of at most 30 cycles requires separate
admission after smoke review. No runner registration, purchase, installation,
host change, external service configuration, publication, or operational run
is authorized by this preparation.

The separate local candidate on `agent/b06-alt02-platform-contracts` advances ALT-02 through ALT-05 as offline engineering preparation. ALT-02's schema-2 journal and regressions distinguish an externally supplied anchor from structural validity and keep uncertain writes non-resumable. ALT-03 uses caller-supplied Linux fixtures only; ALT-04 remains partial; ALT-05 has adversarial local tests. The focused ALT-02/ALT-03 suite passed 125 tests and scoped Ruff and documentation guards passed. One restricted pytest attempt reproduced AppContainer `os.link` denial (`winerror 5`) in the existing synthetic backup test after 140 tests passed. This does not resolve B-06 or establish host behavior. Keep any exact-head gate receipt, negative environment observation and frozen Windows candidate separate; no Linux host, filesystem controls, service, campaign, spend, publication or operational release was authorized.
