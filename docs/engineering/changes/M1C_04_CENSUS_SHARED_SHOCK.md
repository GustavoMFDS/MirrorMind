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
