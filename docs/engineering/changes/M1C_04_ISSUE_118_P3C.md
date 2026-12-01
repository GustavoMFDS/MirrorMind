# Issue #118 P3-C — joint lag-structure and intensity research

> Frozen synthetic research protocol. This is not a runtime feature, model
> promotion, production evaluation, or authorization to acquire external data.

## 1. Goal and current behavior

The integrated `learn_partition_intensity` path learns a posterior over
complete contemporaneous innovation partitions and a shared-strength grid,
conditional on marginal predictions from `learn_modular_ports`. It emits an
exact joint PMF and conserves those marginals. The existing model does not
compare higher-order lagged context tables with signed lag-copy/parity
mechanisms, and it has no recency window. The relevant implementation is
[`census_innovation_intensity.py`](../../../src/mirrormind/domains/retail/census_innovation_intensity.py),
with the conditional parent model in
[`census_modular.py`](../../../src/mirrormind/domains/retail/census_modular.py)
and [`census_port_learning.py`](../../../src/mirrormind/domains/retail/census_port_learning.py).

Issue #118 P3-A found that a lag-copy marginal estimator improved its six
scenario means but did not make adaptive partition strength uniformly better
than fixed strength or independence. P3-B found the marginal improvement only
on parity-3 and higher adverse joint error for the lag-copy/adaptive candidate
than the original adaptive candidate (`0.09536032` vs `0.09119421` mean
conditional expected excess joint Brier). P3-B also found large shared-residual
errors (`0.352174` vs `0.343603`). These isolated results are recorded in
[the P3-A execution comment](https://github.com/GustavoMFDS/MirrorMind/issues/118#issuecomment-7250604468)
and [the P3-B execution comment](https://github.com/GustavoMFDS/MirrorMind/issues/118#issuecomment-7250686560).
They remain exploratory and do not establish a general ranking.

This protocol tests whether a Bayesian mixture that learns lagged structure
and relation intensity together is a useful candidate under fresh synthetic
families, and whether a shorter evidence window helps after a change. The
result may be negative; the existing repository model remains the baseline.

### Capability status

- Previous and proposed runtime capability status: unchanged; no API or
  capability-ledger entry is added.
- The new estimator is research-only in `scripts/research/`; it is not
  imported by `src/`, the API, or the production workflow.
- No numeric claim about real retail demand, a real forecast, causality,
  action authority, or production readiness is in scope.

## 2. Frozen acceptance criteria

- [x] Enumerate all parent subsets of size 0–3 from the six lag axes
  (including the target axis's own preceding value) for each output axis. The
  empty subset is one intercept model.
- [x] For each non-empty subset, compare a Beta-Bernoulli context table with
  a signed-copy model for one parent or a signed-parity model for two/three
  parents. Enumerate both relation polarities. Give equal prior mass to
  parent-set sizes 0–3; within non-empty sizes, split prior mass equally
  between the context and relation families, and split relation mass equally
  between polarities. Represent each structural hypothesis once.
- [x] Integrate Beta(1,1) response parameters analytically in model evidence
  and predictive probabilities. Preserve the posterior over structure and
  the conditional relation-intensity estimate; do not tune on evaluation
  paths.
- [x] Form a six-axis one-step PMF by multiplying the six fitted conditional
  probabilities given the immediately preceding state. State explicitly that
  this assumes conditionally independent residuals and cannot represent a
  shared same-step shock.
- [x] Compare full 24-transition and recent 12-transition versions against
  the actual repository independent, fixed-partition, and joint
  structure/intensity predictors. Use identical path, origin and observed
  target for every candidate.
- [x] Evaluate nine predeclared synthetic families, four fresh deterministic
  paths per family, and target origins 55, 63, 71 and 79. Regime changes
  occur before target index 64. Generate paths through index 79 using the
  versioned SHA-256 draw labels below.
- [x] Primary metric: exact-generator conditional expected excess joint
  Brier, `sum_x (Q(x | previous) - T(x | previous))**2`. Secondary metrics:
  marginal excess Brier and conditional excess log loss. Also report
  posterior mass on the true parent set and, where defined, the true signed
  relation family/polarity and its posterior mean match probability.
- [x] Aggregate by scenario and by path. Report paired wins/ties/losses for
  recent-12 versus full-24 and each family-mixture version versus the
  repository adaptive partition model. No significance or promotion claim
  from four paths per scenario.
- [x] Verify prior/posterior normalization, PMF normalization and positive
  support, marginal conservation, deterministic path generation, target
  cutoff, future-mutation invariance and byte-identical full replay.
- [x] Preserve adverse scenarios and report every predeclared model/scenario.
  Do not change runtime defaults, APIs, capabilities, or shipped forecast
  status on the basis of this study.

### Candidate families and data generation

The nine scenario indices are fixed in this order:

| Index | Scenario | Conditional mechanism |
| ---: | --- | --- |
| 0 | `biased_intercepts` | Independent axis outcomes with fixed positive rates `1/5, 3/10, 2/5, 3/5, 7/10, 4/5`. |
| 1 | `self_copy` | Each axis copies its own preceding sign with probability `3/4`. |
| 2 | `positive_ring` | Each axis copies the preceding axis `(a-1) mod 6` with probability `3/4`. |
| 3 | `negative_ring` | Each axis inverts `(a-1) mod 6` with probability `3/4`. |
| 4 | `parity_2` | Each axis matches the product of preceding axes `(a-1, a-2) mod 6` with probability `3/4`. |
| 5 | `parity_3` | Each axis matches the product of `(a-1, a-2, a-3) mod 6` with probability `3/4`. |
| 6 | `heterogeneous_graph` | Per-axis `(parents, polarity, match probability)`: `0: ((1), +, 5/8)`, `1: ((0,2), -, 3/4)`, `2: ((1,3,5), +, 7/8)`, `3: ((4), -, 5/8)`, `4: ((3,5), +, 3/4)`, `5: ((0,2,4), -, 7/8)`. |
| 7 | `shared_parity_2` | Parity-2 relations with one common match/mismatch draw shared by all axes; deliberately violates the candidate's independent-residual assumption. |
| 8 | `structure_and_intensity_shift` | Before target 64, self-copy at `7/8`; from target 64, parity-2 at `5/8`, with independent per-axis residual draws. |

Seeds are `430001 + 10*i + j`, for scenario index `i=0..8` and replicate
`j=0..3`. Each initial axis is `+1` when the first SHA-256 byte of
`p3c-v1:{seed}:initial:{axis}` is below 128, and `-1` otherwise. Each
transition draw is the integer value of the first eight SHA-256 bytes of
`p3c-v1:{seed}:{target}:{axis}`, interpreted big-endian and divided by
`2**64`; compare that value with the scenario's exact rational threshold.
For relation families, output is `polarity * product(parent signs)` when
the draw is below the match probability and its negation otherwise. For
`biased_intercepts`, output is `+1` when the draw is below the listed rate
and `-1` otherwise. The shared-residual scenario uses axis zero's draw for
every output axis; its exact conditional law is the two outcome vectors
formed by applying one shared match/mismatch choice to all six parity signs.
No environment randomness, external source, customer data, or acquired data
is used.

### Model construction and scoring

Each candidate parent subset uses lag-one signs only and may include the
target axis's preceding value. A context candidate stores a Beta(1,1) Bernoulli response model for
every parent-sign context. A signed relation candidate uses
`polarity * product(parent signs)` as its predicted sign and a Beta(1,1)
probability of matching it. The empty parent set occurs once as an intercept
candidate. Candidate likelihood is the product of exact integrated
Beta-Bernoulli likelihoods; posterior weights and probabilities use rational
arithmetic. The new joint PMF is the product of the six posterior-averaged
conditional Bernoulli probabilities. Thus it learns per-axis graph-family
and intensity posteriors jointly, but factorizes the next-state residuals.

For each target origin, the repository models receive the preceding 48 states
as required by their public research contracts. The new model receives only
the trailing 24 or 12 observed transitions ending at `origin - 1`. The target
at `origin` is scored only after all candidate PMFs are constructed. The true
conditional law is enumerated from the generator, including exact common
noise outcomes in `shared_parity_2`.

## 3. Impact map and compatibility

| Layer | Relevant path/symbol | Change? | Evidence |
| --- | --- | --- | --- |
| Research entrypoint | `scripts/research/issue118_p3c.py::main` | Add isolated CLI only | Full exact-seed replay and report digest |
| Research estimator | `scripts/research/issue118_p3c.py::fit_joint_family` | Add isolated candidate only | Exact posterior and PMF regressions |
| Existing model | `src/mirrormind/domains/retail/census_innovation_intensity.py::learn_partition_intensity` | No | Existing exact model is comparison baseline |
| Existing parent learner | `src/mirrormind/domains/retail/census_port_learning.py::learn_modular_ports` | No | Existing marginal model is shared by partition baselines |
| Tests | `tests/unit/test_issue118_p3c.py` | Add research regressions | Normalization, evidence, cutoff and future mutation |
| API, state and capability ledger | Existing public contracts | No | No runtime imports or externally visible behavior |
| External data / WorldKernel | None | No | No acquisition or cross-project changes |

No runtime compatibility or migration changes. Script output contains only
aggregate synthetic metrics, model identifiers, counts, and SHA-256 digests;
it does not serialize generated paths or raw customer/source content.

## 4. Constraints, risks and non-goals

This finite mixture is a new research candidate, not a validated forecast.
Four paths per family are intentionally small and cannot estimate a stable
generalization ranking. The fixed six-axis generator set is synthetic and
does not represent a retail source. The factorized residual law cannot model
shared same-step shocks; the adverse scenario must remain visible. The
context family may be sparse at 24 transitions. The chosen parent-size prior
is a declared design choice, not an empirically justified default. The
shorter window is one bounded recency comparator, not a learned change-point
detector. The fixed axis ordering in signed relations is only a predictor
parameterization; parent membership is not causal identification.

No external data, data acquisition, Census processing, UCI snapshot read,
paid service, provider, WorldKernel, runtime API, default change, real-world
forecast claim, causal claim, multi-step claim, or automatic decision is in
scope. The current owner decision remains to wait for an archived,
release-specific Census artifact; no current endpoint or UCI snapshot is to
be read.

## 5. Test plan and reproduction

The focused tests are in
[`test_issue118_p3c.py`](../../../tests/unit/test_issue118_p3c.py). They check
the model prior and exact Beta evidence, positive normalized joint PMFs and
marginal conservation, exact shared-shock oracle support, deterministic
scenario cutoffs, bounded input validation, and the rule that mutating future
path states cannot change an earlier forecast. They do not validate real data,
forecast quality, causal structure, or production readiness.

Reproduce the frozen study from the repository root:

```powershell
uv run --no-sync --extra dev python scripts/research/issue118_p3c.py --output $env:TEMP\issue118-p3c.json
uv run --no-sync --extra dev python scripts/research/issue118_p3c.py --output $env:TEMP\issue118-p3c-replay.json
```

The two canonical JSON bodies must be byte-identical. The script prints their
SHA-256 digest and the source digest. It must not print or save individual
paths. The full repository gate remains separate from the research replay.

## 6. Learning and maintenance

Follow the source links above through `fit_joint_family`, the candidate
likelihood/prediction helpers and the existing partition estimator. Verify
one context candidate by hand: for a context with `r` positive and `s`
negative responses, its Beta(1,1) integrated likelihood is
`r! s! / (r+s+1)!`, and its next positive probability is `(r+1)/(r+s+2)`.
Then inspect how relation polarity and the posterior over candidate models
change that probability. The tests name each invariant and can be run alone
with `uv run --no-sync --extra dev python -m pytest -q tests/unit/test_issue118_p3c.py`.

If results justify a runtime candidate later, first write a separate
behavioral change request, test against the existing exact implementation,
add adverse regressions, and independently review posterior semantics and
calibration. Do not copy this research estimator into `src/` as a shortcut.

## 7. Execution record

Protocol frozen before generation. Two independent complete executions each
reported 36 paths, 144 origins, 124 candidates per axis and the same canonical
aggregate report SHA-256:
`98cf396b3c277696511f0aebb6ae51590b38b2f64c8af5eb4db4e11d821448db`.
The script SHA-256 was
`bed63d719cc2d4d6d2c4e68193ce8e294e77b64d883ae3443b1e4df801935c3c`.
The retained local, Git-ignored receipts are `results/issue118-p3c-run4.json`
and `results/issue118-p3c-run5.json`; they are byte-identical and contain
aggregate output only. They can be regenerated with the commands in Section 5.

### Reproduced and superseded execution failures

The first complete scoring attempt stopped before a report was written. The
shared-shock truth PMF intentionally lists only states with positive
probability, while `_brier_excess` originally indexed the oracle as if it
listed all 64 states. This raised `KeyError`. The fix treats omitted oracle
states as zero probability while still requiring each candidate PMF to cover
all 64 states. Regression:
`test_brier_scoring_treats_omitted_oracle_states_as_zero_probability`.

Three later complete report replays produced digest prefix `6fc7f38b` before
diagnostic review found that wraparound parent tuples could use a different
axis order than the candidate's canonical combinations. Exact tuple lookup
then under-reported true parent/hypothesis posterior mass. Parent tuples are
now sorted at generation; regressions
`test_cyclic_true_parent_sets_use_canonical_axis_order` and
`test_parity_three_diagnostics_assign_mass_to_the_true_structure` verify the
diagnostic path. A relation-match diagnostic that averaged across symmetric
polarity hypotheses was removed; the report now conditions the Beta mean on
the exact known synthetic structure/polarity. The three `6fc7f38b` reports
are superseded and none of their metrics is accepted.

### Valid results and interpretation

The full-window candidate's macro mean conditional expected excess joint
Brier was `0.077939131167`, versus `0.043374485937` for the existing adaptive
partition-intensity estimator. It was better on five of nine scenario means
and worse on four. Its severe shared-residual result was `0.413529640667`,
versus `0.061615942348` for the existing adaptive model. The recent-12 model
had macro joint excess Brier `0.091178369968`; it lost to full-24 on 31 of 36
paired path means and won on five. The marginal and log-loss means also vary
by family and do not override the joint-risk failure. Full scenario metrics,
paired path outcomes, structural posterior diagnostics and limitations are
in the [P3-C synthetic model card](../model_cards/ISSUE_118_P3C_SYNTHETIC.md).

The 17 focused regression tests passed and focused Ruff passed before the
documentation refresh. Code-bearing commit
`056e5e95d4df163a0416fe8e9132f8bfd8e31eda` then passed the full local quality
gate: 1,565 tests, zero skips, six successful checks, and one existing
Starlette/httpx TestClient deprecation warning in 204.93 seconds. WorldKernel
`0.0.1` was installed from reviewed commit
`9b133ef873f2b6a7206c9c5742d40df4fccdb04a`. Receipt SHA-256 is
`E9043019203CAB7E54BE2EC9B946D4F8B673C2375EB82FC7393EAD52D2F54DBD`; the
receipt explicitly records that GitHub Actions were not checked. The final
documentation-inclusive head must be re-gated before publication. These
results are synthetic, small-sample, one-step diagnostics only. The candidate
is not promoted, does not alter runtime behavior or capabilities, and does
not identify a causal graph or estimate retail demand. In particular, the
factorized model cannot represent a shared same-step shock.

The pre-integration candidate `a1a57eba8bd1a3bde20a6f2106fd7205aedea724`
also passed the full gate: 1,565 tests, zero skips, six successful checks and
one existing TestClient deprecation warning in 183.04 seconds. Receipt SHA-256
was `55FDF74BEF759ADF9E5F4ABE8AD114079B755BDE65326F0892BD107CCFA0CF81`;
the local receipt marked official Actions as not checked. Its statement that
P3-C remained unpublished was correct at that historical checkpoint and has
been superseded by the integration below.

### Integrated candidate and retained limitations

PR #121 merged normally at `e1d8d2ace9a13a1fbd3a21472fae4f7d9484fd85` from
exact candidate `281e4937281cd0c37d0006fa75e0f65d3a9e90ea`. That candidate
passed 1,656 tests, zero skips and all six documented local checks with
reviewed WorldKernel `0.0.1` at
`9b133ef873f2b6a7206c9c5742d40df4fccdb04a`. Receipt SHA-256:
`A299FEF5CD87A8EF11E9F87EF9B82AEF4830E96023E16DE7BC1F59AB962038D`.
Its PR record reports 12 successful official checks and two expected
conditional skips. The merge's four post-merge workflow runs completed
successfully; the exact IDs and local receipt path are in the
[gate log](../LOCAL_QUALITY_GATE.md). No P3-F/P4 replay was repeated.

The exact research claim remains six-axis synthetic only, with no model
promotion, empirical accuracy or causal interpretation. Review found two
additional limitations: a two-axis `candidate_models` call raises
`ArithmeticError` because the frozen prior includes parent-size-three mass
that is absent in that dimension; and opposite signed-polarity labels are not
separately identifiable under symmetric `Beta(1,1)` evidence. The frozen
report uses six axes, so neither limitation changes its reported metrics.
Do not advertise two-axis support or infer causal direction from the polarity
diagnostic; see the [model card](../model_cards/ISSUE_118_P3C_SYNTHETIC.md).
