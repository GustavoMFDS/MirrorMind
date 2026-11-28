# Exploratory structured marginal protocol

For each existing candidate parent subset of size 0..2, mix
two conditional response families with equal prior weight:
the original independent Beta(1,1) context rows, and a signed
product of parent states with one shared Beta(1,1) agreement
parameter (can learn negative agreement). Empty subset product
is +1; duplicate equivalent families there retain the same
combined subset mass. Uniform prior over available subsets.
Exact evidence and one-step marginal mixture. Existing scope
and history validation; no replacement of default predictor.

Fresh diagnostic: existing five shared-innovation generators plus
AND and asymmetric context generators. AND predicts +1 iff self
and cross predecessor (a-2)%6 are both +1, otherwise -1, with
independent 1/4 flips. Asymmetric context probability of +1 is
1/4 when predecessor is -1, 1/2 when predecessor is +1 and self
is -1, 7/8 when both +1. Use SHA256-derived byte modulo eight
for new generators. Seeds 390001+10*i and 390002+10*i, two
paths each, origins 47,55, preceding 24 observations. Compare
unchanged open marginal predictor, new mixture, privileged
generator marginal reference. Record local Brier, factorized
joint Brier (not true joint oracle for shared shocks), posterior
compact-family mass, paired path differences. 56 origins, 168
model scores. Additional matched two-group diagnostic at origin
55 compares fixed partition law with original and new prequential
marginals from the preceding 48 observations, four paths, no
privileged inputs. Retain exact score hashes and rounded means.
No causal or empirical claim, no promotion. No tuning on results.
