# Shared-innovation research protocol (exploratory)

WO-08 identified joint-distribution misspecification under common shocks.
Investigate a bounded, one-step, mode-aligned common-uniform mixture.
Preserve the exact marginal probabilities of the unchanged open
modular predictor, using 24-state windows throughout. For each
child, let its modal sign be positive on ties, and error probability
be min(p,1-p). Independent error draws give the original joint law.
A shared uniform error draw gives an alternative law with nested
error events and the same marginals. Mix the two laws using a fixed
grid of shared weights 0,1/4,1/2,3/4,1 with equal initial weights.
Update grid weights by the prequential likelihood of outcomes at
indices 24..47, using only the preceding 24 states for each prediction.
Issue the next law from the last 24 observed states. This is a
conditional predictive mixture, not identification of a latent
physical cause or a coherent fitted dynamic SCM. No future target,
interventions or multi-step propagation.

Fresh exploratory scenarios: independent fair signs; cross-copy
with independent 1/4 flips; cross-copy with one shared 1/4 flip;
cross-copy with independent flips in two groups (axes 0..2,3..5);
cross-copy with a shared flip for first three axes and complementary
flip for last three (last three have 3/4 flip probability).
Six axes, modules of two, all 24 directed external candidate ports.
Each scenario i uses seeds 360001+10*i and 360002+10*i, two paths
per seed, origins 47,55,59, exactly 48 observed states per issuance.
Compare independent and learned mixture with identical marginals,
plus privileged true generator oracle. Exact joint and mean local
Brier; report path-level differences, weight mean and outcome counts.
No automatic promotion; no external or statistically independent
holdout. Fix protocol before running fixtures. No empirical data.

## Implementation and exploratory results

The one-step engine and fixed evaluation follow the protocol in
707cc3728d2b652c8bbbcce287dc602f1a370218. All 180 model scores
completed; report digest
d1ee5add618a8ce97248f0a69c5cff7960a0060626f9bef23e5e38ec6084a1a6.
The eleven new tests check mass, exact marginal invariance,
common-uniform enumeration, sequential grid updates and scope.

| Scenario | Independent | Mixture | Oracle | Mean shared weight |
|---|---:|---:|---:|---:|
| Independent | 0.989293 | 0.989466 | 0.984375 | 0.00359314 |
| Cross | 0.969921 | 0.970073 | 0.944614 | 0.00439132 |
| Shared | 0.877519 | 0.495189 | 0.208333 | 0.73698892 |
| Two groups | 0.898100 | 0.873548 | 0.515625 | 0.21563504 |
| Opposite | 0.940630 | 0.715722 | 0.541667 | 0.63433724 |

Local Brier is exactly unchanged. Path-mean wins/ties/losses
are 0/0/4, 1/0/3, 4/0/0, 3/0/1 and 3/0/1 respectively.
The two-group case is poorly represented by a single common factor.
No causal interpretation, stationary latent identification,
multi-step law, intervention semantics or model promotion.
