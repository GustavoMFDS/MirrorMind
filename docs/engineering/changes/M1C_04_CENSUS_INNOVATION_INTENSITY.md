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
