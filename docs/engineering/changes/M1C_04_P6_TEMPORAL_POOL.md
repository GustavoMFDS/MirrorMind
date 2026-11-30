# Change request - P6-INT-03 temporal model pooling

## Scope and acceptance
Implement the selected frozen P6-C/E four complete predictive laws:
pair-context, structured-triple, triple-context and fixed-share pool.
Each expert independently pools windows 24/48/96 using fixed-share 1/16,
then the three issued expert laws are pooled using the same recurrence.
No P6-D expansion, structured-pair ablation, API, default, persistence,
new dependency or authority change. Existing exact fitters unchanged.
Accept only tuples of 5..144 observed three-axis binary states, validate
the entire history before fitting. At target t=5..len(history), each
window uses the last min(t,w+5) states of the observed prefix; identical
suffixes may be deduplicated within an issuance. Convert exact PMFs to
floats only for convex pooling. Initial weights uniform; update using
the actually issued likelihood after observation, fixed-share
15/16 posterior + 1/48 per component. Final issuance unobserved and
unscored. Immutable records expose all nine window laws, three expert
weights, pool weights and four complete laws. Positive finite normalized
laws and weights; no pruning or clipping. All authority flags false.

## Impact map
| Layer | File | Impact |
| --- | --- | --- |
| Source | [census_temporal_pool.py](../../../src/mirrormind/domains/retail/census_temporal_pool.py) | isolated sequence |
| Tests | [test_census_temporal_pool.py](../../../tests/unit/test_census_temporal_pool.py) | recurrence, frozen fixtures and chronology |
| Existing callers and API | none | unchanged |
| Docs | maps, atlas, learning, debugging, evidence, catalog | experimental scope |

## Evidence and limits
Independent rational pooling recurrence (given native component laws),
frozen P6-C complete-law fixtures, suffix/warmup, future mutation,
final issuance and malformed-input rejection. Full P6-E native replay
is INT-04, not claimed here. Bounded refitting may be expensive;
no latency/SLA claim. No causal graph, regime recovery, source rights
or empirical evidence. P6 archive SHA256
79f4244398188c5795ba10734e32d50eb860fc8430d5213d1a6edd0aeecc7c19.
Rollback by removing isolated branch, no migration.

## Focused validation
15 focused tests passed in 24.15s; Ruff passed. Initial mypy fixed-tuple inference diagnostics corrected with explicit variable annotations; no numerical behavior change. Full gate pending.
