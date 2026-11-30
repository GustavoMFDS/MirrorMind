# Exact temporal estimator performance and shared aliases

Baseline 201e0c89c24d0712afb7e0faaeea67218442a683.
Local candidate; no independent review, deployment or capability promotion.

## Goal and impact

Share immutable binary statistics, incrementally update observed rows,
and compute exact structured predictive probabilities without allocating
unused complete posterior objects. Public fit APIs and full posterior
objects, chronological cutoff, dictionary, scope and authority remain
unchanged. Move only State, History and PMF aliases into core, preserve
legacy identity. No dependencies, persistence, API or real data changes.

| Layer | Files and symbols | Acceptance |
| --- | --- | --- |
| Context | census_temporal_context, _Prepared, _fit_axis | exact public objects |
| Structured | census_temporal_functions, _predict_prepared_functions | rational law equality |
| Pool | census_temporal_pool, _RollingRows, _prepare_window | chronological window equality |
| Core | binary_types, census_modular | alias identity |
| Tests | test_census_temporal_context/functions/pool and modular tests | targeted and full gate |
| Research | historical P6 archive | exact regression, not new science |

## Evidence before alias consolidation

OPT-05D: 78 targeted tests; 51/51 engineering cases, 153 measurements
with matching complete object hashes. Rotated comparison: 27/27 exact
matches; selected D (original medians 51.773/33.825/34.885 s,
D 9.925/7.363/7.331 s, E 10.636/9.132/7.733 s). Machine load and
thermals were not fully controlled. No performance SLA.

OPT-05D historical regression: all 96 archived P6 paths, 13,440
issuances including final, 53,760 native laws and 120,960 window laws,
1,397,760 probability entries and 161,280 weight entries matched exactly.
Reference archive SHA256 e1e476a7f1378827ee28c150566a9bfef9ea094abc1fee0636312303150b0f33.
Selected replay summary SHA256 ce549ed6dd1077ecdeecc63d6956716762e29b7b2e619f2fdffc775781d68114.
Local evidence archive opt05d-verified-evidence.zip, 135 entries,
SHA256 ce517d5a835f3bc45e48203021a94989ccec7579f1250f615954195de15b0533.
This compares stored native laws, not independent oracle refitting.
OPT-05D patch SHA256 a1840c50cfc3f341f532b3c512afb28aad28bfc547a9b360d9b1df29b8769a83.

## Consolidated candidate acceptance

The alias-only reconciliation must preserve temporal class/function ASTs
and pass targeted regressions, generated catalog, atlas, evidence and
capability checks. Exact-head full gate, typing and independent review
remain required before publication or integration. Existing receipts
are scoped to earlier candidates, not this tree. Reconcile live PRs
#122/#125 and status documentation before publication. Roll back via a
focused revert; no migration. No change to P7-A or source permissions.
