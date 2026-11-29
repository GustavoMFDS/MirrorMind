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
