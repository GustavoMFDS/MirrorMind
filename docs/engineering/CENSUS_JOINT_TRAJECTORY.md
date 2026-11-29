# Experimental frozen joint trajectories (Issue #118 P4)

## Purpose and evidence boundary

This guide explains the P4-D candidate in [PR #120](https://github.com/GustavoMFDS/MirrorMind/pull/120), which composes the experimental P3 marginal experts with posterior uncertainty over innovation partitions and intensities. Given an observed binary history, a selected P3 pool strategy, a trajectory persistence rule, and a short horizon, the library returns a complete ordered path law plus terminal and cumulative projections.

The frozen P4-B experiment found no method that dominates every scenario, horizon, and score. At H5 the fixed-share full-persistent method had the lowest mean among fitted candidates on the reported path, terminal, cumulative, and realized log-loss measures, but it beat fixed-share expert persistence on only 17/36 path, 21/36 terminal, 21/36 cumulative, and 19/36 log-loss paths. Other methods led some scenario/horizon summaries. The [P4-B record](https://github.com/GustavoMFDS/MirrorMind/issues/118#issuecomment-7252065341) and [P4-D native replay record](https://github.com/GustavoMFDS/MirrorMind/pull/120#issuecomment-7252523455) are synthetic comparisons, not empirical validation, significance tests, causal identification, or authorization to select a default.

The P4-D native replay completed on core commit `4aa0e1813b06fac52c719d19af629b68e9780ce2`, matching all 36 paths, 108 issuances, 432 horizon queries, 4,320 method/query rows, and 3,024 public predictor calls. Seven scores and four path total-variation comparisons matched the frozen P4-B archive within `1e-12`; maximum absolute difference was `1.27675647831893e-14`. Source/guard head `6cd8ea80066ffd5113381b579a858d88a06a5eec` adds malformed-history validation before indexing. Documentation status-refresh head `36aedb630c5d8068930ed5593ab854f5d408189e` passed the exact local gate. The full native replay was not repeated on the guard or documentation descendants; the guard preserves valid-input formulas. The live PR description holds the current exact head and latest receipt. The replay archive is local and hash-pinned in the [gate record](LOCAL_QUALITY_GATE.md).

No Census, UCI, ALFRED, external service, or real source data participates in this feature. The CLI generates its own fictional history. The core library accepts a tuple of binary states but cannot authenticate where a caller obtained it; callers outside the CLI must not infer synthetic provenance from the data type or report scope.

## Components and execution flow

```mermaid
flowchart TD
    C[Strict --trajectory-config JSON] --> G[Deterministic fictional history]
    G --> V[Validate history, axes, strategy, semantics, horizon]
    V --> S[run_joint_sequence on observed prefix]
    S --> W[Freeze equal, cumulative, or fixed-share expert weights]
    V --> E[Fit four marginal experts and partition/intensity posteriors]
    E --> Q[expert_marginals_at for each possible current state]
    Q --> K[Exact Fraction component transition laws]
    W --> M[Select one explicit persistence mixture]
    K --> M
    M --> P[Float64 complete-path propagation, at most 8^5 paths]
    P --> R[Path, terminal, and cumulative laws]
    R --> J[Canonical local JSON and digest; no future observations]
```

`predict_frozen_joint` is the core entry point in [`census_joint_trajectory.py`](../../src/mirrormind/domains/retail/census_joint_trajectory.py). It composes:

- `run_joint_sequence` from [`census_joint_sequence.py`](../../src/mirrormind/domains/retail/census_joint_sequence.py), which chronologically issues and updates the existing three pool strategies only against observed targets.
- `expert_marginals` and `expert_marginals_at` from [`census_joint_experts.py`](../../src/mirrormind/domains/retail/census_joint_experts.py), which produce the four frozen marginal-family predictions and query an explicit possible current state without inserting it into training history.
- `fit_predictions` from [`census_innovation_intensity.py`](../../src/mirrormind/domains/retail/census_innovation_intensity.py), which fits exact posterior mass over the existing canonical partition/intensity candidates using observed issued marginals and their observed next states.
- `independent_law`, `_block_laws`, and `_block_support`, which construct component laws. For marginal vector `p`, partition `P`, and intensity `g`, the conditional law is `(1-g) * Independent(p) + g * PartitionLaw(p, P)`. It preserves each marginal exactly.

The query-state helper affects the conditional probability at a hypothetical state. It never changes the observed context counts. Posterior fitting is completed before hypothetical propagation, and neither the partition/intensity posterior nor the P3 pool weights are updated from generated future states.

## Public contract and result fields

`predict_frozen_joint(history, axes, horizon, *, strategy, semantics)` requires:

- A tuple of 48–96 observed states. Each state is a tuple of two or three exact integers, each `-1` or `+1`; booleans are not accepted as integers.
- One or two ordered, distinct axes within the state dimension. Axis order is preserved when cumulative projections are constructed.
- An integer horizon from 1 through 5.
- An explicit strategy in `equal`, `cumulative`, or `fixed_share`.
- An explicit persistence semantic in `redrawn`, `expert_persistent`, or `full_persistent`.

Invalid inputs fail with `ValueError` before `run_joint_sequence` or posterior fitting. The 96-state limit is the P3 sequence bound. The P4-B score protocol itself used origins 48, 64, and 80 only; support through 96 is a bounded API contract, not an evaluated P4-B origin.

The frozen `FrozenJointTrajectory` record contains:

| Field | Meaning |
| --- | --- |
| `paths` | Complete ordered future `History` tuples and their float64 probabilities. At three axes and H5 there are at most `8^5 = 32,768` rows. |
| `terminal` | Marginal distribution over the final binary state. |
| `cumulative` | Distribution over the signed sums of the requested axes across the simulated horizon. |
| `weights` | Observed P3 pool weights frozen at the issuing origin. |
| `updates` | Number of observed pool updates after the 48-state initialization window. |
| `axes`, `horizon`, `strategy`, `semantics` | The explicit projection and mixture configuration. |
| `forecast_eligible`, `causal_identification`, `action_authorized` | Always false in this experimental contract. |

The CLI's eight-field JSON configuration is deliberately separate from the older World Laboratory modes. It permits only synthetic `stable`/`shift` scenarios, dimensions 2–3, a uint32 seed, 0–8 observed updates, ordered axes, horizon 1–5, and explicit strategy/semantics strings. It rejects duplicate, unknown, missing, oversized, or mistyped keys before fitting. It emits canonical values, a synthetic history digest, null future-observation/score fields, and a report digest. There is no API route, browser form, network input, intervention, or automatic method selection.

## Persistence semantics and probability calculation

The pool strategy chooses the observed expert weights; the persistence semantic determines when model uncertainty is averaged:

| Semantic | Construction for one trajectory | Example method context |
| --- | --- | --- |
| `redrawn` | Mix expert transition kernels using the frozen pool weights at each step, then propagate that mixed kernel. Expert identity is re-marginalized for each transition. | Broad ensemble re-draw at each step. |
| `expert_persistent` | Propagate each expert's marginalized kernel for the whole horizon, then mix complete path laws using frozen expert weights. One expert identity persists. | Partition/intensity uncertainty remains marginalized at each transition. |
| `full_persistent` | Propagate each fixed expert × partition × intensity component for the whole horizon, then mix complete path laws by expert weight times that expert's exact posterior component weight. | Both expert and partition/intensity identities persist. |

The marginal-family uncertainty internal to each expert remains averaged in all three semantics. At horizon one, the three persistence rules reduce to the same issued P3 law for a given strategy. At longer horizons, multiplying a mixture of kernels is generally different from mixing the component path laws after propagation.

The fit and component kernels use exact `Fraction` values. In P3, runtime pool weights are floating-point values; this implementation uses the supplied pool values for the path mixture and checks parity with the P3 issuance within `1e-12`. Complete path propagation uses Python float64 and `math.fsum`, with explicit finiteness, support, and normalization audits. The result is not an exact rational path law. Do not round, clip, prune, or silently substitute a different method to force an audit to pass.

For a fixed kernel `K` and starting state index `i`, `_path_probabilities` repeatedly expands the probability vector by multiplying each current prefix mass by all transitions from its terminal state. Its `i % n` lookup follows the canonical Cartesian ordering of the state space. Each complete path is then projected by its final state and by summing the signed values on the ordered selected axes. For a persistent semantic, the resulting complete path laws are mixed only after each component is propagated. `_audit` rejects non-finite, negative, over-one, zero-pooled-support, or unnormalized masses.

## Tests and what they establish

| Test | What it proves | What it does not prove |
| --- | --- | --- |
| `MM-CEN-073` — `test_hypothetical_query_keeps_training_counts` | Querying the observed state preserves legacy output; a different valid state changes query predictions; boolean state values are rejected. | Source provenance, forecast quality, or authenticated chronology. |
| `MM-CEN-074` — `test_trajectory_h1_matches_p3` | Each persistence semantic reproduces the P3 issuance at H1 and retains its observed weights/update count. | Multi-step predictive skill. |
| `MM-CEN-075` — `test_frozen_trajectory_projections_and_distinct_semantics` | Complete H3 path masses sum to one, terminal/cumulative projections agree with independent test reductions, and the three semantics differ on the fixed history. | General dominance or significance. |
| `MM-CEN-076` — `test_frozen_trajectory_locked_p4b_h5_reference` | Three fixed-share semantics reproduce the locked one-path H5 score reference within `1e-12`, with an independent enumeration of the true fictional path law. | The complete 36-path replay; that is separately archived against core SHA `4aa0e18`. |
| `MM-CEN-077` — `test_trajectory_rejects_before_fitting` | Invalid history, axes, strategy, semantic, and horizon fail before chronological fitting. | Process-level resource isolation for hostile callers. |
| `MM-CEN-078` — `test_trajectory_lab_matches_core_without_future` | The offline report matches the core law and does not populate future observations or scores. | Browser/API execution or external provenance. |
| `MM-CEN-079` — `test_default_p4e_report_matches_frozen_protocol_digest` | Six synthetic three-axis generators, scores and posterior summaries replay to the frozen report digest. | Empirical skill, latent physical identification, significance or model promotion. |
| Additional malformed-history regression: `test_expert_marginals_invalid_history_preserves_value_error` | The P4 query refactor retains the prior `ValueError` contract for malformed outer histories. | Compatibility with arbitrary future schema changes. |

The guard source head `6cd8ea8` and documentation status-refresh head `36aedb6` have separate exact local six-check gate receipts; the latter passed 1,633 tests, zero skips, and all six verifiers. P4-E precursor `e88e2d8b76daac7d30c2baf7aac60d3e174513dd` and published status-reconciled head `88787935b6f6cc135ba6c5c1a906c9b79d3da100` each passed 1,638 tests, zero skips and all six checks, with one existing Starlette/httpx warning. The latter pytest run took 195.42 seconds; receipt and hash are in [LOCAL_QUALITY_GATE](LOCAL_QUALITY_GATE.md). These are local results, not official Actions runs. The full P4-B comparison remains bound to the earlier core replay SHA stated above; no full replay rerun is claimed for any descendant.

## Reproduction and investigation exercises

From the repository root, create a configuration file such as:

```json
{"scenario":"shift","dimension":"3","seed":"320101","updates":"8","axes":"0,2","horizon":"5","strategy":"fixed_share","semantics":"full_persistent"}
```

Run the explicit local mode and its focused tests:

```powershell
uv run --no-sync --extra dev python examples/m1_census_world_lab.py `
  --trajectory-config .\trajectory.json
uv run --no-sync --extra dev python -m pytest -q `
  tests/unit/test_census_joint_trajectory.py `
  tests/unit/test_census_trajectory_lab.py `
  tests/unit/test_census_joint_experts.py
```

Useful investigations:

1. Trace `expert_marginals_at` into the four expert functions. Identify which values use the supplied current state and which counts still come only from observed transitions.
2. At H1, compare a strategy's P3 issuance with all three trajectory semantics. At H2 or H3, explain why kernel-mixture propagation differs from mixture-of-path-laws propagation.
3. For a selected expert, follow one `(partition, intensity)` posterior mass from `fit_predictions` through `_components` and the `full_persistent` mixture weight.
4. Recompute one terminal and one cumulative probability by reducing `paths`; compare exact keys and float64 values with the returned projections.
5. Change only the future target supplied to an independent score harness. Confirm that fitting and the issued distribution do not change because future labels are never passed to this API.
6. Inject an invalid or unnormalized component in a local test double. Confirm that `ValueError`/`ArithmeticError` surfaces rather than triggering clipping, fallback, or method selection.

## Failure handling, maintenance and extension rules

If a parity assertion fails, inspect state ordering before changing probability formulas: P3 law rows and Cartesian state tuples must have the same canonical order. If a mass audit fails, compare component posterior weights, component-row mass, expert-kernel mass, complete path mass, and the final projection in that order. Keep failures visible and preserve the exact failing synthetic fixture.

The main computational cost is `O(m * n^H)` path mass work, where `m` is the number of positive weighted kernels, `n` is `2^dimension`, and `H` is the horizon. The hard limits bound this at three axes and H5; the H5 path array can still contain 32,768 rows per call. This is a library/CLI bound, not a process sandbox or service quota. Do not raise bounds without a scoped request and measured resource evidence.

Keep every strategy/semantic combination explicit and unranked. Any new persistence rule, model family, scoring protocol, or larger origin/path budget needs a separate frozen design, independent replay, and review. Real-source use still needs the project's dataset-rights, publication-time, retention, and model-evaluation gates; this synthetic feature does not satisfy them.

## P4-E: joint structure/intensity recovery diagnostic

P4-D's native replay established that frozen trajectories reproduce the
previous P4-B evaluation. It did not establish that a fitted partition and
intensity posterior can recover known generating parameters. The separate
[P4-E change request](changes/M1C_04_ISSUE_118_P4E_RECOVERY.md) freezes that
question and the [P4-E diagnostic card](model_cards/ISSUE118_P4E_SYNTHETIC_RECOVERY.md)
records exact results and limits.

The runner
[`scripts/research/issue118_p4e.py`](../../scripts/research/issue118_p4e.py)
uses the existing `fit_predictions` estimator with three axes and oracle
`1/2` marginals. It compares the joint partition/intensity posterior, fixed
`3/4` non-singleton intensity, independence, and the known synthetic law.
Each of six scenarios has 96 deterministic 24-transition training samples and
a separate 24-transition score block. The generator defines common
Bernoulli(1/2) draws within each partition block, independent across blocks,
then mixes that law with the independent state law at the scenario's intensity.
The out-of-grid and per-transition switching scenarios are declared
misspecified; parameter recovery is deliberately not reported for them.

The main negative findings are substantive: the matched moderate pair law has
only `0.197040` average posterior mass on the exact pair/intensity and only
`14.58%` exact MAP recovery despite a modest expected-score gain over fixed
intensity. A matched global `3/4` law loses to the fixed-strength comparator
on expected Brier in all 96 replicates. Under independence, the learned joint
law is slightly worse than the independent baseline. The full-strength pair
is recovered cleanly, but it is only one easy case. None of these small,
deterministic synthetic comparisons supplies a significance claim or model
promotion; full metrics appear in the model card.

The generated report
[`evidence/issue118_p4e_synthetic_recovery.json`](evidence/issue118_p4e_synthetic_recovery.json)
has SHA-256
`87f86c74c4a5aedcde1b06e0c180fd08e7d7ec3e84b9420d3a5b1c0bf7287fe9`. Its 576
per-replicate rows are in the adjacent
[`JSONL`](evidence/issue118_p4e_synthetic_recovery.replicates.jsonl), SHA-256
`196cb674683eb671dcda641ab12de85a9107d39d74f3bfa94a3ba589eebaa5d3`. Both
the summary and row digests are regression-locked by
`test_default_p4e_report_matches_frozen_protocol_digest`. This establishes
replay of a controlled synthetic diagnostic, not real-source skill, causal
identification, parameter validity in a physical system, or a production
forecast.
