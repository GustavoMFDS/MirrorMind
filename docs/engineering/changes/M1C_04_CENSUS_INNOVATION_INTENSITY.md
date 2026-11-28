# Exploratory partition-intensity protocol

Keep the same predictive modal-error block laws and marginal predictor.
Use the existing partition prior, but for each non-singleton partition
mix the block law with the independent law at weights 1/4, 1/2, 3/4, 1
with equal conditional prior. Singleton has weight zero; no duplicate
independent hypotheses. Update on 24 prequential predictions; issue
using the last 24 observations. Exact joint posterior; retain partition
mass, mean intensity, pair co-membership and MAP partition. One common
intensity per partition; not independent per-block intensities,
overlapping factors, causal inference or dynamic SCM.

Fresh matched diagnostic: five generator families from previous study,
seeds 380001+10*i and 380002+10*i, two paths per seed, origin 55 only,
20 origins. Compare independent, single grid, fixed partition and
variable intensity using identical learned marginals; privileged
generator oracle as separate reference. Secondary diagnostic reruns
fixed and variable partition updates using true generator marginals
at every historical origin and issuance (not a deployable predictor).
Record joint/local Brier, true partition mass, mean intensity and
paired path differences; exact score digest via hexadecimal rationals,
round only displayed means to 1e-8. No promotion; exploratory small
sample, no independent holdout. Protocol fixed before execution.

## Execution record
Protocol 4ecf48d9478cf868750060d18b04530bdf6d41f3.
20 origins, 140 scores; canonical replay matched.
Report digest b4948769da6165b754dc6c9bbfe1bd2b96e9235b1483b3d70211c6b09b41fc9e.

| Scenario | Fixed | Variable | Known fixed | Known variable | Oracle |
|---|---:|---:|---:|---:|---:|
| Independent | 1.006818 | 1.007806 | 0.984460 | 0.984660 | 0.984375 |
| Cross | 0.976552 | 0.979022 | 0.901379 | 0.902148 | 0.901402 |
| Shared | 0.334947 | 0.341554 | 0.610812 | 0.624869 | 0.625000 |
| Two groups | 0.881465 | 0.878513 | 0.653283 | 0.640645 | 0.640625 |
| Opposite | 0.705743 | 0.715958 | 0.401095 | 0.375012 | 0.375000 |

Variable true partition mass (learned vs privileged marginals):
0.742299/0.934934, 0.793751/0.941711, 0.899458/0.999999,
0.606725/0.999967, 0.991069/1.000000.
Variable versus fixed path wins/ties/losses: 1/0/3, 0/0/4,
1/0/3, 2/0/2, 2/0/2.
The small exploratory sample supports marginal misspecification
as a research priority, not a unique explanation. Privileged
marginals are not guaranteed to improve realized finite-sample
loss (shared scenario). No model promotion.
