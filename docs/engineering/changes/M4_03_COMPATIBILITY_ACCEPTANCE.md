# M4-03 - compatibility and reproducible release acceptance

## 1. Goal and dependency boundary

Baseline: `68e7ce586e6f4182a597eee6671ad6b3dc28d4a2` (PR #131). M4-02 is integrated as an offline synthetic reference, not operational acceptance. The [backlog](../TASK_BACKLOG.md) requires M4-02 and M3-05; At the original baseline, M3-05 was planned and depended on M3-03, M3-04 and B-06. This is preliminary local compatibility work, not a waiver or completion of M3-05. Final release acceptance remains blocked on the documented dependencies and a separate owner decision.

Verify the supported Python versions, actual default workflows with the other domain and optional engine unavailable, exact-pinned retail engine regressions, reject-on-loss mapping, package/API version consistency and reproducible non-authorizing source release preparation. No new maintenance WorldKernel mapping, version bump, tag, release, capability promotion, real data, external provider, payment, deployment or runtime behavior change is authorized. Preserve B-01/B-02/B-04/B-05/B-08, Census option B, UCI #352 stop and separate G-04 gate.

## 2. Acceptance matrix

| Gate | Required evidence | Status at start |
| --- | --- | --- |
| Supported versions | Exact candidate hosted Python 3.11, 3.12, 3.13 tests, actual optional skips recorded | Baseline only |
| Optional engine absent | Fresh full default domain runs under denied engine/opposite-domain imports; no invocation, action or write authority | Targeted regressions planned |
| Exact optional engine present | Reviewed WorldKernel 0.0.1 PEP 610 pin `9b133ef873f2b6a7206c9c5742d40df4fccdb04a`; existing three engine tests execute with no skips and retain parity | Baseline passed |
| Reject unsupported domain | Maintenance scenario rejected before worker launch; existing retail allowlist and strict version checks stay intact | Planned regression |
| Shared contracts | Core/gateway imports independent of domain implementations; trace/report schemas unchanged | Baseline tests passed |
| Reproduction | Preserve frozen maintenance report; two source release preparations byte-identical at exact clean SHA; distinguish source from installed wheel verification | Baseline passed locally; candidate pending |
| Package/API | Existing version metadata alignment, built-wheel and container checks; verify both domains are included in wheel without hard engine dependency | Baseline hosted checks passed; candidate wheel inspection pending |
| Final release | M3-05 acceptance and owner review, exact local/official evidence, no published tag replacement | Blocked; no release authorized |

## 3. Impact map

| Layer | Existing source/test | Scope |
| --- | --- | --- |
| Maintenance | [CLI](../../../examples/m4_synthetic_maintenance.py), [workflow](../../../src/mirrormind/domains/maintenance/workflow.py), [CLI tests](../../../tests/integration/test_maintenance_cli.py) | Full-run import isolation regression; preserve frozen protocol and result |
| Retail | [CLI](../../../examples/m1_retail_decision_workflow.py), [CLI tests](../../../tests/integration/test_retail_synthetic_decision_workflow_cli.py) | Default execution independent of maintenance and engine |
| Shared | [contracts](../../../src/mirrormind/core/contracts.py), [trace](../../../src/mirrormind/core/decision_trace.py), [gateway](../../../src/mirrormind/modules/simulation/gateway.py) | No runtime edits; existing boundary tests |
| Optional runtime | [mapping](../../../src/mirrormind/modules/simulation/worldkernel_mapping.py), [runner](../../../src/mirrormind/modules/simulation/worldkernel_runner.py), [engine tests](../../../tests/integration/test_worldkernel_policy_world_engine.py), [inventory engine test](../../../tests/integration/test_worldkernel_runner_engine.py) | Preserve reviewed pin and retail-only mapping; no external repository edits |
| Release | [preparation](../../../examples/prepare_alpha_release.py), [release guide](../ALPHA_RELEASE.md), [CI](../../../.github/workflows/ci.yml), [quality CI](../../../.github/workflows/quality.yml) | Local preparation and package inspection; no workflow modifications or publication |

No capability ledger change: these checks do not promote a capability or expose a new API. Existing dataset/model cards and decision-trace limitations remain binding. Rollback is a normal revert of the tests/docs; no business state migration or operational change.

## 4. Baseline evidence (2026-12-01)

Exact main `68e7ce5` had nine successful post-merge checks. Python 3.11: 1888 passed, three optional skips, coverage 88.865190850923%; Python 3.12 and 3.13: 1888 passed and three optional skips each. Official job links: [3.11](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46698302510/job/142824383907), [3.12](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46698302510/job/142824384496), [3.13](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46698302510/job/142824384248). Post-merge receipt SHA-256 `7d32d11ef2d2c15e85361f54058ba1978752b87d88248909a7446e512cccaec6`.

Local Python 3.13.5 with existing reviewed WorldKernel pin: 54 focused tests passed, no skips (19.20s). Both real retail engine integration modules, maintenance/retail CLI, portfolio, research preparation and strict mapping tests ran. PEP 610 is declared source metadata, not installed-file attestation. Maintenance report is byte-identical to the frozen prior result SHA-256 `a0ccebdfe2c6ffe13665aa10648ce697ef441dfec71ac76b8bcef762abc00c2b`. Two exact-main local source release bundles were byte-identical across all three files: HTML SHA-256 `7bebf3b8a515c1562f403769fa9182f6c8a75acae315a0433c8764fd2b66d2b6`, checksum file `e0164597a263b1cb2d778bd2efbd3dc17636900e6ab0d062d3bc5743ef7bd0a3`, manifest `453a4429d7556de20676e6d84babd4555ee234096bad6a566a2adb11d205bba2`. Manifest remains preparation-only, publication and official CI verification false; the suggested tag already exists and must not be replaced. Baseline local receipt SHA-256 `7274e8d20f9949c2b42961d8d73ec7040e9ecfbe0315405c57e033afb565128c`. These are baseline observations, not independent review or exact future candidate validation.

## 5. Implementation and review

Add focused non-authorizing boundary regressions before considering any runtime change. Run local checks, exact-head full gate, source and wheel reproduction, then official validation only after separately authorized publication. Document environment differences and preserve mismatches without tuning. Review M3-05 dependency evidence before marking M4-03 or release complete. Do not present synthetic compatibility as empirical or deployment certification.

## 6. Local regression candidate

The existing full maintenance CLI test now executes the actual module in a fresh process that rejects imports of retail, WorldKernel SDK and WorldKernel integration modules and rejects subprocess launch. The new retail test does the inverse for maintenance and checks the existing V2 trace, selected local test double and non-authorization flag. These are import/process regressions, not a security sandbox. The runner regression explicitly constructs a valid maintenance scenario and verifies rejection before the optional worker can launch. No runtime source, protocol or version changed. The targeted suite (maintenance CLI, runner unit tests and both pinned-engine integration modules) passed 24 tests without skips in 19.94s on Python 3.13.5; Ruff passed on both modified test files. Existing baseline direct CLI replay remains separately recorded. Candidate full local gate, wheel inspection and exact-head official CI remain pending.

## 7. Reconciliation against integrated M3 (2026-12-02)

The original candidate `36b3f7fd4a0423b0690115c8cd9d5d72bd6c1103` is retained as first parent; current integrated main `996c44b223cc4b2b5143cfbca7839388f5c2ca38` is the second parent. PR #134 post-merge receipt SHA-256 `f646bf79f137447e5ec2ca63029862b94f2f088700343e3860da8bafc5823bbc` records nine successful checks, three hosted Python versions with 2011 passes and three optional skips each, identical coverage to PR #134. M3 local engineering is integrated, but M3-05 operational acceptance remains blocked on B-06. Seven documentation conflicts were reconciled by retaining integrated M3 documentation and the prior M4-specific additions, with a new dated checkpoint. The prior and current WorldKernel runner regressions are both preserved. No runtime source, workflow, dependency, frozen evidence, version or release changes. Old M4-03 test and package receipts apply only to the original baseline/candidate. Reconciled candidate needs fresh focused tests, exact-head local gate, package/release reproduction and separately authorized official validation. No final M4-03 acceptance or release is claimed.

Reconciliation pre-commit validation: 26 focused tests passed, zero skips, in 34.06 seconds (maintenance and retail CLI, WorldKernel runner and both pinned-engine integration suites). Ruff passed across src/tests; symbol catalog, atlas, evidence and capabilities guards passed. These are focused checks, not the exact committed-head full gate or package replay.

## 8. Integrated preliminary compatibility (2026-12-02)

PR #132 exact head `8be0efe1cda2a06f362351d4ba9d95251692ea26` passed 2016 local tests, zero skips and all ten checks; exact-head source preparation and wheel smoke passed. Twelve active PR checks succeeded; deploy and release-rehearsal were conditional skips. Main `39a48d9b31bc14b8616f4e152cdf781ba1bc9443` matches the validated candidate tree and passed nine post-merge checks. Each hosted Python version passed 2013 tests with three optional WorldKernel skips and one warning; combined coverage 86.4880059970015%. Receipt SHA-256 `effb114698ed40eb5b08730469681bacf375f509a914eab562629eb40242a0cc`. Owner authorized only an exact-head review exception and preliminary integration. Final M4-03 acceptance and operational release remain blocked on M3-05/B-06; preserve G-04.

## PR #136 integration and separate acceptance gates — 2026-12-06

PR #136 merged normally at 978cd0fe7d60e7db435d9f1de257f04d841df97a, with integrated tree 3a9f6d9f4a177d38f4aa2c8ce560d899d821de56 matching its reviewed candidate. The merge does not alter M4-03 acceptance criteria. M4-03 final compatibility acceptance, G-04 and B-06 operational acceptance remain independent gates. The G-02 process-exit test added alongside this note is test-only evidence and grants no operational authority.
