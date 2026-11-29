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
Eleven focused tests passed. Full native replay is separate INT-04.

This is a bounded synthetic conditional model, not exact regime
identification or arbitrary structural discovery. All experts condition
on the last state only; lag2 failure remains. No source acquisition,
new dependency, API, persistence, default changes, or model promotion.
Caller owns observation chronology, provenance and rights.
See [change request](changes/M1C_04_P5_DICTIONARY_POOL.md) and
[P5-F results](https://github.com/GustavoMFDS/MirrorMind/issues/118#issuecomment-7263004499).
