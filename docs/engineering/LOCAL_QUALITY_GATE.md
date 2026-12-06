# Local quality gate and historical Actions fallback

## Current reconciliation gate — PR #135

PR #136 is integrated at 978cd0fe7d60e7db435d9f1de257f04d841df97a. Its prior exact-head receipt remains bound to candidate f67d5083d84febd47b9159133da38d41f9b927aa; no result transfers to the PR #135 reconciliation.

For the local PR #135 reconciliation, use the unchanged schema-2 gate on the final committed candidate and preserve the ignored receipt as results/local-quality-gate-<final-head>-pr135-reconciliation.json. Verify the receipt's head, tree, checks, counts, integrity and SHA-256. A local pass is not official CI, independent review, publication or operational acceptance. Do not edit tracked files after the gate and then attribute its receipt to the new SHA.

## Historical PR #136 audit-correction gate checkpoint

The historical `554d5cf` receipt below does not cover the later review corrections. Use the unchanged gate against the final committed candidate and preserve its SHA-bound receipt. The audit walkthrough explains the new regressions and their limits. A passing local gate is local engineering evidence only and does not satisfy B-06 operational acceptance or replace official CI.

## PR #136 corrected cgroup parser candidate — exact head `554d5cf` (2026-12-05)

The exact-head local schema-2 Quality Gate passed **2,789 tests, zero skips,
and all 10 checks** on Python 3.13.5, with two existing warnings. Installation
provenance is not verified. Receipt
`results/local-quality-gate-554d5cfbeabf1d0cfceca54bda049afc534c9723-b06-alt06-cgroup-cpustat.json`
has SHA-256
`0DE836997458C0D6BBA4EA41C7102E2967024A74D304EDD42BD2749C3C944B99`; it records
local evidence only.

Official [Python API CI run #47581298318](https://github.com/GustavoMFDS/MirrorMind/actions/runs/47581298318)
passed on hosted Ubuntu 26.04.1 / Python 3.11.18. The read-only smoke emitted
`PASS_READ_ONLY_PREFLIGHT`. Identity/procfs, stable cgroup-v2 membership,
required controllers (`cpu`, `memory`, `pids`), filesystem observation and
path-permission metadata all completed. The output did not include raw identity
or paths. The operational-control fields remained not implemented, not
configured, not verified or not run.

Python 3.11, 3.12 and 3.13 each passed **2,759 tests, 30 skips and one warning**;
the 30 skips are existing Windows Job Object tests and do not represent tests
disabled to obtain Linux success. Twelve applicable workflow/check runs
succeeded; the `deploy` and `release-rehearsal` jobs were skipped by conditions.
Repository quality, docs catalog, research maintenance, public-site build and
CodeQL checks also succeeded. None of these results qualifies B-06 operations.
Any documentation-only descendant must receive its own exact-head local gate
and hosted checks; this 554 receipt must not be attributed to it. See PR #136
for the final branch head and separate receipt.

The preceding diagnostic run on `26e8c76` exposed `cgroup_cpu_stats_invalid`.
The runner's raw `cpu.stat` row was not reported; local red/green regression
showed the parser rejected a valid bounded dotted statistic name. The fix and
test are documented in [the ALT-06 walkthrough](changes/B06_ALT06_OPERATIONAL_READINESS.md).

## PR #136 first hosted Linux smoke — exact head `f4211ab` (2026-12-05)

The exact-head local schema-2 gate passed **2,785 tests, zero skips and all
10 checks**, with two existing warnings. Receipt
`results/local-quality-gate-f4211ab6170c1a7206fce3eca6d5e9e1e65666ff-b06-alt06-linux-smoke.json`,
SHA-256 `46465F81936EC507E1F7145A17AE67C79B23F29984409A1C863EE1985B70B855`.
It records local evidence only.

[Python API CI run #47571947395](https://github.com/GustavoMFDS/MirrorMind/actions/runs/47571947395)
executed the read-only smoke on Ubuntu 26.04.1 / Python 3.11.18. The required
`test` job failed at the smoke with exit 2 / `BLOCKED`, after dependency setup
and `pip check` passed. The report showed identity and procfs checks but only
the generic `read_only_observer_unavailable`; code order localizes the refusal
to cgroup observation, while exact errno remains unknown. Ruff, coverage and
artifact steps were skipped downstream; Python 3.12/3.13 compatibility and
the other observed workflows succeeded. The smoke failure is not evidence of
billing exhaustion.

The candidate descendant adds safe failure-stage/error codes and synthetic
redaction regressions. The focused diagnostic suite previously reported 43
passed with one existing pytest cache warning; scoped Ruff passed. Those are
not the full gate for the descendant. Preserve the original receipt unchanged;
the descendant requires its own exact-SHA local receipt and a new hosted run.

## Receipt schema 2 - current procedure

The ten-check gate below supersedes the six-check procedure. All receipts and checkpoint descriptions remain tied to their exact revisions. The local gate is not official CI.

## Historical B-06 ALT-06 starting candidate — exact head `11cfdf8` (2026-12-05)

The requested starting head `11cfdf86341535bf6a3b3f9ddfdcf32d0fd81dd1`, tree
`45e768eb03e977b127de4137048151fc334df026`, passed the unchanged schema-2
local gate: **2,776 tests, zero skips and all ten checks** in 363.37 seconds
on Python 3.13.5. Receipt
`results/local-quality-gate-11cfdf86341535bf6a3b3f9ddfdcf32d0fd81dd1-b06-alt06-prep.json`,
SHA-256 `E05CF24825F1D72EFF209569F4F51E7809904BDC0BCD301E31E4C881F3D3CCFF`.
The receipt records preserved integrity and
`official_github_actions_status=not_checked_by_this_script`.

The previous baseline receipt for `a10a4d15d8a1cc6fbc2e529734b707ebdeeab499`
remains unchanged: 2,744 tests, zero skips, ten checks, SHA-256
`63905D15988C64E684B5401B2DEC2BFC9ECF7965188A31C48221E1D427B1894E`. Do not
transfer either result to a later smoke-preparation descendant; that candidate
requires its own exact-head receipt.

## Current consolidated local M3 candidate

The unpublished continuation starts from preserved candidate c6a4542935d95f5216f115051f8c915d2c054715. The focused suite progressed from 81 tests to 82 after the SQLite uniqueness regression and to 86 after budget lifecycle regressions.

The code-bearing candidate a2a254e9bd1dab51f801b10e8c773d6fb6c793a4 passed the complete local gate: 2,013 tests, zero skips and all ten checks. Pytest emitted one existing Starlette/httpx TestClient deprecation warning. The exact receipt is results/local-quality-gate-a2a254e9bd1dab51f801b10e8c773d6fb6c793a4-m3-consolidated.json (SHA-256 3D7EF7596829141DB6BEFD21F912C00EBA753378DE58169BEEBD34870A9C33A4, tree 1c9db8fa239e0114166b35968ead921a83731675). It reports preserved integrity and official_github_actions_status=not_checked_by_this_script. This receipt is preserved as the code-bearing checkpoint, not as evidence for a later documentation descendant.

The final documentation descendant uses results/local-quality-gate-m3-consolidated-final.json for its own exact-SHA receipt. The 16-iteration M3-05 receipt is separately SHA-keyed as results/m3-05-synthetic-jobs-{candidate-sha}.json. Inspect each JSON for its exact head, pass/result fields, integrity and host-specific scope. Both are local evidence only, not hosted CI or operational acceptance. Preserve prior receipts unchanged.

## PR #134 official CI diagnosis and local correction - 2026-12-02

Published PR #134 head `90d68352f7e8904134c6520d91407c4f05f9ff73` is an open draft. The exact pre-fix hosted runs were inspected; no workflow was retried:

| Workflow | Run / observed result |
| --- | --- |
| [Repository Quality](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46799110467), quality job [143180673916](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46799110467/job/143180673916) | Failed only at whole-package typing after setup, locked dependency installation, package install and `pip check` passed. Container smoke and package jobs succeeded. |
| [Python API CI](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46799110599) | All jobs succeeded. Ubuntu/Python 3.11 test job: 2,010 passed, three optional WorldKernel skips and one existing warning. Python 3.12 and 3.13 compatibility jobs passed. This is runtime evidence for the published head only. |
| [Engineering documentation catalog](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46799110541), [Public portfolio site](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46799110572), [Research maintenance](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46799110629) | Succeeded on the published head. |

The failed command was `python -m mypy --warn-unused-ignores src/mirrormind` under Python 3.11 on Ubuntu. Its eight `attr-defined` errors were three references to `ctypes.get_last_error` (pre-fix lines 214, 220, 227), one `ctypes.WinDLL` (281), `msvcrt.locking` and `msvcrt.LK_NBLCK` (419), and `msvcrt.locking` and `msvcrt.LK_UNLCK` (449). These are Windows-only attributes absent from Linux typeshed. Runtime OS branches had already restricted their execution; the static adapter boundary was missing.

The local correction uses narrow `Protocol` types and runtime guards. It adds no ignore, permissive configuration, skip or workflow change. Reproduction on the old published head produced the same eight errors; after correction, mypy 1.20.2 reports `Success: no issues found in 124 source files` for both `--python-version 3.11 --platform linux` and `--python-version 3.11 --platform win32`. The Windows adapter regression and composed job/authorization/API suite passed locally (138 tests, one existing deprecation warning). These checks do not represent CI for the descendant. Linux mypy checks static compatibility; they do not execute subprocess cleanup. The prior Ubuntu API workflow executed the old head's tests, not this correction.

The final full local gate is recorded in a fresh receipt bound to the exact descendant SHA under ignored `results/`. Read its `head`, checks, counts and integrity fields; do not transfer the earlier 2,013-test receipt, the official 2,010-test count or any workflow conclusion to that SHA. M3-05 performance evidence remains bound to its previous exact SHA because this correction changes no workload, execution algorithm, limits or measurement method. No new performance claim is made.

## M3-02 local candidate receipt rule

Run the full unchanged schema-2 gate only after the code and documentation
candidate is committed and clean. Its ignored JSON receipt is keyed to the
exact commit SHA under `results/`; read that receipt for the actual result,
counts and check integrity. A tracked documentation edit creates a new
candidate and requires a fresh exact-head gate. This receipt is local evidence
only; do not describe it as GitHub Actions or Linux validation.

## M3-03/04/05 local implementation candidate — exact head `3ee7bbd`

The local branch added internal redacted job events, aggregate health with a
supported SQLite schema version, validated no-overwrite backup/restore, a
fail-closed WorldKernel model-budget regression, and a bounded synthetic job
measurement harness. On exact head
`3ee7bbda2055afb29ff9f12367329d9a61d1a1fb`, the full unchanged schema-2 gate
passed **1,991 tests, zero skips and all ten checks**. Pytest reported one
existing Starlette/httpx `TestClient` deprecation warning; no timeout, test,
skip or verifier was changed. Receipt `results/local-quality-gate-3ee7bbda2055afb29ff9f12367329d9a61d1a1fb-m3-03-05.json`,
SHA-256 `F3CE5BE6BF124C2DA59F4F590DBF1EE310DF99F3CA2E5739E1317350ABB8B369`,
tree `fc932e3399e00ef8d1114b90373ae01d46f9710f`, total 248.60 seconds.
The receipt reports `local_gate_passed_not_official_ci`, preserved integrity,
and `official_github_actions_status: not_checked_by_this_script`.

Python was `3.13.5`. Before and after the gate, WorldKernel `0.0.1` package
metadata independently named source revision
`9b133ef873f2b6a7206c9c5742d40df4fccdb04a`; the gate receipt's generic
`installation_provenance` remains `not_verified`. No GitHub Actions status
was queried or claimed. A corrected 16-job synthetic receipt on this same
candidate is documented in [M3-05](changes/M3_05_LOCAL_SYNTHETIC_JOB_MEASUREMENT.md).
This record applies only to the stated source SHA. A later tracked document
reconciliation needs its own exact-head gate.

## Current main #130 post-merge baseline - 2026-12-01

`main` is `2b2e73f4e5e718c9e8e466e6a3859960da2a5955`, the normal merge of PR #130. Its parents are main #129 `86c1d88e17dc0f269f89ee8d2c74e7db5359b643` and exact PR head `36bce883cb4ae33cea41cb7aa71884195b5eecfa`; integrated tree `e4f4248c8d1eeab5adb89d1216195c4a14bf9528` matches the validated candidate tree. The owner authorized a scoped exact-head implementation-review exception; this is not an independent-review claim.

PR #130's exact-head local gate passed **1,891 tests, zero skips, all ten checks**; receipt SHA-256 `20a0788ef0146474a20f524b531f3bdf3b3b37ab38b3b8e3cd5cf67d4d694c0f`. Official pre-merge CI passed **1,888 tests, three optional skips and 12 checks**; two workflow jobs were expected conditional skips. These are separate exact-head local and hosted evidence.

Four post-merge workflows completed successfully: [Engineering documentation catalog](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46673673593), [Repository quality](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46673673446), [Python API CI](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46673673651) and [Push on main](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46673671729). All nine associated check runs report `completed/success`, including `Analyze (python)`, `Analyze (actions)`, Python 3.12/3.13 compatibility, test, symbol catalog, package, quality and container smoke. The legacy commit-status endpoint has zero contexts and returns `pending`; it does not contradict the completed check-run results.

M4-02 is integrated strictly as an offline synthetic experiment under the scoped owner exception. No independent review is claimed. Preserve the report, frozen protocol/cards, negative findings and pre-run attestation limitation; see [M4-02 evidence and limitations](M4_SYNTHETIC_MAINTENANCE.md). M4-03 compatibility, G-04 operational acceptance and operational release remain separate.

### Documentation-only reconciliation candidate `b281164`

This local merge preserves checkpoint `ffcc28defd95b982a06d17c4fd7343fcc9d2811c` as first parent and new main `2b2e73f4e5e718c9e8e466e6a3859960da2a5955` as second parent. Its diff against that main contains only eight documentation paths. Runtime and test files come from the already-integrated main tree.

The unchanged schema-2 gate was run twice on exact head `b281164a3ad6b1e1c21a14ccd689b1a456f4d0d9`, tree `d44baa325a9d2a0b2e4bd32821c5e777851ae6e8`, using Python `3.13.5` and the same lock/environment inventory. In the restricted execution context, `lock_input` and `pip_check` passed, then pytest exited `124` at its unchanged 900-second limit. No test count or downstream verifier result was produced; the receipt says `integrity_preserved: true` and `official_github_actions_status: not_checked_by_this_script`. Receipt `results/local-quality-gate-b281164a3ad6b1e1c21a14ccd689b1a456f4d0d9-docs-reconcile.json`, SHA-256 `EF054E091D1E9E84329238C88B3C975ADAAC1EBD39A89EDC89B946013E212605`.

The exact same commit and tree then passed the full gate when the local execution context permitted loopback: **1,891 tests, zero skips and all ten checks**; pytest took 226.89 seconds and the complete gate 251.37 seconds. The only warning was the existing Starlette/httpx TestClient deprecation. Receipt `results/local-quality-gate-b281164a3ad6b1e1c21a14ccd689b1a456f4d0d9-docs-reconcile-loopback.json`, SHA-256 `1C730C88FA59CD52C4274EEA2D9A594D7CCAA6C07071A70DCA339F5EC4BD7367`. The receipt reports `integrity_preserved: true`, `installation_provenance: not_verified`, and official Actions `not_checked_by_this_script`; it does not establish the WorldKernel installation revision for this run.

The only intentional difference was the sandbox execution context: the second run had local loopback access. The paired runs strongly support the previously reproduced restricted-Windows Proactor/Starlette `TestClient` stall as the cause of the local timeout. The full restricted run emitted no per-test progress, so it does not independently identify which test consumed that timeout. The focused OIDC reproduction and process evidence remain in the diagnostic record below. No timeout, test, skip, verifier or protection was changed, and no Python/pytest process remained after either run. This local evidence is not hosted CI or publication authorization.

### PR #129 exact-head local validation

G-03's code-bearing commit `2a88d09fc16d07924576345b84d74026075e6789`, based on main #127, passed the complete schema-2 local gate on Python `3.13.5`: **1,812 tests, zero skips and all ten checks**. Pytest took 222.92 seconds; total gate time was 253.37 seconds. One existing Starlette/httpx TestClient deprecation warning appeared. WorldKernel `0.0.1` was separately verified in PEP 610 metadata at reviewed source commit `9b133ef873f2b6a7206c9c5742d40df4fccdb04a`; MirrorMind was installed editable so the worker process could import the checkout. The receipt itself conservatively records general installation provenance as unverified. This pre-sync receipt is historical for the source commit only.

Receipt: `results/local-quality-gate-2a88d09fc16d07924576345b84d74026075e6789-g03-final2.json`, SHA-256 `7519F68DB79A8E22CE345E1E3CA53ED3154702057B225A7CF63945CB8B1C0E41`. Its GitHub field is `not_checked_by_this_script`; it cannot validate the later merge or documentation descendant.

### PR #129 exact-head validation

PR #129 head `ba264e53064e0de8e63e0e12199579f0b76b435a` preserves the code commit and the normal #128 main ancestry. The complete schema-2 local gate passed on this exact head: **1,812 tests, zero skips, ten checks, integrity preserved**. Python was `3.13.5`; the existing Starlette/httpx TestClient deprecation warning remained. Receipt: `results/local-quality-gate-ba264e53064e0de8e63e0e12199579f0b76b435a-g03-post128.json`, SHA-256 `44585093FCB27689348C8B7E30EAE5E7031AED47AF36A91CF0E9FFA06EDFA3DA`. The receipt's workflow field is `not_checked_by_this_script`; it is local validation, not CI.

Five PR-triggered workflows completed successfully on exact head `ba264e53064e0de8e63e0e12199579f0b76b435a`: Research maintenance, Public portfolio site, Repository quality, Engineering documentation catalog and Python API CI (including test and Python 3.12/3.13 compatibility jobs). No workflow was manually rerun. PR #129 was merged normally under the scoped owner exception. The integrated tree matches the candidate tree. See [PR #129](https://github.com/GustavoMFDS/MirrorMind/pull/129).

### Local pytest timeout and OIDC diagnostic - 2026-12-01

The full schema-2 gate was attempted on documentation commit `84bdac3bee638e76197ff693aed6aa8449570ece` before the main merge. `lock_input` and `pip_check` passed. Pytest exited `124` at its unchanged 900-second limit after `900.018035` seconds; total elapsed time was `903.756711` seconds. The invocation omitted `--receipt`, so it produced no persistent JSON receipt. It reported no test count and did not reach downstream verifiers. This is an incomplete local gate, neither a pass nor a product-test failure. Do not transfer the 1,812-test result from exact PR head `ba264e5` to this later documentation commit.

A focused reproduction of `tests/integration/test_api.py::test_oidc_rejects_invalid_access_token_profile` then hung while `TestClient` submitted its request. With `faulthandler_timeout=10`, the pytest thread waited in Starlette/AnyIO `TestClient._portal_factory` at `tests/integration/test_api.py:191`; its worker thread was blocked in `socket.accept` through `socket._fallback_socketpair` and `asyncio.proactor_events._make_self_pipe` while constructing a Windows `ProactorEventLoop`. The fixture uses an in-memory `LocalJwksClient`, so this stall occurs before OIDC validation or network JWKS access.

The same minimal background-thread `asyncio.new_event_loop()` stall reproduced under Python 3.12 and 3.13. A separate read-only Windows loopback `TcpClient.Connect` probe failed with socket access denied in this restricted execution context, consistent with the asyncio self-pipe accept never receiving its loopback connection. Hosted post-merge CI ran on Ubuntu and passed; it does not exercise Windows Proactor behavior. Together, these observations establish a local restricted-loopback cause for the focused stall. Because the full gate emitted no per-test progress, attributing its entire timeout to that specific test remains a strong hypothesis, not a proven exclusive cause.

A stale isolated OIDC reproduction process was also found using the same focused test, with 17 threads and about 19.6 MiB working set, all waiting and no established loopback connection. Host resource evidence showed no system-wide thread or memory exhaustion. After verifying its exact test command and parent chain, only that stale pytest child was stopped; unrelated processes and M4-02 work were not touched. No application/test changes, timeout increases, skips or verifier changes were made. Do not terminate unrelated processes. The full gate was not rerun after this diagnosis.

### G-03 local setup attempts and diagnosis

The first exact-head receipt stopped at `pip_check` because the fresh `.venv` had no `pip` module (`No module named pip`); lock input passed and no tests ran. Preserved receipt: `results/local-quality-gate-2a88d09fc16d07924576345b84d74026075e6789-g03.json`, SHA-256 `E5DFDEE2448AB4385ED8A71F15B274703212B164E995F9088D323EC11AD96C28`. Bootstrapping the bundled pip and verifying `pip check` resolved that environment issue.

The next authorized local attempt failed three WorldKernel integration tests because MirrorMind was not installed in editable mode. This was reproduced from the worker's restricted environment as `ModuleNotFoundError: No module named 'mirrormind'`: the worker runs outside the checkout and intentionally does not inherit caller-controlled `PYTHONPATH`. The documented editable install was completed without dependencies; all three affected WorldKernel tests then passed. No product code or test was changed to mask the failure. Preserved receipt: `results/local-quality-gate-2a88d09fc16d07924576345b84d74026075e6789-g03-authorized-local.json`, SHA-256 `5EE6F87F003AD16EDBD091D86A0976AF49CF74272BD26DE88BA5B612891551A5`.

A separate attempt forced `TEMP`/`TMP` under ignored `results/temp`, causing pytest's `tmp_path` fixtures for two gate tests to be created under the receipt directory. Their fake Git adapter does not implement `check-ignore` for that path. The failure was specific to this test-run configuration, not a verifier change; restoring the default system temporary directory made the affected five tests pass. Preserved receipt: `results/local-quality-gate-2a88d09fc16d07924576345b84d74026075e6789-g03-final.json`, SHA-256 `3979ADAE5FCFD3CB275E55F5424C0CF3D27DCE451FE3F37B885E6D0380F72368`.

Do not set test `TEMP`/`TMP` under the ignored receipt directory. A restricted-sandbox attempt was interrupted after no pytest progress and emitted no receipt; its partial log is `results/local-quality-gate-2a88d09fc16d07924576345b84d74026075e6789-g03-retry1.log`; it is not counted as a result. The successful `g03-final2` run used the default system temporary directory and retained every verifier.

## Historical integration checkpoint - main #127 merge / M4-01 integrated - 2026-12-01

`main` is `eede530ce3bdf798bbd67047b8c436ed461d8dca`. Merge tree `f2e675cf56c5543c3043131e53b0fe30b7cb6a3a` matches exact PR #127 candidate `5eb59e9ea36d97706ad5494c49a32d05fd8928c4`. That exact candidate passed the schema-2 local gate with 1,810 tests, zero skips, ten checks and preserved integrity; receipt SHA-256 `3e5687cb73fea8ae822dd817dbd3f9e290d6046280dd6911641396707e9287c3` ([PR evidence](https://github.com/GustavoMFDS/MirrorMind/pull/127#issuecomment-7296958891)). The gate itself records installation provenance as unverified. A separate read of the installed WorldKernel `direct_url.json` in the local executor confirmed version `0.0.1` at reviewed source commit `9b133ef873f2b6a7206c9c5742d40df4fccdb04a`.

The final exact-head hosted record reports six workflows, 12 successful checks, two conditional skips and zero failures. Python CI reported 1,807 passed, three optional WorldKernel skips and 88.88% coverage ([evidence](https://github.com/GustavoMFDS/MirrorMind/pull/127#issuecomment-7297468871)). These hosted and local results are distinct. The tested source commit is the PR head; the integrated main merge has the same tree, not the same commit SHA.

A separate local documentation candidate `201eff9ac157e2baa4a483d446e6ac60e1f9f5a1` passed the same full gate: 1,810 tests, zero skips and ten checks, integrity preserved; receipt SHA-256 `EC848989492CA0BD400BDC36A4DBE99F3D09189498095F08E010CDE09276D1E3`. It was not published and is not this main commit or a validation of any new descendant. The current baseline-documentation branch must receive its own exact-head gate before publication. The live pull request is authoritative for its exact current head, receipt and hosted status.

## Historical integration checkpoint — main #125 and PR #122 — 2026-11-30

## Historical integration checkpoint — main #125 and PR #122 — 2026-11-30

Current `main` is `00c201645f6529734556f97c51e902f2844e0383`, the normal
integration of PR #125. Hosted and local results remain scoped to their
recorded exact commits. PR #122 is open and remains a draft. Its validated
code-bearing baseline is `e228d14cf33d03026f0e78e449285420b4b724bb`, based
on this main revision. Sync merge `0aa81d2bb6abea730d228f7ae0ca262ab467d7e7`
preserves the former PR head and integrated main as parents.

The exact-head PR evidence comment records 74 focused tests and a complete
schema-2 local gate with **1,810 tests passed, zero skips, all ten checks
passed, and checkout integrity preserved**. Its reported receipt SHA-256 is
`e38c0c967dd1c75e13012ad7b8cdc923e39d3123313c43c4113b0ee11d96a3a8`; this
was owner/author-posted evidence, not a receipt retained in this worktree.
The gate is local evidence, not official CI, review or merge approval.

All five exact-head PR workflows subsequently completed successfully:
[Python API CI](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46535856608),
[repository quality](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46535856587),
[engineering documentation catalog](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46535856453),
[research maintenance](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46535856573),
and [public portfolio site](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46535856606).
Deploy and release-rehearsal jobs were conditional skips. Review and inline
thread queries are empty. The exact commit's results do not transfer to a
descendant; every later commit requires its own exact-head gate. Keep the PR
draft and preserve all checks and protections.

### Historical integration checkpoint — main #126 / PR #122 head `58dc13c`

At the earlier checkpoint, `main` was `df2f157cc03f1bf6527caa4aed364da334ecde02`.
The exact `58dc13ce33da05997b5e1c31a0c8f75a2b7322d2` gate passed 1,809 tests,
zero skips and all ten checks (receipt SHA-256
`2FD12F2987726FED6C83D93FA98B4665D36B0D069681D1C59839350135C44B53`). Its
workflow and mergeability observations below are historical and apply only
to those revisions.

### Historical PR #122 head — `19c220c`

PR #122 remains a draft at exact head
`19c220cdd95e77d36c69b80db6eeed3090cc1219`, based on older main
`201e0c89c24d0712afb7e0faaeea67218442a683`; GitHub currently marks it
unmergeable. That head's earlier six-check local gate passed 1,779 tests,
zero skips and all six checks; the PR reports 12 successful hosted checks
and two conditional skips. Repository quality on that old merge ref reported
1,776 hosted passes, three optional WorldKernel skips, 88.83% coverage and
both typing jobs successful. Its receipt and run links are preserved in the
live PR. These results validate the old base only. The current-base merge
had one content conflict in this file; its resolution is in the ancestry-
preserving candidate `b2485f16a2842794afbb37c72b53a4dbb4f7a855`.
The full ten-check schema-2 gate on that candidate passed **1,809 tests,
zero skips and all ten checks**, with checkout integrity preserved. Receipt
SHA-256 is `6349B90B10367567920492ADCF3BD9F166608DD79D58C7D516B4B2D23550254F`.
This local validation does not constitute official CI, independent review or
merge approval. Query the live PR for current
publication, exact-head checks, review and thread state.

At that historical checkpoint, PR #125 was open and non-draft at
`8a892bb422404f65fac36a86cea96b3017b10353`, and PR #127 was the M4-01
proposal at `598a9d5466464423b3030ed7afd2538d7dcfa94e`. Those refs and their
review states have since changed; use the current integration checkpoint
above and [project status](PROJECT_STATUS.md) for the live baseline.

### PR #122 ancestry-preserving #126 merge — exact local candidate `b2485f1`

The manual resolution preserves both parents: PR #122 head
`19c220cdd95e77d36c69b80db6eeed3090cc1219` and current main
`df2f157cc03f1bf6527caa4aed364da334ecde02`. The candidate's ten-check
schema-2 local gate passed **1,809 tests, zero skips, and all ten checks**:
public lock input, dependency integrity, pytest, Ruff, symbol catalog, atlas,
evidence map, capability ledger, whole-package mypy, and strict retrieval
mypy. Pytest took 264.30 seconds; total gate time was 286.31 seconds. Python
was 3.13.5. Ruff and all four documentation guards passed. Mypy passed 107
source files and strict retrieval typing passed five. One existing
Starlette/httpx deprecation warning remains.

WorldKernel `0.0.1` was independently inspected in the gate environment; its
`direct_url.json` identifies reviewed source commit
`9b133ef873f2b6a7206c9c5742d40df4fccdb04a`. The receipt records installation
provenance as `not_verified`; package inventory is informational. Receipt:
`results/local-quality-gate-b2485f16a2842794afbb37c72b53a4dbb4f7a855-pr122-main126.json`,
SHA-256 `6349B90B10367567920492ADCF3BD9F166608DD79D58C7D516B4B2D23550254F`.
It records `local_gate_passed_not_official_ci`, `integrity_preserved: true`
and `official_github_actions_status: not_checked_by_this_script`.

This receipt applies only to `b2485f1`. Subsequent documentation edits need
their own exact-head gate. GitHub workflow results for published `19c220c`
remain scoped to that older base. The receipt itself did not query hosted
status; query the live PR for any later checks on a published descendant.

### Historical PR #122 base before #126

Main is `201e0c89c24d0712afb7e0faaeea67218442a683`, the normal merge of PR #124. Published PR #122 head `87434e1363a447ec9554d7119687741e9fc500a8` includes sync commit `d5f75d2d164a48f12b9b2eac33f2145a5b3066d5`, which preserves previous PR head `a77a9b16135a5004285d2bf76f26e503d82d4f25` as its first parent and integrated main as its second parent.

The complete local gate on exact head `87434e1363a447ec9554d7119687741e9fc500a8` passed **1,779 tests, zero skips and all six checks**: pytest, Ruff, symbol catalog, repository atlas, evidence map and capability ledger. Pytest took 259.27 seconds and emitted one existing Starlette/httpx deprecation warning. WorldKernel `0.0.1` was installed from exact source commit `9b133ef873f2b6a7206c9c5742d40df4fccdb04a`. Receipt: `results/local-quality-gate-87434e1363a447ec9554d7119687741e9fc500a8-p122-p124-sync-final.json`; SHA-256 `9A5C110F5B490363BE9F18441E804C9CD1C2C7006951C60B0193ED605A0D6A54`. It records `local_gate_passed_not_official_ci` and `official_github_actions_status not_checked_by_this_script`.

Supplemental checks on the same head: coverage-instrumented pytest passed 1,779 tests with zero skips; total measured coverage was **89.23%**, above the unchanged 85% threshold. Whole-package `mypy --warn-unused-ignores src/mirrormind` passed 106 files, and `mypy --strict src/mirrormind/modules/retrieval` passed five files.

Exact-head GitHub diagnostics recorded 11 successful checks, two conditional skips and one cancelled check. [Repository quality run 46356763413](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46356763413) passed package and container-smoke jobs; its quality job stopped during coverage after 1,776 passed, three optional WorldKernel skips and 594.57 seconds. The workflow declares a 10-minute timeout in [`quality.yml`](https://github.com/GustavoMFDS/MirrorMind/blob/87434e1363a447ec9554d7119687741e9fc500a8/.github/workflows/quality.yml#L16). The log contains no billing message or annotation. The configured timeout is consistent with this observed cancellation; it does not explain other historical failures. No workflow was manually rerun. Other exact-head successes and expected conditional skips are listed in the live PR body.

The previous `d5f75d2` gate and `b6cff70` checkpoint below are preserved as historical evidence. Keep PR #122 draft pending independent review; local checks are not CI, review approval or merge authorization.

### Docs-only continuation gate — exact head `32af56e` — 2026-11-30

The code-bearing OIDC tree is unchanged from published head `87434e1`; this
continuation contains documentation only. The full local gate passed **1,779
tests, zero skips and all six checks**: pytest, Ruff, symbol catalog, atlas,
evidence and capabilities. Pytest took 261.99 seconds and emitted the
existing Starlette/httpx `TestClient` deprecation warning. The receipt is
`results/local-quality-gate-32af56eede7a60276fc868480f6af03e3904a85b-p122-local-loopback.json`
(SHA-256 `3B0727BD6D70201368015B8583D6A9B69691EE7DB15D914C9474E6ADE33E6476`).
It records `local_gate_passed_not_official_ci`; official Actions were not
queried by the script.

An initial restricted invocation was interrupted after the documented
Windows `TestClient`/AnyIO socketpair stall and produced no receipt. The
unchanged loopback-enabled retry then completed pytest with 1,778 passes and
one failure: `test_live_repository_passes_linked_inventory` correctly rejected
the untracked generated file
`docs/engineering/changes/graphify-out/cache/stat-index.json` because it had
no atlas link. The 13,341-byte Graphify stat index was moved intact to the
Git-ignored path
`results/graphify-docs-changes-cache-20261130/cache/stat-index.json`; no
tracked source or documentation was changed. Repeating the same gate on the
same SHA then passed all six checks. The initial failure was local generated
artifact contamination, not an application or atlas rule defect.

This receipt applies only to `32af56e`. Any later docs-only publication needs
its own exact-head gate; consult the live PR body for the current published
head and hosted diagnostics.

## PR #66 baseline documentation gate — exact head `892a46c` — 2026-11-30

This docs-only commit reconciles the integrated PR #66 state in the handoff,
project status and backlog. The reviewed source tree is unchanged from
`84c3b686`; WorldKernel `0.0.1` was confirmed at reviewed commit
`9b133ef873f2b6a7206c9c5742d40df4fccdb04a`.

The first six-check attempt in the restricted execution context reached the
gate's 900-second pytest timeout (`exit_code: 124`) before reporting a test
count. Its incomplete receipt is
`results/local-quality-gate-892a46c13e73426d1b9a24161dcd42724603fb76-pr66-docs.json`
(SHA-256 `7BC9DEECFD1D8CFC5BCCAC44AD5CB6BD9DE108E0504DDA391837DAB7CDA6222C`).
It is neither a pass nor a product-test failure.

A bounded diagnostic of
`tests/integration/test_api.py::test_health` with
`faulthandler_timeout=5` captured the test blocked in
`socket.accept` → Windows Proactor `_fallback_socketpair` while
`TestClient` started its AnyIO portal. The focused process was interrupted
after the dump; this is diagnostic evidence, not a test result. The API tests
use in-process `TestClient`; tests exercising outbound JWKS/fence clients
replace openers with fakes. No source or test file changed.

The diagnostic and successful gate used
`D:\MirrorMind\.venv\Scripts\python.exe` (Python 3.13.5), pytest 9.2.0,
Starlette 1.10.0 and httpx 0.29.0, with `PYTHONPATH` bound to this checkout's
`src` directory. The optional WorldKernel distribution was version 0.0.1 at
the exact reviewed source commit stated above.

The unchanged full gate then passed in the loopback-enabled local context on
the same exact head: **1,779 tests, zero skips and all six checks**. Pytest
took 289.72 seconds and emitted one existing Starlette/httpx
`TestClient` deprecation warning. `ruff check examples` also passed. Receipt:
`results/local-quality-gate-892a46c13e73426d1b9a24161dcd42724603fb76-pr66-docs-authorized-local.json`
(SHA-256 `28E298953A5F7F8DCE18047E3B036CB674401B9875ABABD1E6DF8E448FD5E0DD`).
Status is `local_gate_passed_not_official_ci`; Actions were not checked by
the script. This reproduces the restricted Windows loopback boundary for
this execution only and does not diagnose unrelated timeouts.

## Historical checkpoint - PR #122 sync with PR #124 main - 2026-11-30

The complete local gate on exact head `d5f75d2d164a48f12b9b2eac33f2145a5b3066d5` passed **1,779 tests, zero skips and all six checks**: pytest, Ruff, symbol catalog, repository atlas, evidence map and capability ledger. Pytest took 224.89 seconds and emitted one existing Starlette/httpx deprecation warning. WorldKernel `0.0.1` was installed from exact source commit `9b133ef873f2b6a7206c9c5742d40df4fccdb04a`. Receipt: `results/local-quality-gate-d5f75d2d164a48f12b9b2eac33f2145a5b3066d5-p122-p124-sync.json`; SHA-256 `5ACD6CAE5E44595D953DC9D3B890E00CE0E08FA9376F430463D14F723383B7D2`. It records `local_gate_passed_not_official_ci` and `official_github_actions_status not_checked_by_this_script`.

A sandbox-restricted attempt was interrupted after the documented Windows TestClient/AnyIO socketpair hang pattern; it emitted no receipt and is not counted. The unchanged complete gate then passed in the authorized local context. This historical record applies only to `d5f75d2`.

## Historical checkpoint - PR #122 sync with PR #123 - 2026-11-30

Main is `7b159bbbfcf605e02194e603f6f7f97608bfc87e`, the normal PR #123 merge. Sync commit `b6cff703281265c2d91aa78507deac3058cfda04` preserves PR #122 head `79ef167354c3a82d913db9ab79fb7a002fce4414` as first parent and the updated main as second parent.

The exact sync candidate passed the temporary full local gate: **1,715 tests, zero skips and all six checks** (pytest, Ruff, symbol catalog, repository atlas, evidence map and capability ledger). Pytest took 248.16 seconds and emitted one existing Starlette/httpx deprecation warning. WorldKernel `0.0.1` was installed with PEP 610 source commit `9b133ef873f2b6a7206c9c5742d40df4fccdb04a`. Receipt: `results/local-quality-gate-b6cff703281265c2d91aa78507deac3058cfda04-oidc-p5-sync-unsandboxed.json`, SHA-256 `D43249EA305EEBAF8EBF3E8B4615C620557ECA5A56A41A2CB278107EDD055618`. The receipt states `local_gate_passed_not_official_ci` and `official_github_actions_status: not_checked_by_this_script`.

The same candidate passed `mypy --warn-unused-ignores src/mirrormind` (103 source files) and `mypy --strict src/mirrormind/modules/retrieval` (5 source files). A preceding restricted-sandbox invocation timed out in pytest with exit 124; its failed receipt is `results/local-quality-gate-b6cff703281265c2d91aa78507deac3058cfda04-oidc-p5-sync.json` (SHA-256 `7001F13B024263F8BC1D80A93B2727B1F53885D5270895475256BF28D5D3A8FA`). The documented Windows Starlette TestClient/AnyIO socketpair restriction explains the environment-specific hang. The exact gate then passed unchanged outside that restriction; no tests, timeouts, verifiers or acceptance criteria were changed.

Exact-head GitHub queries for `b6cff70` returned no PR-triggered workflow runs or commit statuses. The owner confirms included Actions allowance exhaustion and prohibits paid spend; this local gate is not CI. PR #122 remains draft, and review/thread queries returned no independent review. Do not merge or transfer this receipt to a later SHA. The live PR body records subsequent candidates and exact-head evidence.

## Historical checkpoint after PR #121 — 2026-11-29

`main` is `e1d8d2ace9a13a1fbd3a21472fae4f7d9484fd85`, the normal PR #121 merge. Exact PR #121 head `281e4937281cd0c37d0006fa75e0f65d3a9e90ea` passed 1,656 tests, zero skips and all six documented checks with reviewed WorldKernel `0.0.1` at `9b133ef873f2b6a7206c9c5742d40df4fccdb04a`. Receipt: `results/local-quality-gate-281e4937281cd0c37d0006fa75e0f65d3a9e90ea-p3c-final.json`, SHA-256 `A299FEF5CD87A8EF11E9F87EF9B82AEF4830E96023E16DE7BC1F59AB962038D`. The JSON says `official_github_actions_status: not_checked_by_this_script`; this is local evidence.

The PR timeline reports 12 successful official checks and two expected conditional skips. The four post-merge workflow runs `46308050793`, `46308050820`, `46308050807` and `46308050815` completed successfully; their job details were queried independently. Do not transfer local or hosted evidence to later commits. PR #121 integrates six-axis synthetic Issue #118 P3-C research without model promotion or a new P3-F/P4 replay.

Keep the no-acquisition/no-UCI-reread boundary, existing retention and caps,
zero paid Actions spend, required checks and branch protections. Census
release identity, rights and temporal evaluation remain separate gates.
No production readiness, forecast promotion, causal or action authorization.

The temporary six-check local gate does not include mypy. The hosted
quality job initially failed three type diagnostics, corrected at
160c52d; whole-package typing, strict retrieval, coverage and all official
checks subsequently passed. Run both pinned mypy commands on new code
before publication. Do not label local receipts hosted CI.

For PR #121, the exact receipt above contains passing entries for `pytest`,
`ruff`, `catalog`, `atlas`, `evidence` and `capabilities`. The local gate
reported 1,656 tests and zero skips in the PR timeline. Its count and six
check statuses are scoped to candidate `281e493`; the successful post-merge
workflows are separate GitHub evidence for merge `e1d8d2a`.

The P4-E corrected head 1ee07b5 passed 1,639 tests and six checks;
receipt SHA-256 BC98397E1D2FF8D4F2914C809214D4FA05AB1481C9585D3D27A70F3A90761950.
The full gate does not transfer to a later SHA. Earlier checkpoint
details are retained below as historical evidence.

### Historical parent checkpoints (superseded status, exact receipts retained)

PR #119 exact head `2de3b73ed75d3f973ddd7b7cdfde7272cdafbcb2` passed 1,597 tests, zero skips and all six local checks. Its exact-head hosted query reported 12 successful jobs and two conditional skips; evidence is in [the PR timeline](https://github.com/GustavoMFDS/MirrorMind/pull/119#issuecomment-7251949633). These checks do not substitute for independent review or an integration decision.

PR #120 source/guard head `6cd8ea80066ffd5113381b579a858d88a06a5eec` previously passed 1,633 tests, zero skips and all six local checks. Documentation-only follow-ups at `799528606f2165a4fce4396f687939f1a5b29640` and `36aedb630c5d8068930ed5593ab854f5d408189e` also passed the complete gate. On `36aedb6`, 1,633 tests passed with zero skips and all six checks; pytest took 156.62 seconds with one existing Starlette/httpx warning. Receipt: `D:\MirrorMind\results\local-quality-gate-36aedb630c5d8068930ed5593ab854f5d408189e.json`, SHA-256 `FDA5365ADFEBBC320B9B6216592FD2DB08F58C8269552A82D45DB3E86B1C2192`. Its `official_github_actions_status` is `not_checked_by_this_script`. A restricted sandbox run timed out because Starlette TestClient's Windows AnyIO portal blocks in `socket.accept()` during `socket.socketpair()`; the direct probe blocked in both installed Python runtimes, while the same probe and exact gate completed outside that sandbox restriction. No tests, timeout values or verifiers were changed. GitHub reported no workflow run or commit status for `36aedb6`; local validation is not CI. The live PR description holds the current exact branch head and most recent receipt.

The complete P4-D native replay was executed on core `4aa0e1813b06fac52c719d19af629b68e9780ce2`, not on guard descendant `6cd8ea8` or documentation follow-ups `7995286` and `36aedb6`. It covered 36 paths, 108 issuances, 432 horizon queries, 4,320 method/query rows and 3,024 calls to the public predictor. All seven scores and four path total-variation checks matched the frozen P4-B report within `1e-12`; maximum absolute difference was `1.27675647831893e-14`. The local archive is `D:\MirrorMind\results\p4-native-replay-evidence-4aa0e18.zip` (934,402 bytes), SHA-256 `4AF2AEBE0131031C503D459E66F3738E24E820C15F8B9613CDD7533002AABDED`. It is external to the tracked source tree. The guard preserves valid-input formulas; the full replay was not rerun on that descendant.

P4-E protocol `issue118-p4e-v1` was frozen in commit `b13a93f`, then executed twice independently. The six-scenario summary SHA-256 is `87f86c74c4a5aedcde1b06e0c180fd08e7d7ec3e84b9420d3a5b1c0bf7287fe9`; the 576-row JSONL SHA-256 is `196cb674683eb671dcda641ab12de85a9107d39d74f3bfa94a3ba589eebaa5d3`. On exact candidate `e88e2d8b76daac7d30c2baf7aac60d3e174513dd`, the corrected temporary local gate passed **1,638 tests, zero skips and all six checks**. Pytest took 194.45 seconds; the existing Starlette/httpx deprecation warning remains. Receipt: `D:\MirrorMind\results\local-quality-gate-e88e2d8b76daac7d30c2baf7aac60d3e174513dd-workspace.json`, SHA-256 `A03DCB2A5D65F0B98FA538F23EF99C6BBFEB8A40EB7C8EF8A080D4C7C0516A40`. The first invocation at the same SHA omitted `PYTHONPATH=src` and failed collection against the root editable package; receipt `D:\MirrorMind\results\local-quality-gate-e88e2d8b76daac7d30c2baf7aac60d3e174513dd.json` (SHA-256 `C81CDBED167F3EE4C74C29C52FB1963A136195D7107CFBFFC2947B4F11EE7416`) is retained as a configuration failure, not a passing or product test result. The corrected invocation set `PYTHONPATH=src` and left tests, timeouts and verifiers unchanged.

The published P4-E descendant `88787935b6f6cc135ba6c5c1a906c9b79d3da100` was gated again after status-document reconciliation. It passed **1,638 tests, zero skips and all six checks**; pytest took 195.42 seconds with the same existing warning. Receipt: `D:\MirrorMind\results\local-quality-gate-88787935b6f6cc135ba6c5c1a906c9b79d3da100-workspace.json`, SHA-256 `14D239D9A7B1A19E4E2C5756EA8B578A3110E25579FF2973A39213CACD9ECCAB`. GitHub's exact-head query found zero workflow runs, check-runs and commit statuses, so this remains local validation only. The exact current PR head and receipt stay in the live #120 body. This is local validation only; official GitHub Actions status was not checked by the gate.

Keep local gate receipts, hosted check-runs and research replay archives distinct. The local six-check gate runs pytest, Ruff, symbol catalog, repository atlas, evidence map and capability ledger. It does not establish scientific validity, official CI, independent review or merge approval.

The receipt is stored locally as `results/local-quality-gate-3ac84b19fe84c6c43a02c8883974ff0305011222-pr117.json`. PR #117 was normally merged at `f72deb57e6e6ae5132f0861483ab4387752a1d89`. The catalog, atlas, evidence and capability checks are structural guards, not scientific or production validation.

PR #99 was already merged normally at main `f94296fdbc6128037fc11591c97bc5d5793369cc` from exact head `f267d1e660369a9d79d9cf576ba714d7479d6b02`. The exact-head workflow query returned five completed/success runs: [Python API CI](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46218644047), [Repository quality](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46218644013), [Engineering documentation catalog](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46218644065), [Research maintenance](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46218644020), and [Public portfolio site](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46218644021). This turn did not merge or replay #99. The current `main` merge commit has parent `f72deb5`, matching the previously reported pre-merge baseline.

`main` is `f94296fdbc6128037fc11591c97bc5d5793369cc`, the merge commit for PR #99. Its exact head `f267d1e660369a9d79d9cf576ba714d7479d6b02` passed five official workflows; the owner authorized normal integration without an independent review or new local gate. This is a scoped exception for that documentation-only head. It does not change required checks or establish restored Actions allowance. PR #117's earlier local receipt and hosted runs remain tied to its exact tested head, not the #99 merge commit.

The temporary zero-paid-spend procedure below remains the local fallback when exact hosted evidence is unavailable; the owner prohibits paid usage and increased spending limits. New branches must receive the full local gate and SHA-scoped receipt. On code commit `056e5e95d4df163a0416fe8e9132f8bfd8e31eda`, P3-C passed 1,565 tests, zero skips and all six checks; pytest took 204.93 seconds and emitted the existing Starlette/httpx TestClient deprecation warning. WorldKernel was `0.0.1` from reviewed commit `9b133ef873f2b6a7206c9c5742d40df4fccdb04a`. Receipt: `results/local-quality-gate-056e5e95d4df163a0416fe8e9132f8bfd8e31eda-authorized.json` (SHA-256 `E9043019203CAB7E54BE2EC9B946D4F8B673C2375EB82FC7393EAD52D2F54DBD`). The receipt marks official Actions as `not_checked_by_this_script`; no CI result is claimed. A first restricted-sandbox attempt was interrupted without producing a receipt and is not counted. Documentation-inclusive commit `5a34b7ac9f1fd9eaa5a08b50809e4aaf7cedb80f` also passed the full gate in 174.88 seconds with the same 1,565 tests and six checks; receipt `results/local-quality-gate-5a34b7ac9f1fd9eaa5a08b50809e4aaf7cedb80f-authorized.json` has SHA-256 `6F4F991C517E39D7F5ADF3FBBC2C1FBAA75EF0515EE0E9CDA3BD6C38A23AB887`. Queue checkpoint `a1a57eba8bd1a3bde20a6f2106fd7205aedea724` passed the full gate: 1,565 tests, zero skips, six checks, 183.04 seconds; receipt SHA-256 `55FDF74BEF759ADF9E5F4ABE8AD114079B755BDE65326F0892BD107CCFA0CF81`. Final P3-C head `f80d9ecdd7772a43acb6703178f4fc2d68971afd` also passed the full gate with 1,565 tests, zero skips, six checks and one existing TestClient deprecation warning (193.23 seconds), using WorldKernel `0.0.1` at reviewed commit `9b133ef873f2b6a7206c9c5742d40df4fccdb04a`; receipt SHA-256 `A6507D409409F545B6756D00574A5676C4F6E9CECC1BDB063A4F8231DA1C4F8B`. Separately, exact PR #119 head `2de3b73ed75d3f973ddd7b7cdfde7272cdafbcb2` has six hosted workflow runs with 12 check runs succeeded and two conditionally skipped; see [the PR evidence](https://github.com/GustavoMFDS/MirrorMind/pull/119#issuecomment-7251949633). This hosted evidence applies only to that SHA and does not prove allowance recovery. Do not treat any local receipt as CI. Atlas/catalog/evidence/capability checks are structural guards, not scientific or production validation. Re-run the exact local gate before any later publication.


All older checkpoint sections below are historical, including their then-current queue and review instructions; they do not override this record or live GitHub state.

The origin-reconciliation documentation commit `0d6df6464692f0b08b81ed0953136f4f634c91b6` passed the complete gate with 1,565 tests, zero skips, and all six checks: pytest, Ruff, symbol catalog, repository atlas, evidence map and capability ledger. Pytest took 184.64 seconds and emitted one existing Starlette/httpx TestClient deprecation warning. The exact-head receipt is `results/local-quality-gate-0d6df64-authorized.json` (SHA-256 `3F2F7564B2996B436CC0A79B032A5E92F39DF03B067E26FF8B25FC42F8C26964`); official GitHub Actions were not checked by the local script.

## Historical PR #99 documentation correction candidate - exact SHA 47bacc6 - 2026-11-29

The documentation-only candidate reconciles the Census link metadata and the exact-head GitHub Actions evidence. Its full local gate passed 1,032 tests, zero skips and all six checks (pytest, Ruff, symbol catalog, repository atlas, evidence map and capability ledger) with WorldKernel 0.0.1 from reviewed commit 9b133ef873f2b6a7206c9c5742d40df4fccdb04a. Pytest took 43.58 seconds; one existing Starlette/httpx deprecation warning appeared.

Receipt: D:\MirrorMind\results\local-quality-gate-47bacc6c062649e1b8666be78dd3f86738757a69.json (SHA-256 0B959FAB577AA4BF203913E5B15970CDF1FDB789D481A1976C32EE31BFD58B36). The receipt records official Actions as not checked by the local gate. This exact candidate had not yet been published when the local gate ran; query hosted workflows separately after publication. Local validation is not merge approval.


## PR #99 previous published checkpoint - exact SHA b074410 - 2026-11-29

At the recorded query, PR #99 was open, non-draft and based on main 843fc5f4ea8310947f2626f486561de56401f3e2, at exact published head b07441057a890be078fbf63e7681f9ad911f7ffa. The docs-only commit reconciled the Census proposal and current engineering baseline. Its full local gate passed 1,032 tests, zero skips and all six checks (pytest, Ruff, symbol catalog, repository atlas, evidence map and capability ledger) with reviewed WorldKernel 0.0.1. Pytest took 45.66 seconds; one existing Starlette/httpx deprecation warning appeared. Receipt: D:\MirrorMind\results\local-quality-gate-b07441057a890be078fbf63e7681f9ad911f7ffa.json (SHA-256 932F53F2DF9645C8B62802E18570CD4C7D3A42085BADF0CFDE1B5A2BC25F887D).

Five PR-triggered GitHub Actions runs were observed for this exact head: [Python API CI](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46213515869) (test and Python 3.12/3.13 compatibility succeeded), [repository quality](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46213515892) (package, quality and container-smoke succeeded), [engineering documentation catalog](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46213515893) (symbol-catalog succeeded), [research maintenance](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46213515867) (benchmark succeeded; release-rehearsal skipped), and [public portfolio site](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46213515894) (build-site succeeded; deploy and artifact-upload step skipped).

The combined-status query returned no entries, and review/thread queries were empty. The owner reports zero paid spend and exhausted included Actions allowance; these observed runs do not establish current quota or explain earlier no-run incidents. This evidence applies only to b074410; it is local plus hosted evidence, not merge approval. Later heads require independent exact-head queries and a fresh local gate.

## PR #99 earlier published checkpoint - exact SHA `d464299` - 2026-11-29

The prior docs-inclusive candidate `d464299dccd7c872947622209d1f53ba96049874`
passed 1,032 tests, zero skips and all six checks with reviewed WorldKernel
`0.0.1`. Pytest took 42.88 seconds with one existing Starlette/httpx warning.
Receipt SHA-256 `9449EB104B564C1304A8B1D1FD5287FF50658CAF8AC3BEDE3BA95477E78FB28D`.
Post-push queries found no workflow runs, combined status, review submissions
or inline threads on that exact head. This historical receipt does not transfer
to later heads.

## PR #99 remote-head clock correction — exact head `e8a9fd5` — 2026-11-29

The published M2-05 PR #99 head
`e8a9fd56fbe557058c58bb2d726dea1c6d5987d8` is a direct descendant of the
previous published head `2d3756e95e3f75160763007b8bd94cb7fa545192` on the same
feature branch. It changes no public contract: the network client still uses
the local UTC wall clock, and expiry validation remains fail-closed. The
private `_local_utc_now()` helper gives the fake-transport test a deterministic
clock seam; its signed response and local fence now use the same fixture time.

The complete temporary local gate passed on the exact SHA: **1,032 tests, zero
skips, and all six checks** (pytest, Ruff, symbol catalog, repository atlas,
evidence map and capability ledger). WorldKernel `0.0.1` came from reviewed
commit `9b133ef873f2b6a7206c9c5742d40df4fccdb04a`. Pytest took 45.34 seconds
and emitted one existing Starlette/httpx deprecation warning. Receipt:
`results/local-quality-gate-e8a9fd56fbe557058c58bb2d726dea1c6d5987d8-loopback.json`
(SHA-256 `F2550778A7F6F884CBD61F0F28B5EB5F8EF515D576148D9C3E7358AC7AC2A6AF`).
This is local validation, not official CI. After publication, exact GitHub
queries found no workflow run, combined status, review submission or inline
thread for this head.

## PR #99 documentation-state checkpoint — exact head `73f99e4` — 2026-11-29

The documentation-only descendant
`73f99e4e35245b89e2f360ccaa86bfbdf1ea471e` updated the handoff, project
status, backlog and validation history after the code fix. Its complete local
six-check gate passed 1,032 tests with zero skips, using WorldKernel
`0.0.1` from reviewed source commit
`9b133ef873f2b6a7206c9c5742d40df4fccdb04a`. Pytest took 45.64 seconds and
emitted one existing Starlette/httpx deprecation warning. Receipt:
`results/local-quality-gate-73f99e4e35245b89e2f360ccaa86bfbdf1ea471e-loopback.json`
(SHA-256 `B19FB580C89C037A43C8914E5386CBF39347C0F04CCD658DF71845C318B9E5F1`).
This validates the local documentation-inclusive candidate only, not official
CI. The GitHub status query noted above was made for code head `e8a9fd5` before
this later documentation checkpoint was published.

## Integrated review candidate diagnosis — exact head `2b192da` — 2026-11-29

An ancestry-preserving local merge candidate combined PR #99 head `2d3756e`
with review-integration head `a0d6f23`; its parents were retained and no
conflict or duplicate commit was found. The first gate attempt ended at its
900-second sandbox timeout without a test result. The second attempt in the
approved local environment produced **1,547 passed and one failure** in
`test_remote_https_fetch_uses_fresh_nonce_and_never_calls_real_network`.
The test used a fake response at `2026-11-21`, while the real client clock was
`2026-11-29`; the seven-day fixture fence expired on `2026-11-28`. Reproduction
confirmed the production expiry guard was correctly rejecting that stale
fixture. Existing
`test_separate_registry_rejects_missing_recreate_alias_and_expiry` continued
to verify fail-closed local expiry.

After adding the private clock seam and deterministic test, the complete gate
passed on exact integrated candidate SHA
`2b192da1fc81965d9d9418465a0a0080a3a95f06`: **1,548 tests, zero skips, and all
six checks** with the reviewed WorldKernel pin. Pytest took 196.62 seconds and
emitted one existing Starlette/httpx deprecation warning. Receipt:
`results/local-quality-gate-2b192da1fc81965d9d9418465a0a0080a3a95f06-loopback.json`
(SHA-256 `18B2E83532FA884E5C793C4F85D4A2F59A8831D2B2438B5CDEC3B3A888CF69EB`).
This merged integration candidate was for combined-state verification only;
its unrelated Census research stack was not pushed to PR #99. No official CI
result is claimed for this local candidate.

## PR #99 pre-refresh published checkpoint — exact head `eb6b7aa` — 2026-11-28

PR #99 is open, non-draft and mergeable against main
`843fc5f4ea8310947f2626f486561de56401f3e2`, at exact head
`eb6b7aa490a0a1ed63d5bf481659a1402a0d6238`. The complete temporary local
six-check gate passed 1,032 tests, zero skips, and pytest, Ruff, symbol
catalog, repository atlas, evidence and capability checks. WorldKernel
`0.0.1` was installed from reviewed source commit
`9b133ef873f2b6a7206c9c5742d40df4fccdb04a`. Receipt:
`results/local-quality-gate-eb6b7aa490a0a1ed63d5bf481659a1402a0d6238-workspace.json`
(SHA-256 `810C0B8D45B3FF82DAF737CBF1C71CD1E386F021690AFD1FC8BF7D50A9AF4E87`).
Pytest completed in 39.69 seconds with one existing Starlette/httpx
deprecation warning. This is local validation, not CI.

Five official pull-request workflows succeeded for this exact head and merge
ref `35801cc36b6b65a3981c7385b5a0edf6992c2bc0`: [Python API CI](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46200691584),
[repository quality](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46200691619),
[engineering documentation catalog](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46200691575),
[public portfolio](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46200691657),
and [research maintenance](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46200691624).
All executed jobs succeeded; `deploy` and `release-rehearsal` were
conditionally skipped. Combined status returned no legacy records. Exact-head
review and inline-thread queries were empty. These checks are distinct from
the local receipt and do not constitute independent review or merge approval.

## PR #110–#113 reconciled heads — 2026-11-28

The corrected #110 change-request table was propagated through descendants
with ancestry preserved and no conflict or duplicate feature commit. Each
exact head passed the complete temporary six-check local gate in a clean
worktree, with reviewed WorldKernel `0.0.1`. Each showed one existing
Starlette/httpx warning. These are local results, not official CI.

| PR / exact head (base) | Local gate | Receipt SHA-256 |
| --- | --- | --- |
| #110 `ce9eb9fcb47cf9e00b0cc33c82535c0bacf3d7f1` (#109) | 1,480 passed; zero skips; six checks. | `07E7584EF2B95CF9E140AE804314FDE9E4D0CEF6986630DA7ED034604DAF31F0` |
| #111 `0837d80d783d6cd84d4b39fb5e08e223ffca7941` (#110 `ce9eb9f`) | 1,486 passed; zero skips; six checks. | `13356957BD19B38EE97BC3DD7C2A757953771F5A774250B27D9D1928006AA70C` |
| #112 `d51378dcc4353d91f52cc693f435290873d5f3d7` (#111 `0837d80`) | 1,497 passed; zero skips; six checks. | `D7EA5813CD8AA3DD283EF9CC1C8FBA5DDCBD4385F92176BCAFA728B94ACEC143` |
| #113 `f93f41ec2926c864ab9d75a0cb841ca38c5518b8` (#112 `d51378d`) | 1,508 passed; zero skips; six checks. | `E0FECDAC744CF40107BE726FA8DEE3D644C6F6455038538617EA77CD2C800685` |

The per-PR receipt JSON files are under `results/`. The #111 matched-hypotheses
and WO-08 reports, #112 shared-innovation report, and #113 partition report
all independently verified with `REPLAY MATCH`. Their exact protocol digests and JSON artifact SHA-256 values are:

- #111 hypotheses: `81007efa825ec95cb1125ee7c19704ce74f7f42264a46013fec69db6ffbaed33` / `83F0FE5F9B5DEB1FD686E73CE0756AB26C8CD98767124D09B578FC4CAEBCF82F`.
- #111 WO-08: `36c3b3aa21b0d67ac545aaadcc435b2bed2ffe8a3e767ee408382aa747f2dc6f` / `37721D0E4A137FCD165C14013696DD84CEF99E76FCBBDCA0394522FC9488F99E`.
- #112 shared innovations: `d1ee5add618a8ce97248f0a69c5cff7960a0060626f9bef23e5e38ec6084a1a6` / `B95BEF25C88F85CD05F491621FC7F2E51A314B04736E1A44DB954DC01F390A5D`.
- #113 partitions: `b6459e975d29fecd723ced4d45d1baa8d73df835be41308e58112c46291e6dcb` / `9ADB95820FEDB340DCF07B135C87D747B3CAE5EB63606A2DB2FB4577CB1F127F`.

The protocol digest and JSON artifact hash represent different serialized
content. Inputs were
synthetic only; no external data bytes were read.

For a src-layout worktree, invoke the local gate using the reviewed virtual
environment and bind imports to the exact checkout:

```powershell
$env:PYTHONPATH = (Resolve-Path .\src).Path
& <reviewed-python-environment>\Scripts\python.exe scripts/local_quality_gate.py --expected-head <full-sha> --receipt <external-or-ignored-json-path>
```

The gate uses its own `sys.executable` for all checks. A venv with an editable
install from another checkout can otherwise resolve the wrong source. One
#112 attempt used global Python 3.12 without pytest; another omitted the
worktree-specific `PYTHONPATH` and failed collection. Both incomplete receipts
were preserved with `global-python-incomplete` and `venv-import-incomplete`
in their names. Neither is a test result. The exact gate passed once the
reviewed environment and checkout import path were both explicit.

GitHub queries found no reviews, inline threads, workflow runs, check-runs or
combined statuses on exact heads #110–#113. The repository's pull-request
workflow filter targets `main`; these descendants target parent branches.
Absence is expected from filtering, not a pass and not evidence of billing.
Keep the PRs draft pending independent review and the topological decision.

## PR #99 documentation checkpoint — exact head `53bcedf7c5f65d09a7b439016328ccde64a1f6e0` — 2026-11-28

The documentation-only commit `53bcedf` passed the complete local six-check
gate: 1,032 pytest tests, zero skips, and Ruff, symbol catalog, repository
atlas, evidence and capability checks. WorldKernel `0.0.1` was installed from
reviewed source commit `9b133ef873f2b6a7206c9c5742d40df4fccdb04a`. Receipt:
`results/local-quality-gate-53bcedf7c5f65d09a7b439016328ccde64a1f6e0-workspace.json`
(SHA-256 `BDB7292E6A48EEA6909069D79CD1FE02BD656F87AC042D84A375DB0DF2EC8D3B`).
One existing Starlette/httpx deprecation warning appeared. This is local
validation, not CI.

Five PR workflows completed successfully on exact merge ref
`2c2c8a044b177cac293895b0605db454b3851de7`: [Python API CI](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46200243013),
[repository quality](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46200243139),
[research maintenance](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46200242999),
[engineering documentation catalog](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46200243070),
and [public portfolio](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46200243081).
All executed jobs succeeded; `deploy` and `release-rehearsal` were
conditionally skipped. The combined-status endpoint returned no legacy
status records. These official results are separate from the local receipt
and apply only to this SHA.

At this checkpoint PR #99 was open, non-draft and mergeable against main,
with no review submission or inline thread. Current PR body is authoritative
for a later published head. The owner's reported allowance exhaustion and
zero-paid-spend boundary remain unchanged; successful runs on this exact
head do not explain earlier pre-start failures or establish billing state.

## PR #111 independent ancestor-stack gate — exact head `d0aa96d1` — 2026-11-28

PR #111 head `d0aa96d12b4fea619592abc71f3eda0ffaaa8987` was checked in a
detached worktree at `results/pr111-gate-20261128`. The complete temporary
six-check gate passed 1,486 tests, zero skips, and successful pytest, Ruff,
symbol catalog, atlas, evidence and capability checks. The receipt is
`results/local-quality-gate-pr111-d0aa96d12b4fea619592abc71f3eda0ffaaa8987-workspace.json`,
SHA-256 `F976A25E3DB4F55FBF2B8BC9BA33F4A55EA004CB5D5F015FE7A68C41DB9CC804`.
WorldKernel `0.0.1` was installed from reviewed source commit
`9b133ef873f2b6a7206c9c5742d40df4fccdb04a`. One existing Starlette/httpx
deprecation warning appeared. This is local validation, not official CI.

The matched-hypotheses example produced 64 synthetic origins and 384 score
records. Its embedded report digest is
`81007efa825ec95cb1125ee7c19704ce74f7f42264a46013fec69db6ffbaed33`; the JSON
artifact SHA-256 is
`83F0FE5F9B5DEB1FD686E73CE0756AB26C8CD98767124D09B578FC4CAEBCF82F`. The
precommitted WO-08 protocol produced 128 synthetic origins and 1,024 scores;
report digest `36c3b3aa21b0d67ac545aaadcc435b2bed2ffe8a3e767ee408382aa747f2dc6f`
matches its documented execution record, and the JSON artifact SHA-256 is
`37721D0E4A137FCD165C14013696DD84CEF99E76FCBBDCA0394522FC9488F99E`. Both
independent `--verify` replays returned `REPLAY MATCH`. No external data bytes
were read.

Reproduce from a clean checkout of the exact PR head after installing the
repository dependencies and reviewed local WorldKernel source:

```powershell
$env:PYTHONPATH = (Resolve-Path .\src).Path
python -m examples.m1_census_world_hypotheses --output-dir <new-hypotheses-dir>
python -m examples.m1_census_world_hypotheses --verify <new-hypotheses-dir>\world_hypotheses.json
python -m examples.m1_census_world_validation --output-dir <new-validation-dir>
python -m examples.m1_census_world_validation --verify <new-validation-dir>\world_validation.json
```

Exact GitHub queries found no reviews, threads, workflow runs, check-runs or
combined statuses for this head. The PR remains open and draft, stacked on
#110. Its synthetic outcomes carry no promotion, causal, holdout, forecast or
action authority. The parent-feature target is excluded by the current `main`
workflow filter; missing checks are not passes or evidence of billing.

## PR #112 independent cumulative-stack gate — exact head `6814ce95` — 2026-11-28

PR #112 head `6814ce95ad23bdaaf6f3924cb22be5670bb9fe60` was checked in a
detached worktree at `results/pr112-gate-20261128`. The complete temporary
six-check gate passed 1,497 tests, zero skips, and successful pytest, Ruff,
symbol catalog, atlas, evidence and capability checks. The receipt is
`results/local-quality-gate-pr112-6814ce95ad23bdaaf6f3924cb22be5670bb9fe60-workspace.json`,
SHA-256 `B55A705B9CA38C87CC3A30B281D7BAC8EEF37F58CEF430E806889255C9EF0F7D`.
WorldKernel `0.0.1` was installed from reviewed source commit
`9b133ef873f2b6a7206c9c5742d40df4fccdb04a`. The worktree remained clean at
the exact head. One existing Starlette/httpx deprecation warning appeared.
This is local validation, not official CI.

The fixed-seed research example is not part of pytest. It separately generated
60 synthetic origins and 180 score records across five scenarios. Its embedded
protocol digest is
`d1ee5add618a8ce97248f0a69c5cff7960a0060626f9bef23e5e38ec6084a1a6`; the saved
artifact SHA-256 is
`B95BEF25C88F85CD05F491621FC7F2E51A314B04736E1A44DB954DC01F390A5D`. The
independent `--verify` replay returned `REPLAY MATCH`. No external bytes were
read. To reproduce from the PR checkout in PowerShell, after installing the
development dependencies and reviewed local WorldKernel source:

```powershell
$env:PYTHONPATH = (Resolve-Path .\src).Path
$report = Join-Path $env:TEMP "m1-census-shared-innovations.json"
python -m examples.m1_census_shared_innovations --output $report
python -m examples.m1_census_shared_innovations --verify $report
```

The result is a one-step conditional dependence mixture. It preserves
per-axis marginal probabilities but does not consistently outperform the
independent baseline; the privileged oracle is diagnostic only. No causal
identification, forecast eligibility, holdout, model promotion or action
authority is claimed. Exact GitHub queries found no review, inline thread,
workflow run, check-run or combined status. PR #112 remains open, draft and
stacked on #111. Current workflows exclude the parent feature target with a
`main` branch filter; absent checks are not passes or evidence of billing.

## PR #113 independent cumulative-stack gate — exact head `e9780bce` — 2026-11-28

The cumulative synthetic research stack at PR #113 head
`e9780bcec355c5bae08952c06bd13361eed6f20b` was checked in a detached worktree
at `results/pr113-gate-20261128`. Its complete six-check local gate passed:
1,508 tests, zero skips, and successful pytest, Ruff, symbol catalog, atlas,
evidence and capability checks. The workspace receipt is
`results/local-quality-gate-pr113-e9780bcec355c5bae08952c06bd13361eed6f20b-workspace.json`,
SHA-256 `441D3D19F14DE4E787797AC0E03F32C193CECF2F93153080D99E0A03C57A19F8`.
WorldKernel `0.0.1` was installed from the reviewed source commit
`9b133ef873f2b6a7206c9c5742d40df4fccdb04a`. The worktree stayed clean at the
exact head after validation. One existing Starlette/httpx deprecation warning
appeared. This is local validation, not official CI.

The example itself is not executed by pytest, so the fixed-seed research CLI
was also run independently. It produced 60 synthetic origins across five
scenarios and 240 model score records, each with joint and local metrics. No
Census/ALFRED or other external bytes were read. The report's protocol digest is
`b6459e975d29fecd723ced4d45d1baa8d73df835be41308e58112c46291e6dcb`; the
saved artifact's SHA-256 is
`9ADB95820FEDB340DCF07B135C87D747B3CAE5EB63606A2DB2FB4577CB1F127F`. Re-running
the example with `--verify <report.json>` regenerated the report and returned
`REPLAY MATCH`, establishing byte-for-byte reproducibility in this local
environment. The embedded digest and artifact hash measure different byte
representations and should not be conflated.

To reproduce from a clean checkout of the PR head, install the repository's
development dependencies plus the exact reviewed local WorldKernel source, set
`PYTHONPATH` to that checkout's `src`, and run:

```powershell
$env:PYTHONPATH = (Resolve-Path .\src).Path
$report = Join-Path $env:TEMP "m1-census-innovation-report.json"
python -m examples.m1_census_innovation_partitions --output $report
python -m examples.m1_census_innovation_partitions --verify $report
```

The model card and walkthrough document the protocol and tests. The evaluator
is a bounded one-step partition mixture; results do not consistently beat the
single-factor baseline. No promotion, causal identification, forecast
eligibility, action authority or real-data capability is claimed. Exact GitHub
queries for this head found no reviews, inline threads, workflow runs or
combined statuses. PR #113 remains open, draft and stacked on #112. Descendant
branches target feature branches, which the current `pull_request` workflows
exclude with their `main` branch filter; missing checks are not passes and do
not establish a billing cause.

## PR #99 previous hosted checkpoint — exact head `1a27786` — 2026-11-28

PR #99 head `1a27786ae9a23228b25060713c3eca04dc13a1dd` is based on main
`843fc5f4ea8310947f2626f486561de56401f3e2`; GitHub evaluated merge ref
`cb182fb00950bbb161d185473b5dc64a486e3e71`. The documentation-only update
passed the complete local gate: 1,032 pytest tests, zero skips and successful
pytest, Ruff, symbol catalog, atlas, evidence and capability checks. WorldKernel
`0.0.1` was installed from reviewed source commit
`9b133ef873f2b6a7206c9c5742d40df4fccdb04a`. Receipt:
`results/local-quality-gate-1a27786ae9a23228b25060713c3eca04dc13a1dd-workspace.json`,
SHA-256 `5AC898BA04D493EFA7FD9C399129E4EA15A27756DC7B93995E26901E850461F0`.
The receipt records Actions as `not_checked_by_this_script`; pytest completed
in 32.17 seconds with one existing Starlette/httpx deprecation warning.

Five official PR workflows completed all executed jobs successfully on this
exact head and merge ref: [Python API CI](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46190435665),
[repository quality](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46190435722),
[engineering documentation catalog](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46190435740),
[public portfolio site](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46190435724),
and [research maintenance](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46190435654).
`deploy` and `release-rehearsal` were conditionally skipped. Hosted pytest
reported 1,029 passed and three optional WorldKernel skips because that package
was absent on the hosted runner. No independent review or inline thread was
found on #99. The observed workflows apply only to this exact head and do not
establish a billing cause or explain historical pre-start failures.

The final documentation-only descendant of this checkpoint was separately
gated before publication. Its live PR body records the exact SHA, receipt,
review state and current hosted-workflow/status query. Do not transfer the
workflow results above to that descendant.

## PR #99 local documentation checkpoint — exact head `5f22d7e` — 2026-11-28

Exact local head `5f22d7e44efc3d7091e060fe200bbc80ee9fcbdf` passed the
complete temporary six-check gate: 1,032 pytest tests, zero skips, and
successful pytest, Ruff, symbol catalog, atlas, evidence and capability checks.
WorldKernel `0.0.1` was installed from reviewed source commit
`9b133ef873f2b6a7206c9c5742d40df4fccdb04a`. Receipt:
`results/local-quality-gate-5f22d7e44efc3d7091e060fe200bbc80ee9fcbdf-workspace.json`,
SHA-256 `B1C2A6C22BE1F1CDF6530192AF434BAE3A94387A074B49CFBBE3A6666F4C30DE`.
One existing Starlette/httpx deprecation warning appeared. This is local
validation, not official CI.

An initial restricted-sandbox invocation remained silent for over 100 seconds
and was interrupted before producing a result or receipt. It is an interrupted
environment attempt, not a failed test result. The unchanged command then
passed in the authorized local environment with loopback available. No tests,
timeouts, verifiers or protections changed. This documentation-only checkpoint
does not transfer the hosted workflow results observed on `1a27786`.

## PR #99 previous verified checkpoint — `5fa49d6` — 2026-11-28

Exact head `5fa49d63c0dcf99b11192ded84feac0a9df35288` passed the complete
temporary local gate: 1,032 pytest tests, zero skips, and successful pytest,
Ruff, symbol catalog, atlas, evidence and capability checks. WorldKernel
`0.0.1` was installed from reviewed source commit
`9b133ef873f2b6a7206c9c5742d40df4fccdb04a`. Receipt:
`results/local-quality-gate-5fa49d63c0dcf99b11192ded84feac0a9df35288-workspace.json`.
Receipt SHA-256:
`30DA1B1E5F7EC1776F47EA3ACAC2C654AED75309B3890FBB16DF9345620EF85`.
The receipt records official Actions as `not_checked_by_this_script`; this is
local evidence only. Pytest completed in 35.04 seconds with one existing
Starlette/httpx deprecation warning.

Five official pull-request workflows completed for merge ref
`b7fea3aa1993cbe697263f7e8e3458af5aaf6e98` (base `843fc5f` plus this head):
[Python API CI](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46189122702),
[repository quality](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46189122719),
[engineering documentation catalog](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46189122708),
[public portfolio site](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46189122750),
and [research maintenance](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46189122710).
All executed jobs succeeded. `deploy` and `release-rehearsal` were skipped by
workflow conditions. The hosted Python test job reports 1,029 passed, three
optional WorldKernel skips because the dependency was absent on that runner,
and one existing Starlette deprecation warning. Review/thread queries found no
independent review on #99; passing checks do not constitute review or merge
approval. These exact results do not identify billing state or explain
historical pre-start failures.

## PR #99 previous local documentation checkpoint — `c48ea7d` — 2026-11-28

The documentation-only checkpoint
`c48ea7deeda9f29c282b582227a0bd9fea1b3d85` passed the complete temporary
local gate: 1,032 pytest tests, zero skips, and successful pytest, Ruff,
symbol catalog, atlas, evidence and capability checks. WorldKernel `0.0.1`
was installed from reviewed source commit
`9b133ef873f2b6a7206c9c5742d40df4fccdb04a`. Receipt:
`results/local-quality-gate-c48ea7deeda9f29c282b582227a0bd9fea1b3d85-workspace.json`.
Receipt SHA-256:
`FC148E6FE9C51A4F04708C56432D5391C606430D9329D327A7C7545E6A31EA47`.
It records official Actions as `not_checked_by_this_script`; no hosted result
is claimed for this SHA.

The first restricted-sandbox invocation remained silent for over 100 seconds
and was stopped before the gate produced a receipt. It is an interrupted
environment attempt, not a test result. The unchanged command was run in the
authorized local environment with loopback available and passed in 43.40
seconds. No test was skipped and no timeout, verifier or protection changed.
The earlier PR workflow results for `c194821` do not transfer to this SHA;
see the live PR for later exact-head Actions evidence.

## PR #99 previous published documentation head — `c194821` — 2026-11-28

Exact head `c194821ccff27d10d569e24b33bb1d9d6a52600e` passed the temporary
local six-check gate: 1,032 pytest tests, zero skips, and successful pytest,
Ruff, symbol catalog, atlas, evidence and capability checks. WorldKernel
`0.0.1` was installed from reviewed source commit
`9b133ef873f2b6a7206c9c5742d40df4fccdb04a`. Receipt:
`results/local-quality-gate-c194821ccff27d10d569e24b33bb1d9d6a52600e-workspace.json`.
It records `official_github_actions_status` as
`not_checked_by_this_script`; this local result is not CI. The gate completed
in 32.45 seconds with one existing Starlette/httpx deprecation warning.

Five hosted PR workflows tested merge ref
`dafde3a4584b81268d38ce12e4d892bc690c774c` (base `843fc5f` plus this head):
[Python API CI](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46186971881),
[repository quality](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46186971858),
[engineering documentation catalog](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46186972042),
[public portfolio site](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46186971912),
and [research maintenance](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46186971975).
All executed jobs succeeded; `deploy` and `release-rehearsal` were skipped by
workflow conditions. The hosted Python job reports 1,029 passed, three
optional WorldKernel tests skipped because the dependency was absent from that
runner, and one existing Starlette deprecation warning. The legacy combined-
status endpoint returned no records, which does not negate these workflow
runs. Current review and thread queries found none for #99. No paid spend,
runner, workflow, verifier or protection changed.

## Historical continuation after PR #92 - 2026-11-28

Current remote `main` is `843fc5f4ea8310947f2626f486561de56401f3e2`, merged
through PR #92. PRs #87–#92 are integrated. Feature commit
`2d592bd50b15c3b0d463c94e58a70be78553e8a6` on the M2-05 candidate passed the
complete six-check local gate with 1,032 tests and zero skips. WorldKernel
`0.0.1` was installed from reviewed commit
`9b133ef873f2b6a7206c9c5742d40df4fccdb04a`. Receipt:
`results/local-quality-gate-2d592bd50b15c3b0d463c94e58a70be78553e8a6-workspace.json`.
One existing Starlette/httpx deprecation warning appeared. An initial run
inside the restricted sandbox timed out in `test_health`; faulthandler showed
Python 3.13's Windows Proactor blocked while accepting the local half of its
asyncio socketpair. The unchanged test passed in 1.38s outside the sandbox,
and the unchanged complete gate passed in 45.01s with loopback available. This
is local environment evidence, not official Actions. The documentation-
inclusive initial PR head was also gated as recorded below. Immediately before
the latest documentation status refresh, PR #99 code head
`b8695a37ccb8ec68aebc75003f5d3c0ed3879e5b` passed the complete local gate:
1,032 tests, zero skips and all six checks with the exact WorldKernel pin.
Receipt: `results/local-quality-gate-b8695a37ccb8ec68aebc75003f5d3c0ed3879e5b-workspace.json`.
The parsed CLI smoke also confirmed the completed experimental report and
history-abstention path both keep action authority false. Documentation status
commit `4fa243b654c96e928ea480bd9ee25b4d5157eddc` also passed 1,032 tests,
zero skips and all six checks; receipt:
`results/local-quality-gate-4fa243b654c96e928ea480bd9ee25b4d5157eddc-workspace.json`.
Its exact GitHub query returned 12 successes and two conditional skips.
Earlier published documentation head `82962e06e7d76f901092721a32742f59b261cef7` also
passed 1,032 tests, zero skips and all six checks; receipt:
`results/local-quality-gate-82962e06e7d76f901092721a32742f59b261cef7-workspace.json`.
Its exact GitHub query returned 14 check-runs: 12 successes and two conditional
skips (`deploy`, `release-rehearsal`). These results apply only to their named
SHAs. Every later commit requires a fresh gate; the live PR body carries the
current SHA and receipt. Do not transfer local results between `main` and PR
heads or present them as CI. The owner-reported allowance exhaustion and zero
paid spend remain constraints. Historical PR #99 head `4e07b33` did execute on
GitHub-hosted runners; later exact head `1d653ac` had no runs when queried.
Current head `7ceda9c` has five observed pull-request workflows, documented
below. Neither absence nor execution establishes account allowance or
historical pre-start failure causes. GitHub documents standard
hosted runners as free for public repositories
([billing](https://docs.github.com/en/actions/concepts/billing-and-usage),
[runner selection](https://docs.github.com/en/actions/how-tos/write-workflows/choose-where-workflows-run/choose-the-runner-for-a-job?apiVersion=2022-11-28)).
No workflow, check, protection, runner or spending setting was changed.

### Integrated main baseline — exact SHA `843fc5f`

After PR #92, the detached integrated `main` commit
`843fc5f4ea8310947f2626f486561de56401f3e2` passed the complete local gate on
2026-11-28. Python 3.13.5 and WorldKernel `0.0.1` from reviewed commit
`9b133ef873f2b6a7206c9c5742d40df4fccdb04a` were used. Results: 1,027 tests,
zero skips, and successful pytest, Ruff, symbol catalog, atlas, evidence and
capability checks. One existing Starlette/httpx deprecation warning appeared.
Receipt:
`results/local-quality-gate-main-843fc5f4ea8310947f2626f486561de56401f3e2-workspace.json`.
The receipt explicitly marks GitHub Actions as not checked; this is local
evidence for the integrated SHA only.

### PR stack workflow routing — 2026-11-28

An earlier exact-head query returned 14 check-runs for PR #93 head
`76f04028a53bc1b3d008d500b31ca1f75ceb5a08` and PR #99 head
`4fa243b654c96e928ea480bd9ee25b4d5157eddc`: 12 successes and two conditional
skips on each. For both heads, `deploy` and `release-rehearsal` were skipped.
The current `pull_request` triggers in the [CI](../../.github/workflows/ci.yml),
[docs](../../.github/workflows/docs.yml),
[quality](../../.github/workflows/quality.yml),
[pages](../../.github/workflows/pages.yml), and
[research maintenance](../../.github/workflows/research-maintenance.yml)
workflows all use `branches: [main]`. [GitHub's event documentation](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows)
defines this filter as matching the PR's target branch. PRs #94–#98 and
#100–#113 target parent feature branches, so they produce no workflow runs
under the current configuration.
That explains these absent checks; it does not explain earlier pre-start
failures or establish the owner-reported allowance. No workflow filter,
protection, check or spending setting was changed. Keep the exact local gate
for these stacked PRs, and never represent a missing workflow as a pass. See
[PR #93](https://github.com/GustavoMFDS/MirrorMind/pull/93) and
[PR #99](https://github.com/GustavoMFDS/MirrorMind/pull/99) for the exact run
links on the two main-targeting heads.

### PR #99 prior exact head `94f0850` — 2026-11-28

This validation predates the queue-status documentation commit. The live PR
body is authoritative for the later exact head and its receipt.

Exact head `94f0850d17a01e76fb1b97ec96cfcdf35c2c05fc` passed the full local
gate: 1,032 tests, zero skips, and successful pytest, Ruff, symbol catalog,
atlas, evidence and capability checks. WorldKernel `0.0.1` was installed from
reviewed commit `9b133ef873f2b6a7206c9c5742d40df4fccdb04a`. Receipt:
`results/local-quality-gate-94f0850d17a01e76fb1b97ec96cfcdf35c2c05fc-workspace.json`.
The receipt marks official Actions as not checked by the local script.

GitHub returned 14 exact-head check-runs: 12 `success` and two conditional
`skipped` (`deploy`, `release-rehearsal`), with no failures or pending runs.
Evidence: [test and compatibility](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46171884571),
[quality, package and container smoke](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46171884492),
[symbol catalog](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46171884555),
[site build and conditional deploy](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46171884582),
[benchmark and conditional rehearsal](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46171884504),
[CodeQL](https://github.com/GustavoMFDS/MirrorMind/runs/141062023964), and
[Actions/Python analysis](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46171880987).
This exact-head observation establishes execution, not account allowance or
the cause of historical pre-start failures.

### PR #99 subsequent exact head `4e07b33` — 2026-11-28

Exact head `4e07b3318a9a2efd9d26353221c61e14f4d92a71` passed the full local
gate with 1,032 tests, zero skips, all six checks and the pinned WorldKernel.
Receipt: `results/local-quality-gate-4e07b3318a9a2efd9d26353221c61e14f4d92a71-workspace.json`.
The exact GitHub query returned 14 check-runs: 12 successes and two
conditional skips. Those results apply only to this SHA.

### PR #99 subsequent status-only heads — 2026-11-28

Status-only commits `53f12b0dc4c1e3af32e5a3a8edf0688e9cf6c556` and
`1d653ac8081bb1086e96c94eb9175729dc431cef` each passed the complete local
gate with 1,032 tests, zero skips, and all six checks. The latter receipt is
`results/local-quality-gate-1d653ac8081bb1086e96c94eb9175729dc431cef-workspace.json`.
GitHub returned zero workflow runs and zero combined statuses for exact head
`1d653ac`; do not carry the previous `4e07b33` check-runs forward. These were
documentation-only commits, and the local gate is not official CI. The live
PR body records later head-specific evidence.

### PR #99 hosted workflow observation — head `7ceda9c` — 2026-11-28

The exact PR head `7ceda9c5811b8f220f955501478d0539a9be1e56` has five
observed pull-request workflow runs: [Python API CI](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46179601424),
[repository quality](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46179601282),
[engineering documentation catalog](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46179601245),
[public portfolio site](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46179601318),
and [research maintenance](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46179601273).
The Python and quality workflows completed their test, compatibility, typing,
package and smoke jobs successfully. The site `deploy` and research
`release-rehearsal` jobs were skipped by their conditions. Workflow logs show
checkout of PR merge ref `271bcd4d832f48cd5a371a3ef4a0c9bf26a4c2f5`, created
from base `843fc5f4ea8310947f2626f486561de56401f3e2` and the current PR head.
The hosted pytest summary is **1,029 passed, 3 skipped** because the optional
WorldKernel package was not installed on that runner, plus one existing
Starlette deprecation warning. This differs from the exact-head local gate,
which passed 1,032 tests with zero skips and the reviewed WorldKernel pin;
its receipt is `results/local-quality-gate-7ceda9c5811b8f220f955501478d0539a9be1e56-workspace.json`
(SHA-256 `79990EE5F908DD694288D6DFE6F4D0833FB148D34AD79720C5203E2F436025E4`).
The legacy combined-status endpoint returned no records; the Actions workflow
records are separate evidence. These results apply only to this PR candidate
and its then-current merge ref. They do not explain the earlier pre-start
failures or reveal account allowance. No runner or workflow change was made.

### PR #99 status-only local gate — head `47ac2d6` — 2026-11-28

The documentation-only commit
`47ac2d6759208998315e1a7554895741e0a898fe` passed the complete local gate:
**1,032 tests, zero skips, and all six checks** (`pytest`, Ruff, catalog,
atlas, evidence, capabilities). Runtime was 32.74 seconds; one existing
Starlette/httpx TestClient deprecation warning remained. The installed
WorldKernel distribution reported version `0.0.1` and its `direct_url.json`
bound the environment to reviewed commit
`9b133ef873f2b6a7206c9c5742d40df4fccdb04a`. Receipt:
`results/local-quality-gate-47ac2d6759208998315e1a7554895741e0a898fe-workspace.json`.
Its status is `local_gate_passed_not_official_ci`; it does not report Actions
status. This documentation-only descendant changes no source behavior or API.

### PR #99 earlier exact head `82962e0` and runner assessment — 2026-11-28

On exact head `82962e06e7d76f901092721a32742f59b261cef7`, GitHub returned 14
check-runs: 12 `success`, two `skipped` by workflow conditions (`deploy` and
`release-rehearsal`), none failed or pending. Evidence: [test and compatibility](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46170551380),
[quality, package and container smoke](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46170551300),
[symbol catalog](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46170551330),
[site build and conditional deploy](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46170551347),
[benchmark and conditional rehearsal](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46170551403),
[CodeQL](https://github.com/GustavoMFDS/MirrorMind/runs/141057881049), and
[Actions/Python analysis](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46170546405).
These are official checks for that PR head, not local-gate evidence.

This public repository ran those jobs on GitHub-hosted runners. GitHub's
billing guidance documents standard hosted runners as free for public
repositories. This observation establishes neither account allowance nor a
cause for historical pre-start failures. A self-hosted runner is not a safe
zero-cost substitute for public pull-request code: the candidate code executes
on the worker, and GitHub warns about persistent compromise of self-hosted
hosts exposed to untrusted pull requests ([secure use](https://docs.github.com/en/actions/reference/security/secure-use),
[runner access](https://docs.github.com/en/actions/how-tos/manage-runners/self-hosted-runners/manage-access)).
No self-hosted runner, workflow change or protection change is recommended or
configured. Preserve the owner-approved local gate for stacked PRs.

## PR #99 latest published documentation head before this refresh — `520db4e` — 2026-11-28

PR #99 head `520db4e57e6a1de4334a8aff5e6a1c299e1ddca5` was open, non-draft
and mergeable against main `843fc5f4ea8310947f2626f486561de56401f3e2`.
Its documentation-only changes passed 1,032 tests, zero skips and all six
local checks with the reviewed WorldKernel pin. Receipt:
`results/local-quality-gate-520db4e57e6a1de4334a8aff5e6a1c299e1ddca5-workspace.json`,
SHA-256 `BA0A615DA903273CC3992834EE9BA1EC6BE95D925E6FCA5319028063D7677305`.
Six official workflows completed on merge ref
`afdf9cc1796fc21b5ef001a696d7dc9fccb71bd1`: 12 check-runs succeeded and two
conditional jobs (`deploy`, `release-rehearsal`) were skipped. These results
apply only to this head and merge ref. No independent review or inline thread
was found. The current documentation refresh must be gated separately, and the
live PR body remains authoritative for any later published SHA.

The previous timeline query for PRs #93–#109 and current queries for #110–#113
found no comments or review submissions. Exact #100–#109 head queries returned
no workflow runs; current #110–#113 queries returned no runs or combined
statuses. These branches target feature branches and are excluded by the
repository's current main-target filter. PR bodies for #101–#113 report local
gates, but these exact gates were not independently reproduced in this status
update for #101–#110. Exact PR #111–#113 gates and deterministic synthetic
report replays are recorded above. Missing runs and body claims are not passes
or reviews.

### PR #99 local gate — initial exact head `62912e11`

The documentation-inclusive initial PR head
`62912e1174c84cefe3f17009c695600b315072d3` passed the six-check local gate:
1,032 pytest tests, zero skips, and successful Ruff, catalog, atlas, evidence,
and capability checks. Runtime was Python 3.13.5; WorldKernel `0.0.1` came from
reviewed commit `9b133ef873f2b6a7206c9c5742d40df4fccdb04a`. Runtime was 46.20
seconds with one existing Starlette/httpx deprecation warning. Receipt:
`results/local-quality-gate-62912e1174c84cefe3f17009c695600b315072d3-workspace.json`.
This local validation is independent from official PR-head checks below.

### PR #99 official checks — initial exact head `62912e11`

The initial published PR #99 head
`62912e1174c84cefe3f17009c695600b315072d3` returned 14 check-runs: 12
concluded `success` and two concluded `skipped` under workflow conditions.
The skipped jobs were `deploy` and `release-rehearsal`. The successful checks
were `test`, Python 3.12 and 3.13 compatibility, `quality`, `package`,
`container-smoke`, `symbol-catalog`, `build-site`, `benchmark`, CodeQL, and
`Analyze (actions)` / `Analyze (python)`. Exact run records: [test and
compatibility](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46109603884),
[quality, package and container smoke](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46109603895),
[symbol catalog](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46109603994),
[site build and conditional deploy](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46109603934),
[benchmark and conditional rehearsal](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46109603902),
[CodeQL](https://github.com/GustavoMFDS/MirrorMind/runs/140870088636), and
[Actions/Python analysis](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46109602633).
These results are scoped to the initial PR head and do not replace the local
gate or transfer to later commits. The [live PR](https://github.com/GustavoMFDS/MirrorMind/pull/99)
is authoritative for the current SHA and check state.

The previous paragraphs below are historical exact-SHA records. Their results
must not be transferred to current `main` or the M2-05 candidate.

## Historical main and exact-head gate status before PR #92 - 2026-11-28

Current `main` is `d41e661d298255957979779691c2f9f4dbf36461`, following the
normal merge of PR #82 at `c31ecd6dbf3f68be8726bdba2b23a813226c2618`, the
typing-debt/public-coverage-floor follow-up at `128c266`, a public dependency
lock/evaluation-type follow-up at `c8b93da`, and the whole-package typing-gate
change at `d41e661`. PR #82's final exact head
`f6fa2edd80b38b42c3374813816929c2c9d8b2cc` passed 989 local tests, zero skips,
six local checks and 12 official exact-head checks; those results do not
transfer to the merge SHA or later `main`. The M2-03 branch is ancestry-synced
with that baseline. Checkpoint `a27027e` passed before the latest main merge
and is historical; later synchronized candidate gates are recorded below.
The owner-authorized temporary local gate remains separate from official CI.
Do not infer official status for a SHA without querying that exact commit.

### M2-03 PR #87 official checks — exact head `2d71d393`

The exact PR #87 head `2d71d3931cff494ddf0788f663de89efc2bc649f` returned 14
GitHub check-runs: 12 concluded `success` and two concluded `skipped` under
their workflow conditions. Successful checks were `test`, compatibility for
Python 3.12 and 3.13, `quality`, `package`, `container-smoke`,
`symbol-catalog`, `build-site`, `benchmark`, `CodeQL`, and `Analyze (actions)` /
`Analyze (python)`. The skipped checks were the main-only `deploy` and manual
`release-rehearsal`. Run records: [test and compatibility](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46096644655),
[quality, package and container smoke](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46096644633),
[symbol catalog](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46096644618),
[site build and guarded deploy](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46096644615),
[benchmark and guarded release rehearsal](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46096644679),
[CodeQL](https://github.com/GustavoMFDS/MirrorMind/runs/140829522714), and
[Actions/Python analysis](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46096641537).

This head ran on the public repository's `ubuntu-latest` standard runners.
GitHub's billing documentation lists standard hosted runners for public
repositories as free ([billing and usage](https://docs.github.com/en/actions/concepts/billing-and-usage),
[runner selection](https://docs.github.com/en/actions/how-tos/write-workflows/choose-where-workflows-run/choose-the-runner-for-a-job?apiVersion=2022-11-28)).
No spending setting or service was changed, and the account billing state was
not inspected. This observed execution does not establish a cause for the
historical pre-start failures or supersede the owner's zero-paid-spend limit.
The local six-check receipt remains a separate result; local container smoke
is unavailable because this host has no Docker engine, although the official
container check succeeded for this exact head. A commit-status API query for
`2d71d39` returned `pending` with no status entries while the check-run API
returned the 14 completed results; use the check-run collection for these
workflow claims.
At this historical checkpoint PR #87 had not yet merged; it was later
integrated at `45a84d2a4528755a88fccf8d766b5ef18518b9d8`. Any later PR head
needs its own check query.

The synchronized M2-03 worktree initially failed the newly required
whole-package mypy check with 25 diagnostics in three files. Those diagnostics
are resolved without changing runtime contracts. Focused M2-03 validation now
passes 21 tests, `mypy --warn-unused-ignores src/mirrormind` (71 modules),
`mypy --strict src/mirrormind/modules/retrieval` (five modules), and focused
Ruff. These are worktree checks, not an exact committed gate. Coverage and the
owner-authorized six-check gate were subsequently run on the exact committed
SHA below.

### M2-03 typing correction — exact commit `77c9d359`

On exact commit `77c9d359cda75bddcaca40e7912b13c693614af9`, the temporary
local gate passed **1,014 tests, zero skips and all six checks** (pytest, Ruff,
catalog, atlas, evidence and capability ledger). One existing
Starlette/httpx deprecation warning appeared. Receipt:
`results/local-quality-gate-77c9d359cda75bddcaca40e7912b13c693614af9-workspace.json`.
WorldKernel `0.0.1` remained installed from reviewed commit
`9b133ef873f2b6a7206c9c5742d40df4fccdb04a`. The CI-equivalent coverage run
passed all 1,014 tests with **86.92% combined coverage** against the 85% floor;
whole-package mypy passed 71 modules and strict retrieval mypy passed five.

The source distribution and wheel built with `build 1.6.1`, existing
`setuptools 84.2.1` and `wheel 0.48.0` using `--no-isolation`. Isolated build
dependency installation was unavailable because DNS/network access to the
package index failed; no build source step had run in that attempt. The built
wheel was installed to a temporary target and smoke-tested from outside the
checkout with already installed `.venv` runtime dependencies: license/version,
API import and the non-authorizing synthetic decision workflow passed. The
The Docker client is installed, but its Linux engine pipe is absent, so
container smoke was not run locally. At this historical checkpoint, official
Actions was not queried. The owner reports the included allowance exhausted;
the later exact PR #87 check-run observation is recorded above. These local
results remain scoped to this SHA.

### M2-03 documentation evidence sync — exact commit `07a6cdc0`

The documentation follow-up on exact commit
`07a6cdc0f3e1e04a92956027e1aa087d4afe0cca` also passed the temporary six-check
gate: **1,014 tests, zero skips and all six checks**, with one existing
Starlette/httpx deprecation warning. Receipt:
`results/local-quality-gate-07a6cdc0f3e1e04a92956027e1aa087d4afe0cca-workspace.json`.
The exact-SHA CI-equivalent coverage run passed 1,014 tests at **86.92%**;
whole-package mypy passed all 71 modules and strict retrieval mypy passed five.
No source code changed after `77c9d35`; wheel build and external-checkout smoke
results above therefore cover the same package contents. This remains local
evidence, not GitHub Actions or container-smoke evidence.

### M2-03 pre-`d41e661` checkpoint — `a27027e`

On exact commit `a27027e835d157b0ea24ef1ae0d6fc1f94cb864a`, the complete local
gate passed **1,011 tests, zero skips and all six checks**: pytest, Ruff, symbol
catalog, repository atlas, evidence map and capability ledger. The run used
WorldKernel `0.0.1` from reviewed source commit
`9b133ef873f2b6a7206c9c5742d40df4fccdb04a`. Pytest reported one existing
Starlette/httpx deprecation warning. The exact receipt is
`results/local-quality-gate-a27027e835d157b0ea24ef1ae0d6fc1f94cb864a-workspace.json`;
it is a local ignored artifact and explicitly records that official GitHub
Actions status was not checked by the gate. This checkpoint predates the
`d41e661` main merge and later documentation updates; it is historical evidence
only. Later exact-head validation is recorded above; do not transfer this
receipt to a newer commit.

The preceding main before PR #82 was `10b94c9d7b01bc7072a18d8124cbc8090a6b1925`, normal merge of
[PR #81](https://github.com/GustavoMFDS/MirrorMind/pull/81) after
[PR #80](https://github.com/GustavoMFDS/MirrorMind/pull/80) and
[PR #79](https://github.com/GustavoMFDS/MirrorMind/pull/79) at
`5100ebf42265e01b65856e7ba91b659ff1b487c7`. PR #79 head
`b5c1bcc3dff7106e2f370c648c836b3251b17f45` passed 970 tests, zero skips and
six local checks; its receipt is `%TEMP%/mm-rex-public-portal.json` at
`2026-11-27T21:48:33.983163+00:00`. Seven observed PR workflow jobs succeeded:
quality/package in
[46072708700](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46072708700),
symbol catalog in
[46072708733](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46072708733),
Python API test/compatibility in
[46072708789](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46072708789),
and site build in
[46072708801](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46072708801);
the guarded `deploy` job was skipped.

PR #80 head `e6a28acd5cf0470c8d8628d6ee5957f3815d3f67` passed 976 tests, zero
skips and six local checks; its receipt is `%TEMP%/mm-rex-benchmark-release.json`
at `2026-11-27T22:17:07.127571+00:00`. Eight observed PR workflow jobs
succeeded: symbol catalog in
[46075726159](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46075726159),
benchmark in
[46075726114](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46075726114),
site build in
[46075726057](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46075726057),
quality/package in
[46075726238](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46075726238),
and Python API test/compatibility in
[46075726059](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46075726059).
The main-only Pages deployment and manual release rehearsal were skipped by
their workflow conditions. Combined-status queries recorded for the PR #79/#80
heads, merge commits `5100ebf` and `7efced5`, and then-current `main` `7efced5`
returned no individual entries, so preserve the evidence at each exact PR
head. These results do not transfer to the M2-02 candidate.

PR #81 exact head `41e6db8618a00c93f3a00ca6638ed96ab623dcbc` passed 977 tests,
zero skips and six local checks; its receipt is
`%TEMP%/mm-rex-developer-experience.json` at
`2026-11-27T22:29:07.300466+00:00`. Five official workflows completed:
documentation catalog
([46076949626](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46076949626)),
public site
([46076949610](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46076949610)),
repository quality/package/container smoke
([46076949702](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46076949702)),
Python API test and compatibility
([46076949561](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46076949561)),
and research benchmark
([46076949612](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46076949612)).
Nine applicable jobs succeeded. Guarded deployment and release-rehearsal jobs
were skipped by their conditions. Combined-status queries for PR head `41e6db8`
and merge/current-main `10b94c9` returned no individual entries, so retain
workflow evidence only for the exact PR head. This result does not validate the
M2-02 candidate; its clean exact-head six-check gate and PR workflows remain
required.

### M2-02 integrated candidate diagnostic - 2026-11-27

Candidate `e3e55d4635a2ee0dd355de995ff704cca4afe0e3` first timed out only when
the full gate ran inside the restricted sandbox: `pytest` reached its fixed
900-second limit and returned `124` (receipt
`results/local-quality-gate-e3e55d4635a2ee0dd355de995ff704cca4afe0e3.json`).
A diagnostic trace localized the wait to Windows asyncio Proactor self-pipe
startup inside Starlette TestClient/AnyIO (`socket.accept`); a standalone
`socketpair()` probe did not return in five seconds under the same sandbox.
Without changing source or tests, the isolated API health test passed outside
the sandbox with one Starlette deprecation warning. The unchanged full gate
then passed on the exact candidate: 989 tests, zero skips, and all six checks.
Its receipt is
`results/local-quality-gate-e3e55d4635a2ee0dd355de995ff704cca4afe0e3-workspace.json`.
The subsequent exact-head gate on `4ccff24cbc73045a4d01fdc9a5aa299d69e59038`
also passed 989 tests, zero skips and all six checks; its receipt is
`results/local-quality-gate-4ccff24cbc73045a4d01fdc9a5aa299d69e59038-workspace.json`.
Both are local-only evidence, not GitHub Actions. Run a new receipt for the
final PR head after any subsequent tracked changes, and verify that PR's
official checks independently.

PR #82 initial candidate opened at exact head
`d542e5e129e091dc649e1a187c96e18c59ccc695`. Diagnostics pinned all results to
that head. Its local gate passed 989 tests, zero skips and all six checks with
the reviewed WorldKernel pin; receipt:
`results/local-quality-gate-d542e5e129e091dc649e1a187c96e18c59ccc695-workspace.json`.
Twelve official checks succeeded and two condition-controlled jobs were skipped.
Python API test/compatibility 3.12/3.13 passed in
[46081696063](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46081696063);
quality, package and non-root container smoke passed in
[46081696099](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46081696099);
site build passed and guarded deployment skipped in
[46081696082](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46081696082);
symbol catalog passed in
[46081696007](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46081696007);
synthetic benchmark passed and release rehearsal skipped in
[46081696075](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46081696075);
and both CodeQL language analyses passed in
[46081693804](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46081693804).
The CodeQL check reported no new alerts
([check details](https://github.com/GustavoMFDS/MirrorMind/runs/140782041800)).
The quality workflow completed coverage measurement and strict retrieval
typing. One non-blocking annotation warns that Actions using Node.js 20 are
being forced onto Node.js 24; it did not fail a check. These are historical
PR-head results only; PR #82 later merged at `c31ecd6`. They do not establish
checks on the merge commit, current main or current M2-03 candidate. Any later
PR head needs its own exact checks.

## PR #77 public CI baseline - 2026-11-27

PR #77 merged normally as `540c47411898cc820ac651c19430017ecd8c20fe` over
main `51c90d2`; reviewed PR head was
`df7c450523a8f3475e0a8161936f6ac80e705720`. Nine official contexts completed
successfully on that exact PR head: `test`, compatibility 3.12/3.13,
`symbol-catalog`, `Analyze (actions)`, `Analyze (python)`, `quality`,
`package` and `CodeQL`. Run links:
[46066734014](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46066734014),
[46066733925](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46066733925),
[46066734009](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46066734009),
[46066732130](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46066732130)
and [140733898759](https://github.com/GustavoMFDS/MirrorMind/runs/140733898759).
The query for combined status on merge commit `540c474` returned no entries;
do not conflate PR-head evidence with checks on the merge SHA.

The PR #77 body records its exact-head local gate: 968 tests, zero skips,
six checks, one known warning and its temporary receipt
`%TEMP%/mm-rex-quality-packaging-final.json` at
`2026-11-27T20:53:44.941779+00:00`. Separate quality evidence measured
89.77% statement coverage, 79.58% branch coverage and 87.09% combined coverage;
strict typing passed on four retrieval files while whole-package mypy found
62 diagnostic errors across 16 files; wheel/sdist build and clean installed
wheel smoke passed on Python 3.13.5. These are PR-head results and do not
validate later commits or the current M2-02 candidate. The pre-PR #77 exact-main
`51c90d2` receipt passed 968 tests, zero skips and six local checks with the
reviewed WorldKernel pin; historic receipt is described below.

The owner-authorized temporary six-check local gate remains complementary for
exact-head validation and the optional pinned WorldKernel dependency. It is
not official Actions evidence. The PR #77 workflows ran on public GitHub-hosted
runners without a paid service, budget increase or protection change. Historical
pre-start failures remain unexplained and are not attributed to billing without
evidence. Preserve zero paid usage and do not register a self-hosted runner or
weaken, bypass or disable checks.

## PR #78 MM-024 exact-head validation

The final published head `8c8f8627a7162cb766a70d264569d3fcc2d442c8` passed
the full temporary local gate at `2026-11-27T21:45:12.655657Z`: 968 tests,
zero skips, all six checks and one existing Starlette/httpx `TestClient`
deprecation warning. WorldKernel `0.0.1` was installed from reviewed source
commit `9b133ef873f2b6a7206c9c5742d40df4fccdb04a`. Receipt:
`results/local-quality-gate-8c8f8627a7162cb766a70d264569d3fcc2d442c8.json`.
Six official jobs succeeded on that exact PR head across three workflows:
documentation catalog in
[46072345590](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46072345590),
Python API test and compatibility jobs in
[46072345631](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46072345631),
and repository quality/package jobs in
[46072345603](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46072345603).
Combined-status queries for its merge commit and current `main` returned no
entries; do not assign those PR-head results to another SHA.

Earlier exact PR head `7059dc55f2f5f2d1bf69c5fc26e3bcbc981c44b7` also passed
at `2026-11-27T21:38:27.280983Z` with 968 tests, zero skips, six local checks,
the same WorldKernel pin and receipt
`results/local-quality-gate-7059dc55f2f5f2d1bf69c5fc26e3bcbc981c44b7.json`;
nine official contexts were observed on that earlier head. Both local receipts
mark GitHub Actions as not checked by the script. These records document the
merged docs-only policy change and do not authorize another source read. Any
later tracked change requires its own exact-head gate.

## PR #65 synchronized candidate

### Integrated main receipt - `51c90d2`

PR #65 merged normally at `51c90d2601b2fba16b03a13a8723df0a54437d92`, with
pre-merge main `2a7641b88b0d97a239d44102d4da9497460f21d1` and reviewed head
`77b3afd6aeb2a2fe7b27489f9b9c4aabb59b9a88` as parents. Exact-main GitHub
checks passed as recorded above. The full local gate passed at
`2026-11-27T20:57:20.907650Z`: 968 tests, zero skips and all six local checks,
with WorldKernel `0.0.1` installed from reviewed source commit
`9b133ef873f2b6a7206c9c5742d40df4fccdb04a`; one existing Starlette/httpx
`TestClient` deprecation warning. Receipt:
`results/local-quality-gate-51c90d2601b2fba16b03a13a8723df0a54437d92.json`.
This is exact-merge local evidence, not a replacement for official checks.

The ancestry-preserving merge of current main `2a7641b` is complete at
`0182eba`. The previous local receipt predates this latest main; it does not
validate the newly combined tree. Every candidate needs the full six-check
local gate on the exact synchronized, documentation-inclusive SHA before
publication. Published head `35bff7824970ebc511e05add240088b2ffd74057`
passed at `2026-11-27T20:26:36.841691Z`: 968 tests, zero skips and all six
local checks, with reviewed WorldKernel `0.0.1` at source commit
`9b133ef873f2b6a7206c9c5742d40df4fccdb04a`. Receipt:
`results/local-quality-gate-35bff7824970ebc511e05add240088b2ffd74057.json`.
All seven observed GitHub checks succeeded on that exact head: `test` and
Python 3.12/3.13 compatibility in
[run 46063704228](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46063704228),
`symbol-catalog` in
[run 46063704465](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46063704465),
`Analyze (actions)` and `Analyze (python)` in
[run 46063699783](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46063699783),
and `CodeQL` at
[run 140723990206](https://github.com/GustavoMFDS/MirrorMind/runs/140723990206).
These results do not transfer to descendants; any
later tracked change requires a new exact-head gate and check observation.
These pre-merge candidate receipts remain historical; PR #65 was later
reviewed and merged at `51c90d2` as recorded above.

The documentation-only descendant
`d454b48477af4691a363622ecf8b2fd85a7e5a60` passed at
`2026-11-27T20:40:28.598238Z`: 968 tests, zero skips and all six local checks,
with WorldKernel `0.0.1` installed from the same reviewed source commit
`9b133ef873f2b6a7206c9c5742d40df4fccdb04a`. Receipt:
`results/local-quality-gate-d454b48477af4691a363622ecf8b2fd85a7e5a60.json`.
All seven observed GitHub checks succeeded on that exact head: `test` and
Python 3.12/3.13 compatibility in
[run 46065329990](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46065329990),
`symbol-catalog` in
[run 46065330030](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46065330030),
`Analyze (actions)` and `Analyze (python)` in
[run 46065326027](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46065326027),
and `CodeQL` at
[run 140729286173](https://github.com/GustavoMFDS/MirrorMind/runs/140729286173).
These checks are public CI; the optional private dependency remains covered by
the separate local gate. A later documentation-only descendant requires its
own local gate, publication and exact-head check observation.

### Pre-latest-main synchronized candidate receipts

Exact head `53a932295c4c981590e6bee105247a65a357eba6` passed at
`2026-11-27T20:08:46.341800Z`: 960 tests passed, zero skips, all six checks,
and one existing Starlette/httpx `TestClient` deprecation warning. WorldKernel
`0.0.1` was installed from reviewed source commit
`9b133ef873f2b6a7206c9c5742d40df4fccdb04a`. Receipt:
`results/local-quality-gate-53a932295c4c981590e6bee105247a65a357eba6.json`.

Its immediately preceding exact documentation candidate
`0ead3ec51e6400e9d216250aa6babef75e3a10f8` passed at
`2026-11-27T20:06:38.086100Z`: 960 tests passed, zero skips, all six checks,
and one existing Starlette/httpx `TestClient` deprecation warning. WorldKernel
`0.0.1` was installed from reviewed source commit
`9b133ef873f2b6a7206c9c5742d40df4fccdb04a`. Receipt:
`results/local-quality-gate-0ead3ec51e6400e9d216250aa6babef75e3a10f8.json`.
Both are `local_gate_passed_not_official_ci`; the script did not check GitHub
Actions. These receipts apply only to their named SHAs and predate the latest
main merges through `f6e10e0` and `2a7641b`. Re-run all six checks on the
final publication head.

### Previous PR #65 code-head receipt - `c6c1326`

Before the latest scalar-payload correction, exact code head
`c6c1326be9332e51b160931de4dd994d54868793` passed the complete local gate:
881 tests, zero skips and all six checks, with WorldKernel `0.0.1` installed
at reviewed source commit `9b133ef873f2b6a7206c9c5742d40df4fccdb04a`. Receipt:
`results/local-quality-gate-c6c1326be9332e51b160931de4dd994d54868793-loopback.json`.
An earlier restricted-sandbox invocation timed out before producing a pass;
its separate failure record is
`results/local-quality-gate-c6c1326be9332e51b160931de4dd994d54868793.json`.
The successful receipt applies only to `c6c1326`, not the current synchronized
candidate, and is local evidence rather than Actions CI.

## Run on the exact intended PR head

In a separate, clean checkout with Python 3.11+ and project development
dependencies installed (`python -m pip install -e ".[dev]"`), get the
current full commit SHA with `git rev-parse HEAD` and run:

```bash
python scripts/local_quality_gate.py --expected-head FULL_40_CHARACTER_SHA
```

Optionally add `--receipt results/local-quality-gate.json` after creating
the ignored `results/` directory. The receipt includes the full
revision, UTC execution time, ordered check names, exit codes and an
explicit `official_github_actions_status=not_checked_by_this_script`.
Use the reviewed Python environment with public development and quality
dependencies already installed; do not install dependencies implicitly.
The tool refuses a dirty tracked checkout or visible untracked files,
a changed or truncated SHA, optimized Python and existing receipt targets.
It stops on the first failed check. Receipts retain legacy fields and add
schema 2, tree SHA, per-check duration, total duration, installed metadata
inventory hash and count, lock hash and integrity status. The inventory
does not prove installation provenance. Before and after each child,
verify the visible checkout and exact revision; compare environment
inventory before and after the gate. Ignore inherited PYTHONPATH,
PYTHONHOME, PYTHONOPTIMIZE, PYTEST_ADDOPTS and PYTEST_PLUGINS in children;
set PYTHONPATH to this checkout's src. Receipt publication refuses
overwrite. This is not a hostile-environment sandbox: ignored files,
transient edits, plugins and unverified package contents remain possible.

The fixed ordered checks are:

1. Public lock input consistency.
2. Installed dependency consistency (`pip check`).
3. Full `python -m pytest -q -rs`.
4. `python -m ruff check src tests examples`.
5. AST source catalog `--check`.
6. Linked repository atlas `--check`.
7. Curated evidence reference `--check`.
8. Capability ledger `--check`.
9. Whole-package mypy.
10. Strict retrieval mypy.

Coverage remains a separate check; no local receipt implies coverage or
official runner success. The hosted Python 3.11 required test job now
runs the full suite under coverage, retains the 85% floor and publishes
the same coverage artifact. The 3.12/3.13 compatibility matrix, typing,
wheel and container jobs remain. Hosted quality typing uses the same
hash-locked public development install as the test job.

### Restricted Windows sandbox note

`TestClient` may create a Windows asyncio event loop whose self-pipe uses a
local TCP socket pair. In a sandbox that blocks loopback sockets, the
`test_health` request can wait in `socket.accept` before application code
runs. A faulthandler stack in `_fallback_socketpair` and a bounded
`asyncio.new_event_loop()` child-process reproduction identify this as an
executor limitation for that run, not proof of a route defect. Do not skip
the test or alter its timeout to obtain a pass. Preserve the failed receipt,
then run the same exact clean SHA and all six checks in an already authorized
local environment where loopback is permitted. A passing local receipt still
does not stand in for GitHub Actions.

### Preserved PR #57 evidence

The owner-reported exact-head retest of `1bf178b5c4b31bcd68072b69748a14249c6c2649`
ran `tests/integration/test_api.py::test_health` successfully in 1.07 seconds,
then passed the complete six-check gate with 700 tests in 23.18 seconds on an
isolated checkout. A later exact-head gate on
`1cff92c1345ab20c0533281809502a33025cff10` passed 712 tests and all five
remaining checks in 22.68 seconds. Both receipts are explicitly
`local_gate_passed_not_official_ci`; neither resolves the cause of the older
`8f906b8` timeout. The current restricted execution separately reproduced a
stack wait during Windows asyncio fallback socket-pair setup; it is recorded
as executor-specific evidence and does not replace the independent pass.

The owner's PR #57 comments `7164856818`, `7164895449`, `7167002881` and
`7169397485` are the source for these decisions and exact results. GitHub
Actions remains unavailable within the approved free budget. Do not make
repeated workflow runs, paid usage, limit increases or runner/workflow changes
to obtain a remote green check. Keep all required check definitions and
repository protections unchanged.

Reviewers must inspect the relevant code, tests, assumptions, and source
rights separately. This local gate cannot validate cloud-specific runner
behavior or missing Linux-only integration details, substitute for
authenticated publisher vintages, or establish forecast calibration.
When quota is available, rerun both official workflows against the exact
integrated changes and investigate any discrepancy.

## PR #60 integration receipts — 2026-11-26

The M2-01 branch was synchronized with PR #62's merged `main` using the
ancestry-preserving merge `a5186a680b307c4ecd9d56321321a5b27048731d`. The
exact merge head passed 845 tests with zero skips, Ruff, source catalog,
repository atlas, evidence and capability checks at
`2026-11-26T03:43:45.974393+00:00`. WorldKernel was installed from reviewed
source commit `9b133ef873f2b6a7206c9c5742d40df4fccdb04a`. Receipt:
`results/local-quality-gate-a5186a680b307c4ecd9d56321321a5b27048731d.json`.

The docs candidate `26e45b4620e9e13e12a745db3c99ead196c656d0` passed the same
exact-head gate at `2026-11-26T03:51:23.258821+00:00`: 845 tests, zero skips,
all six checks, and one existing Starlette/httpx `TestClient` deprecation
warning. Receipt:
`results/local-quality-gate-26e45b4620e9e13e12a745db3c99ead196c656d0.json`.
Both receipts say `local_gate_passed_not_official_ci`; Actions were not checked
by these scripts. The installed WorldKernel source revision was
`9b133ef873f2b6a7206c9c5742d40df4fccdb04a`. Any subsequent tracked change
requires another exact-head gate before publication or review.

The [local-gate regressions](../../tests/unit/test_local_quality_gate.py)
verify fail-closed SHA checking, dirty-tree refusal, ordered manifest,
failure/timeouts, and honesty of the receipt. The source
[`scripts/local_quality_gate.py`](../../scripts/local_quality_gate.py)
is standalone and performs no remote calls or repository mutations.

## Stacked PR and final integration candidate

A passing gate on each PR head does not verify the combined tree. For a
stacked or topologically integrated candidate:

1. Preserve and review each branch head and its exact local receipt.
2. Integrate reviewed commits in dependency order on a separate candidate
   branch/worktree without force-pushing or discarding branch history.
3. Check conflicts, contracts, generated references, API capability parity
   and the final diff on the combined tree.
4. Run the current ten-check gate again on the exact clean integrated SHA and record a
   new receipt. Never reuse a child branch's receipt as evidence for the
   combined commit.
5. Obtain the required independent code/review evidence. If an official
   required check cannot run, leave the PR in review state and report the
   specific unavailable check. A local pass is not a remote check and cannot
   be used to bypass or weaken repository rules.

Do not label a per-branch gate as the final integrated-candidate gate. Record
both sets of evidence separately in the backlog and change report.

### Integrated M1 candidate receipt — 2026-11-25

The local candidate that combines PR #57 with the M1F/M1E stack passed the
exact clean-head gate on `42560e441f5020a5b4319a0f7b56474ef0485681`:

- Pytest: 828 passed in 28.32 seconds.
- Ruff, source catalog, repository atlas, curated evidence and capability
  checks: all passed.
- One existing Starlette/httpx `TestClient` deprecation warning appeared.
- Receipt: `%TEMP%\mirrormind-integrated-42560e441f50-local-gate.json`.
- Status: `local_gate_passed_not_official_ci`; the script explicitly records
  `official_github_actions_status=not_checked_by_this_script`.

This exact receipt covers the combined tree, including the synthetic UCI
evaluator and both exact-pin WorldKernel paths. It does not cover later
documentation commits, GitHub Actions, independent approval of the combined
diff, real-source rights, point-in-time availability, forecast calibration,
or production isolation. Rerun the same command after any subsequent tracked
change; do not reuse this receipt as evidence for a later SHA.

### Corrected engine-provenance candidate — 2026-11-25

The independent review of predecessor `995f55dd4ba039e9990ec7db9aaf2321fa44266a`
found that the selected WorldKernel metrics still declared the test-double
contract. Corrected commit
`74330d811145f10fcaaddadc56c3f95e7c8b7a85` adds selected-engine execution
records and a separately linked test-double parity-oracle record. With the
optional `worldkernel==0.0.1` installed from reviewed source commit
`9b133ef873f2b6a7206c9c5742d40df4fccdb04a`, its exact-head six-check gate
completed at `2026-11-25T21:43:47.564941+00:00`:

- Pytest: 832 passed; no skipped tests.
- Ruff, source catalog, repository atlas, evidence map and capability ledger:
  all passed.
- One existing Starlette/httpx `TestClient` deprecation warning appeared.
- Status: `local_gate_passed_not_official_ci`; the script records Actions as
  `not_checked_by_this_script`.

This gate covers code commit `74330d8`; it does not attest to later status and
handoff edits. After the consolidated PR documentation is committed, rerun the
same exact-head command with `--receipt results/local-quality-gate-<head>.json`.
`results/` is ignored local evidence: preserve it for inspection, but do not
claim it as a repository artifact or official CI. Record the actual final
head and outcome in the PR discussion.

### Census review corrections — descendant implementation head — 2026-11-25

Commit `3c7603677a9ca7fb9f00bc0e959986e5fbb5a3f6` is a Census-only follow-up
on local descendant branch `codex/m1-census-vintage-adapter`. It contains the
four reproduced review corrections: Decimal-context-independent metrics,
first-estimate/revision chronology and unanchored-revision exclusion, plus
fail-closed metric overflow/underflow. The test suite remains synthetic-only.
With WorldKernel `0.0.1` installed from reviewed source commit
`9b133ef873f2b6a7206c9c5742d40df4fccdb04a`, its exact clean-head six-check gate
passed at `2026-11-26T01:48:54Z`:

- Pytest: 877 passed, zero skipped; one existing Starlette/httpx TestClient
  deprecation warning appeared.
- Ruff, source catalog, repository atlas, evidence map and capability ledger:
  all passed.
- Receipt: `results/local-quality-gate-3c7603677a9ca7fb9f00bc0e959986e5fbb5a3f6.json`.
- Status: `local_gate_passed_not_official_ci`; GitHub Actions was not checked.

This receipt covers the implementation and feature-documentation commit. The
subsequent status, backlog, handoff and gate-documentation edits require a new
exact clean-head gate. The branch is not pushed and has no separate PR while
consolidated PR #62 remains open; these Census fixes are not part of PR #62.

### Status-documentation-inclusive descendant — 2026-11-25

After the status, backlog, handoff, change-request and gate-receipt updates,
exact clean commit `a6e3ed3355a1e52712542e6ae0d80d908885a82b` passed all six
checks with 877 tests and zero skips. WorldKernel `0.0.1` remained pinned to
reviewed source commit `9b133ef873f2b6a7206c9c5742d40df4fccdb04a`. One existing
Starlette/httpx TestClient deprecation warning appeared. Receipt:
`results/local-quality-gate-a6e3ed3355a1e52712542e6ae0d80d908885a82b.json`.
Status is `local_gate_passed_not_official_ci`; Actions remains unchecked. This
record does not include later edits to the gate record itself; gate any newer
tracked head separately.

### DecisionTrace V2 chronology correction — 2026-11-25

The independent PR #62 review reproduced acceptance of execution evidence
dated after its enclosing trace. Code commit
`20e7b50f88df046eaf3541c5ea706b2e3b051aad` compares timezone-aware instants
and rejects later evidence while preserving earlier/equal timestamps. With
WorldKernel `0.0.1` installed from reviewed source commit
`9b133ef873f2b6a7206c9c5742d40df4fccdb04a`, its exact clean-head gate passed:

- Pytest: 835 passed, zero skipped; one existing Starlette/httpx TestClient
  deprecation warning.
- Ruff, source catalog, repository atlas, evidence and capability checks:
  all passed.
- Receipt: `results/local-quality-gate-20e7b50f88df046eaf3541c5ea706b2e3b051aad.json`.
- Status: `local_gate_passed_not_official_ci`; GitHub Actions remains unchecked.

This receipt covers code commit `20e7b50`, not the status, backlog, handoff
and gate-documentation update that records it. Rerun the six-check gate on the
exact clean documentation-inclusive SHA before publishing the branch. Preserve
that final SHA and receipt in the PR discussion; never treat either local
receipt as official Actions or integration approval.

## Published Census PR #63 baseline — 2026-11-26

The separate Census branch includes merged `main` at
`a456034c55ed7634ad4768b26788fec09dab1d08` through ancestry-preserving merge
`55e91f7d73c67867edaf1aa790242f6cdbc611b9` (main is the second parent). The
exact merged candidate passed all six checks at
`2026-11-26T03:58:32.075461+00:00`:

- Pytest: 877 passed, zero skipped; one existing Starlette/httpx TestClient
  deprecation warning appeared.
- Ruff, source catalog, repository atlas, evidence and capability checks:
  all passed.
- WorldKernel `0.0.1` was installed from reviewed source commit
  `9b133ef873f2b6a7206c9c5742d40df4fccdb04a`.
- Receipt: `results/local-quality-gate-55e91f7d73c67867edaf1aa790242f6cdbc611b9.json`.
- Status: `local_gate_passed_not_official_ci`; Actions were not checked by the
  local script.

The candidate was published as the separate open PR #63 at head
`b5e989314bcdcb566df479931794a5f56c07d477`. Pilot-status reconciliation
commit `162268ded05eb8ba291025b6cc98e5658ae2e0a1` passed the exact six-check
gate at `2026-11-26T04:49:09.425850+00:00`:

- Pytest: 877 passed, zero skipped; one existing Starlette/httpx TestClient
  deprecation warning appeared.
- Ruff, source catalog, repository atlas, evidence and capability checks:
  all passed.
- WorldKernel `0.0.1` was installed from reviewed source commit
  `9b133ef873f2b6a7206c9c5742d40df4fccdb04a`.
- Receipt: `results/local-quality-gate-162268ded05eb8ba291025b6cc98e5658ae2e0a1.json`.
- Status: `local_gate_passed_not_official_ci`; the script records Actions as
  `not_checked_by_this_script`.

The follow-up documentation head `941d72956d9d00f6fd281fd3a3039a1786777c70`
passed the exact six-check gate at `2026-11-26T04:52:25.496219+00:00`:

- Pytest: 877 passed, zero skipped; one existing Starlette/httpx TestClient
  deprecation warning appeared.
- Ruff, source catalog, repository atlas, evidence and capability checks all
  passed.
- WorldKernel `0.0.1` was installed from reviewed source commit
  `9b133ef873f2b6a7206c9c5742d40df4fccdb04a`.
- Receipt: `results/local-quality-gate-941d72956d9d00f6fd281fd3a3039a1786777c70.json`.
- Status: `local_gate_passed_not_official_ci`; the script records Actions as
  `not_checked_by_this_script`.

The previously published baseline-documentation head
`42a9746d7925e023a97445a6fe6cd4db324173fa` passed the exact gate at
`2026-11-26T05:49:17.262178Z`: 877 tests, zero skips and all six checks. Its
receipt is `results/local-quality-gate-42a9746d7925e023a97445a6fe6cd4db324173fa.json`.
The current status refresh has a separate exact-head gate; its final receipt
is maintained in PR #63. This is local evidence, not official CI; no source
bytes, credential or licensed-data permission is implied. See
[B-08](BLOCKERS.md) for the exact pre-start Actions annotations and their
unresolved alternatives.

### PR #63 published head — 2026-11-26

The exact clean head `5ec904dc0be6555d3651f947ef1f02fdd6ce20f7` passed the
complete temporary local gate at `2026-11-26T15:42:29.443936+00:00`:

- Pytest: 877 passed, zero skipped; one existing Starlette/httpx
  `TestClient` deprecation warning.
- Ruff, source catalog, repository atlas, evidence and capability checks: all
  passed.
- WorldKernel `0.0.1` was installed from reviewed source commit
  `9b133ef873f2b6a7206c9c5742d40df4fccdb04a`.
- Receipt: `results/local-quality-gate-5ec904dc0be6555d3651f947ef1f02fdd6ce20f7-authorized-local.json`.
- Status: `local_gate_passed_not_official_ci`; Actions were not checked by the
  local script.

The exact-head Actions attempts and unresolved alternatives-only annotation
are recorded in [B-08](BLOCKERS.md). This result covers local synthetic tests
and source guards. It does not establish real-source permission, empirical
accuracy, official Actions success or production readiness.

### Census period-close chronology correction — 2026-11-26

Code and feature-documentation commit
`00311c6344e8a70bb72315afc10f4fbd02926d26` rejects any normalized first
estimate or revision published before its reference month closes. The focused
Census selector/evaluator/CLI suite passed 47 tests. Its exact clean-head gate
passed at `2026-11-26T17:35:07.989722+00:00`:

- Pytest: 882 passed, zero skipped; one existing Starlette/httpx `TestClient`
  deprecation warning appeared.
- Ruff, source catalog, repository atlas, evidence and capability checks: all
  passed.
- WorldKernel `0.0.1` was installed from reviewed source commit
  `9b133ef873f2b6a7206c9c5742d40df4fccdb04a`.
- Receipt: `results/local-quality-gate-00311c6344e8a70bb72315afc10f4fbd02926d26.json`.
- Status: `local_gate_passed_not_official_ci`; Actions were not checked.

The restricted sandbox run stalled in `socket.accept` during Windows
`asyncio` self-pipe creation for `tests/integration/test_api.py::test_health`.
A bounded faulthandler reproduction confirmed the known executor limitation;
the interrupted run emitted no gate receipt. The same exact clean SHA then
passed the full gate in the authorized local environment, with all checks
enabled. Status, handoff, backlog and gate-documentation commit
`a09b4c332519547c3ebc81890170873d4bfeee27` passed the same exact-head gate at
`2026-11-26T17:41:09.165939+00:00`: 882 tests, zero skips and all six checks.
Receipt:
`results/local-quality-gate-a09b4c332519547c3ebc81890170873d4bfeee27.json`.
The final acceptance-marker commit receives its own exact-head gate before
publication; the current PR head and final receipt are recorded in PR #63.
Neither local result establishes GitHub Actions success, real-source rights,
publisher authenticity or empirical forecast quality.

### PR #62 merge and separate review branches — 2026-11-26

Independent final review of PR #62 head `0bed1269613eb689e84ad971c7d8f1878767d6cf`
passed the exact six-check local gate with WorldKernel pin
`9b133ef873f2b6a7206c9c5742d40df4fccdb04a`: 835 tests, zero skips, one
existing warning. The ancestry-preserving merge `a456034c55ed7634ad4768b26788fec09dab1d08`
was independently compared to the reviewed head with no tree differences and
passed 835 tests, zero skips, six checks. The post-merge receipt is
`%TEMP%\mirrormind-independent-main-a456034c.json` at
`2026-11-26T03:11:16.900697+00:00`.

Exact published main-based review heads also have these complete local gates:

| PR / head | Pytest | Other checks | Receipt / status |
| --- | --- | --- | --- |
| #60 `fafded...` | 845 passed, zero skips; one existing TestClient deprecation warning. | Ruff, catalog, atlas, evidence and capabilities passed. | `results/local-quality-gate-fafdedae3a76398e0450773065e40384c96d1ed7.json`; `local_gate_passed_not_official_ci`. |
| #63 `b5e989314bcdcb566df479931794a5f56c07d477` | 877 passed, zero skips; one existing TestClient deprecation warning. | Ruff, catalog, atlas, evidence and capabilities passed with the exact WorldKernel pin installed. | `results/local-quality-gate-b5e989314bcdcb566df479931794a5f56c07d477.json`; `local_gate_passed_not_official_ci`. |
| #61 merge head `66fc9fa001eaa6bd3adbc8f8d1606f3743239d21` | 841 passed, zero skips; one existing TestClient deprecation warning. | Ruff, catalog, atlas, evidence and capabilities passed with the exact WorldKernel pin installed. | `results/local-quality-gate-66fc9fa001eaa6bd3adbc8f8d1606f3743239d21.json`; `local_gate_passed_not_official_ci`. |

PR #61 documentation refresh commit
`47fdceb58a2c3802f8e66e5aea51318a698ffe62` passed its exact six-check gate
at `2026-11-26T04:30:28.981947+00:00`: 841 tests, zero skips, Ruff, symbol
catalog, atlas, evidence and capability checks. The one existing warning is
the Starlette/httpx TestClient deprecation. WorldKernel `0.0.1` was installed
from source commit `9b133ef873f2b6a7206c9c5742d40df4fccdb04a`. Receipt:
`results/local-quality-gate-47fdceb58a2c3802f8e66e5aea51318a698ffe62.json`;
status `local_gate_passed_not_official_ci`.

The status/documentation follow-up `20ce86bde740d5b46d7aeba4d13138884e211dba`
also passed the exact six-check gate at `2026-11-26T04:34:17.237663+00:00`:
841 tests, zero skips, all checks passed and one existing TestClient
deprecation warning. The same exact WorldKernel pin was installed. Receipt:
`results/local-quality-gate-20ce86bde740d5b46d7aeba4d13138884e211dba.json`;
status `local_gate_passed_not_official_ci`. The #61 PR body carries the latest
head and receipt; re-run the gate after any additional tracked change.

These receipts cover only the named exact revisions. A later documentation
commit on PR #61 requires a fresh exact-head gate. GitHub Actions was not
checked by these local runs. No runner, paid usage, workflow change or
protection bypass was used. The independent #62 review also recommends keeping
the Census changes separate and retaining #52–#59 as ancestors of the merge.

## Historical PR #87 latest-main synchronization before #92 - 2026-11-28

PR #88 merged cryptography 50 dependency-lock update into `main` at
`00e6cf11ac05a94055242573fd3cfc18086bad10`. The M2-03 branch incorporates
that exact commit with ancestry preserved by merge
`66b591317b375a270b5d0ed682c94e161d52a956`; the merge was conflict-free.

The first attempt at the exact six-check gate in the restricted sandbox
stopped producing output during the API `TestClient` startup and was
interrupted before the configured per-check timeout. It emitted no receipt
and is not counted as a test result. The same unchanged command, exact clean
SHA and all six checks then passed in the authorized local environment with
loopback access:

```powershell
.\.venv\Scripts\python.exe scripts/local_quality_gate.py `
  --expected-head 66b591317b375a270b5d0ed682c94e161d52a956 `
  --receipt results/local-quality-gate-66b591317b375a270b5d0ed682c94e161d52a956-workspace.json
```

Result at `2026-11-28T02:33:41Z`: 1,014 tests passed, zero skips, and Ruff,
catalog, atlas, evidence and capability checks passed. Runtime was 34.21
seconds. One existing Starlette/httpx TestClient deprecation warning remains.
Receipt:
`results/local-quality-gate-66b591317b375a270b5d0ed682c94e161d52a956-workspace.json`;
status `local_gate_passed_not_official_ci`.

This `66b5913` receipt was created while the local venv had
`cryptography 46.0.7`. After PR #88 merged, the local venv was upgraded to
`50.0.0` from public PyPI at no cost; no tracked project file changed. Keep
the receipt above scoped to its original environment. The live PR description
records the gate for its documentation-inclusive head and its current exact
check-run status. Require a fresh gate and check query after every later head;
never transfer the `00e6cf1` or `66b5913` results to it. Exact-main commit
`00e6cf1` separately has 11 successful official check-runs. Local and official
evidence remain distinct.

### PR #87 published head `b931bbe` — pre-correction review candidate

On exact SHA `b931bbe2279dd0865f535e0f56e5165ed402ef96`, the owner-authorized
temporary gate passed **1,014 tests, zero skips and all six checks** under
`cryptography 50.0.0`. One existing Starlette/httpx TestClient deprecation
warning appeared. Receipt:
`results/local-quality-gate-b931bbe2279dd0865f535e0f56e5165ed402ef96-cryptography50-workspace.json`.
This exact SHA's check-run query returned 14 jobs: 12 `success` and two
workflow-conditional `skipped` (`deploy`, `release-rehearsal`). See the live
PR body for run links. These checks show that Actions executed for that SHA;
they do not establish why earlier runs failed before job startup or identify a
billing cause.

An independent review of the same source path reproduced that exact-type
checking an `AgentTurn` was insufficient because `model_copy(update=...)`
skips validation for nested drafts and tool calls. The previous implementation
could emit an empty abstention summary, raise on missing citations/payloads,
or assert on a missing final payload. The current candidate reconstructs the
turn from plain data before use. Run a fresh exact-head gate and exact-SHA
check query for that correction; the receipt and status live in the PR body.

### PR #87 provider-turn correction — exact commit `48e7efe`

The full owner-authorized local gate passed on exact commit
`48e7efe98aae2df3811302fbf7875a2bd8a48dc4`: **1,019 tests, zero skips and
all six checks** (pytest, Ruff, symbol catalog, atlas, evidence map and
capability ledger). Receipt:
`results/local-quality-gate-48e7efe98aae2df3811302fbf7875a2bd8a48dc4-workspace.json`.
One existing Starlette/httpx TestClient deprecation warning remains. The
focused M2-03 unit suite passed 25 tests; whole-package mypy passed all 71
source modules. The receipt records official Actions as not checked by the
local script. Its official check runs were queried separately at the later
published head; see the exact-head record below.

### PR #87 published head `c69f93b` — documentation-inclusive correction

The exact published head
`c69f93b5428b0b1bb265c7039e38d1d99ea90d10` passed the complete owner-authorized
local gate: **1,019 tests, zero skips and all six checks**. Receipt:
`results/local-quality-gate-c69f93b5428b0b1bb265c7039e38d1d99ea90d10-workspace.json`.
The exact check-run query returned 14 jobs: 12 `success` and two conditional
`skipped` (`deploy`, `release-rehearsal`). See [test and compatibility](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46102213546),
[quality, package and container smoke](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46102213543),
[symbol catalog](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46102213563),
[site build](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46102213498),
[benchmark](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46102213579),
[CodeQL](https://github.com/GustavoMFDS/MirrorMind/runs/140847079791) and
[workflow analysis](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46102209976).
The local Docker engine was unavailable; official container smoke passed.
The independent review thread was unresolved at this checkpoint. PR #87 later
merged normally at `45a84d2a4528755a88fccf8d766b5ef18518b9d8`. These
exact-SHA results do not transfer to a later commit.

## Historical M4-01 reconciliation — exact candidate `8a1a80d` — 2026-11-30

The documentation-only M4-01 reconciliation merged current main #126 while preserving both parent histories and combining the overlapping engineering walkthroughs. On exact candidate `8a1a80db5aa0d46552027ea26466f8f2d203b143`, the full schema-2 local gate passed: **1,795 tests, zero skips, and all ten checks**. Pytest took 383.36 seconds; total gate time was 427.10 seconds. The existing Starlette/httpx deprecation warning remains. Ruff, catalog, atlas, evidence, capabilities, package typing (106 files) and strict retrieval typing (five files) passed; integrity remained true. WorldKernel `0.0.1` was present, and its installed `direct_url.json` names reviewed source commit `9b133ef873f2b6a7206c9c5742d40df4fccdb04a`; the gate receipt itself conservatively records general installation provenance as unverified.

Receipt: `results/local-quality-gate-8a1a80db5aa0d46552027ea26466f8f2d203b143-m4-01-unrestricted.json`, SHA-256 `30E47E4F1853D17DDF213759754695BF4F5EE0A1B3C82099552EB7C975FC0210`. Its GitHub field is `not_checked_by_this_script`; this is local validation, not official CI, independent review, a maintenance behavior test, or production evidence.

A restricted-runner attempt on the same SHA reached the unchanged 900-second pytest timeout with exit code 124 and preserved tree/environment integrity. Its receipt is `results/local-quality-gate-8a1a80db5aa0d46552027ea26466f8f2d203b143-m4-01-reconcile.json`, SHA-256 `6E562AF5DB6710BFEC513372FC77359BEF505738B94E8D3C461208931D942B56`. This is an incomplete environment attempt, not a product test failure or pass. The unchanged gate then passed outside that restriction on the same SHA. Any documentation descendant still requires its own exact-head gate.

## Historical M4-01 main #125 gate

PR #127 head `b668f8ae1b489abf050c710fb52b3d3763af3ca7` passed the schema-2 local gate; receipt SHA-256 `B17E31E430702C808BF0FFC1F82164B2338D6FD2430AD2C11B753004DC510BE3`. [Hosted Python CI](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46532564316) passed 1,793 tests with three optional skips and 88.89% coverage. These are exact historical results, not acceptance of a descendant.
