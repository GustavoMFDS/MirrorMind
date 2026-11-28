# Change request - modular candidate port posterior evidence

Consolidate the synthetic port learning prototype using the existing
bounded modular scope and persistent local priors. Exact posterior
subset weights, one-step predictions, MAP parent sets and candidate
port inclusion probabilities. Optional rational external-parent
penalty, not automatic port admission. No API, storage, external
data, dependency, model promotion or causal claim.

| Layer | Path | Impact |
|---|---|---|
| Core | census_port_learning.py | Candidate port posterior evidence |
| Tests | test_census_port_learning.py | Independent sequential likelihood and predictive parity |
| API/storage | None | Existing contracts unchanged |

Independent review pending.
