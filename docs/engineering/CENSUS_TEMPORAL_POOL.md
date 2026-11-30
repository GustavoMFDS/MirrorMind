# Experimental P6 temporal model pool

## Purpose and boundary
[run_temporal_pool](../../src/mirrormind/domains/retail/census_temporal_pool.py)
reproduces the selected four complete laws from P6-C/E: pair-context,
structured-triple, triple-context and their fixed-share combination.
No existing runtime consumer, API, default, new dependency or authority
change. P6-D variants and structured-pair ablations stay research-only.
Input is exactly a tuple of 5..144 observed three-axis binary states.
The entire input is validated before fitting.

## Architecture and chronology
At target index t, use history[:t] only. For windows 24, 48, 96
the training rows correspond exactly to the last min(t,w+5) states.
The first five states are warmup; at most 96 observed targets per fit.
The immutable rolling masks retain only observed training rows; append
after issuance and shift out the oldest row at capacity. Each distinct
window length shares one prepared context and target representation
between the [context estimator](CENSUS_TEMPORAL_CONTEXT.md) and
[structured estimator](CENSUS_TEMPORAL_FUNCTIONS.md). Identical suffix
lengths within one issuance reuse their exact fits. The structured
expert computes its exact predictive law without materializing an
unused complete posterior; public standalone fits still return it.
Each expert independently combines its three complete window laws;
then the three expert laws are combined, never their marginals.
All exact component PMFs are converted to floats for convex mixing.
Each weight vector begins uniformly. After issuing a law and observing
the actual target, update weights by normalized issued likelihood,
then mix 15/16 of the posterior with 1/16 of the uniform prior.
No clipping, pruning or future evidence. The final target index equals
len(history) and has observed=None; it is unscored.

Immutable issuance records retain nine window laws, three window-weight
vectors, the expert pool weights and all four complete canonical
eight-state laws. Weights are those used at issuance, not after update.
Finite positive normalized support is checked to 1e-12.
The sequence is experimental; all three authority flags remain false.

## Evidence
- MM-TPOOL-001 (`test_rational_pool_recurrence_and_suffixes`):
  independent rational recurrence given exact native component laws.
- MM-TPOOL-002 (`test_frozen_p6c_pool_issuances`):
  P6-C selector seed 630701, origins 29,49,97, all four laws.
- MM-TPOOL-003 (`test_future_mutation_and_final_issuance`):
  issuance invariance under future mutation, final unobserved target.
- MM-TPOOL-004 (`test_window_cap_and_suffix_deduplication`):
  full sequence length and suffix bound with test-double fitters.
- MM-TPOOL-005 (`test_invalid_history_before_pool_fit`): input guards.

Run `python -m pytest tests/unit/test_census_temporal_pool.py -q`.
See [change request](changes/M1C_04_P6_TEMPORAL_POOL.md).
Full P6-E native replay of the four selected laws passed at core
aaa51aea6310c726a1e6a8c470d757ec725c15cc; see the change request for
exact receipts and limits. Refitting is bounded but
potentially expensive; no performance SLA or empirical claim.

## Debugging and learning
Compare the observed prefix and suffix target indices first, then
inspect window weights and expert weights before the target is observed.
A uniform cold start must yield uniform complete laws. Mutation of
future states cannot change an earlier issuance. Derive the fixed-share
recurrence independently from the actual issued likelihoods.
Do not treat posterior weights as causal, regime, source or action
authority. Weak or rare relations, lag5, parity4, and arbitrary shared
residuals remain unsupported. Rollback is isolated removal, no migration.

## Internal performance regression

The optimized source candidate OPT-05D was selected by a rotated
27-run engineering benchmark and matched all 96 historical native P6
receipts (including final issuances, window laws and issuance weights).
The later type-alias consolidation is a separate candidate and needs
its own gate; these historical receipts do not attest to that tree.
See [change request](changes/MM_OPT_05_06.md).
MM-TPOOL-006 (`test_rolling_preparation_matches_every_batch_window`):
three bounded histories, every window at every origin, exact prepared
object equality against the batch implementation. This is not a
universal proof of equivalence, new scientific validation or SLA.
