# Change request - experimental complete joint distribution pool

## Goal and scope
Issue [#118](https://github.com/GustavoMFDS/MirrorMind/issues/118) P3-F
replication supports considering an opt-in joint pool, not a default promotion.
Existing partition predictors construct separate one-step laws. Add a reusable
numerical pooling and prequential update primitive for four supplied full
binary joint laws. This slice does not implement the four expert estimators or
their historical orchestration. No API, default, data acquisition, engine,
persistence, deployment, causal or action change.

## Acceptance and impact
- Four complete canonical binary PMFs, two to six axes, strictly positive
  finite float probabilities; reject malformed, non-normalized or mismatched
  inputs. Preserve normalization and mixture marginals to 1e-12.
- Start uniform; equal, cumulative likelihood and fixed-share (1/8) modes.
  Issue before target; update the immutable state only from the supplied
  issuance and observed state. Bound updates to 48; fail closed on numerical
  underflow. No silent clipping or fallback.
- Test hand-computed posterior, convex marginal identity, history isolation,
  invalid payloads, underflow and update budget.

| Layer | Path | Impact |
| --- | --- | --- |
| Domain research | [census_joint_pool.py](../../../src/mirrormind/domains/retail/census_joint_pool.py) | Numerical pooling and update only |
| Tests | [test_census_joint_pool.py](../../../tests/unit/test_census_joint_pool.py) | Exact small oracles and adverse cases |
| API/storage/WorldKernel | None | Unchanged |

## Evidence boundary
P3-F used synthetic known-truth generators and float64 dependence calculations.
No empirical forecast/model promotion or live capability change. The caller
must enforce chronological issuance/observation and provenance; this in-memory
primitive is not an authenticated or persistent receipt. Numerical equivalence
to the complete prototype requires a later composition test. Review pending.

## Walkthrough and verification
Construct `JointPoolState("fixed_share")`, then pass four complete ordered
laws to `issue_joint_pool`. Every returned PMF retains the weighted expert
marginals up to numerical tolerance. Only after observing a target, call
`observe_joint_pool`; it recomputes the issuance and returns a new state.
An update at the cap or invalid numerical input raises ValueError. The caller
must retain the correct state and bind outcomes to the correct time; replaying
an old issuance is not prevented by this stateless library.

The existing exact two-family and intensity learners remain unchanged.
Conversion of exact rational laws to float is explicit at a future caller;
no arbitrary rounding, fitting or full-history orchestration is provided.
Focused tests: `tests/unit/test_census_joint_pool.py`, particularly
`test_joint_pool_convex_law_and_marginals`,
`test_joint_pool_prequential_modes_and_immutability` and
`test_joint_pool_update_bound_and_underflow`. Evidence-map claim IDs
and promotion remain pending independent review; no live capability changed.

## INT-02: opt-in expert construction
The [expert composition](../../../src/mirrormind/domains/retail/census_joint_experts.py)
accepts 48 binary observations with two to six axes. At each historical
cutoff it fits four 24-state marginal experts: original all-parent-context
mixture, signed lag-copy, equal-prior intercept/context/parity family
mixture (up to three parity parents), and equal 24/12-state family mixture.
The latter three are the frozen P3-C formulas, not aliases for the older
two-family structured predictor. All axes are candidate parents, with no
causal admission. Reuse the existing exact `fit_predictions` intensity
learner for each expert's 24 historical predictions and next issuance.
Convert only the resulting rational PMFs to float, in fixed expert order.
No caller-supplied future target or externally supplied model is accepted.

The [expert tests](../../../tests/unit/test_census_joint_experts.py) cover
constant-history analytical marginals, composition, invalid histories,
future exclusion, and a frozen P3-F shared-parity fixture
(seed 450111, first issuance). All 256 probability masses match the
isolated P3-F reference when rounded to nine decimal places. The reference
was extracted from the original script (SHA256
207a562dcee1c63acf9e65504b1ae25a868d494553d761397b612a7280fc557f).
This is one six-axis reference, not full P3-F replay. The exact learner
cost about 4.95 seconds for that fixture in the local Windows test; full
trajectory cost needs measurement before integration. No new dependencies.
A future bounded chronological runner must compose the expert issuance
with the pool state; no default/API/WorldKernel changes.

## INT-03: chronological composition
[run_joint_sequence](../../../src/mirrormind/domains/retail/census_joint_sequence.py)
accepts 48 to 96 ordered binary observations (2-6 axes). For each cutoff
t=48..len(history), fit the four expert laws on history[t-48:t] once,
issue equal, cumulative and fixed-share pools from their current states,
then update those states using history[t] only if observed. The final step
has no target. Index t is the target index, corresponding to research
origin t-1. Up to 49 issuances and 48 updates are allowed. All three
strategies share the same expert laws. The caller owns data provenance;
an ordered tuple is not evidence of actual release-time chronology.
The runner is a one-step rolling experiment, not a multistep simulator.

Acceptance tests in tests/unit/test_census_joint_sequence.py compare
explicit sequential composition, future mutation and prefix invariance,
bounded update count and shared fitting (mocked at the maximum), invalid
history rejection before fitting. Full P3-F replay and performance
optimization are deferred. No API, defaults, storage or new dependency.

## INT-04A: exact PMF-only optimization
The [integer-scaled path](../../../src/mirrormind/domains/retail/census_joint_exact.py)
reuses the existing adaptive prior and block laws. For each historical step,
the product of marginal denominators is a common scale for both independent
and partition probabilities; multiplying by four also accounts for the
intensity grid. Removing this shared positive denominator from every
hypothesis leaves posterior ratios invariant. At issuance, accumulate
integer masses on a shared denominator and construct exact Fractions once.
The full diagnostic learner remains unchanged. No floating-point approximation,
hypothesis pruning, or new dependency is used in this optimization; conversion
to float still occurs only at the expert/pool boundary.

Seven tests compare exact rational PMFs against the full learner across
dimensions 2-6, zero-likelihood and unequal-denominator cases, and malformed
inputs. The frozen six-axis expert regression also remains unchanged.
An informal local timing on four issuances of seed 450111 went from 21.101s
to 5.322s with identical printed final weights; this is a single paired
workload, not a controlled performance benchmark.

The explicit [single-path replay](../../../examples/m1_census_joint_pool_replay.py)
compares all four experts and three pools (1,792 masses at four cutoffs,
rounded to nine decimal places) to the frozen P3-F script. It runs 49
issuances and 48 updates, using seed 450111 shared_parity2. The reference
digests were extracted from the frozen P3-F prototype, not generated by
the new implementation. The separate full replication completed against
core `3c63ff0784b12012e75ceec980429f74fcf70876`: 72 paths, 288 origins,
2,592 score rows and all 12 frozen scenario digests matched at the declared
seven-decimal score/weight precision and exact history hashes. The portable
local archive SHA-256 is
`3bb1e745eff2f803f7ac09bde4036ae2f0f9c1b75350f98d5fd74a3d402c3578`;
its independent verifier accepted 78 hashed files, 12 scenarios and 2,592
records, and ZIP integrity passed. The archive contains the executed runner,
path results, summary, receipts, README, verifier and manifest; the original
prototype and reference report are identified by hash but are not included.
This archive-backed check is not a new independent execution, hosted CI result
or empirical evaluation. See the [PR replay record](https://github.com/GustavoMFDS/MirrorMind/pull/119#issuecomment-7251949633).

## INT-05 candidate: offline World Laboratory report
The existing [World Laboratory](../../../examples/m1_census_world_lab.py)
has a separate explicit `--joint-pool-config` CLI option. Its bounded JSON
object accepts only four string fields: scenario (stable/shift),
dimension (2-6), seed (uint32) and updates (0-8). It extends the existing
fixed synthetic generator without altering the original 48-state fixture.
There is no uploaded history, browser route, intervention, multistep
rollout, API, persistence or default change. The lower lab budget limits
interactive local compute; the core sequence retains its 48-update cap.
The report includes each observed one-step joint Brier score for all
four experts and three pools, their historical pool weights, the final
unscored PMFs, the history hash and canonical report digest. It does not
claim a real forecast, causal relation, calibrated uncertainty or action.

Example: save {"scenario":"shift","dimension":"2","seed":"320101","updates":"2"}
in a local JSON file and explicitly run
`python examples/m1_census_world_lab.py --joint-pool-config config.json`.
Tests in tests/unit/test_census_joint_lab.py cover matched core scores,
report replay, the zero-update case, malformed and duplicate input, and
validation before fitting. The existing laboratory regression suite also
runs unchanged. Candidate publication remains subject to the INT-04B
full reproduction disposition and review.
