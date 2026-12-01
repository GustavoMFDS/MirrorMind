# M4-02 synthetic maintenance reference workflow

Status: merged normally in [PR #130](https://github.com/GustavoMFDS/MirrorMind/pull/130) at `2b2e73f4e5e718c9e8e466e6a3859960da2a5955`, strictly as an offline synthetic experiment. Exact PR head `36bce883cb4ae33cea41cb7aa71884195b5eecfa` has tree `e4f4248c8d1eeab5adb89d1216195c4a14bf9528`, matching integrated main. The owner authorized a scoped exact-head implementation-review exception; no independent review is claimed. M4-03 compatibility, G-04 operational trust and operational release remain separate gates. The M4-01 proposal was integrated at PR #127; PR #128 refreshed its baseline. The owner separately accepted the exact frozen protocol; see [acceptance](changes/m4_02_protocol/ACCEPTANCE.json), [protocol](changes/m4_02_protocol/protocol-review-v4.json), [dataset card](changes/m4_02_protocol/DATASET_CARD_DRAFT.md) and [model card](changes/m4_02_protocol/MODEL_CARD_DRAFT.md). The draft labels in the immutable approved bytes are historical.

## Integration and validation record - 2026-12-01

The exact PR head passed the full local gate: **1,891 tests, zero skips and all ten checks**, receipt SHA-256 `20a0788ef0146474a20f524b531f3bdf3b3b37ab38b3b8e3cd5cf67d4d694c0f`. Official pre-merge CI completed 12 active checks successfully with two expected conditional workflow skips; hosted pytest reported **1,888 passed and three optional WorldKernel skips**, 88.865% coverage, and receipt SHA-256 `cf120ce73546606cf5aa8141614061b78a9320ac340f4642a320b1464454d2a1`. These evidence sources are scoped to the exact head and are distinct from the post-merge status.

Post-merge, four workflows and all nine check runs completed successfully: [Engineering documentation catalog](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46673673593), [Repository quality](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46673673446), [Python API CI](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46673673651) and [Push on main](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46673671729). The Actions allowance and zero-paid-spend policy remain separate from these successful runs.

## Entry point, data flow and impact

Run `python -m examples.m4_synthetic_maintenance` from the repository with its reviewed local Python environment. The command accepts no input, output path, seed or threshold options; it emits validated canonical JSON on stdout. Redirection is the caller's responsibility. No network, file ingestion, persisted raw history, external engine, equipment interface, new API route or actuator exists. Failure of validation prevents report emission. Keep core contracts, generic gateway, retail and WorldKernel mapping unchanged. The public API and its capability ledger are intentionally unchanged: this candidate is a separate local CLI experiment, not an HTTP capability. All costs are fictional cost units, not money; each step is a whole day, age is completed exposure days, downtime is measured in hours, and probability and availability are fractions.

| Source | Responsibility / consumer |
| --- | --- |
| [contracts.py](../../src/mirrormind/domains/maintenance/contracts.py) | Strict immutable daily records; UTC day-end observation and 0-2 day publication delay, consistent failure/repair/age transitions. |
| [innovations.py](../../src/mirrormind/domains/maintenance/innovations.py) | Canonical SHA-256 coordinates, separate failure/delay channels and integer ppm threshold. |
| [generator.py](../../src/mirrormind/domains/maintenance/generator.py) | Two bounded 64-asset, 182-day generated histories; reject missing/duplicate/reordered/discontinuous complete histories. |
| [temporal.py](../../src/mirrormind/domains/maintenance/temporal.py) | Filter both clocks, resolve only immediate previous record, batch retrospective labels separately. Late/missing evidence abstains, not imputation. |
| [risk.py](../../src/mirrormind/domains/maintenance/risk.py) | Pooled Beta(1,1) point estimate, fixed 30-exposure shrinkage per age band, seven-day survival product, exposure floors 100 global and 30 per needed band. |
| [metrics.py](../../src/mirrormind/domains/maintenance/metrics.py) | Matched Brier/log loss and fixed reliability bins, explicit denominators and unknown/abstention counts. |
| [policies.py](../../src/mirrormind/domains/maintenance/policies.py) | Origin-126 frozen fit and operating-ready cohort; 32 paired 28-day replications, independent policy states and common innovations. |
| [trace.py](../../src/mirrormind/domains/maintenance/trace.py) | Eligible snapshot digest, observed counts, risk estimates, assumptions and selected local execution linked into unchanged DecisionTraceV2. |
| [workflow.py](../../src/mirrormind/domains/maintenance/workflow.py) | Separate diagnostic and test prequential phases; predict all origins in each phase before label extraction. |
| [report_contract.py](../../src/mirrormind/domains/maintenance/report_contract.py) | Strict frozen report wire shape; check denominators, selected cohort, exact accounting, digest and pending review before emission. |
| [CLI](../../examples/m4_synthetic_maintenance.py) | Fixed local entrypoint; no data or execution options. |

The protocol fixes 84 training days, six diagnostic origins and eight test origins spaced seven days apart; 384 and 512 asset-origin pairs per generator respectively. Evaluation is prequential: earlier test observations may enter later fits only when observed and available. It is not a fixed untouched training fit. A target is known only for an operating-ready origin with continuous observed exposure until first failure or seven failure-free days; late or missing origin state cannot be reconstructed retrospectively. Do not treat unknown as no failure. No thresholds, bands, seeds or costs were changed after opening results. No confidence/prediction interval, empirical significance or real reliability claim.

Repair has priority, resets age on completion and consumes a whole day. Planned service costs 10 plus 24 downtime units; corrective service costs 40 plus 24 downtime units; horizon-end pending repair is reported but not charged beyond the horizon. Age threshold 60, risk threshold 0.10 plus at least one completed exposure day. Missing risk falls back to corrective behavior and is counted. Each policy receives the same hash innovation at a given replication/asset/day coordinate but may have a different age and hazard. Max transitions 172032 per generator, 344064 across both. No real recommendation or optimality claim. If all initial forecasts abstain, the local comparison payload remains available when executed but V2 outcomes and execution links are omitted rather than inventing forecast references. Trace timestamps are logical, digests are local identity, not signed attestations.

## Observed local experiment (pre-audit source snapshot)

Two CLI runs produced identical 97,606-byte reports, file SHA-256 `a0ccebdfe2c6ffe13665aa10648ce697ef441dfec71ac76b8bcef762abc00c2b`; original replay receipt SHA-256 `9295fac1265794a4dd1f99d2aadd511a56e61123e0d9d98612b24f5d2b79714a`. These are local snapshot evidence, not a claim of exact-commit CI or cross-version byte identity. The strict report validator was added after this replay to audit the existing output, not to tune outcomes. This original replay receipt does not validate the later strict validator or establish a pre-run attestation; exact PR-head validation is recorded above.

| Generator | Test scored / total | Candidate / pooled Brier | Candidate / pooled log loss | Selected assets |
| --- | --- | --- | --- | --- |
| Fixed | 162 / 512 | 0.0674121 / 0.0686824 | 0.2569644 / 0.2647958 | 22 |
| Misspecified | 163 / 512 | 0.0865999 / 0.0885647 | 0.3113644 / 0.3212451 | 19 |

Fixed test abstentions: 348 missing/late, 2 repair due; misspecified: 344 missing/late, 5 repair due. No exposure-floor abstentions in either test phase. Diagnostic scored counts 144/384 and 127/384. Selection and coverage are major limitations. The slight matched-score improvement is descriptive only; no confidence interval, model promotion or generalization.

| Generator / alternative | Mean failures | Mean planned / unplanned downtime h | Mean availability | Mean cost units |
| --- | --- | --- | --- | --- |
| Fixed / corrective | 8 | 0 / 186 | 0.987419 | 496 |
| Fixed / age | 1.9375 | 376.5 / 45 | 0.971489 | 653.375 |
| Fixed / risk | 1.84375 | 378.75 / 42.75 | 0.971489 | 650.5625 |
| Misspecified / corrective | 7.3125 | 0 / 169.5 | 0.986725 | 452 |
| Misspecified / age | 4.1875 | 187.5 / 95.25 | 0.977855 | 519.625 |
| Misspecified / risk | 4.125 | 207 / 94.5 | 0.976386 | 545.25 |

These results trade fewer failures for more total downtime and higher cost in the artificial cases. No winner selected. Model/data cards retain their frozen assumptions; this result addendum is not a protocol change.

## Post-result temporal contract correction

The official CI of reconciled head `617f536083232e572dbd3e283c07aaf3ea72cccf` passed 12 active checks (1,880 public tests, three optional skips; local 1,883 tests). A later hand-authored edge audit found that target-wide adjacency validation raised for conflicts before or after a confirmed failure. Audit SHA-256 `862000b5527419033bb85fe5de296b483948e08d375b6601df3e6f9131b9bafb`. The correction is narrowly scoped to retrospective labels: strict available-row validation and unique keys remain mandatory, forecast-prefix adjacency rejection is unchanged, and a target is interpreted sequentially until its first confirmed failure. Conflicts before that event yield unknown; later adjacency conflicts do not erase the event or poison another asset. Malformed or duplicate target rows still reject. New hand-authored tests reproduced six failures on the original implementation (11 passed) and all 17 passed after the fix. This is a post-result contract correction, not a preregistered new experiment or model tuning. Original reports and protocol/cards remain immutable. The original replay receipt records source hashes checked in memory before/after execution, but was persisted after execution, not an independently timestamped pre-run attestation. Preserve that provenance limitation. A corrected-source freeze and byte-equivalence replay were completed on the exact integrated candidate; the full corrected-head evidence is recorded above. The owner's scoped implementation-review exception enabled integration without independent review; no operational release or M4-03 acceptance is implied.

## Evidence map and limitations

- `MM-MAINT-001`: `tests/unit/test_maintenance_temporal.py::test_maintenance_future_mutation_does_not_affect_origin`. Future fictional rows cannot change the earlier as-of prefix in the controlled regression; no authenticated availability or operational-source claim.
- `MM-MAINT-002`: `tests/unit/test_maintenance_risk.py::test_maintenance_hazard_risk_matches_survival_product`. Hand-authored counts establish the frozen survival arithmetic only; no empirical accuracy, calibration or inference.
- `MM-MAINT-003`: `tests/unit/test_maintenance_policies.py::test_maintenance_policies_share_innovations_without_sharing_state`. Controlled deterministic innovations verify pairing and state isolation in local simulation; no causal or optimal policy inference.
- `MM-MAINT-004`: `tests/unit/test_maintenance_trace.py::test_maintenance_trace_identifies_selected_simulator`. Local result digest and V2 links identify the selected test double; no authenticated provenance or action authority.
- `MM-MAINT-005`: `tests/unit/test_maintenance_workflow.py::test_maintenance_report_contract_rejects_mutated_accounting`. Strict report wire contract rejects selected malformed or inconsistent fields even with a recomputed digest; not a hostile-code sandbox.
- `MM-MAINT-006`: `tests/integration/test_maintenance_cli.py::test_maintenance_shared_contracts_import_without_domain_implementations`. Fresh subprocess denies domain and WorldKernel imports while shared contracts and gateway import; no general dependency or deployment certification.
- `MM-MAINT-007`: `tests/integration/test_maintenance_cli.py::test_maintenance_cli_produces_strict_local_report`. Actual generated cohorts produce a strict local report with no operational authority; no external dataset, model promotion or release acceptance.

## Debugging, rollback and acceptance

Start with `test_maintenance_as_of_excludes_unavailable_events` for a cutoff mismatch; inspect available records, never use future rows to fill origin state. For accounting discrepancies, check integer service days and pending repairs before derived costs. For digest mismatch, compare canonical report and protocol, then source/environment identity; do not rewrite a previously recorded receipt. The CLI is stateless and has no durable business writes. PR #130 integrated only MirrorMind code through normal protected review flow; it did not change protection settings or the separate WorldKernel repository. Exact-head local gate and hosted checks are complete; integration used the scoped owner exception, not independent review. M4-03 compatibility, G-04 operational trust and owner release remain separate gates. No real-source approval, operational acceptance or WorldKernel maintenance mapping is delivered.
