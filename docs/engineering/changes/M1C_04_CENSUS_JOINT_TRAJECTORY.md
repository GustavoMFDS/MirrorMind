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
reference is also retained. The P4 guard source head
`6cd8ea80066ffd5113381b579a858d88a06a5eec` passed the temporary local
quality gate: 1,633 tests, zero skips, and all six local verifiers. The
documentation-only follow-up head
`799528606f2165a4fce4396f687939f1a5b29640` also passed that exact gate.
The subsequent status-refresh head
`36aedb630c5d8068930ed5593ab854f5d408189e` passed the same gate with
1,633 tests, zero skips, six checks and a 156.62-second pytest run.
Both receipts are local evidence; they do not represent a GitHub Actions
run. No
default recommendation follows from the research: full persistence only
narrowly improved mean H5 path error relative to expert persistence in
P4-B, and no method dominated across scenarios, horizons, and scores.

## P4-D.3 candidate: offline World Laboratory
The existing [World Laboratory](../../../examples/m1_census_world_lab.py)
offers an explicit mutually exclusive `--trajectory-config` mode.
Its bounded JSON object requires eight string fields: scenario
(stable/shift), dimension (2-3), seed (uint32), updates (0-8), axes
(one or two comma-separated ordered distinct indices), horizon (1-5),
strategy (equal/cumulative/fixed_share), and semantics
(redrawn/expert_persistent/full_persistent). Unknown, duplicate, missing,
oversized and unsupported values are rejected before fitting.
The generator emits only the observed prefix. The report includes
the complete path, terminal and cumulative laws, observed history hash,
issuance weights, explicit null future observations/scores and canonical
report digest. There is no browser route, external history, intervention
or automatic choice.

Example: save the following JSON in a local file and explicitly run
`python examples/m1_census_world_lab.py --trajectory-config config.json`.

```json
{"scenario":"shift","dimension":"3","seed":"320101","updates":"8","axes":"0,2","horizon":"5","strategy":"fixed_share","semantics":"full_persistent"}
```

The [tests](../../../tests/unit/test_census_trajectory_lab.py) compare the
complete report with the core prediction and exercise input rejection.
The native P4-D replay completed on core commit
`4aa0e1813b06fac52c719d19af629b68e9780ce2`: 36 paths, 108 issuances, 432
horizon queries, 4,320 method/query rows, and 3,024 predictor calls. Seven
scores and four path total-variation comparisons matched the frozen P4-B
archive within `1e-12`; maximum absolute error was `1.27675647831893e-14`.
The full replay was not repeated after the guard source descendant. Both
documentation-only follow-ups separately passed the local gate stated above.
Its replay archive is
`results/p4-native-replay-evidence-4aa0e18.zip`, SHA256
`4AF2AEBE0131031C503D459E66F3738E24E820C15F8B9613CDD7533002AABDED`.
PR #120 remains a draft pending independent review and the owner's
integration decision. The last live head query was `36aedb6`, for which no
workflow run was reported. The live PR description contains the current
exact branch head and latest receipt.

## P4-D.3 review correction: malformed history compatibility
The hypothetical-query refactor initially accessed history[-1] before
validating the outer container. A truthy integer or float raised TypeError
and a dictionary without key -1 raised KeyError, whereas the pre-P4
expert_marginals entrypoint rejected these with ValueError. Restore the
tuple/length guard before indexing, preserving all valid-input formulas.
Seven parameterized regression cases cover malformed containers. No
changes to trajectory enumeration, posterior fitting, laboratory schema,
authority or default behavior. The correction is included in guard source
head `6cd8ea80066ffd5113381b579a858d88a06a5eec`; the documentation-only
follow-ups `799528606f2165a4fce4396f687939f1a5b29640` and
`36aedb630c5d8068930ed5593ab854f5d408189e` also passed the exact gate. The
full native replay remains bound to core commit
`4aa0e1813b06fac52c719d19af629b68e9780ce2`, before this guard, and was not
rerun on the descendant. Review that limitation together with the focused
regressions when evaluating the candidate.

## Hosted typing correction

The first official P4 PR quality job (run 46303881104) passed coverage but
reported three mypy errors: the nested kernel accumulator lacked an
annotation and the variable holding alternative mixtures was inferred as
a fixed-length singleton tuple. Add the precise existing kernel types.
Acceptance: whole-package mypy and strict retrieval mypy pass unchanged;
focused trajectory tests pass; the source logic and evidence remain
unchanged. Impact: internal annotations only, no runtime/API/model change.
