# WO-08 - locked synthetic stress evaluation protocol

Protocol committed before executing any stress fixture. This is a
fresh synthetic evaluation, not an externally controlled holdout.
No model fitting beyond the existing per-origin posterior, no tuning
or model promotion based on this evaluation.

## Design

Four scenarios: independent fair binary outcomes, stationary cross
(parent (a-2) mod 6, copy probability 3/4), double shift (local copy
through transition 49, parity of self and cross parent at 50..55,
cross copy from 56), common shock (all six children share one
Bernoulli 1/4 sign-flip per transition of the cross-copy mechanism).
Independent cases use distinct SHA256-derived uniform two-bit draws
per child and time; common shock shares a draw. These are synthetic
pseudorandom fixtures, not evidence of genuine iid sampling.

For scenario index i=0..3, seeds 350001+10*i+j for j=0..3, two paths
per seed, 64 states each. Evaluate origins 47,51,55,59. Exactly 48
states through the origin enter issuance; next state enters scoring
only. 32 origins per scenario, 128 overall. Reuse unchanged WO-07
local/open/sparse/balanced/adaptive hypotheses. Add fair independent
and Laplace-smoothed independent-frequency baselines (48 states),
and a privileged exact generator oracle (not a fitted candidate).
Common-shock oracle has two possible joint states with probabilities
3/4 and 1/4; other oracle laws factor by child. No fitted model
changes on the basis of outcomes.

Primary metric: joint Brier loss over all 64 next states (sum of
squared probability errors); secondary mean local binary Brier.
Record each exact score by digest and publish its rounded value at
1e-8; aggregate exact means then round once to 1e-8. Retain seed/path,
origin, history digest, issuance digest and target. Compare adaptive
minus open and adaptive minus frequency as paired path-mean
differences, report strict wins/ties/losses over eight paths per
scenario and exact aggregate differences rounded to 1e-8.
No independent-origin significance tests, threshold for deployment
or automatic winner. Oracle is a privileged reference, not a sample
minimum guarantee. Report adverse outcomes and baseline failures.

## Acceptance

Independent enumeration validates joint scoring and common-shock
oracle. Future mutation leaves issuance invariant. Canonical replay
matches bytes; changed payload fails replay. Fixed report and HTML
record all scenarios, no omitted negative outcome. No empirical,
calibration, causal or operational authority claim. Independent
review and official CI remain pending.

## Execution record (after protocol commitment)
The locked protocol is fb746b78b917423be944178c6062507d750abc46.
All 128 origins and 1,024 scores completed. Report digest:
36c3b3aa21b0d67ac545aaadcc435b2bed2ffe8a3e767ee408382aa747f2dc6f.
Canonical replay matched; self-consistently rehashed promotion
tampering was rejected. Aggregate rounded score consistency checked.
No model or generator tuning after inspecting outcomes.
