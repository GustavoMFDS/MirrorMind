# Model card — Issue #118 P4-E synthetic joint recovery

> Research diagnostic only. This card evaluates a finite conditional law; it
> does not claim a deployable forecaster, physical dependency mechanism or
> model recommendation.

## 1. Target, version and provenance

- Study: `issue118-p4e-v1`; frozen protocol recorded in
  [the change request](../changes/M1C_04_ISSUE_118_P4E_RECOVERY.md).
- Estimator: `fit_predictions` in
  [census_innovation_intensity.py](../../../src/mirrormind/domains/retail/census_innovation_intensity.py).
- Target: one of eight three-axis binary states at the next synthetic
  transition. There is no retail quantity, Census value, physical unit or
  business decision target.
- Data: six code-defined synthetic generators only. No external files,
  network access, private snapshot, Census/ALFRED data or WorldKernel input.
- Marginals: oracle `P(axis=+1)=1/2`, supplied at each training origin to
  isolate the conditional dependency learner from marginal-model error.
- Code and reports: study runner
  [`scripts/research/issue118_p4e.py`](../../../scripts/research/issue118_p4e.py),
  generated report
  [`evidence/issue118_p4e_synthetic_recovery.json`](../evidence/issue118_p4e_synthetic_recovery.json),
  and per-replicate records
  [`evidence/issue118_p4e_synthetic_recovery.replicates.jsonl`](../evidence/issue118_p4e_synthetic_recovery.replicates.jsonl).
- Summary report SHA-256:
  `87f86c74c4a5aedcde1b06e0c180fd08e7d7ec3e84b9420d3a5b1c0bf7287fe9`.
- Per-replicate JSONL SHA-256:
  `196cb674683eb671dcda641ab12de85a9107d39d74f3bfa94a3ba589eebaa5d3`.
- Data rights/retention: not applicable to synthetic values; the generated
  report stores aggregate metrics and fixed synthetic seeds, not source data.

## 2. Evaluation design

Each scenario has 96 deterministic training replicates of 24 transitions and
an independent 24-transition synthetic score block. A categorical draw uses
the first 16 SHA-256 bits of the frozen scenario/seed/split/index label. Every
generating probability is aligned to the resulting `1/65536` grid. The test
block is never used to update the posterior.

The scenarios are independent axes, pair `(0,1)` at intensity `1/2`, that pair
at intensity `1`, a global three-axis partition at `3/4`, an out-of-grid pair
at `1/8`, and a per-transition mixture of two pair structures at `3/4` each.
The last two cases are intentional misspecifications. Parameter-recovery
metrics are omitted for them.

The four comparators are the learned joint partition/intensity posterior,
partition learning with non-singleton intensity fixed at `3/4`, the independent
law, and the known generating law. The known law is an oracle reference, not a
candidate. The existing positive singleton prior means an all-singleton
partition represents the independent case.

## 3. Metrics and observed results

The multiclass Brier score is the sum of squared differences across all eight
state probabilities. Log loss uses natural logarithms. Expected scores
integrate exactly over the known generator law for each fitted replicate;
held-out scores average the separate 24-state synthetic score block. Means and
paired win rates below summarize 96 fixed-seed replicates; they are descriptive
simulation results, not confidence intervals or significance tests.

| Scenario | Joint expected Brier | Fixed `3/4` | Independent | Joint expected log loss | Fixed log loss | Joint Brier wins vs fixed |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Independent | 0.876140 | 0.875945 | 0.875000 | 2.083881 | 2.083996 | 2.08% |
| Pair `(0,1)`, `1/2` | 0.856521 | 0.858211 | 0.875000 | 2.002429 | 2.015780 | 77.08% |
| Pair `(0,1)`, `1` | 0.750014 | 0.757855 | 0.875000 | 1.391501 | 1.519940 | 100.00% |
| Global partition, `3/4` | 0.668307 | 0.664473 | 0.875000 | 1.397848 | 1.383493 | 0.00% |
| Pair `(0,1)`, `1/8` (outside grid) | 0.875217 | 0.876135 | 0.875000 | 2.080729 | 2.086012 | 77.08% |
| Switching pair structures | 0.857588 | 0.866754 | 0.875000 | 2.012840 | 2.051116 | 90.63% |

| Matched scenario | Mean posterior mass on true partition | Mean mass on true intensity | Mean joint mass on true pair | Exact MAP recovery rate |
| --- | ---: | ---: | ---: | ---: |
| Independent | 0.828746 | 0.828746 | 0.828746 | 97.92% |
| Pair `(0,1)`, `1/2` | 0.455213 | 0.258366 | 0.197040 | 14.58% |
| Pair `(0,1)`, `1` | 0.999629 | 0.959719 | 0.959719 | 100.00% |
| Global partition, `3/4` | 0.984089 | 0.781615 | 0.778613 | 83.33% |

### Interpretation and negative evidence

- The moderate pair case often improves expected score over fixed `3/4`, yet
  the exact joint hypothesis has only `0.197040` mean posterior mass and wins
  MAP recovery on `14.58%` of replicates. Better predictive score does not
  imply reliable parameter identification.
- The global `3/4` law is inside the candidate family, but joint learning loses
  expected Brier to the fixed-strength baseline in all 96 replicates. The
  prior and short fitting window can misallocate mass even under a matched law.
- Under independence, the learned model is slightly worse than the independent
  baseline on mean expected Brier. The pair with intensity `1/8` is outside the
  grid; the joint model also trails the independent baseline slightly.
- The full-strength pair is an easy, sharply identifiable synthetic case. It
  does not offset the failures above or establish generalization.
- The switching case can score better than the fixed comparator while still
  lacking a single true static partition/intensity pair. This is not evidence
  that the posterior recovered the changing structure.

No model is promoted, automatically selected, declared superior or made
forecast-eligible. The result supports retaining the current no-promotion
boundary.

## 4. Reproduction and tests

Reviewed evidence claim: `MM-CEN-079`.

From a repository environment with the package installed, run:

```powershell
python scripts/research/issue118_p4e.py `
  --output docs/engineering/evidence/issue118_p4e_synthetic_recovery.json
```

The default run generates 576 fitted posteriors and writes a compact scenario
summary plus one JSONL line per replicate. The summary digest is locked by
[`test_default_p4e_report_matches_frozen_protocol_digest`](../../../tests/unit/test_issue118_p4e.py).
The same test locks the separate per-replicate SHA. Other tests check
marginal-preserving normalized generators, SHA draw replay, the multiclass
score definition, all six scenarios and the no-promotion flag. These tests
prove the finite synthetic protocol and output reproducibility; they do not
prove empirical accuracy, scientific significance or causal identification.

## 5. Limitations and next evaluation

This is an i.i.d. one-step study with three binary axes, fixed oracle marginals,
24 training transitions, and a small hand-selected generator set. It does not
evaluate learned marginal uncertainty, covariates, long-run drift, source
availability, real Census/retail outcomes, temporal leakage in a data adapter,
calibration intervals or domain transfer. The out-of-grid and switching cases
show misspecification sensitivity but are not an exhaustive stress test.

Before any forecast or default-model claim, require a separately approved real
snapshot, a predeclared temporal holdout, baselines, coverage/abstention
reporting, uncertainty evidence and independent review. Census option B remains
wait-for-release-archive; this synthetic report does not unblock that gate.

Custom output basenames are supported: resolve replicate_results_file
relative to the summary directory and check replicate_results_sha256.
The default frozen report digests remain unchanged. The custom-output
regression validates this association without altering scientific results.
