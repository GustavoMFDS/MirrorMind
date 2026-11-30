# Change request - P5-INT-02 chronological multiscale structural learning

## Scope and acceptance
Compose the validated structural residual estimator with the frozen P5-E
window strategy (Issue #118 comment 7262922647). Explicit local synthetic
entrypoint only; no API, dependency, source authorization or default change.
Accept an exact tuple of 1..144 three-axis binary states and explicit
parity/expanded dictionary and equal/fixed_share strategy. Validate the
entire history before fitting. Windows are 12,24,48,96 transitions
(truncated to available evidence; include one more state). Initial weights
are uniform. Issue complete predictions before each observed target, update
using its actual issued likelihood and fixed share 1/16 toward uniform;
equal strategy never updates weights. Final issuance has no observed target.
Use the existing exact posterior per window and float64 convex weights as
in the frozen pilot. No positive pruning, clipping, or source claims.
Immutable chronological output includes each window law, weights, combined
law and observed target (None for final). Bounded to 144 issuances and 143
updates. Deduplicate identical suffix lengths within one issuance only.
No persistent state, caller-supplied weight receipt or mutable global cache.

## Impact
- [census_structural_multiscale.py](../../../src/mirrormind/domains/retail/census_structural_multiscale.py):
  isolated sequence composition; existing structural estimator unchanged.
- [test_census_structural_multiscale.py](../../../tests/unit/test_census_structural_multiscale.py):
  chronological reference, window bounds, P5-E fixed fixtures, invalid inputs.
- Existing P3/P4 and API unchanged; no externally visible capability change.
- P5-INT-03 dictionary pooling is separate. Full native replay deferred to INT-04.

## Risks and verification
Long prefixes can cost seconds per sequence; no throughput promise.
Caller owns source identity and actual availability chronology. Longer
learning memory is not a higher-order conditional model. No empirical
forecast, causal or action claim. Test exact suffix laws, independently
recompute weights, check prefix mutation, equal strategy, malformed late
states, frozen P5-E issuance at targets49/97 and unscored final. Use
whole-package/strict retrieval mypy, Ruff, four structural checks and
exact committed full gate. Preserve Codex checkout.
Prior INT-01 gate 3746a202: 1676 tests, zero skips, six checks, 224.47s
total, receipt SHA256 FC19FCB79B9EA775AEE3C3DD560EE8EC8D038F16623751D436B0B6683CD9468E.
No official CI is asserted for the local branch.


Focused tests: 14 passed in 10.88s before static corrections. Initial import-order lint and mypy inferred fixed-length weight tuple were corrected (explicit Weights annotation); no math change. Full gate and review are separate. No externally visible capability change.

## Completed local checkpoint

Exact head 7ad54c43fe7106c3285b99e5caab2fc8acc5f2e5 passed 1690 tests,
zero skips and six checks (194.85s total). Receipt SHA256
7c0d124ac732fd5aa1a7d463657d6b17a7294fc25ff4343a655095293a7eaf8a.
The [integrated P5-F replay](../CENSUS_DICTIONARY_POOL.md) is complete
on descendant 74ca872, not a full replay of all P5-E ablations.
Independent review and hosted CI remain separate.
