# Change request - P6-INT-01 temporal context posterior

## Goal and scope
Implement only the frozen P6-B pair and P6-C triple context one-step
estimators as opt-in synthetic functions. Issue #118 comments 7264890081,
7265010257 and 7265796811 record protocol and results. No change to P5,
existing callers, API, default behavior, dependencies or data authority.
Structured functions and chronological pooling are separate slices.

## Acceptance
- Exact tuple of 5..101 observed three-axis binary states, explicit pair or
  triple dictionary; reject invalid input before fitting.
- Predictors ordered lag 1..4 then axis 0..2; all unordered subsets up to
  size 2 or 3, 79 or 299 hypotheses per output. First five states are warmup;
  score only target indices 5..len(history)-1; at most 96 target observations.
- Frozen size priors (1/2,1/4,1/4) or (1/2,1/4,1/8,1/8), uniform within
  size; independent Beta(1,1) for each context. Integrate exact evidence
  and posterior predictive without pruning; complete positive canonical
  eight-state Fraction law and per-axis parent-set posterior.
- Validate against an independent sequential Fraction reference, frozen
  prototype fixtures, support/normalization, suffix semantics, bounds and
  malformed input. Immutable output with false forecast/causal/action flags.
- Focused tests, lint, mypy, docs guards, exact-head full gate before publication.

## Impact map
| Layer | File | Impact |
| --- | --- | --- |
| Experimental source | [census_temporal_context.py](../../../src/mirrormind/domains/retail/census_temporal_context.py) | new pure bounded fit |
| Tests | [test_census_temporal_context.py](../../../tests/unit/test_census_temporal_context.py) | independent reference and fixtures |
| Existing callers/API | none | unchanged |
| Docs | system map, atlas, debugging, learning, evidence and catalog | new local scope only |

## Risks and rollback
Caller supplies chronology; observed binary states do not certify source
rights or availability. Factorized output laws cannot express arbitrary
shared innovations; weak and rare relations may not be identified. Parent
posterior is predictive, not causal. No empirical evidence or operational
approval. Remove isolated branch to roll back; no migration.
Frozen P6 archive SHA256
79f4244398188c5795ba10734e32d50eb860fc8430d5213d1a6edd0aeecc7c19.

## Focused validation
24 tests passed in 0.76s; focused Ruff passed. Exact-head full gate remains pending until receipt.

## Exact-head checkpoint
534e6e182d5b8398689d0d37051d69f04084149e: 1725 tests passed, no skips, one existing Starlette warning, 255.60s pytest, all six local checks. Receipt SHA256 fabb229aa5b9d9d25c5dd8455ea7804a34df990047616ea03af58f69db2a97fe. Not hosted CI.
