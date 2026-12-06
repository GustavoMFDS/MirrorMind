# Project status - current baseline, 2026-12-06

## Current integrated baseline and PR #135 reconciliation — 2026-12-06

Main is 978cd0fe7d60e7db435d9f1de257f04d841df97a, the normal merge of PR #136 exact head f67d5083d84febd47b9159133da38d41f9b927aa; integrated tree 3a9f6d9f4a177d38f4aa2c8ce560d899d821de56 matches the reviewed candidate. The exact-head local gate for #136 passed 2,819 tests, zero skips and 10/10 checks. Receipt SHA-256: baf3174f306b38bd0935963ab7c9c008ff4a90508d7a0f13d6ebdcba3aa97129; it remains bound to that candidate only.

The five applicable pre-merge workflows succeeded: [Python API CI](https://github.com/GustavoMFDS/MirrorMind/actions/runs/47701399587), [Engineering documentation catalog](https://github.com/GustavoMFDS/MirrorMind/actions/runs/47701399534), [Research maintenance](https://github.com/GustavoMFDS/MirrorMind/actions/runs/47701399420), [Repository quality](https://github.com/GustavoMFDS/MirrorMind/actions/runs/47701399431) and [Public portfolio site](https://github.com/GustavoMFDS/MirrorMind/actions/runs/47701399561). The supervised Ubuntu smoke in Python API CI returned PASS_READ_ONLY_PREFLIGHT; it verifies only bounded read-only observers. Post-merge [Python API CI](https://github.com/GustavoMFDS/MirrorMind/actions/runs/47702618350), [Engineering documentation catalog](https://github.com/GustavoMFDS/MirrorMind/actions/runs/47702618355) and [Repository quality](https://github.com/GustavoMFDS/MirrorMind/actions/runs/47702618442) all succeeded. No operational B-06 control was exercised. The technical opinion was AI-assisted and is not independent human review; no synthetic reviewer or review object was created. Integration used the repository's normal protection path.

PR #135 remains open/draft at published head decf37bfcd74306f2d5d819c422b5476b7c14119, based on the older main. A separate local branch codex/pr135-reconcile-136-20261206 preserves that published head as an ancestor and brings in current main. Preserve its exclusive test and two documentation changes: [G-02 process interruption](changes/G02_PROCESS_CRASH_RECOVERY.md), [M4-03 compatibility note](changes/M4_03_COMPATIBILITY_ACCEPTANCE.md), and tests/unit/test_atomic_governed_publisher.py. The exact candidate receipt must be read by SHA from ignored results/; no #135 publication, hosted validation, independent review or merge is implied.

G-02 remains a synthetic local SQLite process-exit regression. It does not establish power-loss durability, physical-storage behavior, external trust or operational authorization. B-06 enforcement, authoritative event continuity, process containment, independent custody and operational acceptance remain separate blockers. G-04 and final M4-03 acceptance remain separate gates.

## Historical PR #136 REV-136-002 follow-up checkpoint — pre-review

The seven previous findings remain corrected on baseline `1e9ac600c7326f6f91018e479beb5b5f3b8cc735`; their exact-head receipt still applies only to that SHA. The new increment moves read-only Linux observations into a fixed one-shot child using the existing B-06 bounded process transport. The parent shares one monotonic evidence/wait deadline, caps and validates the structured response, and confirms child/pipe cleanup separately. A blocked kernel operation may outlive the deadline; if the child cannot be reaped or pipe ownership is uncertain, the report is BLOCKED and the session cannot retry. No Linux runtime or operational acceptance is implied. Do not transfer the earlier receipt; validation evidence must bind to the final candidate SHA. PR #135 and the frozen Windows candidate are preserved.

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

## Historical B-06 ALT-06/07 baseline before PR #136 — 2026-12-05

The requested starting candidate was clean at branch `agent/b06-alt02-platform-contracts`,
HEAD `11cfdf86341535bf6a3b3f9ddfdcf32d0fd81dd1`, tree
`45e768eb03e977b127de4137048151fc334df026`, with merge-base
`f017d48ad37ee8b8b6473998d8dc4078dd44f648`. The complete local gate passed
2,776 tests, zero skips and 10/10 checks in 363.37 seconds. Its receipt is
`results/local-quality-gate-11cfdf86341535bf6a3b3f9ddfdcf32d0fd81dd1-b06-alt06-prep.json`
(SHA-256 `E05CF24825F1D72EFF209569F4F51E7809904BDC0BCD301E31E4C881F3D3CCFF`).
The older `a10a4d15` receipt remains unchanged and applies only to its 2,744-test
tree; see [the gate record](LOCAL_QUALITY_GATE.md). Neither receipt is hosted CI.

The smoke continuation reads procfs identity, cgroup-v2 counters and available
controllers, filesystem capacity, regular-file metadata, and ACL/permission
summaries. It is inserted in the active existing Ubuntu API CI job; repository
metadata confirms public visibility, and standard hosted Linux runners are
documented as free for public repositories. The Windows guard was exercised
and returned sanitized `BLOCKED` with no host reads. The focused ALT-03/ALT-06
suite, including `test_linux_smoke_blocks_other_platforms_before_host_probes`,
and `test_linux_smoke_root_guard_records_identity_probe_only`, passed 59 tests,
zero skips. At this checkpoint no Linux host or remote workflow had run; the later PR #136 smoke failed within the cgroup observer. See the current status above. The
descendant receipt must be read by its exact SHA and must not inherit the
starting-head result.

At the requested starting HEAD, GitHub `main` was `39a48d9` and an ancestor;
the candidate was 0 commits behind and 56 ahead, and the read-only merge-tree
preview showed no conflicts. This is integration-preparation evidence only;
recheck `main` before publication.

| Area | Current state | Evidence and boundary |
| --- | --- | --- |
| Read-only Linux observers | Implemented in preparation module; include controller availability and cgroup mount-relative depth | Hosted run #47581298318 passed identity/procfs, cgroup-v2, filesystem and path-permission observers on one ephemeral runner. Ancestor ceilings, writable delegation and target parity remain unestablished. |
| Existing CI integration | Sanitized smoke step reuses `.github/workflows/ci.yml` Ubuntu test job; no new workflow | Initial run #47571947395 and diagnostic run #47580290235 failed closed; corrected code head `554d5cf` passed its read-only smoke on run #47581298318. Public-runner success does not prove delegated controllers or target controls. |
| Event source, enforcement, process containment, independent custody | Blocked or not implemented | Require owner/operator choice, delegated target, approved limits, separate anchor custodian and target evidence. |
| ALT-07 performance | Measurement method only | One-second sampling is a target; no measurements or SLO. |
| B-06 operational acceptance | Blocked | No environment admission, operational cycle, recovery evidence, independent review, or release acceptance. |

See the [ALT-06 readiness protocol](changes/B06_ALT06_OPERATIONAL_READINESS.md),
[ALT-07 method](changes/B06_ALT07_PERFORMANCE_PROTOCOL.md), [platform matrix](B06_PLATFORM_EQUIVALENCE.md),
[backlog](TASK_BACKLOG.md), and [blocker register](BLOCKERS.md).

## B-06 ALT-02 to ALT-06 status matrix — 2026-12-05

At this checkpoint the work was unpublished; it was later published in PR #136. The branch remains based on preserved Windows candidate `f017d48ad37ee8b8b6473998d8dc4078dd44f648`. The Windows candidate on `agent/b06-cleanup-recovery-20261204` remains a separate frozen baseline; its 2,619-test / 10-check receipt is not transferred to this branch.

ALT-02 has immutable evidence contracts, structural reconciliation and a bounded single-use schema-2 journal. Its external-anchor comparison detects tail changes and valid-prefix truncation only when the caller separately retains and supplies the prior anchor. Write/flush/fsync failures remain uncertain and non-resumable. ALT-03 adds fixture-only Linux identity, event, cgroup and POSIX ACL analysis; ALT-06 later added read-only Linux observers. Run #47581298318 passed one hosted observer smoke, but live enforcement, process supervision, independent custody and operational equivalence remain blocked. ALT-04 records semantic differences and evidence status in [the matrix](B06_PLATFORM_EQUIVALENCE.md). ALT-05 uses synthetic fault injection, concurrency and subprocess interruption tests. No claim of physical durability, public capability or release acceptance follows.

One restricted composite pytest attempt produced 140 passes and one failure in the existing B-06 qualification backup regression: `os.link` returned Windows `PermissionError(13), winerror 5` inside the AppContainer temporary directory. A bounded hard-link probe reproduced the denial in both default and permitted temporary roots. The tests and backup implementation were not changed. A separate focused ALT-02/ALT-03 run passed 125 tests; scoped Ruff and catalog, atlas coverage, evidence and capability guards passed on the candidate working tree. Those are not the full gate. Any full-gate result belongs only to the exact-SHA receipt under `results/local-quality-gate-<head>.json`; neither local result implies hosted CI.

The candidate is local-only. Preserve B-01 through B-09, the production B-06 blocker, zero spend, no host mutation, no publication, no merge and the frozen Windows evidence. See [ALT-02 source walkthrough](changes/B06_ALT02_PLATFORM_CONTRACTS.md), [task backlog](TASK_BACKLOG.md), [blocker register](BLOCKERS.md) and [continuous handoff](CODEX_HANDOFF.md).

## Integrated M3/M4 baseline and local G-02 continuation - 2026-12-02

Main `39a48d9b31bc14b8616f4e152cdf781ba1bc9443` is the normal merge of PR #132 exact head `8be0efe1cda2a06f362351d4ba9d95251692ea26`, with prior main `996c44b223cc4b2b5143cfbca7839388f5c2ca38` as first parent and exact validated tree `a8de6304ca0bbb702033d7c689e6d8bc080a3e04`. All 12 active PR checks and nine post-merge checks passed; hosted Python 3.11/3.12/3.13 each reported 2013 passes, three optional engine skips and one existing warning. Post-merge combined coverage returned to 86.4880059970015%, with the exact three lines and two branches missing from the PR run recovered; the cause of variability is not established. Post-merge receipt SHA-256 `effb114698ed40eb5b08730469681bacf375f509a914eab562629eb40242a0cc`. The local PR gate passed 2016 tests and all ten checks; earlier receipts remain SHA-bound. The scoped owner review exception is not independent review. No open PRs were observed at this checkpoint. M3 engineering and preliminary M4-03 compatibility are integrated, not operational acceptance or release.

Continue locally with [G-02 process interruption regression](changes/G02_PROCESS_CRASH_RECOVERY.md): test-only synthetic signed SQLite registry recovery before COMMIT, with exact predecessor preservation and successful retry. Focused pre-commit suite: 54 passed, no skips. Fresh exact-head local gate and separate publication decision remain pending. No runtime, dependency, workflow or capability changes. Keep M3-05/B-06, G-04/B-03, B-01/B-02, B-04/B-05/B-08 and all existing source, spend and release restrictions. Earlier checkpoints are historical.

## Historical integrated M3 baseline and preliminary M4-03 reconciliation - 2026-12-02

Main `996c44b223cc4b2b5143cfbca7839388f5c2ca38` is the normal merge of PR #134 exact head `26872c8ce16239c12fa11e59faa887b1d08a8977`; tree `1cf03de5fcbf821665bfe278cefec1ccb2864985` matches the validated PR tree. All 9 post-merge checks and 4 workflows passed. Hosted Python 3.11/3.12/3.13 each passed 2011 tests, with 3 optional WorldKernel skips and one existing warning. Global coverage 86.4880059970015% and per-file summaries exactly match the PR. Post-merge receipt SHA-256 `f646bf79f137447e5ec2ca63029862b94f2f088700343e3860da8bafc5823bbc`. The scoped owner review exception is not independent review. M3 local synthetic engineering is integrated; M3-05 operational acceptance and B-06 remain open. Prior checkpoints are historical, not current remote state.

PR #132 remains a separate preliminary [M4-03 compatibility candidate](changes/M4_03_COMPATIBILITY_ACCEPTANCE.md). This local reconciliation preserves both histories, retains M3 runtime and all limits, and adds no new public route, capability, mapping, release or deployment. Fresh exact-head local, package/reproduction and official evidence are required; old receipts stay bound to old SHAs. G-04 and all existing blockers remain unchanged.

## Historical PR #134 CI correction - local candidate - 2026-12-02

Integrated `main` remains `334dbcbe25a3a48057230f3b29cff0b2228a0bd3`. PR #134 remains open as a draft at published head `90d68352f7e8904134c6520d91407c4f05f9ff73`; this worktree contains its unpublished local correction. On that published head, Repository Quality run [46799110467](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46799110467) failed only at whole-package mypy because Linux typeshed does not expose Windows-only `ctypes` and `msvcrt` members; Python API CI [46799110599](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46799110599) passed its Linux test job and Python 3.12/3.13 compatibility jobs. The local correction uses narrow typed adapters with runtime platform guards, not ignores or relaxed checks. Local mypy passes for Python 3.11 `linux` and `win32`; the adapter regression and focused jobs/authorization/API tests pass on Windows. No new hosted run was triggered, and no result is transferred to the unpublished descendant.

The prior M3 implementation and receipts remain preserved: schema-v4 full-store invariants, explicit non-destructive v3-to-v4 copy migration, bounded SQLite backup, opt-in local synthetic budget ledger and M3-05 measurement v2. The focused follow-up passed 138 tests with one existing Starlette/httpx deprecation warning. The complete local gate is recorded only against its final exact SHA under ignored `results/`; the earlier 2,013-test receipt remains tied to its original code-bearing candidate. No push, merge, provider, paid spend or operational acceptance occurred. PR #132 and all external blockers remain unchanged.

### Capability boundaries at that checkpoint

- **M3-02 jobs:** the fixed local worker/store, schema-v4 validation, copy migration and bounded backup remain experimental. The Linux mypy defect on published PR #134 head `90d6835` is locally corrected with typed `ctypes`/`msvcrt` adapters; mypy passes Python 3.11 targets `linux` and `win32`. Hosted Linux tests passed on the prior published head, but the local descendant has no hosted rerun. No public job API, arbitrary handler, network sandbox or production service is claimed.
- **M3-03 budgets:** an opt-in local SQLite ledger reserves synthetic simulation/transition/time counters and fake model-call/token allowances in the job transaction. It enforces supplied lifetime caps per exact owner and tenant and settles, forfeits or releases reservations under generation fencing. No provider is called; reported tokens are synthetic. Production quotas, periods, provider billing contracts and service-wide accounting remain open under B-05/B-06.
- **M3-04 operations:** internal aggregate health validates the complete semantic store; backup/restore validate schema, integrity, jobs and budget history, reject lock contention within the configured two-second copy deadline, and install only to a new path. Schema version is 4. This is not encrypted/off-host backup, deployed monitoring or recovery acceptance.
- **M3-05 measurement:** local measurement v2 records concurrent admission latency (up to four submitters), sequential worker round-trip, CPU and available memory observations, SQLite file/WAL/SHM sizes, bounded backup contention and synthetic lease-recovery elapsed time. It sets no SLO, does not expand limits and does not establish production capacity.

The exact final-SHA local receipt is the source for full-gate counts and integrity. The failed Repository Quality run is evidence of a platform typing defect on the published head, not billing. The earlier Python API CI exercised the prior head on hosted Linux; `mypy --platform linux` proves static symbol compatibility only. No retry was started for this descendant. Preserve M4-02 evidence, the prior pytest timeout diagnosis, PR #132 and all external blockers. G-04 operational acceptance and release remain separate gates.

## Historical integration checkpoint - main #130 / G-03 and M4-02 - 2026-12-01

`main` is `2b2e73f4e5e718c9e8e466e6a3859960da2a5955`, the normal merge of PR #130. Its parents are prior main #129 `86c1d88e17dc0f269f89ee8d2c74e7db5359b643` and exact PR head `36bce883cb4ae33cea41cb7aa71884195b5eecfa`; integrated tree `e4f4248c8d1eeab5adb89d1216195c4a14bf9528` matches the validated candidate. The owner authorized a scoped exact-head implementation-review exception. No independent review is claimed.

PR #130's exact head passed the full local gate: **1,891 tests, zero skips and all ten checks**; receipt SHA-256 `20a0788ef0146474a20f524b531f3bdf3b3b37ab38b3b8e3cd5cf67d4d694c0f`. Official pre-merge CI reported **1,888 passed, three optional skips and 12 successful checks**; two workflow jobs were expected conditional skips. After merge, four workflows and all nine check runs completed successfully: [Engineering documentation catalog](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46673673593), [Repository quality](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46673673446), [Python API CI](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46673673651) and [Push on main](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46673671729). Local, pre-merge hosted and post-merge evidence remain distinct.

G-03 remains an integrated test-only TLS loopback regression. Its exact-head gate, scoped owner exception and post-merge CI are recorded in the [G-03 change request](changes/G03_LOOPBACK_HTTPS_INTEGRATION.md) and [local gate history](LOCAL_QUALITY_GATE.md). The prior restricted-Windows pytest timeout and OIDC diagnostic are preserved there; they do not identify an application defect.

M4-02 is integrated strictly as an offline synthetic experiment. The original report and frozen protocol/cards remain intact; no winner, empirical accuracy, calibration, causal inference, model promotion, real-data permission, external execution, equipment control or production readiness is established. The post-result target-label correction, preserved negative/audit evidence and original pre-run attestation limitation are documented in [the M4-02 guide](M4_SYNTHETIC_MAINTENANCE.md). M4-03 compatibility, G-04 operational trust and operational release remain separate gates.

Preserve existing blockers: B-01/B-02 source rights and temporal evaluation; Census option B and the UCI #352 no-reread boundary; B-04 WorldKernel isolation; B-05 credentials/spend/external evaluation; B-08 zero paid spend and unchanged protections. Nine post-merge check successes do not prove restored Actions quota or explain historical failures.

## Current functional baseline

- **M1 synthetic path:** experimental, fictional-data composition exists across evidence, forecast diagnostics, policy comparison, optional pinned WorldKernel parity and DecisionTrace. It does not establish empirical accuracy, production readiness or action authority. M1 acceptance remains governed by the backlog.
- **M2-05 offline decision report:** integrated experimental composition; no live provider, durable service route, reviewer identity or action authority.
- **M3-01 identity/resource authorization:** experimental OIDC and local exact-grant resource authorization are integrated through PR #133; real issuer, provisioning, online revocation and deployment acceptance remain open.
- **M3-02 jobs:** the fixed worker and persistent store are experimental and local. Schema-v4 validation covers row/collection/budget invariants across operations, health, backup and restore. The Windows-API mypy error on PR #134's former head is corrected in integrated main; hosted Linux tests and whole-package typing passed. This is not production process isolation or operational service readiness.
- **M3-03 budgets:** opt-in local SQLite ledger enforces explicit synthetic owner/tenant lifetime caps and generation-fenced reservation/settlement with fake counters only. Production limits, periods, provider usage and billing remain open.
- **M3-04 operations:** local structured events, full semantic schema-v4 health checks, bounded backup and restore-to-new-path are implemented. The final exact-SHA receipt is results/local-quality-gate-m3-consolidated-final.json; public route, encryption/off-host recovery and B-06 operations acceptance remain separate.
- **M3-05 measurement:** local harness v2 measures up to four concurrent submissions, one sequential worker, available CPU/memory, storage, SQLite lock contention and synthetic lease-recovery time. A separate 16-iteration sample receipt is bound to the clean candidate SHA under ignored results/; no SLO or production-capacity claim.
- **M4-01/M4-02:** M4-01 proposal is integrated as documentation. M4-02 is integrated only as the offline synthetic reference experiment in #130; see the current checkpoint and guide for exact evidence and limits.
- **G-03:** test-only loopback HTTPS is integrated; runtime API and capability ledger remain unchanged. G-04 operational trust remains blocked by B-03.

### Active constraints

Census follows owner-selected option B: wait for a release-specific archived artifact; do not acquire or process data. UCI #352 processing stopped at the authorized 250,000 product-day group ceiling; do not reread, retry, sample, chunk, reacquire or raise the limit. WorldKernel remains an exact-pinned local synthetic integration behind versioned contracts; broader hostile-code/service isolation is unresolved. B-05 forbids credentials, paid providers and external evaluation. The owner reports the included Actions allowance exhausted and prohibits paid spend; preserve all protections and use the temporary local gate as local-only evidence. Nine successful post-merge checks do not establish restored quota or explain earlier cancellations. The previous local pytest timeout is documented in [the gate record](LOCAL_QUALITY_GATE.md); it is not evidence of an application failure or a reason to weaken checks.

Graphify's local navigation map covers 102 `docs/engineering/changes` files (66,218 words) with 446 nodes, 520 unique edges and 25 communities. Outputs are ignored under `results/graphify-docs-changes-20261130/graphify-out/`; no runtime claims or measured token savings follow.

## Historical integration checkpoint - main #128 baseline refresh / G-03 candidate - 2026-12-01

`main` is `29c497158137438938f0f5ba4a0c3ea82c210f89`, the normal merge of PR #128 from `831e9d452bbd47cdda5dfaa2404ce14815f44d45`. Its parents are main #127 `eede530ce3bdf798bbd67047b8c436ed461d8dca` and the documentation candidate; tree `7d20a63f81d02f89497a3de8ce1d3ce06025436b` matches that candidate. PR #128 refreshed the post-M4-01 documentation baseline and added no runtime capability.

Branch `codex/g03-local-https-integration` carries the [test-only G-03 socket integration](changes/G03_LOOPBACK_HTTPS_INTEGRATION.md) from code commit `2a88d09fc16d07924576345b84d74026075e6789`; merge `89b51d8cf75b6775bde1b846cfa4fa9bc134f07f` preserves that commit and current main ancestry. The code-bearing commit passed 1,812 tests, zero skips and all ten local schema-2 checks (receipt SHA-256 `7519F68DB79A8E22CE345E1E3CA53ED3154702057B225A7CF63945CB8B1C0E41`). That receipt predates the #128 synchronization and does not validate a descendant; a fresh exact-head gate is required before publication. The local script did not check GitHub Actions. No hosted CI, production listener or authority is claimed.

PR #122 is integrated at `8d6ef6c3e5b038a40e117f977e7bfcedd4fb670a`. Its OIDC behavior is experimental and limited to two sensitive POST routes. M3-01 remains partial: resource ACL, retrieval/tool/job authorization, revocation, live issuer and deployment acceptance are not delivered.

## Historical integration checkpoint - main #125 / OIDC reconciliation - 2026-11-30

## Historical integration checkpoint - main #125 / OIDC reconciliation - 2026-11-30

`main` is `00c201645f6529734556f97c51e902f2844e0383`, the normal merge of PR #125, with tree `70b97340346e84439725111f4cbbaf39521b2b20`. All nine post-merge checks succeeded; [Python CI](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46521708086) passed 1,793 tests, three optional WorldKernel skips and 88.89% coverage. The [PR #125 evidence](https://github.com/GustavoMFDS/MirrorMind/pull/125#issuecomment-7292650036) records the local 1,796-test ten-check gate and 12 successful hosted checks. The owner exception was limited to #125, as the prior exception was limited to #126. The G-02 regression covers denied SQLite COMMIT rollback and reopen, not process-crash or hardware durability, remote identity or operational trust.

PR #122 remains an open draft. Its normal sync merge `0aa81d2bb6abea730d228f7ae0ca262ab467d7e7` preserves prior head `a2731512854e8e70a6263254ee043c274328b08a` and main #125 `00c201645f6529734556f97c51e902f2844e0383` as parents. The code-bearing head `e228d14cf33d03026f0e78e449285420b4b724bb` fixes OIDC-F01 by applying the existing bounded NumericDate predicate to optional `nbf`; generated-key regressions reject malformed/out-of-profile and future values while retaining valid past values and omission. The exact-head record reports 74 focused tests and a full schema-2 gate with 1,810 passed, zero skips, ten checks and preserved integrity; receipt SHA-256 `e38c0c967dd1c75e13012ad7b8cdc923e39d3123313c43c4113b0ee11d96a3a8` ([evidence](https://github.com/GustavoMFDS/MirrorMind/pull/122#issuecomment-7295027628)). Five PR workflow runs now report success; deploy and release-rehearsal were conditional skips. Reviews and inline threads are empty. Keep the OIDC boundary experimental: only two existing sensitive POST routes, no resource ACL, real issuer, revocation, job identity or deployment acceptance. A later docs-only descendant needs its own exact-head local gate.

PR #127 remains an open, non-draft M4-01 documentation proposal at `b668f8ae1b489abf050c710fb52b3d3763af3ca7`. Its exact-head local gate passed 1,796 tests, zero skips and all ten checks, and its five PR workflow runs now report success. No review or inline thread is recorded. Keep M4-02 source work gated on independent review and integration of the proposal.

## Historical integration checkpoint - main #126 / G-02 reconciliation - 2026-11-30

`main` is `df2f157cc03f1bf6527caa4aed364da334ecde02` after the normal merge of PR #126 (MM-OPT). Its tree `0eceec9cdf927477ac92871b2237fb0bdd68562e` matches the validated PR head. The [PR evidence](https://github.com/GustavoMFDS/MirrorMind/pull/126#issuecomment-7288625888) records 12 successful checks and 51/51 differential matches; the [post-merge Python CI](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46493047167) passed 1,792 tests with three optional WorldKernel skips and 88.88% combined coverage. All nine observed post-merge checks succeeded. The owner exception to independent review applied only to #126; it does not extend to other PRs.

PR #125 (G-02) is reconciled locally with this main at merge commit `20f0d4c61c7d4f56521dd6c80d1e115fed09af3c`, preserving original PR head `aa09ab290b738fed99bcb3a5a258866c9444a9d9`. The focused `tests/unit/test_atomic_governed_publisher.py` suite passed 51 tests on that merge commit. This documentation descendant requires its own ten-check local gate before publication. No new hosted result is claimed for it; independent review and integration remain pending. The denied-COMMIT regression is test-only and does not establish crash or hardware durability or operational trust.

PR #122 remains separate and draft at observed head `19c220cdd95e77d36c69b80db6eeed3090cc1219`; reconciliation with the new main is pending. Preserve the existing resource-authorization and deployment boundaries.

Keep zero paid Actions spend and all protections, the B-01/B-02/B-04/B-05 restrictions, Census option B, and the no-reread/no-reacquisition boundary for UCI #352. No production readiness, empirical forecast, causal or action authority is implied.

## Historical integration checkpoint - main #126 and review queue - 2026-11-30

`main` is `df2f157cc03f1bf6527caa4aed364da334ecde02`, the normal merge of PR #126. This is the current baseline; historical receipts and hosted checks remain scoped to their named heads.

PR #122 is open as a draft at published head `58dc13ce33da05997b5e1c31a0c8f75a2b7322d2`, based on current main #126 `df2f157cc03f1bf6527caa4aed364da334ecde02`. Review and inline-thread queries found no submissions. The exact published head passed the schema-2 local gate: 1,809 tests, zero skips, all ten checks, and preserved checkout integrity; receipt SHA-256 `2FD12F2987726FED6C83D93FA98B4665D36B0D069681D1C59839350135C44B53` ([details](LOCAL_QUALITY_GATE.md)). This is local evidence, not review or merge approval.

The latest exact-head hosted diagnostic returned successful CodeQL and workflow-analysis jobs (`actions` and `python`); it returned no API test, quality, compatibility or documentation-catalog results. No conclusion is drawn about why those results are absent. GitHub's PR API reports `mergeable_state=dirty`, but the commit comparison says base #126 is an ancestor (14 commits ahead, zero behind), and local `git merge-tree` produced the same tree as the published head with exit code 0. Treat the API/merge-tree discrepancy as unresolved: keep draft and do not bypass checks or protections.

The prior published head `19c220c` and its old-base test/hosted results are historical; they do not validate this #126 descendant. Merge commit `b2485f16a2842794afbb37c72b53a4dbb4f7a855` preserves both parents.

PR #125 is open, non-draft and mergeable at exact head `8a892bb422404f65fac36a86cea96b3017b10353`, based on #126 main. Its five PR workflows succeeded. A distinct local candidate `8c4fcab96d06c6224789169a7ac6024b70ea73b6` preserves the PR ancestry and matches the remote head in source and tests; its five-document difference passed the full ten-check gate with 1,796 tests, zero skips, and all checks. Review and inline-thread queries are empty. This is candidate-specific local evidence, not an approval or merge.

PR #127 is an open, non-draft M4-01 documentation proposal at `598a9d5466464423b3030ed7afd2538d7dcfa94e`, based on #126. It selects synthetic maintenance as the reference domain, adds no runtime behavior, and passed its ten-check local gate (1,795 tests, zero skips). Review and inline-thread queries are empty. Keep M4-02 source work gated on independent review and acceptance of this proposal.

M1's synthetic retail CLI/API remains an experimental vertical path using fictional evidence, forecasts, policy comparison, optional pinned WorldKernel parity and DecisionTrace. It does not establish empirical accuracy, production readiness or action authorization. Keep the approved source and evaluation gates visible; do not acquire Census data or reread UCI #352.

B-01/B-02 remain data-rights, privacy and temporal-evaluation gates. Census is option B: wait for a release-specific archived artifact. B-04 keeps WorldKernel integration local, versioned and contract-bounded; do not edit the separate repository. B-05 blocks credentials, paid providers and external evaluation. B-08 preserves zero paid Actions spend and all repository protections. Successful exact-head workflows on #122 and #125 do not establish the current allowance or explain prior cancellations; no billing cause is inferred.

## Historical integration checkpoint - post-PR #124 - 2026-11-30

`main` is `201e0c89c24d0712afb7e0faaeea67218442a683`, the normal merge of PR #124, with parents `7b159bbbfcf605e02194e603f6f7f97608bfc87e` and `d0af790aeb1109a035330539411cf2312b7df86b`. It integrates isolated P6-INT-01 through INT-05 synthetic temporal-context, function and pooling estimators; code-bearing revision `707bcd6cb437f2ea1ae251e25a3c934399f2dcfb`.

The final PR candidate passed 1,765 tests, zero skips and six local checks; receipt SHA-256: `028FEBFACA9350DF1B55701DB3A793F489533FCCF1A755248CAAC3789C0A4967`. The PR records 12 successful hosted checks and two conditional skips for that head. The owner explicitly authorized a PR-specific exception to independent review; no independent approval is claimed. These are not post-merge results, empirical forecast evidence or model promotion.

P6 remains isolated synthetic research with no production caller, API or default. Its methods and limitations are covered by [context](CENSUS_TEMPORAL_CONTEXT.md), [functions](CENSUS_TEMPORAL_FUNCTIONS.md) and [pooling](CENSUS_TEMPORAL_POOL.md). P5-F found no universal winner and did not support lag-2 structure in the tested configuration. P3-C remains negative synthetic evidence with support and identifiability caveats. Preserve these findings.

M1's synthetic retail CLI/API is an experimental end-to-end path over fictional data. It composes evidence, a 28-day profile, policy comparison, optional pinned WorldKernel parity and DecisionTrace; late publication causes abstention. This is not empirical validation, production authorization or model promotion.

PR #66 is also integrated in `main`: its merge `4efba1e830f2836b6d4f9c9b4f5ed776126e55cc` preserves the reviewed PR #60, #61 and #64 heads. Independent post-merge verification confirmed the merged tree matches candidate `ed9dc38c3ffc900b1340f762c11c1ae4ecb56e9e` and passed 856 tests, zero skips, all six local checks and `ruff check examples` ([verification record](https://github.com/GustavoMFDS/MirrorMind/pull/66#issuecomment-7225707213)). This is local validation, not official CI. M2-01 retrieval remains experimental and caller-scoped; G-01 remains a read-only in-process responder; ENG-02 is example maintenance.

PR #122 is a separate open draft for the owner-selected OIDC boundary. Its last published head at the start of this documentation continuation was `87434e1363a447ec9554d7119687741e9fc500a8`, based on integrated main `201e0c89c24d0712afb7e0faaeea67218442a683`; sync commit `d5f75d2` preserves the previous PR head and main ancestry. That code head passed 1,779 tests, zero skips and six local checks; supplemental same-head coverage measured 89.23%, whole-package mypy passed 106 files, and strict retrieval mypy passed five. GitHub reported 11 successful checks, two conditional skips and one cancelled repository-quality job. Its log stopped during coverage at the declared 10-minute timeout after 1,776 passed and three optional WorldKernel skips; it contains no billing message. Review and inline-thread queries were empty.

The subsequent docs-only candidate at `32af56e` passed 1,779 tests, zero skips and all six local checks. Its first full attempt exposed a local Graphify index inside the documentation tree, which the atlas correctly rejected; the generated index was moved intact to ignored `results/` and the unchanged exact-head gate then passed. Receipt and reproduction details are in [LOCAL_QUALITY_GATE](LOCAL_QUALITY_GATE.md). This remains local evidence and does not replace hosted CI or independent review. Keep the PR draft and consult its live body for any later published head and exact-head diagnostics.

B-01/B-02 block approved real-source evidence and temporal evaluation. Census remains option B; do not acquire it or reread UCI #352. B-04 limits WorldKernel to a trusted local handler; B-05 blocks live-provider credentials and spend. B-08 preserves zero paid Actions spend and repository protections. No production readiness, causal claim, forecast promotion or action authorization follows.

Historical G-02 follow-up at the pre-#125 checkpoint was a review candidate on `codex/g02-fence-cas`, based on this main. It adds regression and learning material for a denied SQLite `COMMIT` after the existing signed-transition insert; it does not change the writer implementation or promote the experimental registry. The exact-head temporary local gate passed 1,766 tests, zero skips and all six checks with WorldKernel `0.0.1` installed from reviewed commit `9b133ef873f2b6a7206c9c5742d40df4fccdb04a`. This is local evidence, not official CI. Independent review remains pending. The behavior evidence is limited to the local rollback/reopen path, not OS crash recovery, hardware durability or an external authority.

## Historical integration checkpoint — pre-PR #121 main — 2026-11-29

## Historical integration checkpoint — post-PR #123 — 2026-11-29

`main` is `7b159bbbfcf605e02194e603f6f7f97608bfc87e`, the normal merge of PR #123, with first parent PR #121 merge `e1d8d2ace9a13a1fbd3a21472fae4f7d9484fd85` and second parent exact PR #123 head `bf6a091554aa4a623e693761b204bb6f269b9fa9`. PRs #119–#123 and #99 are integrated; earlier #52–#117 work is already represented in main.

PR #123's exact head passed the documented full local gate: 1,701 tests, zero skips and six checks using reviewed WorldKernel `0.0.1` at `9b133ef873f2b6a7206c9c5742d40df4fccdb04a`; receipt SHA-256 `3f74835d1af144c988128270687ebaa0c3f73de7bc20cd53324870bce50a5aa3`. Its native synthetic replay matched 144 paths, 144,144 PMFs and 112,896 scored evaluations, with maximum absolute probability error `1.2989609388114332e-14`; archive SHA-256 `d77cdabfa2c5104d1bc9dbbdb18ed173943a4431d3c60d3e6737a113b0acaf5`. The exact PR head had 12 successful official checks and two conditional skips. Local gate, replay and hosted checks are distinct, head-scoped evidence; none establishes empirical validity.

P5-F is synthetic research only: no universal winner was found, lag-2 structure was unsupported in the tested configuration, and the adaptive comparator showed no universal advantage. No model was promoted. P3-C remains a negative six-axis synthetic comparison with its support and identifiability caveats; neither study validates forecasts on real retail demand.

M1's synthetic CLI/API composes generated evidence, historical diagnostics, a 28-day profile, policy comparison and a versioned decision trace. The default path uses the test double; explicit local CLI selection invokes the pinned MirrorMind-owned WorldKernel policy handler. This is demonstrable end to end on generated evidence, but remains experimental. Approved-source evidence and empirical forecast/uncertainty remain blocked by B-01/B-02; broader engine isolation by B-04. Open draft PR #122 implements OIDC validation inside MirrorMind for two sensitive POST routes. Sync commit `b6cff703281265c2d91aa78507deac3058cfda04` has first parent `79ef167` and second parent main `7b159bb`, preserving both histories. It passed the full six-check local gate with 1,715 tests and zero skips, plus global and strict retrieval mypy; exact receipt details are in [LOCAL_QUALITY_GATE](LOCAL_QUALITY_GATE.md). Exact-head queries found no hosted workflow run, commit status, review or inline thread. Keep the PR draft for independent review; the live PR body is the source for any later exact head. Tenant resource ACLs, retrieval/tool authorization, durable job identity and real issuer/deployment acceptance remain open.

PR #99 / M2-05 remains integrated experimentally from exact head `f267d1e` at merge `f94296f`. M2-04 remains gated by B-05; M2-06 depends on approved M1F-03 evidence and M2-04. Keep Census option B, do not acquire Census data or reread UCI #352, preserve approved UCI caps/retention, spend zero on Actions and preserve repository protections. No production readiness, forecast promotion, causal or business-action authorization follows from these integrations.

## Historical checkpoint after PR #121 — 2026-11-29

`main` is `e1d8d2ace9a13a1fbd3a21472fae4f7d9484fd85`, a normal merge of PR #121. The merge has first parent PR #120 merge `ed21a16a06704f894caa7b241dc698ec0eb32591` and second parent PR #121 head `281e4937281cd0c37d0006fa75e0f65d3a9e90ea`. PR #119 and #120 are incorporated; PR #99 was integrated at `f94296f`. The previously consolidated #52–#117 work is already represented in main.

PR #121 reconciles the Issue #118 P3-C study with integrated P3/P4 evidence. Its exact head passed 1,656 local tests, zero skips and all six documented checks with reviewed WorldKernel `0.0.1` at `9b133ef873f2b6a7206c9c5742d40df4fccdb04a`. Receipt: `results/local-quality-gate-281e4937281cd0c37d0006fa75e0f65d3a9e90ea-p3c-final.json`, SHA-256 `A299FEF5CD87A8EF11E9F87EF9B82AEF4830E96023E16DE7BC1F59AB962038D`. The PR record reports 12 official checks successful and two expected conditional skips. Post-merge runs `46308050793`, `46308050820`, `46308050807` and `46308050815` each completed successfully. Local and hosted evidence remain separate.

The owner authorized this integration under a scoped exception after author-side technical review; no formal independent review was recorded. This governance fact does not change the evidence scope or scientific limits.

The P3-C result is a six-axis synthetic diagnostic and remains unpromoted. Its macro joint error exceeded the adaptive comparator. Review limitations: two-axis calls are outside the frozen prior's support, and opposite signed polarity is not separately identifiable under the symmetric prior. See the [P3-C protocol](changes/M1C_04_ISSUE_118_P3C.md) and [model card](model_cards/ISSUE_118_P3C_SYNTHETIC.md); no P3-F/P4 replay was repeated for this documentation/reconciliation increment.

PR #99 / M2-05 is integrated experimentally from exact head `f267d1e` at merge `f94296f`; the owner-authorized exception covered six documentation files and five approved official workflows, without a new local gate on that exact head. M2-04 remains gated by B-05, and M2-06 depends on approved M1F-03 evidence plus M2-04. For M3-01 the owner selected OIDC validation inside MirrorMind and authenticated-only sensitive POST routes. Draft PR #122 contains a strict configured JWT verifier, signed tenant/scope policy and generated-key/JWKS regressions. Exact published head `17be3b5c0c0049f68f6b2eb45b6b4a6a0a3f646d` passed the full local gate: 1,670 tests, zero skips and six checks; the PR record reports 12 official checks successful and two conditional skips. The current review/thread query returned no submissions. This is validation evidence, not approval; keep #122 draft and require a fresh exact-head gate after any later commit. Retrieval/tool service boundaries and real provider/deployment acceptance remain open.

Keep the no-acquisition/no-UCI-reread boundary, existing retention and caps,
zero paid Actions spend, required checks and branch protections. Census
release identity, rights and temporal evaluation remain separate gates.
No production readiness, forecast promotion, causal or action authorization.

P3-F native replay matched 72 paths, 288 origins and 2,592 scores;
P4-D native replay matched 36 paths, 432 horizon queries and 4,320 scores
at the recorded core revisions. P4-E has 576 replicates and negative
recovery evidence; its custom-output linkage and typing corrections
passed the relevant checks. No universal winner or empirical validation.
P3-C has worse macro joint error than its adaptive comparator and
remains research-only.

Historical checkpoint text is preserved in parent commits `ed21a16a06704f894caa7b241dc698ec0eb32591` and `d31405a3f3915b211edd9118eeab58a186af2c67`.

Census is option B: wait for a release-specific archived artifact. Do not acquire Census data, revisit the current-named workbook URL, reread the UCI snapshot, or widen the UCI group cap. B-02 temporal availability and empirical evaluation remain open. B-08 retains the zero-paid-spend and protections constraints; local receipts are not CI evidence, and no shared-workstation runner or verifier change is authorized.

All older checkpoint sections below are historical, including their then-current queue and review instructions; they do not override this record or current GitHub state.

## Historical Current reconciled state — 2026-11-29

The M1C-04 research queue is a conflict-free ancestry chain: #110
`ce9eb9f` → #111 `0837d80` → #112 `d51378d` → #113 `f93f41e`.
The #110 Markdown table correction was propagated to descendants without
duplicating or losing feature commits. All remain open, draft, and mergeable;
none was merged. Main remains `843fc5f4ea8310947f2626f486561de56401f3e2`.

| PR | Exact head (base) | Exact local gate | Replay |
| --- | --- | --- | --- |
| #110 | `ce9eb9fcb47cf9e00b0cc33c82535c0bacf3d7f1` (#109 `3f3b83aad936a07044c6cc3671b9fe420ba9b772`) | 1,480 passed, zero skips, six checks | Observatory and timeline replay; lab default deterministic |
| #111 | `0837d80d783d6cd84d4b39fb5e08e223ffca7941` (#110 `ce9eb9f`) | 1,486 passed, zero skips, six checks | Hypotheses and WO-08: REPLAY MATCH |
| #112 | `d51378dcc4353d91f52cc693f435290873d5f3d7` (#111 `0837d80`) | 1,497 passed, zero skips, six checks | Shared innovations: REPLAY MATCH |
| #113 | `f93f41ec2926c864ab9d75a0cb841ca38c5518b8` (#112 `d51378d`) | 1,508 passed, zero skips, six checks | Partitions: REPLAY MATCH |

Each gate used reviewed WorldKernel `0.0.1` and emitted one existing
Starlette/httpx deprecation warning. See [LOCAL_QUALITY_GATE](LOCAL_QUALITY_GATE.md)
and each live PR for receipts, hashes, and reproduction commands. Exact-head
reviews and inline threads are absent. No hosted runs/statuses exist because
the `pull_request` workflows target `main` while these PRs target parent
branches. Missing runs are expected from the filter, not successful CI or
billing evidence. Independent review and the topological integration decision
remain pending.

The recorded M2-05 PR #99 checkpoint was exact published head b07441057a890be078fbf63e7681f9ad911f7ffa, based on main 843fc5f4ea8310947f2626f486561de56401f3e2. The clock-fix seam preserves local fence expiry enforcement. The docs-only follow-up reconciled source-approval and engineering status records. Its local six-check gate passed 1,032 tests, zero skips with reviewed WorldKernel 0.0.1; receipt SHA-256 932F53F2DF9645C8B62802E18570CD4C7D3A42085BADF0CFDE1B5A2BC25F887D.

Five PR-triggered GitHub Actions runs were observed for this exact head: [Python API CI](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46213515869) (test and Python 3.12/3.13 compatibility succeeded), [repository quality](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46213515892) (package, quality and container-smoke succeeded), [engineering documentation catalog](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46213515893) (symbol-catalog succeeded), [research maintenance](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46213515867) (benchmark succeeded; release-rehearsal skipped), and [public portfolio site](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46213515894) (build-site succeeded; deploy and artifact-upload step skipped). The combined-status query returned no entries; review and inline-thread queries were empty. This evidence is scoped to b074410. Query the live PR for any later head and keep it open pending independent review.

The docs-only reconciliation candidate 47bacc6c062649e1b8666be78dd3f86738757a69 was separately gated before publication: 1,032 tests, zero skips, all six checks, reviewed WorldKernel 0.0.1. Pytest took 43.58 seconds with one existing Starlette/httpx warning. Receipt SHA-256 0B959FAB577AA4BF203913E5B15970CDF1FDB789D481A1976C32EE31BFD58B36; the current PR head and hosted status must be verified live.

At the pre-refresh checkpoint, PR #99 was open, non-draft and mergeable at
exact head `eb6b7aa490a0a1ed63d5bf481659a1402a0d6238` against main
`843fc5f4ea8310947f2626f486561de56401f3e2`. Its exact local six-check gate
passed 1,032 tests, zero skips, with receipt SHA-256
`810C0B8D45B3FF82DAF737CBF1C71CD1E386F021690AFD1FC8BF7D50A9AF4E87`.
Five official PR workflows completed on merge ref
`35801cc36b6b65a3981c7385b5a0edf6992c2bc0`: Python API CI, repository
quality, engineering documentation catalog, public portfolio and research
maintenance. All executed jobs succeeded; `deploy` and `release-rehearsal`
were conditionally skipped. The combined-status endpoint returned no legacy
records. No independent review or inline thread was found. These results apply
only to `eb6b7aa` and do not imply review approval or integration. The live PR
body is authoritative for any later documentation-only head.

## Historical pre-reconciliation research-stack checkpoint — PR #113 head `e9780bce`

The cumulative M1C-04 synthetic stack head
`e9780bcec355c5bae08952c06bd13361eed6f20b` (PR #113, based on PR #112) was
checked in a detached disposable worktree. The full local six-check gate passed
1,508 tests, zero skips and all six verifiers, with WorldKernel `0.0.1` from
reviewed commit `9b133ef873f2b6a7206c9c5742d40df4fccdb04a`. Receipt:
`results/local-quality-gate-pr113-e9780bcec355c5bae08952c06bd13361eed6f20b-workspace.json`
(SHA-256 `441D3D19F14DE4E787797AC0E03F32C193CECF2F93153080D99E0A03C57A19F8`).

The separate fixed-seed research CLI generated a synthetic report with embedded
protocol digest `b6459e975d29fecd723ced4d45d1baa8d73df835be41308e58112c46291e6dcb`
and artifact SHA-256
`9ADB95820FEDB340DCF07B135C87D747B3CAE5EB63606A2DB2FB4577CB1F127F`. Running
the CLI's independent `--verify` replay returned `REPLAY MATCH`. This experiment
is a conditional one-step partition comparison only; its result did not
consistently outperform the single-factor baseline, and the implementation
explicitly denies model promotion, causal identification, forecast eligibility
and action authority. No external dataset was read.

The PR remains open, draft, mergeable and stacked on #112. Fresh exact-head
queries found no independent review, inline thread, workflow run or combined
status. The current `pull_request` workflows target `main`, so this parent-
branch PR receives no runs under their present filters; absence is not CI
success and does not establish a billing cause. See the exact commands and
receipt in [LOCAL_QUALITY_GATE](LOCAL_QUALITY_GATE.md). Review and the separate
topological integration decision remain necessary.

The parent #112 head `6814ce95ad23bdaaf6f3924cb22be5670bb9fe60` was also
independently gated in its own detached worktree: 1,497 tests, zero skips and
all six checks with WorldKernel at the reviewed pin. Its fixed-seed synthetic
report matched digest
`d1ee5add618a8ce97248f0a69c5cff7960a0060626f9bef23e5e38ec6084a1a6`; independent
`--verify` returned `REPLAY MATCH`. No external data was read. The exact GitHub
query found no reviews, threads, workflows, check-runs or combined statuses;
#112 remains draft and unmerged. See its live PR body and the local receipt in
[LOCAL_QUALITY_GATE](LOCAL_QUALITY_GATE.md).

Ancestor PR #111 head `d0aa96d12b4fea619592abc71f3eda0ffaaa8987` was
independently gated in a separate detached worktree after its descendants were
reproduced: 1,486 tests, zero skips and all six checks with the same reviewed
WorldKernel pin. The matched-hypotheses report verified with digest
`81007efa825ec95cb1125ee7c19704ce74f7f42264a46013fec69db6ffbaed33`; the
locked WO-08 report verified with digest
`36c3b3aa21b0d67ac545aaadcc435b2bed2ffe8a3e767ee408382aa747f2dc6f`. Both
canonical replays returned `REPLAY MATCH`. Exact GitHub queries found no
reviews, threads, workflows, check-runs or combined statuses. PR #111 remains
open and draft; its validation does not transfer to other stack heads. See
[LOCAL_QUALITY_GATE](LOCAL_QUALITY_GATE.md) and the live PR body for the
receipt, artifact hashes and reproduction commands.

## Historical PR #99 documentation checkpoint — `520db4e`

PR #99 was open, non-draft and mergeable at exact head
`520db4e57e6a1de4334a8aff5e6a1c299e1ddca5`, against main
`843fc5f4ea8310947f2626f486561de56401f3e2`. Its full local gate passed 1,032
tests, zero skips and all six checks with the reviewed WorldKernel pin. Six
official workflows completed on merge ref
`afdf9cc1796fc21b5ef001a696d7dc9fccb71bd1` with 12 successes and two
workflow-conditional skips; none failed or remained pending. No independent
review or inline thread was found. These results apply only to this SHA and
merge ref; the live PR body records any later published head.

## PR #99 prior hosted checkpoint — exact head `1a27786`

PR #99 is open, non-draft and mergeable at exact head
`1a27786ae9a23228b25060713c3eca04dc13a1dd`, against main
`843fc5f4ea8310947f2626f486561de56401f3e2`. Its documentation-only update
passed the complete local gate: 1,032 tests, zero skips and all six checks with
the reviewed WorldKernel pin. Five hosted workflows succeeded on merge ref
`cb182fb00950bbb161d185473b5dc64a486e3e71`; two workflow-conditional jobs were
skipped. Hosted pytest reports 1,029 passed and three optional WorldKernel
skips because the dependency was not installed on that runner. The exact
receipt, run links and scope limits are in [LOCAL_QUALITY_GATE](LOCAL_QUALITY_GATE.md).
No independent review or inline thread was found; keep the PR open pending
review and the separate integration decision.

The following local documentation checkpoint
`5f22d7e44efc3d7091e060fe200bbc80ee9fcbdf` passed the exact six-check local
gate: 1,032 tests, zero skips and all checks with the reviewed WorldKernel pin.
Its receipt SHA-256 is
`B1C2A6C22BE1F1CDF6530192AF434BAE3A94387A074B49CFBBE3A6666F4C30DE`. A
restricted-sandbox attempt was interrupted after remaining silent for over
100 seconds; the unchanged command passed in the authorized local environment
with loopback available. No official check result transfers from `1a27786`.
The final documentation-only descendant was gated separately before
publication. The live PR body records its exact published head, local receipt
and current GitHub query; hosted evidence above applies only to `1a27786`.

## Historical PR #99 candidate snapshot — exact head `5fa49d6`

At the last remote query before this documentation-only refresh, PR #99 was at
`5fa49d63c0dcf99b11192ded84feac0a9df35288`, based on `main`
`843fc5f4ea8310947f2626f486561de56401f3e2`; GitHub reports it open,
non-draft and mergeable. The two commits after `c194821` only reconcile
documentation and validation evidence; the M2-05 code did not change. The
complete local gate passed 1,032 tests, zero skips and all six checks with
WorldKernel `0.0.1` from reviewed commit
`9b133ef873f2b6a7206c9c5742d40df4fccdb04a`. Its receipt is in
[LOCAL_QUALITY_GATE](LOCAL_QUALITY_GATE.md).

Five hosted pull-request workflows completed successfully on the exact merge
ref; all executed jobs passed, with only the conditional deploy and release
rehearsal jobs skipped. Hosted pytest reported 1,029 passed and three optional
WorldKernel skips because the package was absent on that runner. No review
submission or thread is present on #99; current review/thread queries also
returned none for #93–#98 and #100–#113. The PR remains pending independent
review. These check results do not constitute approval or merge authorization.
This SHA-specific snapshot is superseded by any later PR head; the live PR body
records the latest publication and validation state.

## Historical baseline after PR #92 - 2026-11-28

Remote `main` is `843fc5f4ea8310947f2626f486561de56401f3e2`, the normal merge
of PR #92. PRs #87–#92 are integrated; #87 delivers the
bounded M2-03 orchestration correction at merge commit
`45a84d2a4528755a88fccf8d766b5ef18518b9d8`. Earlier local and hosted results
remain scoped to their recorded PR heads. The complete six-check local gate
has now passed on exact integrated `main` SHA
`843fc5f4ea8310947f2626f486561de56401f3e2`: 1,027 tests, zero skips, Ruff,
catalog, atlas, evidence and capabilities. WorldKernel `0.0.1` came from
reviewed source commit `9b133ef873f2b6a7206c9c5742d40df4fccdb04a`. Receipt:
`results/local-quality-gate-main-843fc5f4ea8310947f2626f486561de56401f3e2-workspace.json`.
One existing Starlette/httpx deprecation warning appeared. This is local
validation, not official Actions.

## Historical candidate — PR #99 exact head `c194821`

PR #99 is open, non-draft and mergeable against the current `main` at
documentation-only head `c194821ccff27d10d569e24b33bb1d9d6a52600e`. Its exact
head passed the complete local gate: 1,032 tests, zero skips and all six
checks, with WorldKernel `0.0.1` from reviewed commit
`9b133ef873f2b6a7206c9c5742d40df4fccdb04a`. The receipt is recorded in
[LOCAL_QUALITY_GATE](LOCAL_QUALITY_GATE.md). Five hosted PR workflows had all
executed jobs succeed on merge ref `dafde3a4584b81268d38ce12e4d892bc690c774c`;
`deploy` and `release-rehearsal` were conditional skips. Hosted pytest reports
1,029 passed, three optional WorldKernel skips because the package was not
installed on that runner, and one existing Starlette deprecation warning.
The live PR is mergeable, but current review and thread queries found no
independent review; no merge is claimed or performed. PR #93 also remains open
without a review submission or inline thread in the current query. Preserve
the separate topological integration decision for the research stack.

After that remote query, the local PR #99 branch added documentation-only
checkpoint `c48ea7deeda9f29c282b582227a0bd9fea1b3d85`. Its complete local gate
passed 1,032 tests, zero skips and all six checks, with WorldKernel at the
reviewed source commit; receipt and sandbox attempt boundaries are recorded
in [LOCAL_QUALITY_GATE](LOCAL_QUALITY_GATE.md). This checkpoint did not change
code or tests. The official workflow result above applies to `c194821` only;
the live PR body is authoritative for any later published head and checks.

The current local candidate is
`codex/m2-05-usable-decision-workflow-20261128`, based on `843fc5f` through
ancestry-preserving merges. Its M2-05 change request is
[M2_05_LOCAL_DECISION_REPORT](changes/M2_05_LOCAL_DECISION_REPORT.md).
Implementation reuses M1F-02 and M2-03: default offline HTML keeps the exact
M1 payload; explicit `--agent-preview` adds matching bounded inputs, fixed
tool receipts and an untrusted digest-linked draft. An incomplete-history
request renders abstention and sanitized `tool_failed`. No API route, live
provider, persistence, data source or authorization is added. Capability
labels remain experimental. Feature commit
`2d592bd50b15c3b0d463c94e58a70be78553e8a6` passed the complete local gate:
1,032 tests, zero skips and all six checks, with the exact WorldKernel pin.
The receipt is
`results/local-quality-gate-2d592bd50b15c3b0d463c94e58a70be78553e8a6-workspace.json`.
That SHA had one existing Starlette/httpx deprecation warning. A sandboxed
attempt timed out in `test_health` because the Windows Proactor loopback
socketpair blocked inside the restricted sandbox; the unchanged isolated test
and full gate passed with loopback available. This is local environment
evidence, not official Actions. Any later documentation commit needs its own
exact-head gate before publication; the final PR body carries the published
SHA and receipt.
PR #99 is open against `main`, mergeable and ready for independent review.
Previous exact head `94f0850d17a01e76fb1b97ec96cfcdf35c2c05fc` passed the
complete local gate: 1,032 tests, zero skips and all six checks. Its official
exact-head query returned 12 successes and two conditional skips. The live
PR body is authoritative for the current head, receipt and checks.
Immediately before the status refresh commit, its code head was
`b8695a37ccb8ec68aebc75003f5d3c0ed3879e5b`; that exact SHA passed 1,032 tests,
zero skips, all six local checks and the documented CLI smoke. The status
commits `4fa243b654c96e928ea480bd9ee25b4d5157eddc` and
`34141eba0d4ea6b76b06fdce57a89afddd6743de` and recorded PR #99 head
`82962e06e7d76f901092721a32742f59b261cef7` also passed 1,032 tests, zero skips
and all six local checks. The #829 receipt is historical:
`results/local-quality-gate-82962e06e7d76f901092721a32742f59b261cef7-workspace.json`.
The later exact #99 head `94f0850d17a01e76fb1b97ec96cfcdf35c2c05fc` passed
1,032 tests, zero skips and all six checks. Its query returned 14 check-runs:
12 successes and two workflow-conditional skips (`deploy` and
`release-rehearsal`), with no failures or pending checks. These results apply
only to their named SHAs. Later status-only commits `53f12b0` and `1d653ac`
also passed the exact local gate: 1,032 tests, zero skips, and all six checks.
The exact GitHub query for `1d653ac` returned zero workflow runs and combined
statuses at that time; no official CI pass is claimed for that head. The
PR #99 was at head `7ceda9c5811b8f220f955501478d0539a9be1e56` when that
workflow query ran, based on
`main` at `843fc5f4ea8310947f2626f486561de56401f3e2`. A later query returned
five pull-request workflows on hosted runners, testing merge ref
`271bcd4d832f48cd5a371a3ef4a0c9bf26a4c2f5`: Python API CI, repository
quality, engineering documentation catalog, public portfolio site, and
research maintenance. All executed jobs succeeded; deploy and release
rehearsal were skipped by workflow conditions. The Python API log reports
1,029 passed, three optional WorldKernel tests skipped because the package
was absent from that hosted job, and one existing Starlette warning. The
exact-head local gate receipt separately records six passing checks with the
reviewed WorldKernel installed. The combined-status endpoint returned no
legacy status records; it does not negate the workflow records. No inference
about billing or historical pre-start failures follows. See [B-08](BLOCKERS.md)
and [LOCAL_QUALITY_GATE](LOCAL_QUALITY_GATE.md) for exact evidence. The
subsequent documentation-only local commit `47ac2d6759208998315e1a7554895741e0a898fe`
also passed the full gate: 1,032 tests, zero skips and all six checks with
the reviewed WorldKernel pin. Receipt:
`results/local-quality-gate-47ac2d6759208998315e1a7554895741e0a898fe-workspace.json`.

B-08 assessment: this repository is public. Historical checks for prior exact
PR #99 head `4e07b33` executed on GitHub-hosted runners; GitHub documents
standard hosted runners as free for public repositories. The later exact head
`1d653ac` had no workflow runs or combined statuses at query time, while
the queried `7ceda9c` head has the five hosted workflows recorded above. Neither
observation explains historical pre-start failures or discloses account
allowance. Self-hosted runners are not
a safe replacement for public pull-request code: GitHub warns that untrusted
workflow code can persistently compromise a host. No runner, workflow, check,
protection or spending setting changed; see [B-08](BLOCKERS.md).

The open synthetic research stack now contains #93–#98 and #100–#113:
twenty open PRs in ancestry order. #93 is ready for review; its descendants
await review. #99 remains a separate M2-05 PR.
The previous timeline query for #93–#109 and current queries for #110–#113
found no comments or submissions. Earlier exact
tree gates independently passed on #98 and #100; #111–#113 have now
independently passed their exact six-check local gates and synthetic replays as
recorded above. PR bodies for #101–#110 report local gates not independently
reproduced in this checkpoint. #93 has 12
official successes and two conditional skips; the live PR body records #99's
current exact head and hosted-check state. Descendants target parent feature
branches, while repository `pull_request` workflows filter target branch
`main`; exact #104–#109 queries returned no workflow runs and current #110–#113
queries returned no runs or combined statuses. This routing explains absent
runs, not historical pre-start failures or account allowance.

The chain extends fictional probability, temporal, modular and counterfactual
experiments. It adds no source acquisition, real-data evaluation or M1
production capability. Stop extending it; preserve drafts and ancestry until
independent review and a separate topological owner decision. Do not treat
local PR-body claims or absent checks as review or validation.

The full local gate passed on the exact remote #98 tree
`dda5ebd9ca82cd0b2bbc2b6eec4e330afa3710e1` (1,116 tests, zero skips, six
checks) and the integrated #100 tree
`6df9d110c05fb8238d1d0270abcd835c46396b0c` (1,162 tests, zero skips, six
checks). Both runs used scratch commits with matching tree IDs, not the
published commit IDs; local-only receipts are
`results/local-quality-gate-pr98-tree-dda5ebd9ca82cd0b2bbc2b6eec4e330afa3710e1.json`
and
`results/local-quality-gate-pr100-tree-6df9d110c05fb8238d1d0270abcd835c46396b0c.json`.
These are local tree-equivalent results, not official CI or independent
review. Keep the stack synthetic and
do not integrate without the separate review/decision. B-01/B-02 still block
real-source bytes and empirical claims. PRs #60 and #61 are already merged;
do not replay their commits.

The user-approved UCI #352 local reader profile remains tightly scoped. The
MM-024 classification is implemented and its synthetic regression set passed
11 tests: six-digit IDs process normally, exact uppercase `C` plus six digits
means cancellation, other single ASCII-letter prefixes are excluded under one
aggregate class, and other forms fail closed. The earlier attempt already
excluded those rows before aggregation and exceeded the 250,000 product-day
group ceiling; no complete projection or metrics exist. A focused rerun of
four synthetic regression functions collected 18 cases and passed; no private
source was reread. Do not retry, chunk,
sample or expand the cap. Delete the private snapshot by `2026-12-26`.
B-01/B-02 still gate Census/ALFRED source bytes and empirical temporal claims;
B-04 remains a separate WorldKernel production-isolation gate.

Metadata review identifies CB26-181, the October 2026 Advance MARTS release
published November 17. Its official “Advance Monthly Retail Trade Report
Tables” link resolves to [`marts_current.xlsx`](https://www.census.gov/retail/marts/www/marts_current.xlsx).
A HEAD-only request returned Excel MIME type and Last-Modified
`2026-11-17T13:30:10Z`, with no ETag or Content-Length; no body was requested
or received. The current-named endpoint does not prove an immutable release
pin. No Census/FRED/ALFRED file, API value or credential was acquired. The
landing page displayed headline values incidentally; none was transcribed,
copied or used. Owner decision remains: authorize one guarded, schema-only
capture or wait for a release-specific archive artifact. No numeric parsing or
evaluation is permitted at this stage; later processing requires separate
rights and owner approval. FRED/ALFRED remains excluded under current terms.
See the [Census vintage protocol](CENSUS_ALFRED_VINTAGE_PROTOCOL.md).

Historical continuation text below records the pre-#87-merge baseline and
must not be read as current PR or branch status.

## Historical pre-#87 review reconciliation - 2026-11-28

Remote `main` is `00e6cf11ac05a94055242573fd3cfc18086bad10`, merged through
PR #88 as a direct child
of `d41e661d298255957979779691c2f9f4dbf36461`. Its change is limited to the
cryptography 50 dependency constraints, public lock and related supply-chain
documentation. The exact commit has 11 completed GitHub check-runs, all
successful; those results apply only to `00e6cf1`. PR #87 was open and
unmerged at published head `48fc51d` when synchronization began. The local
M2-03 branch now includes `main` through ancestry-preserving merge
`66b591317b375a270b5d0ed682c94e161d52a956`, with no conflicts. The full local
six-check gate on that exact merge commit passed 1,014 tests, zero skips and
all six checks. Receipt:
`results/local-quality-gate-66b591317b375a270b5d0ed682c94e161d52a956-workspace.json`.

The restricted-sandbox attempt at `66b5913` stalled in the API `TestClient`
startup and was interrupted before its timeout; it emitted no receipt and is
not counted as a gate result. The same clean SHA passed unchanged in the
authorized local environment with loopback access in 34.21 seconds. One
existing Starlette/httpx deprecation warning remains. This matches the known
Windows sandbox limitation in [B-07](BLOCKERS.md). That `66b5913` receipt was
created while the local venv still had `cryptography 46.0.7`. The venv has now
been aligned to the synchronized `50.0.0` dependency. Do not reuse the earlier
receipt as evidence for that runtime; the live PR body holds the exact
documentation-inclusive receipt and current PR check status. The exact-main
checks on `00e6cf1` are separate evidence. Recheck after any later push. See
[LOCAL_QUALITY_GATE](LOCAL_QUALITY_GATE.md) and [B-08](BLOCKERS.md).

M2-03 remains bounded to a typed local registry, fixed fictional retrieval
and decision tools, and a scripted provider test double. The provider cannot
author forecasts, simulations, writes or business actions; no live provider,
route, persistence or authenticated identity is present. The prior published
head `b931bbe2279dd0865f535e0f56e5165ed402ef96` passed the local gate with
1,014 tests and zero skips; 12 of 14 exact-head official check-runs succeeded
and `deploy` plus `release-rehearsal` were skipped by conditions. Independent
review reproduced Pydantic `model_copy(update=...)` bypasses in nested
provider turns. Correction commit `48e7efe98aae2df3811302fbf7875a2bd8a48dc4`
revalidates each exact turn from plain data before dispatch or draft handling,
with regressions for malformed fields, invariants and missing payloads. Its
full local gate passed 1,019 tests, zero skips and six checks. Current
published SHA and official check-run state are recorded in the live PR #87;
independent re-review remains pending. Local
Docker remains unavailable. Never transfer evidence between SHAs.

The bounded UCI reader and MM-024 classification are already implemented in
main with synthetic regressions. The approved source call stopped above the
250,000 product-day group limit without returning a projection, complete
exclusion counts or metrics. The owner's MM-024 clarification preserves exact
six-digit identifiers, treats only uppercase `C` plus six digits as
cancellation, and excludes other one-letter ASCII prefixes before sales
aggregation under one aggregate category. It changes exclusion labels, not
accepted rows or group cardinality. Do not chunk, sample, reread or raise the
cap. Preserve the local snapshot deletion deadline `2026-12-26`. B-01/B-02
still gate empirical and point-in-time claims; B-04 remains open for broad
service isolation and deployment acceptance.

The MM-024 documentation-only candidate was merged through
[PR #78](https://github.com/GustavoMFDS/MirrorMind/pull/78) at
`291562a5e5358f2ed8327ba611737a33511e2fc9`; its final head was
`8c8f8627a7162cb766a70d264569d3fcc2d442c8`. That exact head passed the local
gate (968 tests, zero skips, six checks) and six observed official jobs in
three workflows: documentation catalog
([46072345590](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46072345590)),
Python API test/compatibility
([46072345631](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46072345631)),
and repository quality/package
([46072345603](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46072345603)).
Combined-status queries for the #78 head, merge commit and current main
returned no entries; the PR workflow runs are scoped to the PR head only. This
increment changes no parser contract and did not reread the private workbook.
Its exact local receipt is
`results/local-quality-gate-8c8f8627a7162cb766a70d264569d3fcc2d442c8.json`.
PR #82 has since integrated M2-02's fictional/offline retrieval evaluator into
main. Continue on the separate M2-03 orchestration slice and other existing
G-02 criteria without claiming production retrieval or real-source quality.

PR #79 merged at `5100ebf42265e01b65856e7ba91b659ff1b487c7`. Its exact head
`b5c1bcc3dff7106e2f370c648c836b3251b17f45` passed 970 tests, zero skips and
six local checks; seven observed GitHub Actions jobs succeeded, with the
main-only deployment job skipped. PR #80 merged normally at
`7efced55a6821bb1de84190eab5ab3db654da4b8`. Its exact head
`e6a28acd5cf0470c8d8628d6ee5957f3815d3f67` passed 976 tests, zero skips and
six local checks. Five PR workflows were observed: eight jobs succeeded and
the main-only Pages deployment and release-rehearsal jobs were skipped by
their conditions. The release rehearsal only prepares a synthetic bundle;
no tag or release is created. Combined-status queries for merge commits
`5100ebf` and `7efced5`, including then-current `main` `7efced5`, returned no
entries; keep PR-head evidence scoped to those heads. See
[LOCAL_QUALITY_GATE](LOCAL_QUALITY_GATE.md) for run links and timestamps.

PR #81 / REX-15 merged normally at `10b94c9d7b01bc7072a18d8124cbc8090a6b1925`.
Its exact head `41e6db8618a00c93f3a00ca6638ed96ab623dcbc` passed 977 tests,
zero skips and six local checks; nine applicable jobs succeeded across five
official workflows, including package and non-root container smoke, with
main-only deployment and release rehearsal skipped. Local Docker was
unavailable for that authoring run, so only the official CI container-smoke
job is evidence. Combined-status queries for the exact PR head and merge SHA
returned no individual entries.

**Current main:** `d41e661d298255957979779691c2f9f4dbf36461`, after PR #82 merged
normally at `c31ecd6dbf3f68be8726bdba2b23a813226c2618`. PR #52–#59 remain
incorporated through #62; #60/#61/#64 through #66; Census #63 through #67;
PRs #68–#81 through their existing merges, including MM-024 (#78), the curated
portfolio/index (#79), synthetic benchmarks/read-only release preparation
(#80), and developer onboarding/container smoke (#81). PR #82 adds the bounded
fictional M2-02 retrieval evaluator. The later `128c266` commit reduces typing
debt and establishes a public coverage floor; `c8b93da` locks public
development dependencies and narrows evaluation types. Commit `d41e661` closes
remaining package typing diagnostics and adds whole-package typing to the
quality workflow; no exact-current-main check result is asserted here.
WorldKernel and dataset terms remain separate. No combined-status or exact-main
gate result is inferred from PR-head checks.
The exact #62 post-merge receipt and review remain in
[comments 7181452369](https://github.com/GustavoMFDS/MirrorMind/pull/62#issuecomment-7181452369)
and [7181477141](https://github.com/GustavoMFDS/MirrorMind/pull/62#issuecomment-7181477141).

| Review item | Current exact state | Limits |
| --- | --- | --- |
| PRs #60, #61, #64 | Closed as merged through PR #66; main ancestry preserved at `4efba1e830f2836b6d4f9c9b4f5ed776126e55cc`. The combined local gate passed 856 tests, zero skips, six checks and examples Ruff. | Retrieval remains experimental and caller scope is not authenticated identity; responder is in-process only; ENG-02 is example lint maintenance. |
| PR #63 | Closed as merged through PR #67 at `858211d6f87d483d151013205bc5737cb4585ed2`; exact combined local gate passed 904 tests, zero skips and six checks. | Synthetic Census evaluator only; no Census/ALFRED source bytes, API responses or credentials; no empirical result. |
| PR #65 | Closed as merged at `51c90d2601b2fba16b03a13a8723df0a54437d92`; exact integrated main passed 968 local tests, zero skips and six checks. | Reader accepted within bounded synthetic scope. UCI attempt remains stopped above 250,000 groups; no projection or metric. Preserve `2026-12-26` deletion deadline. |
| PR #77 | Closed as merged at `540c47411898cc820ac651c19430017ecd8c20fe`; nine official contexts succeeded on exact reviewed head `df7c450`. | Quality checks measure public coverage, strict retrieval typing and packaging. No release upload, private dependency change, empirical result or production readiness. |
| PR #78 (MM-024 UCI documentation) | Merged normally at `291562a`; final head `8c8f862` passed 968 tests, zero skips, six local checks and six observed official jobs. Existing MM-022 code and synthetic tests implement the approved classification. | No empirical UCI metric: the approved call stopped above the 250,000-group ceiling. Keep source-processing stop and deletion deadline. |
| PR #79 / REX-11/12 | Merged normally at `5100ebf`; exact head `b5c1bcc` passed 970 tests, six local checks and seven observed successful workflow jobs; guarded deployment was skipped. | Static site and curated index only; no live model, source processing or automatic deployment. |
| PR #80 / REX-13/14 | Merged normally at `7efced5`; exact head `e6a28ac` passed 976 tests, six local checks and eight observed successful jobs across five workflows; two guarded main-only jobs were skipped. | Synthetic timing only; release bundle is non-authorizing preparation. No tag, release or production benchmark claim. |
| PR #81 / REX-15 | Merged normally at `10b94c9`; exact head `41e6db8` passed 977 tests, six local checks and nine applicable official jobs across five workflows. Deployment and release rehearsal were skipped by conditions. | Public onboarding and CI container smoke only; no claim of local Docker validation or production deployment. |
| PR #82 / M2-02 retrieval evaluation | Merged normally at `c31ecd6` into current main. Exact PR head `f6fa2ed` passed 989 local tests, zero skips and six checks; 12 official exact-head checks passed, with deploy and release rehearsal skipped by conditions. | Evidence is scoped to the PR head. Synthetic retrieval remains experimental; no live source or production retrieval claim. |
| PR #88 / cryptography 50 lock | Merged at `00e6cf11ac05a94055242573fd3cfc18086bad10`; 11 completed exact-SHA official check-runs succeeded. | Updates public dependency constraints and lock; does not infer account billing state or explain historical pre-start failures. |
| M2-03 bounded tool orchestration / [PR #87](https://github.com/GustavoMFDS/MirrorMind/pull/87) | The ancestry-synced branch includes `main` `00e6cf1` through merge `66b5913`. Commit `48e7efe` fixes the nested Pydantic `model_copy(update=...)` bypass. | Exact correction commit passed 1,019 tests, zero skips and six local checks. Current published SHA and official checks are in the live PR; independent re-review remains pending. Provider is scripted; tools are fixed/fictional. No route, persistence or action authority. |

Metadata-first Census due diligence on 2026-11-27 proposes direct MARTS
original release files for one verified national seasonally adjusted
retail-and-food-services total. Exact table, unit and methodology edition
must be checked before use; the annual-revision index spans January 1992
through August 2026 but does not prove complete first-release vintages. The
official schedule gives 8:30 a.m. for advance sales without stating a timezone
in its table; any unorderable same-day correction must remain ambiguous.
Census documents the April 2025 removal of nonemployers, so methodology and
coverage comparability must be reviewed before pooling outcomes.

The [Census citation guidance](https://www.census.gov/about/policies/citation.html)
supports attribution when deriving estimates from disseminated tables and
assigns analytical conclusions to the analyst. Its [research transparency
policy](https://www2.census.gov/foia/ds_policies/ds027.pdf) states that works
created by Census employees generally are not subject to U.S. copyright, with
foreign and non-Census creator exceptions. These are general policy statements,
not file-specific clearance for MARTS release artifacts. The source proposal
now distinguishes project-scope approval from artifact-rights review; see the
[Census/ALFRED protocol](CENSUS_ALFRED_VINTAGE_PROTOCOL.md). No Census file
was downloaded into the workspace or pilot store. Search previews incidentally
displayed published aggregate values; none was retained or used in evaluation.

Current FRED Services terms apply to ALFRED and the API, prohibit storage,
caching or archiving service content, and the API terms prohibit use in
connection with software/AI development. FRED/ALFRED is therefore NO-GO for
this development and archival route absent St. Louis Fed written authorization
or revised terms, and separate clearance of any series-owner rights; this is
not a finding on the separate original Census files.
The owner proposal is non-commercial internal research with attribution,
access-controlled local storage, no redistribution, and 30-day retention of
value-bearing artifacts followed by deletion. The proposed temporal protocol
uses a 60/20/20 chronological development/validation/locked holdout, first
estimates as primary targets, fixed baselines at 1/3/6 horizons, date-only
strict-before selection, and a 12-month moving-block bootstrap only with at
least 60 matched holdout origins per horizon. These are proposals requiring
approval, not authorized use or completed Census evaluation. No Census file,
FRED/ALFRED response, account or credential was acquired. The privately held
UCI workbook was acquired and its one approved bounded attempt stopped without
a projection or score; it remains subject to its deletion deadline. See the
[Census/ALFRED protocol](CENSUS_ALFRED_VINTAGE_PROTOCOL.md) and UCI source card.

At the pre-integration baseline, `ruff check examples` found five pre-existing
findings in three M1 examples (I001, RUF007, F401). ENG-02 was merged through
PR #66; its pairwise change has empty/singleton/consecutive/gap regressions,
preserves the missing-day failure, and passed `ruff check examples`. It does
not alter forecast results or capability claims.

## Historical PR #51 baseline — 2026-11-23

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

**Baseline:** 2026-11-26 (Brazil local date); merged `main`
`a456034c55ed7634ad4768b26788fec09dab1d08`, ancestry-preserving merge of PR
#62. This is the latest confirmed main baseline, not a claim that the open
follow-up branches have been accepted.

## Historical merged baseline — 2026-11-26

**Historical main baseline:** `a456034c55ed7634ad4768b26788fec09dab1d08` integrates PR #62 by an
ancestry-preserving merge. PR #62's final independent review recommended this
method; #52–#59 are incorporated and their branches remain available. The
independent post-merge gate reported 835 tests, zero skips, all six checks,
one known warning and the exact WorldKernel pin
`9b133ef873f2b6a7206c9c5742d40df4fccdb04a`; receipt:
`%TEMP%\mirrormind-independent-main-a456034c.json`. This is local evidence,
not GitHub Actions.

The integrated M1 workflow is experimental and synthetic. It joins evidence
staging, temporal baselines, uncertainty diagnostics, three-policy simulation
and a v2 decision trace; the optional WorldKernel path is locally pinned and
records the test-double parity run separately. It does not establish real-data
rights, temporal source availability, empirical forecast accuracy, production
isolation or approval to act. B-01/B-02 remain open. B-04 is resolved only
for the reviewed local compatibility slice; broader service/deployment
acceptance remains open. B-08 remains open under the owner's zero-paid-budget
decision.

**Historical independent review queue at this baseline:**

| PR | Current published head | State and exact local evidence | Limits |
| --- | --- | --- | --- |
| #60 | `fafdedae3a76398e0450773065e40384c96d1ed7` | Open, non-draft, based on `main`; 845 tests, zero skips, six checks. | Experimental lexical retrieval; scope is caller-declared, not authenticated RBAC. |
| #61 | Current exact head and receipt are maintained in the live PR body; documentation baseline gate `20ce86bde740d5b46d7aeba4d13138884e211dba` passed 841 tests, zero skips and all six checks. | Open, non-draft, based on `main`, ready for independent review. Any later commit receives a fresh exact-head gate; no CI result is claimed. | Read-only in-process responder; no route, persistence, authentication or deployed authority. |
| #63 | `b5e989314bcdcb566df479931794a5f56c07d477` | Open, non-draft, separate from #60/#61; 877 tests, zero skips, six checks on the final docs head. | Synthetic Census vintage protocol only; no real source bytes or authorization. |

The #62 final comments in this historical baseline are [7181452369](https://github.com/GustavoMFDS/MirrorMind/pull/62#issuecomment-7181452369)
and [7181477141](https://github.com/GustavoMFDS/MirrorMind/pull/62#issuecomment-7181477141).
They confirm technical approval of experimental synthetic M1, recommend
preserving #52–#59 ancestry, and keep Census separate from #62. No real
UCI/Census bytes, paid Actions usage or limit increase are authorized. The
UCI then Census/ALFRED pilot sequence remains preparation-only; automated
tests stay synthetic.

The pre-existing `ruff check examples` findings were resolved by ENG-02 in PR #66; the separate PR is retained in the historical record below.

---

The following entries are a **historical evidence archive** captured before
PR #62 was integrated. Their branch heads, PR states and next steps are not
the current queue; use the baseline above plus live GitHub metadata for current
status. Historical receipts remain useful for tracing exact revisions.

**Baseline:** 2026-11-23 (Brazil local date); main
`e4f05a152aefcf68fa8ec22f3baa3b61adb8519d` (PR #51 merge commit).
This was the latest confirmed merged-main baseline after the handoff-doc
update. PR #50 (`036b8d6`) is its parent. It is retained as historical
evidence, not as a working-branch or current PR inventory.

**Independent post-merge evidence:** the exact `a456034` tree passed the local
six-check gate with 835 tests, zero skips and one existing TestClient warning;
WorldKernel was installed from reviewed source commit
`9b133ef873f2b6a7206c9c5742d40df4fccdb04a`. Receipt and independent reviewer
attestation are linked in [PR #62 comment 7181477141](https://github.com/GustavoMFDS/MirrorMind/pull/62#issuecomment-7181477141).
This is local evidence only. GitHub Actions did not run successfully, no paid
usage is approved, and no real source bytes were acquired.

PR #62 integrates the exact published heads of #52–#59 without duplicate
merges; ancestry checks confirm each published head is an ancestor of
`a456034`. PR #52 is already closed as merged. PRs #53–#59 have been closed
as incorporated after exact-head ancestry checks; all branches remain
available. #60 (M2-01 retrieval) and #61 (G-01 current
head responder) remain separate. #60 now contains the new main through
ancestry-preserving merge `a5186a680b307c4ecd9d56321321a5b27048731d`; the
exact sync-head gate passed 845 tests with zero skips and all six checks. The
docs candidate `26e45b4620e9e13e12a745db3c99ead196c656d0` also passed the same
gate; its receipt is recorded in `LOCAL_QUALITY_GATE.md`. The current status
refresh still needs its exact gate before push and independent review. #61
still needs synchronization and an exact gate.

## Historical consolidated M1 candidate before PR #62 merge — 2026-11-25

The published candidate is branch `codex/m1-engine-provenance`, PR #62 against
`main`, at head `0bed1269613eb689e84ad971c7d8f1878767d6cf`. GitHub metadata
verified on 2026-11-26 UTC reports it open and mergeable. Its history preserves
the published ancestry of PRs #52–#59; #60 and #61 are excluded. Commit
`74330d8` fixes selected-engine provenance, and `20e7b50` rejects DecisionTrace
V2 execution evidence later than trace creation. The exact docs-inclusive #62
head passed its six-check local gate with 835 tests, zero skips and the
reviewed WorldKernel pin; receipt:
`results/local-quality-gate-0bed1269613eb689e84ad971c7d8f1878767d6cf.json`.
This is local evidence, not official Actions or merge approval. No real source
bytes were acquired and `main` was not changed.

The local branch `codex/m1-census-vintage-adapter` descends from the published
#62 head through merge `8560ad6`. Its Census corrections remain outside PR #62
and are not pushed as a separate PR while the consolidated candidate awaits
review. Independent review comment
[7179081819](https://github.com/GustavoMFDS/MirrorMind/pull/62#issuecomment-7179081819)
reproduced Decimal-context drift, invalid release chronology, unanchored
revisions entering features, and non-finite/underflowing metrics. Commit
`3c7603677a9ca7fb9f00bc0e959986e5fbb5a3f6` fixes those cases, advances the
experimental result envelope to `mirrormind.census.vintage_backtest.v2`, and
adds public evaluator, selector and CLI regressions. The focused Census suite
passed 42 tests. Its exact clean-head six-check local gate passed 877 tests,
zero skips, with WorldKernel `0.0.1` installed from reviewed commit
`9b133ef873f2b6a7206c9c5742d40df4fccdb04a`; one existing Starlette/httpx
TestClient deprecation warning appeared. Receipt:
`results/local-quality-gate-3c7603677a9ca7fb9f00bc0e959986e5fbb5a3f6.json`.
These synthetic results do not establish source rights, archive completeness
or forecast quality. B-01/B-02 still gate real-source work, and B-08 keeps
official Actions unavailable under the zero-cost decision. The status,
backlog, handoff and gate-documentation commit
`a6e3ed3355a1e52712542e6ae0d80d908885a82b` then passed the exact six-check
gate with 877 tests, zero skips and the reviewed WorldKernel pin. Receipt:
`results/local-quality-gate-a6e3ed3355a1e52712542e6ae0d80d908885a82b.json`.
This is local evidence only; any later tracked change needs a gate on its own
exact clean SHA.

## Historical branch evidence — 2026-11-25

The merged M1 path is a complete **synthetic experimental** evidence-to-
comparison flow: fixed retail evidence, evaluation, residual diagnostics,
policy simulation, DecisionTrace V2 and optional exact-pin local WorldKernel
execution. The HTTP/default path still uses the Python test double. This does
not complete licensed ingestion, empirical forecasting, broad engine
isolation, authenticated review, production controls or human decision
acceptance. M1 remains incomplete.

The local Census descendant `codex/m1-census-vintage-adapter` contains the
separate synthetic vintage selector/evaluator and four review corrections.
Published candidate `da540a2` passed 877 tests, zero skips and all six local
checks, plus 64 focused tests, with the reviewed WorldKernel pin. Merge
`55e91f7` preserves its ancestry while including `a456034`; the reconciled
exact head still needs the full gate before publication as a separate PR. Its
fixtures do not resolve B-01/B-02 or authorize acquisition.

The separate `ruff check examples` inspection found five pre-existing
diagnostics in three tracked M1 example files: three import-order findings
(I001), one unused import (F401), and one `zip`/`pairwise` recommendation
(RUF007) flagged as unsafe to auto-fix. The integrated gate's Ruff check
targets `src` and `tests`; these examples were not changed in the integration
branch. Tracked as ENG-02 maintenance after PR consolidation, not as a gate
failure.

The approved pilot order remains A (UCI #352 event-time retrospective), then B
(aggregate Census/ALFRED publication-vintage evaluation). Preparation is
allowed; source bytes remain unauthorized until the source-specific terms,
privacy, minimization, storage, retention, vintage evidence and evaluation
gates in [B-01/B-02](BLOCKERS.md) are met. Keep automated tests synthetic.

## Historical branch evidence recorded before the PR #62 merge — 2026-11-25

The following dated snapshots preserve exact prior branch, review and local
gate evidence. Their PR states and branch heads are historical; use the
current baseline above and live GitHub metadata for present status.

The composed synthetic evidence flow is implemented in the history beginning
at `c51ab30370db47e9f7105c97f870008e4fc442c5`; the latest published PR #52
follow-up is `b431d11bf0ac841ff30353a06263d23fb901307c` on
`codex/m1b-02-synthetic-evidence-flow`, proposed in draft
[PR #52](https://github.com/GustavoMFDS/MirrorMind/pull/52). The PR is
unmerged. Its one new capability is experimental and uses only bounded
local fixtures and caller-declared dates.

The full local quality gate passed on exact published head `b431d11bf0ac841ff30353a06263d23fb901307c`
at 2026-11-25 03:51:25 UTC: all 696 tests, Ruff, symbol catalog, repository
atlas, evidence map and capability checks passed. The focused M1B-02 tests
also passed, including child-to-aggregate receipt equality, missing and late
availability abstention, calendar/release rejection, and digest/declaration
mismatch rejection. This is local evidence on the exact branch head; it is
not official CI or merge evidence.

The prior published heads `c093ba6` and `e3aedaf` also passed complete gates
at 03:48:38 and 03:35:40 UTC. An earlier restricted exact-gate run on
implementation commit `c51ab30`
timed out at 900 seconds while `tests/integration/test_api.py::test_health`
waited during asyncio socket-pair creation before application code. The
standalone reproduction occurred on Python 3.12 and 3.13.5. A host/sandbox
loopback cause was proposed but never established. The subsequent full gate
pass on the current head resolves that timeout as an active blocker for PR #52;
retain the failure as historical evidence only. See [B-07](BLOCKERS.md).

PR #53 is on `codex/m1c-01-synthetic-retail-evaluation`, stacked on PR #52.
Merge commit `e922b03` synchronizes it with PR #52 head `b431d11`; its current
published head is `79d3679013576c6a209bed9fa031b7f0fabd0d8d`. The PR remains a
draft and unmerged. It composes the staged synthetic evidence flow with
release-aware matched-origin baselines and a deterministic fictional CLI; no
real-data ingestion, HTTP forecast endpoint or predictive-skill evidence is
added. Four integration tests plus six retail backtest unit tests pass, and
the exact-head gate passed 700 tests plus Ruff, catalog, atlas, evidence and
capability checks at 2026-11-25 04:08:00 UTC. API tests ran; one existing
Starlette/httpx deprecation warning was emitted. This is local evidence only.
Current Actions runs [45544705354](https://github.com/GustavoMFDS/MirrorMind/actions/runs/45544705354)
and [45544705397](https://github.com/GustavoMFDS/MirrorMind/actions/runs/45544705397)
failed with no steps/logs and no specific cause recovered. B-01/B-02 still gate
real data and empirical evaluation; B-08 blocks official CI. The older B-07
timeout on #52 is historical, not evidence of failure on #53.

The active continuation branch `codex/m1f-01-decision-trace-contract`
implements M1F-01 on top of the M1C-01 stack. The local result contract
separates observations, estimates, conditional outcomes, assumptions, missing
evidence, cost measurement states and human review. Review correction commit
`f02459d977fd263b03ddf60264b9069ae08b189b` adds terminal-review chronology,
context-independent lossless Decimal hashing, and field/aggregate/reference
bounds; evidence links now name each regression function. The decision-trace
unit suite passes 28 tests. Ruff, source catalog, atlas, evidence and
capability checks pass locally, as does `git diff --check`. For the atlas
check, only the existing untracked Graphify output was excluded via
a temporary local Git exclude file; no source guard or project ignore rule was
changed. The published integrated candidate `4d220066c3e9ab83a321ac9517bbabc8fc22e293`
passed the complete local gate at 2026-11-25 04:25:37 UTC: 728 tests, Ruff,
catalog, atlas, evidence and capability checks. One existing
Starlette/httpx deprecation warning appeared. HTTP runtime was not tested and
no new route was added. The result digest remains a recomputable content hash,
not a signature; all source/model/engine references remain caller assertions.
The task remains interface-only and has no authenticated producer, storage,
decision ranking, execution permission or real engine evidence. The source
walkthrough is in [DECISION_TRACE_RESULT](DECISION_TRACE_RESULT.md). PR #54
remains a draft stacked on #53. Merge commit `e493b4c` synchronizes the local
branch with published PR #53 head `79d3679`, retaining both histories and the
nested-receipt regressions. The complete local gate passed on this integrated
candidate as recorded above. On published #54 head `4d22006`, the latest test
run [45546742718](https://github.com/GustavoMFDS/MirrorMind/actions/runs/45546742718)
and symbol-catalog run
[45546742695](https://github.com/GustavoMFDS/MirrorMind/actions/runs/45546742695)
failed before repository steps with the same alternative account annotation;
no code tests ran remotely. See [B-08](BLOCKERS.md).

## Historical PR #55 review correction and sync

Draft PR #55's implementation commit `8769241` builds a pure allowlisted
request for the versioned WorldKernel exchange. Review fix `07c405b`
revalidates the mutable `ScenarioSpec` at the mapping boundary and enforces
the effective minimum of scenario and operator `max_runs`. Regression tests
are `test_mapping_revalidates_mutated_scenario_before_budget_mapping` and
`test_mapping_preserves_lower_scenario_or_operator_run_ceiling`. The walkthrough
explains why unrepresentable scenario timeouts/model/output budgets must be
rejected or enforced by a future adapter. No engine is imported or executed;
B-04 remains open.

The prior integrated #52–#55 candidate `fd72b76` passed 756 tests plus all
five non-pytest gate checks. Merge commit `b9eba02` synchronizes PR #55 with
published PR #54 head `4d22006`, preserving both histories and PR #53's
nested-receipt regressions. Merge commit `b9eba02` and documentation head
`cc9bdb4739507baa55cb857579ef70f7c92430d8` both passed the full local gate.
On exact head `cc9bdb4` at 2026-11-25 04:37:00 UTC, all 756 tests, Ruff,
catalog, atlas, evidence and capability checks passed, with one existing
Starlette/httpx deprecation warning.
Published PR #55 head `56aa92a6920a429b83458380231642fe59feaf08` includes the
review correction and docs sync; its exact gate passed 756 tests plus Ruff,
catalog, atlas, evidence and capability checks at 2026-11-25 04:39:14 UTC.
Its latest Actions checks failed before job steps with the alternative account
annotation under B-08; no remote tests ran. The mapper remains request
construction only; no WorldKernel import or execution is claimed.

## PR #56 disjoint residual calibration

Merge `b9bb86d` integrates PR #53's receipt-parity regressions into PR #56.
Published head `e993391a61a99d63008bc970cb19af673be4c18c` passed the exact
local gate at 2026-11-25 05:02:30 UTC: 700 tests plus Ruff, symbol catalog,
atlas, evidence and capability checks. One existing Starlette/httpx
deprecation warning appeared. Its Actions test [45550857405](https://github.com/GustavoMFDS/MirrorMind/actions/runs/45550857405)
and symbol-catalog [45550857276](https://github.com/GustavoMFDS/MirrorMind/actions/runs/45550857276)
checks failed before job steps with an annotation listing alternative account
conditions; no remote tests ran. This remains experimental and does not prove
empirical calibration. The latest change and exact-head gate are recorded in
the [M1D-01 change request on PR #56](https://github.com/GustavoMFDS/MirrorMind/blob/e993391a61a99d63008bc970cb19af673be4c18c/docs/engineering/changes/M1D_01_DISJOINT_UNCERTAINTY_HOLDOUT.md).

## PR #58 synthetic policy comparison

PR #58's published head is `37737c2ab329309fffb7dc3c8d8cdc6eee6c89a8`.
It includes merge `5544bc0` with PR #55 head `56aa92a` and passed its exact
local gate with 768 tests plus Ruff, catalog, atlas, evidence and capability
checks. The arrival-day/one-day behavior stays an explicit toy-policy caveat;
paired streams and item mass balance remain tested. Actions on `37737c2` failed
before repository steps under B-08, with no job steps or logs. No policy
optimization or WorldKernel execution is claimed; actual engine acceptance
remains B-04.

## PR #57 source-review proposal

Draft PR #57 (`codex/m1b-01-source-review`, published head
`646e4db6991b1769c922cf87a0b85630039915da`) records UCI Online Retail II as a
candidate for narrowly scoped retrospective research and compares a no-download
Census/ALFRED release-vintage method. It distinguishes event time from first
availability, does not derive publication dates from `InvoiceDate`, and adds
no dataset bytes. The review task is decision-ready only as a proposal: source
rights, privacy/minimization, retention, exact scope and temporal-vintage
evidence still require owner/reviewer decisions under B-01/B-02. PR #57 remains
draft and must sync with current PR #53 before its documentation gate.

## PR #59 end-to-end synthetic workflow

The corrected PR #59 code integration commit is
`c000ebd3484e1d9a83f1a440a12369361f4a52b1`, with normal merge commit
`c000ebd` bringing in dependency base `35ecc83` and current PR #56/#58 work.
The review fixes include request-sensitive deterministic identity, versioned
artifact digests, a separate whole-response digest, and propagation of #58's
modeling caveats to affected trace outcomes. The exact integrated head passed
the full local gate: 790 tests, Ruff, symbol catalog, atlas, evidence and
capability checks. One existing Starlette/httpx deprecation warning appeared.
Actions runs [45616226536](https://github.com/GustavoMFDS/MirrorMind/actions/runs/45616226536)
and [45616226367](https://github.com/GustavoMFDS/MirrorMind/actions/runs/45616226367)
failed before repository steps; the connector exposed no steps/logs and did not
return the annotation text. This is not remote test evidence. The route remains
experimental, unauthenticated and without body-size/rate/concurrency controls;
WorldKernel execution and real-source claims remain blocked.

## Historical PR #60 and #61 evidence at their original heads

PR #60's excerpt-integrity correction is published at
`59deef2a780d7802d8b8d29b66dd0189e96365ea`; same-length excerpt tampering and
wrong well-formed digest regressions are present, and its prior exact-head gate
passed 738 tests plus all five other checks. It is based on PR #54 and currently
reports a base conflict; sync to published #54 head `4d22006` and re-gate before
review follow-up. Scope filtering remains caller-declared, not authenticated
RBAC.

PR #61's typed clock-failure correction is published at
`8101bc78dfa6a0f96bdfabe3dd8c9dc46d19a93e`; expected clock errors produce the
generic bodyless 503 while unexpected programming errors remain visible. The
two regressions distinguish those cases, and the exact-head gate passed 697
tests plus all five other checks. Its current branch is independent of M1 and
reported mergeable; it remains draft for separate review. No HTTP adapter,
persistence, authentication or authority is claimed.

The local M1F dependency stack now integrates published PR #56 head `e993391`
and PR #58 head `37737c2` without cherry-picking their commits. Its merge
candidate `eb6601ddfec7f021a8377b32abda8934fed02640` passed the complete local
gate outside the restricted sandbox: 768 tests, Ruff, symbol catalog, atlas,
evidence and capability checks. This candidate validates the #56 calibration
consumer alongside #58's policy result, but PR #59's workflow consumer still
needs to be merged and gated before the #56 review follow-up is complete. See
[B-07](BLOCKERS.md) for the restricted-run limitation and [B-08](BLOCKERS.md)
for official Actions diagnostics. PRs remain drafts pending separate review
and integration decisions.

## Historical PR #60 and #61 evidence at their original heads

### M2-01 permission-filtered retrieval

Draft PR #60 retains the correction from `73c191050865b0865e582f31a78859cc24262efb`:
the result contract hashes the exact UTF-8 excerpt, and regression tests reject
same-length excerpt tampering and a wrong well-formed digest. The branch was
normally merged with the latest published PR #54 head `4d220066` at
`a3a342450b3aa72b69d10b52485175ca497ffd5d`. That merge's first full local
gate exposed one documentation inventory failure after shared status pages
from unrelated PR #55–#59 work were selected; 737 tests passed and
`tests/unit/test_docs_coverage.py::test_live_repository_passes_linked_inventory`
reported two absent M1E links. The shared pages have been restored to PR #54's
dependency scope. The exact corrected integration head
`d1d4f74d69a3d4e772ba3eeb3119493491921875` passed the complete local gate:
738 tests, Ruff, catalog, atlas, evidence and capability checks. One existing
Starlette/httpx TestClient deprecation warning appeared. The initial failure
and correction are both retained here; neither retrieval code nor verifiers
were changed to address the documentation mismatch. Local validation does not
resolve official Actions B-08.

The documentation-only evidence follow-up at published head
`5b0a026cc008bffb953b3a6ae7d3cbdd252bd161` was also gated exactly: 738 tests,
Ruff, catalog, atlas, evidence and capability checks passed with the same
existing warning. See the [retrieval walkthrough](M2_EVIDENCE_RETRIEVAL.md)
and [change request](changes/M2_01_PERMISSION_FILTERED_EVIDENCE_RETRIEVAL.md).
The corresponding Actions checks failed before repository steps; their exact
annotation text was not exposed, so this is not CI success or an account-cause
finding.

The scope filter is caller-declared, not authenticated RBAC. The digest binds
the excerpt bytes but does not authenticate the source snapshot or prove
absolute offsets without source bytes. Retrieval remains local, fictional and
experimental; no HTTP route or model call is exposed.

### G-01 current-head service

Draft PR #61's typed clock-failure correction is published at
`8101bc78dfa6a0f96bdfabe3dd8c9dc46d19a93e`. Expected operational clock errors
produce the generic bodyless 503; unexpected programming errors remain
visible. The regressions distinguish those cases, and the exact-head gate
passed 697 tests plus Ruff, catalog, atlas, evidence and capability checks.
The branch is independent of M1 and remains draft for separate review. No HTTP
adapter, persistence, authentication or authority is claimed.

## Architecture and actual execution boundaries

| Area | Verified implementation / status | Missing product gate |
| --- | --- | --- |
| API and contracts | [FastAPI app](../../src/mirrormind/api/app.py), [system routes](../../src/mirrormind/api/routes/system.py), [scenario validation](../../src/mirrormind/api/routes/scenarios.py), [typed contracts](../../src/mirrormind/core/contracts.py) | No execution pipeline or tenant authorization implied |
| Evidence and retail staging | [CSV snapshots](../../src/mirrormind/modules/evidence/snapshots.py), [UCI-shaped workbook](../../src/mirrormind/domains/retail/uci_workbook.py), [intake packet](../../src/mirrormind/modules/evidence/intake_review.py), [composite retail preflight](../../src/mirrormind/domains/retail/evidence_flow.py), synthetic coverage/release diagnostics | Real permission, original snapshot/provenance, availability and authorized ingestion |
| Forecasting | [Offline baselines](../../src/mirrormind/modules/forecasting/baselines.py), [retail release backtest](../../src/mirrormind/domains/retail/release_backtest.py), [residual envelope](../../src/mirrormind/domains/retail/residual_envelope.py), selection/drift/sensitivity diagnostics | Locked empirical holdout, evaluated models, calibrated or explicitly limited uncertainty, real inference |
| Governance | [Signed review history](SIGNED_SOURCE_REVIEW.md), [atomic governed publisher](ATOMIC_GOVERNED_PUBLISHER.md), [signed fence](INTEGRATED_HEAD_FENCE.md), [two-witness transcript](INTEGRATED_FENCE_TRANSCRIPT.md), [separate local registry](LOCAL_INTEGRATED_FENCE_REGISTRY.md), [HTTPS reader](REMOTE_FENCE_HEAD_CLIENT.md) | Server-side implementation and operational independence/custody, real source authorization |
| Simulation | [Synthetic retail policy comparison](M1_RETAIL_POLICY_SIMULATION.md), [SimulationGateway](../../src/mirrormind/modules/simulation/gateway.py), and strict pure [WorldKernel request mapping](../../src/mirrormind/modules/simulation/worldkernel_mapping.py) | Actual compatible optional engine adapter, execution, result validation and budgets |
| Decision, orchestration and UI | Experimental synthetic M1F-02 CLI/API workflow and typed trace | Approved-source evaluation, actual engine result, authenticated review, production transport controls, agent/RAG workflow and review interface |
| Operations and generalization | Scaffold Docker/CI and reviewed design | Auth, isolation, durable jobs, runtime limits, observability, recovery, second domain |

### Historical governance chain description

The combined local SQLite publisher checks current operator policy and
signed publication together. A distinct registry replays full signed
integrated fence transitions with two witnesses. The HTTPS reader
validates a fresh nonce-bound service signature and compares the
claimed head to the registry and publisher. These are experimental
metadata mechanisms; they do not authorize ingestion or forecasting.
The remote signer/server has not been deployed or contacted in
baseline tests. Even a fresh signature over a false old head can be
accepted if local state is rolled back to match. See
[protocol details](REMOTE_FENCE_HEAD_CLIENT.md).

## Evidence interpretation

The most recent known gate was local. Reproduce on the actual commit:

```powershell
Set-Location D:\MirrorMind
git status --short --branch
git log -1 --oneline
$head = (git rev-parse HEAD).Trim()
uv run --no-sync --extra dev python scripts/local_quality_gate.py --expected-head $head --receipt (Join-Path $env:TEMP "mirrormind-$($head.Substring(0,12))-quality.json")
```

For an isolated worktree, use its own correctly bound environment and
working directory; never import the canonical checkout by accident.
The [local gate guide](LOCAL_QUALITY_GATE.md) explains what it checks.
If the environment is missing, follow the setup in [README](../../README.md)
and record any dependency changes; do not silently commit generated
lockfiles or reuse an editable environment bound to another worktree.

## What is next

The [master plan](MASTER_EXECUTION_PLAN.md) and
[task backlog](TASK_BACKLOG.md) are the actionable sequence.
The [blocker register](BLOCKERS.md) explains why external source,
infrastructure and empirical claims remain gated. The
[definition of done](DEFINITION_OF_DONE.md) defines closure rather
than assigning a speculative percentage.

After a material change, update this baseline only using the
actual reviewed commit and verification. Distinguish branch-local
evidence, merged-main evidence, actual remote CI and deployment
evidence. Record outstanding work instead of declaring the product
finished because test counts increased.

## M3-01 local resource checkpoint - 2026-12-01

The [synthetic resource composition](changes/M3_01_RESOURCE_AUTHORIZATION_AND_JOB_HANDOFF.md) is implemented locally with targeted regressions; no public routes, tenant database or production readiness claim. Full exact-head gate and integration pending.

## B-06 local preparation (unpublished)

B-06 preparation-only candidate: explicit synthetic ledger composition, aggregate evidence and pure metric evaluation, four focused tests passed. No qualification campaign, target acceptance or operational release. See [proposal](changes/B06_OPERATIONAL_ACCEPTANCE_PROPOSAL.md). Remote main and PR #135 are unchanged.
