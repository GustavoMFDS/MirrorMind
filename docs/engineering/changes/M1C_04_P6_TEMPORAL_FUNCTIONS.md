# Change request - P6-INT-02 structured temporal functions

## Goal and scope
Implement frozen P6-C structured pair/triple estimators only, in a separate
opt-in module. Use the exact P6-C dictionary modulo global complement,
Beta(1,1) residual match learning, and size/subset/function priors.
Issue #118 comments 7265490327 and 7265796811 record evidence and limits.
No API, default, caller, dependency, data, storage or authority change.

## Acceptance
- Exact tuple of 5..101 observed three-axis states, explicit pair/triple
  dictionary, validation before fit. Same lag ordering and warmup as INT-01.
- Canonical functions (1,1,5,19) per subset size, all inputs essential;
  exact ordering, 343 or 4523 hypotheses per output. Null, identity,
  parity, signed conjunction, signed majority, unsigned selector.
  No signed selector or exactly-one extension. Global complements equivalent.
- Prior size masses pair (1/2,1/4,1/4), triple (1/2,1/4,1/8,1/8),
  uniform subsets then functions. Exact integrated Beta evidence and
  posterior averaging, complete eight-state positive Fraction law,
  immutable per-axis posterior aligned to ordered hypotheses.
- Use finite bitsets for observed contexts and target labels; exact
  match counts, no approximation or pruning. Validate against independent
  sequential Fraction reference, frozen pilot fixtures, function ordering,
  priors, bounds, complement semantics and immutability.
- Full lint, typing, documentation guards and exact-head local gate before
  publication. Chronological sequence and pooling deferred to INT-03.

## Impact map
| Layer | File | Impact |
| --- | --- | --- |
| Experimental source | [census_temporal_functions.py](../../../src/mirrormind/domains/retail/census_temporal_functions.py) | isolated exact fit |
| Tests | [test_census_temporal_functions.py](../../../tests/unit/test_census_temporal_functions.py) | independent rational reference and fixtures |
| Existing consumers | none | unchanged |
| Documentation | maps, atlas, learning, debugging, evidence, catalog | local experimental only |

## Risks and rollback
Finite Boolean dictionary cannot identify arbitrary functions or long
lags; rare/weak relations and shared residuals remain limitations.
Global complement and residual polarity are not separately identified.
No provenance, empirical, causal or operational claim. No new persistence;
rollback by isolated module removal. Frozen P6 archive SHA256
79f4244398188c5795ba10734e32d50eb860fc8430d5213d1a6edd0aeecc7c19.

## Focused validation
25 focused tests passed in 0.91s. Initial test import ordering diagnostic corrected. Full exact-head gate and review pending.

## Exact-head checkpoint
832d5f93fe0430cba2b58ab8cbc6782ba6ad09ad: 1750 tests passed, zero skips, one existing warning, 216.96s pytest, six local checks. Receipt SHA256 d68bb6450f620c01abb9cb72c2802fee68d3812c25dfde08a419b8c6a6bc66b3. Not hosted CI.
