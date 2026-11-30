# Experimental P6 structured temporal functions

## Purpose and boundaries
[fit_temporal_functions](../../src/mirrormind/domains/retail/census_temporal_functions.py)
implements the frozen P6-C structured pair and triple dictionaries as
isolated one-step synthetic estimators. Input is the same observed tuple
of 5..101 three-axis binary states as [temporal context](CENSUS_TEMPORAL_CONTEXT.md).
No production caller, API, default, dependency, storage or authority change.

## Mathematics and data flow
Parent subsets refer to the lag-then-axis predictor order of INT-01.
For sizes 0, 1, 2, 3 the dictionary contains 1, 1, 5, 19 functions per
subset respectively. Tables are lexicographic in binary inputs and
canonicalized by complementing all outputs if the first output is one.
Every listed input is essential. Constant, identity, parity, signed
conjunction, signed majority and unsigned selector are represented.
Global output complement and residual match polarity cannot be separately
identified. Signed selector and exactly-one are absent.
There are 343 pair or 4523 triple hypotheses per output; prior mass by
subset size matches INT-01, divided uniformly among subsets and functions.

The first five states are warmup. For each subset, compute disjoint
integer bitsets of observed contexts. Combine bitsets corresponding to
truth-table ones, and XOR with each observed output bitset. Subtract
the mismatch bit count from n observed targets to obtain m matches.
Beta(1,1) integrated evidence is 1/((n+1)*binomial(n,m)); next match
probability is (m+1)/(n+2). Multiply by prior, scale integer denominators
by their LCM, normalize and average predictions using exact integers
and Fractions. No pruning, floating evidence or invented observation.
The immutable result includes the canonical eight-state factorized PMF,
ordered hypotheses and complete posterior for each axis. All probability
entries are positive and normalize exactly. Authority flags remain false.

## Evidence
- MM-TFUN-001 (`test_exact_sequential_function_reference`): independent
  sequential rational evidence and PMF for both dictionaries.
- MM-TFUN-002 (`test_frozen_dictionary_order_and_essential_inputs`):
  frozen canonical table order and essential inputs.
- MM-TFUN-003 (`test_frozen_p6c_function_fixtures`): four frozen P6-C
  selector fixtures, seed 630701, origins 29/101, PMFs and two posterior
  entries; absolute PMF tolerance 1e-12.
- MM-TFUN-004 (`test_invalid_function_history_before_fit`): input guards.

Run `python -m pytest tests/unit/test_census_temporal_functions.py -q`.
See [change request](changes/M1C_04_P6_TEMPORAL_FUNCTIONS.md).
These are targeted synthetic checks; native replay of the four selected P6-E laws passed through
[temporal pooling](CENSUS_TEMPORAL_POOL.md), not every ablation or
recovery posterior. P6-E shows complementary structured/contextual strengths, not
universal dominance or independent scientific replication.

## Debugging and learning
Check warmup, truth-table order and canonical complement; derive match
counts from explicit target comparisons and compare with XOR bit counts.
Compare the independent sequential Beta reference with batch evidence.
Inspect posterior masses without interpreting them as causal links.
Rare conjunctions, weak relations, lag5, parity4, shared residuals and
unrepresented functions remain limitations. Rollback is isolated module
removal with tests/docs; no data migration.

## Private law-only path

The pool groups hypotheses by equal evidence denominator d. If group
count is c and summed prediction numerator is a, its contributions to
normalization and prediction are c/d and a/d. Divide the sum of a/d
by (n+2) times the sum of c/d. Integer LCM scaling makes this exactly
the same rational predictive mean; the full public fit still returns
ordered individual posterior probabilities. The private path checks
hypothesis count, positive denominators, numerator bounds and PMF mass.
MM-TFUN-005 (`test_grouped_law_matches_full_exact_posterior`): both
dictionaries, five history lengths; exact predictive law equality.
MM-TFUN-006 (`test_grouped_mean_exact_and_invalid_inputs`): rational
reference and malformed inputs. Neither test establishes empirical
accuracy or universal performance.
