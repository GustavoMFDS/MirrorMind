# Forecast model card — Issue #118 P3-C synthetic family mixture

> **Status: research-only, not promoted.** This card documents a deterministic
> synthetic comparison. It is not evidence of real-world forecast quality,
> commercial utility, causal discovery, production safety or decision authority.

## 1. Target, version and provenance

- **Model/protocol:** `issue118-p3c-v1`; full-history candidate `family_full_24` and bounded recent-history candidate `family_recent_12`.
- **Code digest:** SHA-256 `bed63d719cc2d4d6d2c4e68193ce8e294e77b64d883ae3443b1e4df801935c3c` for [`issue118_p3c.py`](../../../scripts/research/issue118_p3c.py). It is research code outside `src/`, not imported by the API or decision workflow.
- **Reviewer:** no independent review completed for this research increment.
- **Intended use:** reproduce a synthetic study of joint lag-parent structure and signed-relation intensity; compare two frozen evidence windows against existing repository predictors.
- **Out of scope:** real retail or Census forecast, model selection for production, causal graph recovery, intervention, multistep prediction, recommendation or action authority.
- **Predicted target:** one next-state six-axis vector in `{−1,+1}^6`, with a probability mass function over 64 states, conditioned on the immediately preceding six-axis state.
- **Snapshot/license:** deterministic synthetic generator only; no external dataset or data license applies. No UCI snapshot or Census artifact was read or acquired.
- **Prediction cutoff:** for target index `t`, the model sees only `path[:t]`; target indices are 55, 63, 71 and 79. The regime shift, when present, changes the generator at target 64.

The experiment uses path-wise pairing and an exact conditional oracle. It does not assert that synthetic families resemble actual retail behavior.

## 2. Temporal evaluation design

The predeclared corpus has nine synthetic families, four deterministic paths per family, 80 states per path and four target indices per path: 36 paths and 144 one-step forecasts. Every model sees the same path prefix, target and oracle distribution. Seeds are `430001 + 10*i + j`, where `i` is the fixed scenario index and `j` is replicate `0..3`. Initial signs and transition draws are derived from versioned SHA-256 labels; there is no environment randomness.

| Scenario | Generating mechanism |
| --- | --- |
| `biased_intercepts` | Independent axes with fixed positive rates `1/5, 3/10, 2/5, 3/5, 7/10, 4/5`. |
| `self_copy` | Each axis copies its own preceding sign with probability `3/4`. |
| `positive_ring` | Axis `a` copies `(a-1) mod 6` with probability `3/4`. |
| `negative_ring` | Axis `a` inverts `(a-1) mod 6` with probability `3/4`. |
| `parity_2` | Each axis matches the product of `(a-1, a-2) mod 6` with probability `3/4`. |
| `parity_3` | Each axis matches the product of `(a-1, a-2, a-3) mod 6` with probability `3/4`. |
| `heterogeneous_graph` | Per-axis parents, signs and match probabilities differ; see the frozen [protocol](../changes/M1C_04_ISSUE_118_P3C.md). |
| `shared_parity_2` | Parity-2 with one match/mismatch draw shared by all axes; deliberate violation of factorized residuals. |
| `structure_and_intensity_shift` | Self-copy at `7/8` before target 64; parity-2 at `5/8` from target 64, with independent per-axis draws. |

### Estimators compared

| Report key | Estimator |
| --- | --- |
| `independent_product` | Existing independent one-step law `independent_law`. |
| `fixed_partition_3_4` | Existing fixed partition reference with relation strength `3/4`. |
| `adaptive_partition_intensity` | Existing repository estimator `learn_partition_intensity`, composed with its existing modular marginal fit. This is the primary comparator. |
| `family_full_24` | New mixture fit on the most recent 24 observed transitions. |
| `family_recent_12` | Same candidate family fit on the most recent 12 observed transitions. |

The new candidate enumerates one intercept plus all parent sets of size one through three from six lagged axes. There are `6 + 15 + 20 = 41` non-empty parent sets. Each non-empty set has one context-table hypothesis and two signed relation hypotheses, yielding `1 + 41*3 = 124` candidates per axis. Prior mass is equal across parent-set sizes 0–3. Each non-empty size divides its mass evenly between context and relation families, then divides relation mass evenly between positive and negative polarity.

For a context with `r` positive and `s` negative outcomes, the Beta(1,1) integrated likelihood is `r! s!/(r+s+1)!`; its next-positive probability is `(r+1)/(r+s+2)`. A signed-copy/parity hypothesis applies the same Beta-Bernoulli update to match versus mismatch with the hypothesized signed product. Exact rational arithmetic is used for evidence and prediction. For each output axis, posterior model weights average the conditional next-positive probability. The six marginals are multiplied to form a joint PMF.

```mermaid
flowchart LR
  A[Versioned synthetic generator] --> B[Path and exact conditional oracle]
  B --> C[Past-only prefix at each target]
  C --> D[Existing independent, fixed and adaptive baselines]
  C --> E[124-hypothesis posterior per axis]
  E --> F[Six conditional probabilities]
  F --> G[Factorized 64-state PMF]
  B --> H[Joint oracle metrics]
  D --> H
  G --> H
  H --> I[Scenario/path aggregates and canonical JSON digest]
```

`generate_path` and `oracle_joint_law` create truth. `candidate_models`,
`beta_bernoulli_evidence`, `_candidate_evidence` and `_candidate_positive`
define the finite family and exact updates. `fit_node` computes one axis's
posterior; `fit_joint_family` fits all axes; `forecast_at_origin` enforces the
past-only cutoff; `_joint_law` enumerates all 64 predictions. Metric helpers
compare each predictive law with the oracle, and `run_experiment`,
`canonical_json` and `main` aggregate and write the deterministic report.

### Inputs and outputs

- `fit_joint_family` accepts a tuple of six-element states containing only
  integer `-1` or `+1` values and exactly 12 or 24 transitions (plus their
  preceding state). Other windows and malformed histories raise `ValueError`.
- `forecast_at_origin` requires an origin with the requested full context and
  forecasts the state at that target index without reading it or later states.
- The CLI requires `--output <new-path>`. It creates the path exclusively;
  an existing path fails rather than being overwritten.
- JSON contains scenario names, counts, candidate metrics, paired path
  summaries, posterior diagnostics and digests. It contains no generated
  states, path identifiers, source rows, credentials or personal data.

## 3. Metrics and uncertainty

For exact conditional oracle law `T` and candidate law `Q`, the primary metric
is conditional expected excess joint Brier,
`sum_x (Q(x)-T(x))^2`. The marginal excess Brier sums squared errors for each
axis's positive probability. Conditional excess log loss is
`sum_x T(x) log(T(x)/Q(x))`, the exact-oracle KL loss. Lower is better for all
three. Scenario means are macro-averaged equally; four paths per scenario
contribute equally. W/T/L counts compare paired **path means**, each averaging
the four possibly overlapping forecast origins within that path. These are
descriptive aggregates, not independent samples or inferential tests.

### Macro means over nine scenarios

| Candidate | Joint excess Brier | Marginal excess Brier | Conditional excess log loss |
| --- | ---: | ---: | ---: |
| `independent_product` | 0.065973053446 | 0.189343347223 | 0.747757287557 |
| `fixed_partition_3_4` | 0.044553027069 | 0.275460321982 | 0.614737300789 |
| `adaptive_partition_intensity` | 0.043374485937 | 0.275460321982 | 0.591032020310 |
| `family_full_24` | 0.077939131167 | 0.222080738507 | 0.808274209848 |
| `family_recent_12` | 0.091178369968 | 0.290253202788 | 0.945750936380 |

### Every scenario/model score

| Scenario | Candidate | Joint excess Brier | Marginal excess Brier | Conditional excess log loss |
| --- | --- | ---: | ---: | ---: |
| biased_intercepts | independent_product | 0.006426381778 | 0.040382390518 | 0.104208110394 |
| biased_intercepts | fixed_partition_3_4 | 0.011096565547 | 0.083575140804 | 0.199770365947 |
| biased_intercepts | adaptive_partition_intensity | 0.011175358469 | 0.083575140804 | 0.200685478960 |
| biased_intercepts | family_full_24 | 0.010183974836 | 0.075431133089 | 0.180506474347 |
| biased_intercepts | family_recent_12 | 0.014247624887 | 0.100331692490 | 0.239112651365 |
| self_copy | independent_product | 0.022354308295 | 0.136593772088 | 0.298548452918 |
| self_copy | fixed_partition_3_4 | 0.034369988746 | 0.245260540024 | 0.535044032733 |
| self_copy | adaptive_partition_intensity | 0.034425941584 | 0.245260540024 | 0.536041050248 |
| self_copy | family_full_24 | 0.036109845224 | 0.270742462871 | 0.588244022350 |
| self_copy | family_recent_12 | 0.035021373553 | 0.258565522760 | 0.568207207929 |
| positive_ring | independent_product | 0.016282142029 | 0.096504293488 | 0.216596294671 |
| positive_ring | fixed_partition_3_4 | 0.034610975401 | 0.235685644036 | 0.508090154064 |
| positive_ring | adaptive_partition_intensity | 0.034655557773 | 0.235685644036 | 0.507997486474 |
| positive_ring | family_full_24 | 0.036457543768 | 0.262688481657 | 0.560475168919 |
| positive_ring | family_recent_12 | 0.043923046078 | 0.366565438719 | 0.781179724971 |
| negative_ring | independent_product | 0.009274811886 | 0.046703211912 | 0.129452925202 |
| negative_ring | fixed_partition_3_4 | 0.023492578187 | 0.143093568559 | 0.329613753665 |
| negative_ring | adaptive_partition_intensity | 0.024483111407 | 0.143093568559 | 0.337566797443 |
| negative_ring | family_full_24 | 0.023638564392 | 0.148036736031 | 0.346811048745 |
| negative_ring | family_recent_12 | 0.032095858645 | 0.223033922685 | 0.483121170174 |
| parity_2 | independent_product | 0.027892372048 | 0.183088576666 | 0.398516346632 |
| parity_2 | fixed_partition_3_4 | 0.044592971973 | 0.371446516697 | 0.786319369489 |
| parity_2 | adaptive_partition_intensity | 0.044813290194 | 0.371446516697 | 0.782648451483 |
| parity_2 | family_full_24 | 0.039688428241 | 0.302608016527 | 0.640265129522 |
| parity_2 | family_recent_12 | 0.046375916552 | 0.407321886231 | 0.866446625767 |
| parity_3 | independent_product | 0.047295882921 | 0.419686642605 | 0.880955057526 |
| parity_3 | fixed_partition_3_4 | 0.050236402308 | 0.463826807237 | 0.973603575530 |
| parity_3 | adaptive_partition_intensity | 0.050897305105 | 0.463826807237 | 0.977343800908 |
| parity_3 | family_full_24 | 0.038490028174 | 0.295439132503 | 0.629067951685 |
| parity_3 | family_recent_12 | 0.043739959943 | 0.377878530737 | 0.796470035895 |
| heterogeneous_graph | independent_product | 0.052375996812 | 0.438632305706 | 0.967631532097 |
| heterogeneous_graph | fixed_partition_3_4 | 0.060180672719 | 0.509452727617 | 1.160967756469 |
| heterogeneous_graph | adaptive_partition_intensity | 0.061027516110 | 0.509452727617 | 1.137746959084 |
| heterogeneous_graph | family_full_24 | 0.034592596180 | 0.206069733185 | 0.470761081125 |
| heterogeneous_graph | family_recent_12 | 0.049566701872 | 0.373784279802 | 0.823784499774 |
| shared_parity_2 | independent_product | 0.352371778407 | 0.044020244841 | 2.955730863928 |
| shared_parity_2 | fixed_partition_3_4 | 0.074926686011 | 0.127464045149 | 0.324786648636 |
| shared_parity_2 | adaptive_partition_intensity | 0.061615942348 | 0.127464045149 | 0.128809140765 |
| shared_parity_2 | family_full_24 | 0.413529640667 | 0.136874855541 | 3.145289712044 |
| shared_parity_2 | family_recent_12 | 0.483348417083 | 0.251935941653 | 3.380694706135 |
| structure_and_intensity_shift | independent_product | 0.059483806842 | 0.298478687179 | 0.778176004645 |
| structure_and_intensity_shift | fixed_partition_3_4 | 0.067470402732 | 0.299337907713 | 0.714440050572 |
| structure_and_intensity_shift | adaptive_partition_intensity | 0.067276350445 | 0.299337907713 | 0.710449017424 |
| structure_and_intensity_shift | family_full_24 | 0.068761559017 | 0.300836095163 | 0.713047299898 |
| structure_and_intensity_shift | family_recent_12 | 0.072286431096 | 0.252861610016 | 0.572741805409 |

### Paired path-mean joint comparisons

For `difference`, the left score minus the right score is shown; negative is better for the left candidate. W/T/L counts are four path means within each scenario, not individual origins.

| Scenario | Comparison | Mean difference | W/T/L |
| --- | --- | ---: | ---: |
| biased_intercepts | family_full_24 vs adaptive | -0.000991383633 | 3/0/1 |
| biased_intercepts | family_recent_12 vs adaptive | 0.003072266418 | 1/0/3 |
| biased_intercepts | recent_12 vs full_24 | 0.004063650051 | 0/0/4 |
| self_copy | family_full_24 vs adaptive | 0.001683903640 | 2/0/2 |
| self_copy | family_recent_12 vs adaptive | 0.000595431969 | 2/0/2 |
| self_copy | recent_12 vs full_24 | -0.001088471671 | 3/0/1 |
| positive_ring | family_full_24 vs adaptive | 0.001801985996 | 0/0/4 |
| positive_ring | family_recent_12 vs adaptive | 0.009267488305 | 0/0/4 |
| positive_ring | recent_12 vs full_24 | 0.007465502310 | 0/0/4 |
| negative_ring | family_full_24 vs adaptive | -0.000844547015 | 3/0/1 |
| negative_ring | family_recent_12 vs adaptive | 0.007612747238 | 1/0/3 |
| negative_ring | recent_12 vs full_24 | 0.008457294253 | 0/0/4 |
| parity_2 | family_full_24 vs adaptive | -0.005124861953 | 3/0/1 |
| parity_2 | family_recent_12 vs adaptive | 0.001562626358 | 2/0/2 |
| parity_2 | recent_12 vs full_24 | 0.006687488311 | 0/0/4 |
| parity_3 | family_full_24 vs adaptive | -0.012407276932 | 4/0/0 |
| parity_3 | family_recent_12 vs adaptive | -0.007157345162 | 4/0/0 |
| parity_3 | recent_12 vs full_24 | 0.005249931769 | 1/0/3 |
| heterogeneous_graph | family_full_24 vs adaptive | -0.026434919929 | 4/0/0 |
| heterogeneous_graph | family_recent_12 vs adaptive | -0.011460814238 | 4/0/0 |
| heterogeneous_graph | recent_12 vs full_24 | 0.014974105692 | 0/0/4 |
| shared_parity_2 | family_full_24 vs adaptive | 0.351913698319 | 0/0/4 |
| shared_parity_2 | family_recent_12 vs adaptive | 0.421732474736 | 0/0/4 |
| shared_parity_2 | recent_12 vs full_24 | 0.069818776416 | 0/0/4 |
| structure_and_intensity_shift | family_full_24 vs adaptive | 0.001485208572 | 2/0/2 |
| structure_and_intensity_shift | family_recent_12 vs adaptive | 0.005010080651 | 2/0/2 |
| structure_and_intensity_shift | recent_12 vs full_24 | 0.003524872079 | 1/0/3 |

Across all 36 path means, full-24 versus adaptive had mean difference
`+0.034564645229` and W/T/L `21/0/15`; recent-12 versus adaptive had
`+0.047803884031` and `16/0/20`; recent-12 versus full-24 had
`+0.013239238801` and `5/0/31`. Positive differences favor the adaptive or
full-24 comparator. The shared-residual misspecification drives a large part
of the candidate's joint-risk failure. The full window is better than the
adaptive baseline on five scenario means and worse on four; recent-12 beats
full-24 on only one scenario mean.

### Structure/intensity diagnostics

Mass values average six axes across each scenario's 16 origin forecasts.
`true parent mass` sums posterior mass for the known parent set across all
families; `true hypothesis mass` additionally requires its known family and
polarity. These diagnostics have privileged access to synthetic truth and
cannot be used at deployment. `fitted θ` is the posterior Beta mean
conditional on the exact known relation hypothesis; `relation family mass`
is total posterior weight on signed-copy/parity candidates.

| Scenario | True parent mass | True hypothesis mass | Relation-family mass | True θ | Fitted θ under true hypothesis |
| --- | ---: | ---: | ---: | ---: | ---: |
| biased_intercepts | 0.377365008390 | 0.377365008390 | 0.247203490307 | n/a | n/a |
| self_copy | 0.157512716824 | 0.050407192358 | 0.338265117076 | 0.750000000000 | 0.720753205128 |
| positive_ring | 0.224387845071 | 0.072950387540 | 0.407117422628 | 0.750000000000 | 0.715945512821 |
| negative_ring | 0.372125582087 | 0.119340039542 | 0.426828954947 | 0.750000000000 | 0.760416666667 |
| parity_2 | 0.215197658637 | 0.081273704065 | 0.479021195280 | 0.750000000000 | 0.736778846154 |
| parity_3 | 0.205541495648 | 0.090991497779 | 0.546729548352 | 0.750000000000 | 0.740384615385 |
| heterogeneous_graph | 0.367407219479 | 0.167246774784 | 0.575919969401 | 0.750000000000 | 0.728766025641 |
| shared_parity_2 | 0.025180955906 | 0.007795826220 | 0.343321070640 | 0.750000000000 | 0.733173076923 |
| structure_and_intensity_shift | 0.183494745007 | 0.059521342630 | 0.350268704936 | 0.750000000000 | 0.693509615385 |

True parent/hypothesis mass is modest in most scenarios. Exact evidence
calculation does not imply that this small context identifies the generating
family. Even privileged diagnostics show low posterior concentration on the
true relation hypothesis in the shared-residual and regime-shift scenarios.

## 4. Leakage and adverse-case tests

- [x] Future path mutation leaves a forecast at an earlier origin unchanged.
- [x] Sparse oracle support is interpreted as zero probability for omitted
  states; candidate PMFs must still cover the full state space.
- [x] Cyclic parent tuples are canonicalized before posterior diagnostics.
- [x] Deterministic seeds, target cutoff, regime boundary, candidate prior,
  exact Beta evidence, joint normalization, positivity and marginal
  conservation are regression-tested.
- [x] Shared same-step shock is included as an adverse case.
- [ ] Real-data availability, revisions, calibration, interval coverage,
  unseen-entity and deployment behavior are not evaluated by this synthetic
  protocol; they remain separate acceptance requirements.
- [ ] Independent review and a future re-evaluation date are pending.

Focused evidence before the documentation refresh: 17 focused tests passed
with no skips; Ruff passed for the P3-C module, package initializers and test
file. Code-bearing head `056e5e95d4df163a0416fe8e9132f8bfd8e31eda` passed the
full local gate with 1,565 tests, zero skips and six checks. Pytest took
204.93 seconds and emitted one existing Starlette/httpx TestClient deprecation
warning. WorldKernel `0.0.1` came from reviewed commit
`9b133ef873f2b6a7206c9c5742d40df4fccdb04a`. Receipt:
`results/local-quality-gate-056e5e95d4df163a0416fe8e9132f8bfd8e31eda-authorized.json`
(SHA-256 `E9043019203CAB7E54BE2EC9B946D4F8B673C2375EB82FC7393EAD52D2F54DBD`).
The receipt records official Actions as not checked; no CI evidence is claimed.
This receipt is historical and applies only to `056e5e9`; later gate evidence
must be cited by its exact SHA rather than transferred to this commit.

The documentation-inclusive PR #121 head `281e4937281cd0c37d0006fa75e0f65d3a9e90ea`
passed 1,656 tests, zero skips and all six documented local checks with the
same reviewed WorldKernel pin. Receipt:
`results/local-quality-gate-281e4937281cd0c37d0006fa75e0f65d3a9e90ea-p3c-final.json`
(SHA-256 `A299FEF5CD87A8EF11E9F87EF9B82AEF4830E96023E16DE7BC1F59AB962038D`).
The PR record reports 12 successful official checks and two expected
conditional skips; post-merge checks are recorded separately in the
[current gate log](../LOCAL_QUALITY_GATE.md). This is evidence that the
frozen six-axis study passes its implementation gate, not model validation.

### Review limitations retained at integration

- The frozen protocol calls `candidate_models` only for six axes. A direct
  call with two axes raises `ArithmeticError`: the frozen prior allocates
  equal mass across parent-set sizes zero through three, but size three is
  absent in a two-axis space, leaving total prior mass at `3/4`. Do not
  advertise two-axis support or change the frozen research script under this
  result; any correction needs a separate protocol/version and regression.
- Opposite signed-polarity labels are not separately identifiable under the
  symmetric `Beta(1,1)` evidence and complementary match parameters, even
  when synthetic truth is available to diagnostics. Do not interpret the
  polarity diagnostic as identifying causal direction.
- The formal PR review list was empty at integration. The owner authorized a
  scoped integration after author-side technical review; this is not an
  independent scientific review or external-data evaluation.

## 5. Decision-use boundary

No candidate is promoted. The full-24 macro joint score (`0.077939131167`)
is materially worse than the existing adaptive partition-intensity baseline
(`0.043374485937`); the shared-residual score is `0.413529640667` versus
`0.061615942348`. Marginal error is lower on average, but that does not erase
the joint-risk failure. The recent-12 version is worse still on the macro
joint metric. No API, capability ledger, model default, user recommendation or
business decision changes. An experimental result can guide a later, separate
change request, but any such proposal must address joint residual dependence,
independent evaluation, calibration and adverse cases before review.

Reproduce two reports from the repository root with two new output paths:

```powershell
uv run --no-sync --extra dev python scripts/research/issue118_p3c.py --output $env:TEMP\issue118-p3c-a.json
uv run --no-sync --extra dev python scripts/research/issue118_p3c.py --output $env:TEMP\issue118-p3c-b.json
```

Each prints only counts and digests; compare the report SHA-256 values. The
full protocol, run-failure record and repository validation are in the
[change request](../changes/M1C_04_ISSUE_118_P3C.md).
