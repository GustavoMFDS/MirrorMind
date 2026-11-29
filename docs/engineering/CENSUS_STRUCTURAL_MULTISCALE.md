# Experimental structural multiscale learning

[run_structural_multiscale](../../src/mirrormind/domains/retail/census_structural_multiscale.py)
composes the exact [structural residual estimator](CENSUS_STRUCTURAL_RESIDUAL.md).
The caller supplies an observed tuple of 1..144 three-axis binary states
and explicit dictionary (parity/expanded) and strategy (equal/fixed_share).
All states are validated before any fit; no API or default caller exists.

## Chronological execution

At target index t, use only history[:t]. Each window w in (12,24,48,96)
contains at most w observed transitions, hence w+1 states. Truncate to
the available prefix, with no padding. Within one issuance, identical
suffix lengths share an immutable fit. Integrate each window's exact
posterior separately, then convert its eight positive probabilities to
float64 for complete-law pooling. Initial weights are 1/4 per window.
The issued distribution is the weighted sum of the four full PMFs,
not a product of pooled marginals.

If target y has actually been observed, update the window weights using
the likelihoods issued before y: posterior_i = w_i p_i(y) / sum_j w_j p_j(y).
For fixed_share, next weight = (15/16) posterior_i + 1/64. Equal weights
never change. Both strategies retain all hypotheses. There is no pruning,
no rounding-based threshold or synthetic historical observation.
The final issuance has observed=None and does not update. Every immutable
row retains the four exact fits, weights, pooled PMF, target index and
optional observed state. The result is a research report, not a durable
authority receipt or a mutable update API. Caller owns time/provenance.

## Verification and limitations

Evidence MM-MULTIS-001: `test_chronological_reference_and_suffixes`
checks per-issuance window sizes, exact selected suffix fits, independent
rational recurrence (rounded between updates), normalization and final
unscored semantics. Evidence MM-MULTIS-002: `test_frozen_p5e_issuances`
checks weights and predictions at targets 49 and 97 of seed 551101
against the frozen P5-E float prototype to absolute tolerance 1e-12.
[Tests](../../tests/unit/test_census_structural_multiscale.py) also cover
malformed late input, future mutation, uniform prior and equal strategy.
Fourteen focused tests passed before static fixes. The exact INT-02
local gate passed 1690 tests and six checks on 7ad54c43. The integrated
P5-F replay is recorded in the [dictionary pool guide](CENSUS_DICTIONARY_POOL.md);
this is not a full replay of all P5-E ablations.

A longer training window does not add higher-order state context. Fixed
share adapts memory emphasis, not the true change-point process.
No source acquisition, empirical forecast eligibility, causal recovery,
action authority, storage, new dependency or model promotion.
Maximum 144 issuances, 143 updates; runtime depends on prefix length,
dictionary and hardware. No throughput guarantee.
See [change request](changes/M1C_04_P5_MULTISCALE.md).
