# Change request — synthetic joint structure and intensity recovery

## Goal and motivation

`fit_predictions` computes an exact posterior over dependency partitions and a
shared intensity, while P4-D propagates that frozen uncertainty through bounded
joint trajectories. Existing P4-D evidence proves parity with the frozen P4-B
experiment. It does not measure whether the posterior recovers a known
partition/intensity pair or how joint fitting compares with a fixed-intensity
reference under controlled misspecification.

This P4-E diagnostic evaluates that narrow learning question using only
deterministic synthetic data. It does not change runtime APIs, defaults,
capabilities, Census data access, model promotion or action authority.

## Frozen protocol

- Three binary axes with marginal probability `1/2`; candidate state ordering is
  the existing lexicographic order from `itertools.product((-1, 1), repeat=3)`.
- Each replicate has 24 synthetic training transitions and an independent
  24-transition synthetic score block. Training passes the known marginal
  vector at each origin to the existing `fit_predictions` API.
- Six data-generating laws: independent; pair `(0,1)` at intensity `1/2`; the
  same pair at intensity `1`; all three axes at intensity `3/4`; pair `(0,1)` at
  unsupported intensity `1/8`; and a per-transition equal mixture of pair
  `(0,1)` and pair `(0,2)`, each at intensity `3/4`.
- A partition law shares one Bernoulli draw within each block. Each transition
  mixes that law with the fully independent law at its declared intensity.
  The regime-mixture case redraws its structure at every transition and is
  intentionally outside the static-hypothesis model.
- Generate each categorical draw from the first 16 SHA-256 bits of
  `issue118-p4e-v1:{scenario}:{seed}:{split}:{t}`. All generator probabilities
  are integer multiples of `1/65536`; the draw is therefore exact on this grid.
  Seeds are `480001 + 1000 * scenario_index + replicate_index`.
- Run 96 deterministic replicates per scenario. Compare the learned joint
  posterior, the existing fixed-`3/4` partition posterior, the independent
  baseline, and the known generating law. Report realized held-out Brier/log
  loss, exact-law expected Brier/log loss, and posterior mass on the generating
  partition/intensity pair only where that pair belongs to the fitted family.
- Report all scenarios and paired outcomes. No significance claim, threshold,
  tuning, ranking-based selection or model promotion is allowed.

## Acceptance criteria

- [ ] The experiment is deterministic, bounded, and uses no external data or
      non-standard dependency.
- [ ] Generator laws normalize and preserve each declared marginal.
- [ ] The report includes all six scenarios, all four comparators and explicit
      scope/limitations; misspecified scenarios do not claim parameter
      recovery.
- [ ] Regression tests verify replay identity and the no-promotion boundary.
- [ ] Technical, learning, debugging, atlas and evidence documentation explain
      execution, interpretation, diagnosis and limitations.
- [ ] The exact final commit passes the repository's complete local gate.

## Impact map

| Layer | Symbol or file | Change | Evidence |
| --- | --- | --- | --- |
| Existing estimator | `census_innovation_intensity.fit_predictions` | No | Existing exact posterior and fixed-intensity API |
| Research protocol | `scripts/research/issue118_p4e.py` | Add deterministic study runner | Protocol tests and reproducible report |
| Tests | `tests/unit/test_issue118_p4e.py` | Add generator, scoring and replay regressions | Named pytest selectors |
| Research evidence | `docs/engineering/evidence/issue118_p4e_synthetic_recovery.json` | Generate report | SHA-256 and replay command |
| API, stored state, capability ledger | None | No | Research script is offline and opt-in |
| External projects/data | None | No | No WorldKernel dependency or external data |

## Risks and limitations

The evaluation conditions on oracle marginals, has only three axes and samples
24 transitions for fitting. It isolates partition/intensity learning from
marginal-model uncertainty, temporal covariates, real-data availability,
causal identification and production behavior. Its generated score block is
not an empirical or Census holdout. Finite samples can leave posterior mass
diffuse or favor a wrong hypothesis; such outcomes remain findings, not a
reason to alter the frozen protocol or select a winner.

## Review correction: custom evidence output linkage

The CLI accepts a custom summary path but previously recorded the default
replicate filename, even when it wrote a differently named JSONL sibling.
The correction is limited to the output metadata: derive the reported
basename from the actual sibling path before serializing the summary.
The generator, scores, posterior, default output names and locked scientific
digests must remain unchanged.

Acceptance: a custom output in a fresh directory must reference the actual
JSONL sibling by basename and its SHA-256 must match the file bytes; the
default report and JSONL digests must still match the frozen protocol.
Impact: research CLI and its focused regression only; no domain, API,
capability, data-access or model-promotion change.
