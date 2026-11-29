# Change request - P5-INT-03 adaptive dictionary pooling

## Scope and acceptance
Compose INT-01/02 with generic context experts and the frozen P5-F
dictionary pool (Issue #118 comment 7263004499). Explicit experimental
local entrypoint only. Accept one to 144 observed three-axis binary
states; validate the entire tuple before fitting. Reuse the unchanged
parity and expanded fixed-share multiscale sequences, and learn eight
generic experts (categorical Dirichlet(1/8), factorized Beta(1,1),
each at 12,24,48,96 transitions; last-state context).
Generic experts use uniform initial weights and fixed share 1/16.
Combine the three complete laws using equal, cumulative, fixed-share
1/16 and adaptive hazard (0,1/64,1/16,1/4) with uniform initial hazard
weights. Before issuing, each hazard resets its family weight toward
uniform; update family and hazard posterior only from the actually
issued likelihood and observed target. Keep all seven laws and
diagnostics per issuance, with final unscored row. Positive support
and normalization tolerance 1e-12, no pruning or clipping.
Immutable results, no new dependencies, no default or API change.

## Impact
- [Dictionary pool](../../../src/mirrormind/domains/retail/census_dictionary_pool.py):
  bounded chronological composition of existing structural fits and generic laws.
- [Tests](../../../tests/unit/test_census_dictionary_pool.py):
  independent short-prefix rational reference, frozen P5-F fixtures,
  suffix cap, prefix invariance, malformed inputs and unscored final.
- P3/P4 and existing callers unchanged; INT-04 full native replay separate.

## Verification and risks
Caller owns chronological source-valid history. All estimators use only
last-state context; lag2 remains unrepresented. Adaptive mixture is not
an identified regime law. Generic experts do not discover arbitrary causal
structure. Float weights follow pilot; exact structural and generic
predictives retained at their calculation boundary. Runtime bounded
by 144 states; no throughput, empirical, causal or action claim.
Prior INT-02 exact local gate 7ad54c43: 1690 passed, zero skips, six
checks, 194.85s total; receipt SHA256
7C0D124AC732FD5AA1A7D463657D6B17A7294FC25FF4343A655095293A7EAF8A.
No official CI for this branch. Validate focused tests, typing, lint,
catalog, atlas, evidence and capability guards before committed full gate.
Preserve separate Codex PR #122 and checkout.


Focused validation: 11 passed in 13.95s, Ruff targeted passed. Full gate, independent review and full native replay remain separate. No externally visible capability change.

## Completed native evidence checkpoint

INT-03 gate on 74ca8723c6c784cc09316d1ff762015b9b61e778:
1701 passed, 0 skips, 6 checks, 245.11s total; receipt SHA256
b2475096897290fc1bb8c144ce6b342b5bd06bf4c9afb50d6f051b2e3d91ac52.
Both mypy invocations passed (102 package files, 5 strict retrieval files).
INT-04 native replay: 144/144 paths matched, 144144 native PMFs, 112896
native scores; full evidence and limits in the
[dictionary pool guide](../CENSUS_DICTIONARY_POOL.md).
This supersedes the earlier pending local validation note. No formal
independent review, hosted CI approval, merge or promotion is asserted.
