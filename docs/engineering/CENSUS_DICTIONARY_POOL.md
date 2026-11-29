# Experimental dictionary pooling (P5-INT-03)

[run_dictionary_pool](../../src/mirrormind/domains/retail/census_dictionary_pool.py)
accepts an observed tuple of 1..144 binary three-axis states. Validate all
states before any fitting. The entrypoint has no API or default caller.

## Experts and chronology

Reuse two [multiscale structural learners](CENSUS_STRUCTURAL_MULTISCALE.md)
with fixed share 1/16 (parity and expanded). Their complete PMFs are
already issued before their targets, even when the entire prefix sequence
is computed at once. The generic expert computes eight laws: joint
categorical Dirichlet(1/8 each) followed by factorized Beta(1,1), each
over windows 12,24,48,96. Count only transitions in each suffix whose
previous state matches the current query state. Unknown context gives
the uniform law. Calculate conjugate probabilities exactly before
converting to float. Pool eight generic laws with uniform initial
weights and fixed share 1/16. No model receives generator labels.

The three complete laws (parity, expanded, generic) feed four pools:
uniform, cumulative likelihood, fixed share 1/16, and adaptive hazard.
For a hazard h in (0,1/64,1/16,1/4), predictive family weight is
(1-h) times its posterior plus h/3. Issue each hazard-conditioned
complete law, then mix them using the previous hazard posterior.
On actual observed target y, multiply each predictive family weight
by its expert's issued likelihood of y and normalize. Update the
hazard posterior using each hazard-conditioned issued likelihood of y.
No target enters its own predictive law. Equal/cumulative/fixed-share
pools follow the same issue-before-observe order. Initial weights are
uniform; no pruning or clipping. Every row stores all seven complete
laws, generic/cumulative/fixed-share weights, hazard family priors
and hazard weights, observed target or None for the final issuance.
False forecast, causal and action flags remain on the report.

## Verification and limits

Evidence MM-DICTPL-001: `test_independent_rational_pool` compares
the complete-law mixture and chronological weights to a rational
reference rounded between updates; the first two structural laws
are inputs to this independent pooling check, not independently refit.
Evidence MM-DICTPL-002: `test_frozen_p5f_issuances` checks all seven
laws and hazard weights at target97, plus adaptive target49, seed561101
of frozen P5-F, absolute tolerance 1e-12.
[Tests](../../tests/unit/test_census_dictionary_pool.py) cover generic
suffix caps, future mutation, prior and malformed late inputs.
Eleven focused tests passed. The exact INT-03 local gate passed 1701
tests, zero skips and six checks. INT-04 native P5-F replay is complete
(see evidence below). Review and hosted CI remain separate.

This is a bounded synthetic conditional model, not exact regime
identification or arbitrary structural discovery. All experts condition
on the last state only; lag2 failure remains. No source acquisition,
new dependency, API, persistence, default changes, or model promotion.
Caller owns observation chronology, provenance and rights.
See [change request](changes/M1C_04_P5_DICTIONARY_POOL.md) and
[P5-F results](https://github.com/GustavoMFDS/MirrorMind/issues/118#issuecomment-7263004499).

## Native P5-F replay (INT-04, 2026-11-29)

[Registered protocol](https://github.com/GustavoMFDS/MirrorMind/issues/118#issuecomment-7263952642)
and [completed replay](https://github.com/GustavoMFDS/MirrorMind/issues/118#issuecomment-7264391229).
Exact clean source head: `74ca8723c6c784cc09316d1ff762015b9b61e778`.
One native sequence call per frozen path, 144 paths, 12 scenarios,
20,592 observed-target issuances, 144,144 native complete PMFs,
112,896 scored native method-target evaluations, 145,152 including the
prototype P5-B and oracle comparators. Final 144 issuances unscored.
All seven native laws agreed with the frozen prototype within 1e-12;
maximum absolute probability error 1.2989609388114332e-14. Maximum
difference versus rounded frozen per-path metrics 4.999160807539482e-13.
All scenario/subgroup means, worst-scenario means and paired counts
matched. Runtime 1023.955 seconds, four workers; no throughput guarantee.

The summary digest is
`563b0991709c9107a7448aede9a79933dbd303c21d3b12205d15e4e3f64fe742`.
The local portable archive `results/p5f-native-replay-evidence-74ca872.zip`
(4,565,812 bytes) has SHA256
`d77cdabfa2c510d4a1bc9dbbdb18ed173943a4431d3c60d3e6737a113b0acaf5`.
It contains the original P5-A-F archive, exact local gate receipt,
replay/audit scripts, 144 path-score artifacts, summary and manifest.
Stored-artifact audit and ZIP verification passed. This archive is local
and not tracked or remotely published. The prototype report digest is
`3d0445c7ffe9a6f701cefe78c4540eab9b76900515210b308a55047c1518bfce`.

This validates numerical equivalence of the integrated one-step P5-F
mechanisms, not native implementation of all P5-A-D methods or P5-E
ablations, not independent scientific replication and not empirical
validity. P5-B and oracle comparators remain prototype calculations.
Adaptive hazard was best on the frozen macro mean (0.070863655039)
but expanded alone was better on the control subgroup; adaptive beat
expanded on 82/144 paths, not universally. Lag2 remains unsupported.
No promotion, new source authorization, default model or API changes.
