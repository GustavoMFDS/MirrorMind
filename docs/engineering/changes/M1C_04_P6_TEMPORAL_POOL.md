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

## Exact-head checkpoint and full native replay
Core aaa51aea6310c726a1e6a8c470d757ec725c15cc: 1765 tests passed,
zero skips, one existing Starlette warning, 250.03s pytest, all six local
checks. Receipt SHA256 b6fa24bb845bc618f17805da38e3189324fa1eccad2307427eb62bcabea2541b.
P6-INT-04 preregistration: Issue #118 comment 7266389409; completion
comment 7267525990. All 96 P6-E held-out paths reproduced: 13344 actual
origins, 53376 complete PMFs, 427008 probabilities, 43008 native scored
method-target evaluations, 96 final unscored issuances. Both stored
artifact recurrence/aggregate audit and independent generator/oracle
audit passed. Max PMF error 2.970956813896919e-13; max metric error
5.213607323639735e-13; independent oracle error zero; all paired counts
identical. Summary SHA256
6d9966b5caf354e5f7d6dba6edce85d602aea71124c72311abd98bdd7dc44d02.
Local archive p6e-native-replay-evidence-aaa51ae.zip, 15196595 bytes,
103 hashed entries, verified SHA256
e1e476a7f1378827ee28c150566a9bfef9ea094abc1fee0636312303150b0f33.
This is replay of four selected laws, not all research ablations or
recovery posteriors, not independent scientific replication, not
empirical evidence or causal/action/operational authority.
Final documentation-inclusive gate and hosted review remain separate.
