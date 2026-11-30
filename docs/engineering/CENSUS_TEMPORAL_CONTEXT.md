# Experimental P6 temporal context posterior

## Purpose and boundaries
The isolated [fit_temporal_context](../../src/mirrormind/domains/retail/census_temporal_context.py)
implements frozen P6-B pair and P6-C triple contextual models. It has no
production caller, API, default, storage or authorization change. Input is
an observed tuple of 5..101 three-axis binary states; callers must establish
chronology and provenance. Output flags for forecast eligibility, causality
and action authority are false.

## Mathematics and data flow
Predictors are ordered by lag 1..4 then axis 0..2; parent sets contain
indices into PREDICTORS. All subsets of size 0..2 (79) or 0..3 (299)
are enumerated. Pair prior masses by size are 1/2, 1/4, 1/4; triple
masses are 1/2, 1/4, 1/8, 1/8. Within each size the prior is uniform.
For each output, each candidate has independent Beta(1,1) tables
for binary contexts. Observed target indices start at 5; the first
five states are not targets. For context counts (a,b) of negatives and
positives, integrated evidence is 1/((a+b+1)*binomial(a+b,a));
predictive positive probability is (b+1)/(a+b+2). Multiply evidence
across contexts and the prior; scale denominators by their integer LCM,
normalize weights, then average the predictive probabilities. No floating
point evidence, pruning, future target or padded observation. The output
joint law factors across the three separately learned marginals.
All eight probabilities and all parent posterior entries are exact Fractions.
The returned immutable record includes target count and dictionary.

For a 24-target local window pass the last 29 observed states (or all
available if fewer). Index zero is intentionally unused, matching the
five-state warmup in the frozen experiments. Maximum lag4 does not mean
a four-state warmup may be substituted. The final state is observed;
the issued law concerns the next state. Sequence adaptation is a later slice.

## Evidence and reproduction
- MM-TCTX-001 (`test_exact_sequential_reference`): independent sequential rational reference for both dictionaries.
- MM-TCTX-002 (`test_frozen_p6c_context_fixtures`): frozen P6-C selector seed 630701, origins 29/101,
  both dictionaries, complete PMFs and one null posterior; tolerance 1e-12.
- MM-TCTX-003 (`test_invalid_history_rejected_before_fit`): malformed input rejected before axis fitting, exact bounds.

Run `python -m pytest tests/unit/test_census_temporal_context.py -q`.
See [change request](changes/M1C_04_P6_TEMPORAL_CONTEXT.md).
The frozen synthetic archive is retained locally; native replay of the four selected
P6-E laws passed through [temporal pooling](CENSUS_TEMPORAL_POOL.md),
not every ablation or recovery posterior. Shared residuals, rare
and weak dependencies, unrepresented lags and parent counts, and
unidentified causal structures remain limitations.

## Debugging and learning
Check target count first; inspect parent ordering and size prior before
interpreting posterior mass. With five states, the law is uniform and
posterior equals the prior. Compare an observed prefix to a sequential
Beta update; then mutate only unused initial state index zero. Do not
treat a MAP parent set as a discovered causal graph. Rollback is isolated
module removal with its tests/docs; no data migration.

## Shared exact context representation

The prepared representation stores disjoint context bitsets in the
original canonical parent order and target-axis masks; intersection
and bit_count recover the same negative and positive counts. Pair
parents are the leading subset of triple parents. Public validation,
exact Fraction posterior, and predictive normalization remain in place.
State, History and PMF are shared structural aliases in
[binary_types](../../src/mirrormind/core/binary_types.py); the original
census_modular imports remain identity-preserving aliases, not validators.
MM-TCTX-004 (`test_shared_binary_alias_identity`) checks these imports,
not validation or domain transfer.
