# Change request - P5-INT-01 structural residual posterior

## Goal and scope
P5-C/E/F synthetic research (Issue #118 comments 7262598140, 7262922647,
7263004499) motivates a bounded opt-in one-step estimator, not model promotion.
Existing P3/P4 estimators and their callers remain unchanged. New module
learns a three-axis Boolean map and residual distribution jointly, from a
caller-provided observed prefix. No external data, API, default, storage,
WorldKernel, dependency or action changes. Multiscale and dictionary pooling
are separate later work items, not included here.

## Acceptance
- Accept exact tuple of 1..97 binary three-axis states, dictionary explicitly
  parity or expanded. Reject malformed values (including bool), dimensions,
  unsupported modes, empty/oversize history before computing.
- Uniform 512 parity maps; expanded 1728 maps with half prior on original
  512, half on 1216 extensions. Equal joint/factorized residual family prior.
- Same Beta(1,1) and Dirichlet(1/8 each) posterior as P5-E. Use integer-scaled
  exact evidence and prediction (stdlib only), not float logs or pruning.
- Immutable canonical eight-state positive exact PMF, diagnostics for joint
  residual and nonlinear-map posterior mass; false authority flags.
- Verify against sequential Fraction oracle, P5-E frozen float fixtures,
  unobserved-context prior, deterministic replay, malformed-input rejection,
  and 96-transition bound. No caller integration until later work.
- Local tests, lint, package typing, strict retrieval typing and structural
  guards; exact commit full gate before publication.

## Impact map
| Layer | File | Impact |
| --- | --- | --- |
| Experimental source | [census_structural_residual.py](../../../src/mirrormind/domains/retail/census_structural_residual.py) | new isolated pure function |
| Unit tests | [test_census_structural_residual.py](../../../tests/unit/test_census_structural_residual.py) | exact oracle and bounds |
| Existing callers | P3/P4, synthetic CLI, API | unchanged |
| External contracts | none | no dependency or capability promotion |

## Data/model review and risks
Only synthetic evidence; frozen P5-A-F archive SHA256
acd42c4e1bfb9e7eacfd587f97f2c9879a8370d3ce8232f6135de94246f3b667
is retained locally. P5-F adverse lag2 remains unrepresented. Posterior
weights are not causal graph recovery. Prior redistributes family mass by
design. Caller owns chronology, source approval and availability; a binary
tuple cannot certify provenance. Fixed three axes, at most 96 transitions,
no unbounded fitting or new dependencies. Rollback by removing isolated
branch; no migration or persistence.

## Implementation and evidence
Fit from observed transitions; compute integer common-denominator likelihood
weights for both residual families; integrate conditional prediction and
diagnostics exactly. Compare independent sequential evidence and frozen
prototype. Update maps/atlas/learning/debugging/catalog. Full receipt and
review remain pending until actual execution. No independent approval implied.


Focused validation: 20 tests passed (0.58s), Ruff src/tests passed; whole-package mypy 100 files and strict retrieval mypy 5 files passed. Initial test-only Ruff B023 loop closure diagnostic corrected with explicit binding. Full gate and review pending. No externally visible capability changed; no capability ledger/API update required.

## Completed local checkpoint

Exact head 3746a2020448ef6cb8b7370c9cd426dab41fc83b passed 1676 tests,
zero skips and six checks (224.47s total). Receipt SHA256
fc19fcb79b9ea775aee3c3dd560ee8ec8d038f16623751d436b0b6683cd9468e.
The [integrated P5-F replay](../CENSUS_DICTIONARY_POOL.md) is complete
on descendant 74ca872; independent review and hosted CI are separate.
