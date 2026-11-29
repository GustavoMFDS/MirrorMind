# Change request - bounded synthetic scenario configurator

Add an explicitly launched loopback-only browser form and a local JSON
configuration mode for existing modular exact and sampled engines.
Synthetic generator only, 48 observed states, bounded candidate
scope, axes, schedules, seed, horizon and sampling budget. No uploaded
histories, arbitrary code, external binding, automatic approximation,
external data, persistence, deployment or authority.

| Layer | Path | Impact |
|---|---|---|
| Example | m1_census_world_lab.py | Bounded configuration, report and optional local browser form |
| Tests | test_census_world_lab.py | Determinism, sampled scope, rejected inputs and escaping |
| Core/API/storage | None | Existing contracts unchanged; separate example only |

Independent review pending. Loopback restrictions are not a production
authentication or multi-user security review.
