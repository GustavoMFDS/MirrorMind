# Synthetic maintenance hazard estimator card (review draft)

Status: proposed, not fitted, implemented or validated. Protocol SHA-256: `5fd2856344706014867d51f7f7c238f7b0bef89c2368fba6e4558e0b0f7f7482`.

## Purpose and prohibited use

Local synthetic seven-day first-failure point risk under continued exposure, no preventive action in the forecast target. Not a calibrated probability for real equipment, interval, maintenance instruction or production capability. No autonomous choice or action authorization.

## Estimator and comparator

At each UTC origin, use only unique completed operating asset-days whose observation and availability are both at or before origin. Fit separately per generator. Pooled daily hazard h=(F+1)/(E+2). Band hazard h_b=(f_b+30*h)/(e_b+30), fixed positive exposure-day bands 1-30,31-60,61+. Forecast 1-product(1-h_band(age+d)) for d=1..7. Pooled comparator 1-(1-h)^7. Require at least 100 global and 30 observed exposure days in each required band. No tuned hyperparameters, test-informed thresholds or recalibration. Missing/late preceding record, repair due or insufficient exposure causes abstention. Compare on identical eligible labeled pairs; separately report potential baseline-only eligibility.

## Diagnostics

Prequential expanding fits, diagnostic and test phases reported separately. Brier mean squared probability error, natural log loss with probability clipping only for log loss, reliability bins with count/mean probability/observed fraction, null for empty bins or no scored pairs. Explicit denominators, exclusions and abstention reasons. No independent empirical inference or confidence/prediction interval. Synthetic correlated origins do not support generalization.

## Policy study boundary

Freeze origin-126 fit and eligible operating-ready initial states. For each generator, simulate 3 alternatives, 32 replications, 28 days, common exogenous hash innovations and independent policy state. Repair takes precedence. Age scheduled at >=60 completed days; risk threshold >=0.10 with age>=1 guard. Unknown risk falls back to corrective-only, counted. Full-day preventive/repair costs and downtime counted on execution; failure at horizon end leaves a reported pending repair. No policy winner, optimality, causal or real-life recommendation. Maximum 172,032 asset-policy-day transitions per cohort, 344,064 total.

## Review and verification gates

Separate proposal review/source-start acceptance remains pending. Freeze the protocol and cards before implementation or opening evaluation labels. Planned regressions: risk survival arithmetic, exposure minima, matched denominators, chronology and future-mutation isolation, shared innovations, independent state, accounting invariants, trace/CLI replay, no action/write authority. M4-03 compatibility and release acceptance separate. No real provider, WorldKernel integration, equipment data or external services authorized.
