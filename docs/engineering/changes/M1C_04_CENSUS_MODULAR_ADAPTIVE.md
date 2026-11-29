# Change request - experimental modular reset mixture

Consolidate the finite local Bayesian reset prototype with the
existing modular candidate scope and priors. Explicit separate
experimental entry point; no default replacement or promotion.
No API, storage, external data, dependency or operational authority.

| Layer | Path | Impact |
|---|---|---|
| Core | census_modular_adaptive.py | Finite reset posterior and candidate inclusion |
| Tests | test_census_modular_adaptive.py | Independent sequential oracle and bounds |
| API/storage | None | Existing contracts unchanged |

Independent review pending.
