# Change request - frozen experimental joint trajectories

## Scope
Issue #118 P4-A/P4-B (comments 7252005561 and 7252065341) motivates
bounded opt-in integration, not a default model selection. This candidate
depends on PR #119. It preserves all three persistence semantics:
redrawn complete expert mixture per transition; persistent expert with
marginalized partition/intensity; persistent expert and partition/intensity.
Marginal-family uncertainty remains averaged in all three.
The historical two-family frozen dynamics implementation is untouched.

## Contract
`predict_frozen_joint` accepts 48-96 observed binary states of dimension
2-3, one or two distinct ordered projection axes, horizon 1-5, and explicit
strategy (equal/cumulative/fixed_share) and semantics
(redrawn/expert_persistent/full_persistent). It runs the existing P3
chronological estimator to obtain the final issuance weights and fits the
last 48 states' dependence posteriors. Querying a hypothetical input state
changes only evaluation, never historical counts, likelihoods or weights.
The resulting immutable report contains the complete ordered future path
law (maximum 32768 paths), terminal state law, projected cumulative sum
law, issuance weights, updates and explicit negative authority flags.

Use the existing rational posterior and component laws; then use standard
library float64 propagation. Exact zero-posterior hypotheses are omitted,
not positive hypotheses. All components preserve exact marginal mass;
pooled laws must conserve mass and positive support to 1e-12. No clipping,
approximate fallback or sampling. Validate one-step equivalence with P3
before propagation. No API, browser, intervention, new dependency, real
data, causal claim, storage or production promotion.

| Layer | Path | Impact |
| --- | --- | --- |
| Research | [census_joint_trajectory.py](../../../src/mirrormind/domains/retail/census_joint_trajectory.py) | Bounded complete paths and projections |
| Research | [census_joint_experts.py](../../../src/mirrormind/domains/retail/census_joint_experts.py) | Separate observed evidence from query state |
| Tests | [test_census_joint_trajectory.py](../../../tests/unit/test_census_joint_trajectory.py) | One-step parity, projections, rejection, locked P4-B |

## Verification
14 new tests; initial 30 focused tests across trajectory (before the locked
fixture), expert and sequence modules passed. The locked fixture uses
shared_ring seed 470021, target index 64, H5, axes (0,2), 16 observed updates.
All three fixed-share semantics compare path/terminal/cumulative excess
Brier and observed path log loss to P4-B report SHA256
09bcee41ac0fcabc960a29ed42ad1a4c636d276f7ed6bff01094025c6462bfa9,
within absolute 1e-12. The three 32768-path laws are exercised, with true
generator paths independently enumerated. This checks one issuance,
not the entire P4-B experiment. The original P3 locked six-axis expert
reference is also retained. Full exact-head gate and independent review
pending. No default recommendation; full persistence only narrowly
improved mean H5 path error relative to expert persistence in P4-B.
