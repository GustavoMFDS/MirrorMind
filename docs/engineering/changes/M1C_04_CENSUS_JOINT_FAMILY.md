# Exploratory joint predictive family and partition protocol

Two existing marginal predictors: open and structured. Each receives
the preceding 24 observed states. Use the existing fixed 3/4
contaminated partition law and prior; equal prior on predictor family.
Compute exact joint prequential evidence over the 24 historical
targets (indices 24..47) for every family and partition. Issue from
the last 24 states. Compare three family mixing rules over identical
within-family posterior partition laws: equal family weight, family
weight proportional to independent marginal evidence, and family
weight proportional to full partition-mixture evidence. The latter
is the joint conditional predictive mixture. Also retain both
single-family partition laws. No physical mechanism identification,
full dynamic SCM, external history ingestion or promotion.

Fresh seven scenarios from structured marginal study, seeds
400001+10*i and 400002+10*i, two paths per seed, origin 55.
28 origins; five fitted laws and privileged true joint oracle
(AND/asymmetric factorized, others existing generator oracle),
168 joint/local score pairs. Record exact hexadecimal score hashes,
rounded means 1e-8, joint-minus-marginal-weighted paired differences
and family weights. Structural grouping diagnostic only for the
original five scenarios; known grouping is not a predictor input.
No tuning, independent holdout or deployment claim.
Protocol committed before execution.

## Execution record
Protocol 5b01a8bc306853f835dfd81d8450c080178bbaf7.
28 origins, 168 model scores completed. Report digest:
684cc5575461a980b384f6a0b7cbba07bd0af723aaa5f92f3fc612d5746b34d1.

| Scenario | Equal | Marginal-weighted | Joint-weighted | Oracle |
|---|---:|---:|---:|---:|
| Independent | 0.982034 | 0.983609 | 0.983610 | 0.984375 |
| Cross | 0.964729 | 0.965541 | 0.965572 | 1.006870 |
| Shared | 0.415779 | 0.366910 | 0.348961 | 0.375000 |
| Two groups | 0.998665 | 1.000920 | 1.034236 | 0.640625 |
| Opposite | 0.431558 | 0.429507 | 0.429937 | 0.375000 |
| AND | 0.973114 | 0.974415 | 0.974344 | 0.960728 |
| Asymmetric | 0.944215 | 0.941165 | 0.942115 | 0.943598 |

Joint versus marginal weight wins/ties/losses:
3/0/1, 2/0/2, 2/0/2, 1/0/3, 1/0/3, 3/0/1, 1/0/3.
Joint evidence improves aggregate loss in two of seven scenarios.
No promotion. Small exploratory sample; no general superiority.
