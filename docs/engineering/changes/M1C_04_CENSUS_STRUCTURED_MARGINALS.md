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

## Execution record
Protocol 2ce535e87bc7a6591b890e749589f355683fff02.
56 origins, 168 main scores and eight integrated scores completed.
Canonical replay matched. Report digest:
b6a7f043fef28f253536bd5d2d92a08f3243df5e252e1360c68c902a49dc3a08.

| Scenario | Open local Brier | Structured local Brier | Privileged local Brier |
|---|---:|---:|---:|
| Independent | 0.292945 | 0.291005 | 0.250000 |
| Cross | 0.254334 | 0.252231 | 0.197917 |
| Shared | 0.214968 | 0.266854 | 0.125000 |
| Two groups | 0.163852 | 0.174739 | 0.156250 |
| Opposite | 0.127575 | 0.138872 | 0.062500 |
| AND | 0.199894 | 0.204386 | 0.187500 |
| Asymmetric | 0.236596 | 0.242646 | 0.192708 |

Structured versus open local path wins/ties/losses: 2/0/2,
3/0/1, 0/0/4, 1/0/3, 1/0/3, 1/0/3, 2/0/2.
Integrated two-group diagnostic (four matched paths): open versus
structured joint Brier 0.79908991 vs 0.83025575, local Brier
0.14112753 vs 0.14789086, true partition mass 0.2459437 vs
0.4882056. Improved partition mass did not improve predictive loss.
No promotion or tuning on these outcomes. Family posterior mass
does not identify a physical mechanism; small exploratory sample.
