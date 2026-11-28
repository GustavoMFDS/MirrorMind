# Model card — synthetic aggregate Census vintage baselines

## Status and intended use

This card describes two fixed, untuned heuristics implemented by
evaluate_census_vintage_backtest. They demonstrate date-aware data selection,
matched-origin scoring and abstention on fictional aggregate records. They are
not fitted forecasting models, empirical performance claims, causal estimates,
inventory recommendations or decision support.

## Data and temporal protocol

The only runnable data are generated in memory by
examples/m1_census_vintage_evaluation.py and the unit-test fixtures. The
example creates 21 fictional monthly records from January 2020 through
September 2021, one later revision, and fixed validation/holdout origin sets.
Validation reference months are December 2020 and January 2021; holdout months
are February and March 2021. Their issue dates are date-only and are strictly
after the origin first-estimate publication dates. These are arbitrary test
dates, not observed Census release dates.

At every origin, only the latest normalized vintage with
published_on < issued_on can become history. First estimates are the primary
labels at reference months one, three and six months ahead. The method requires
12 consecutive visible monthly observations and never pads a gap. A later
revision published after an origin cannot rewrite its inputs or score. The
split labels and origin dates are fixed in the example, but all values and
source identities are public synthetic fixtures; this is not a blind or locked
empirical holdout.

When a first-estimate publication is present for a reference month, monthly
and annual revisions must be published on a strictly later date. Earlier
revisions are rejected and same-day collisions remain ambiguous because the
contract has no intraday ordering. If an archive fragment contains a revision
but no first-estimate anchor for its month, the evaluator excludes that row
from all feature vintages, increments `unanchored_revision_count`, and leaves
the missing month absent. The full input manifest still binds the excluded
row; origin feature manifests do not.

## Baselines and metrics

- seasonal_naive_lag12: use the selected vintage value for the target month
  minus 12 months.
- trailing_12_month_mean: average the 12 consecutive visible months ending at
  the origin; hold that estimate constant across the requested horizon.
- MAE: average absolute difference over matched target/origin pairs.
- RMSE: square root of average squared error on the same pairs.
- WAPE: total absolute error divided by total first-estimate values; null when
  the denominator is zero.
- Coverage: scored origins divided by requested origins for each horizon.

The trailing mean and additive error aggregates use exact `Fraction`
arithmetic, so local Decimal precision and rounding settings cannot alter a
score. The supported Decimal inputs contain at most 34 coefficient digits,
raw exponent `-433..150`, nonzero adjusted exponent `-400..150`, and magnitude
no greater than `1e150`. Metrics that overflow float range, become non-finite,
or underflow a positive exact result to zero raise `ValueError`; output never
substitutes infinity, NaN or a false zero. RMSE applies square root after
scaling the exact mean-square's power-of-two exponent: only its bounded
mantissa is converted to float, then `ldexp` restores the square-root exponent.
This avoids rejecting a representable RMSE because its intermediate square is
below float range. The final result still fails closed if it overflows or
underflows. These are computational bounds, not source-unit limits.

Metrics are withheld for a horizon with fewer than two matched origins. The
evaluator does not select a winner, tune parameters or calculate uncertainty.
Its result schema is `mirrormind.census.vintage_backtest.v2`, which reports the
unanchored-revision count. The earlier v1 output was only on an unmerged
experimental branch and no in-repository consumer remains on it.

## Results and uncertainty

The example emits numerical results only for its fictional fixture. Those
numbers are deterministic arithmetic checks and must not be quoted as Census,
ALFRED, retail-demand or forecast-accuracy evidence. There are no empirical
observations, confidence intervals, calibration results, statistical tests or
source completeness evidence. Target entries expose their publication date,
release ID and digest string; origin summaries expose a count and selected
vintage fingerprint, without values or forecasts. The normalized-input
fingerprint does not authenticate source bytes or make low-entropy aggregates
anonymous.

## Review gates before real use

B-01/B-02 remain open. The current proposal prefers original Census MARTS
release artifacts, subject to exact artifact rights, attribution, official
archive completeness, publication schedule/timezone, privacy scope, local
storage, retention/deletion and output review. FRED Services terms apply to
ALFRED and prohibit storage/cache/archive; API terms also prohibit
software/AI-development use, so FRED/ALFRED is currently NO-GO for this
development/archive route absent St. Louis Fed written authorization or
changed terms, plus separate source-owner rights clearance. Before any Census
source access, verify original bytes and first-estimate releases, pre-register
chronological fit/validation/locked-holdout origins, compare with fixed
baselines, and obtain independent source/model review. Preserve later annual
revisions as a separate sensitivity analysis. A passing test or local quality
gate cannot resolve these reviews or establish official CI.

See the source walkthrough (../CENSUS_VINTAGE_EVALUATION.md), vintage selector
guide (../CENSUS_VINTAGE_ADAPTER.md), aggregate-vintage protocol
(../CENSUS_ALFRED_VINTAGE_PROTOCOL.md) and synthetic fixture card
(../datasets/SYNTHETIC_CENSUS_VINTAGES.md).

### Experimental descriptive companion

The optional local descriptive result includes exact paired absolute losses
for fictional scored origins; the default v2 output remains minimized.
It explicitly abstains from inferential comparison and winner selection.
A caller-supplied split does not prove cross-split disjointness or a frozen
holdout. No uncertainty calibration or empirical performance is claimed.
See [paired loss walkthrough](../CENSUS_VINTAGE_EVALUATION.md).

The experimental predeclared schedule wrapper uses cumulative 60/80%
floor cuts and rejects cross-split target reach or late/missing prior
labels. This is local caller-retained digest matching only. It neither
verifies an independent holdout lock nor authorizes empirical evaluation.

The local experiment contract binds caller-retained normalized manifest,
schedule and declared code revision. Replay compares complete canonical
receipt bytes; no empirical source or independent code attestation.
The current schedule permits at most 50 holdout origins, below the
proposed 60 matched-pair minimum; inference remains abstained.

The experimental journal persists only the local experiment identity and
replayed result digest. It does not establish independent preregistration,
blind access or empirical performance. All inference remains abstained.

The separate fictional runner fixture has 80 invented records,
deterministic trend and seasonality, and 30/10/10 declared origins with
embargo gaps. Metrics are descriptive only; inference remains abstained.

The local observatory displays the fixed synthetic runner's descriptive
metrics and receipt provenance. It does not provide inference, independent
holdout protection or empirical claims.

The experimental catalog adds flat, deterministic volatile and abrupt
level-shift fixtures to the original trend-seasonal example. These fixed
designed sequences share the origin schedule but have distinct manifests.
They are not independent random draws, a calibration study or evidence
of empirical forecasting skill.

The comparative observatory retains separate results and identities for
the four deterministic fictional scenarios, with no pooled metric,
ranking, inference or empirical model selection.

The experimental history view displays stored commitment metadata without
scoring by default. Explicit replay checks one recorded digest using current
code and the known fictional catalog. No chronology, independent attestation,
empirical validation or inference is claimed.

The one-factor sensitivity example uses 15 fixed cells, 13 unique
commitments and a shared zero baseline. Exact paired differences are
descriptive, not inferential. No stochastic replication, model selection,
empirical validation or independent holdout claim.

The separate five-model experimental protocol adds persistence, seasonal
drift and OLS trend with a 13-month common history requirement. It uses
validation only, checks legacy losses exactly and reproduces complete
receipts. No model promotion, holdout execution, inference or empirical
skill is asserted. A designed validation break is distinct from the
original post-validation break fixture.

The separate experimental probability core provides exact finite
discrete mathematical operations. It has no fitted model or predictive
calibration evidence, does not modify the deterministic protocols and
does not authorize empirical uncertainty or forecasting claims.

The separate fixed probability study evaluates five methods (including
a privileged reference) under two deterministic synthetic designs.
Exact scores and local receipt replay do not establish calibration,
empirical skill, independent registration or a statistical winner.

The local probability observatory renders a freshly replayed fixed
fictional study and one preselected example per group. Reference-law
coverage, observed coverage and CRPS do not establish empirical
calibration or a statistical winner.

The separate experimental bivariate core adds bounded joint mathematical
operations, not a fitted predictor. Equal marginal scores do not
establish accurate dependence; joint Brier excess is reference-relative.
No empirical calibration or causal effect is established.

The fixed fictional bivariate study estimates contemporaneous dependence
from observed pairs and compares matched independent forecasts. It uses
independent-in-time increments and a privileged reference; no causal
effects, empirical calibration, holdout or statistical winner.

The bivariate observatory visualizes a freshly replayed fixed study and
preselected joint examples, not an operational model or independent
calibration or causal evidence.

The experimental joint Markov engine adds exact conditional propagation
for four paired sign states under bounded caller-supplied schedules.
It does not establish learned dynamics, authentic transitions,
causal effects, empirical calibration or operational forecasts.

Experimental temporal estimators learn fixed transition rows from
24 supplied paired sign states, then propagate conditional joint PMFs.
No authenticated temporal availability, model selection, empirical
calibration, causal effects or operational forecasts.

The fixed fictional temporal study compares four estimated transition
structures under known synthetic mechanisms. The oracle knows the
future schedule. No causal identification, empirical calibration,
independent holdout or operational forecast is established.

The offline temporal observatory visualizes a freshly replayed fixed
study, estimated transition rows and privileged oracle schedules.
It does not establish causal effects or empirical calibration.

Experimental three-axis propagation adds exact conditional joint
distributions for bounded supplied schedules, including an alternative
for bijective parent laws. It does not establish graph learning,
arbitrary-dimensional scalability, causal effects or empirical skill.

Experimental local parent posteriors and fixed graph candidates
support one-step predictive integration under explicit independent
priors. They do not establish causal effects, calibrated confidence,
multistep Bayesian predictions or empirical skill.

Bounded persistent Bayesian prediction integrates graph and parameter
uncertainty over at most three hypothetical steps. The fixed study
reuses exploratory fixtures; no independent confirmation, calibrated
inference, causal effect, empirical skill or authority is established.

Modular exact queries compose explicitly supplied candidate scopes
over 2..12 binary axes and at most two future steps. They do not
identify causal connections or establish empirical forecast skill.
Queries beyond declared closure bounds are rejected.

Modular trajectory sampling supports bounded 12-axis and 12-step
synthetic simulations. Finite-look event intervals quantify only
conditional Monte Carlo error under ideal iid draws. No empirical
calibration, full PMF guarantee, causal claim or operational authority.

Modular interventions replace specified local mechanisms under
synthetic posterior assumptions. Paired contrast sampling bounds
are conditional on ideal iid draws, not empirical effect estimates
or identification of individual counterfactuals. No action authority.

Structural counterfactuals condition on a complete natural factual
trajectory and known three-axis mechanisms. Sensitivity bounds apply
only to independent occurrence-specific binary response types with
specified marginals. No causal discovery, empirical identification,
prospective forecast claim or operational authority.

Candidate port learning reports conditional posterior inclusion
under supplied scopes and local priors, not discovered causal
structure or authenticated graph admission. No empirical validation.

The experimental local reset mixture compares five fixed hypotheses
per child. Synthetic exploratory results do not establish superiority
to fixed windows, calibration, empirical change detection or authority.
No default replacement or automatic promotion.

The offline World Observatory joins fixed synthetic prospective
queries and a separate supplied retrospective SCM in a static report.
It is a research inspection tool, not an interactive live world
model, empirical forecast service or decision authority.

The configurable world laboratory is a local synthetic research
example with bounded prospective queries and explicit method
selection. Its loopback form is not a production security boundary;
no real data, causal discovery, forecast eligibility or action authority.

The temporal observatory separates 48-state issuance windows from
subsequent two-state scoring targets. Two fixed synthetic paths
with overlapping histories are not independent holdout evidence.
No causal identification, empirical forecast eligibility or authority.

Matched hypothesis comparison is exploratory and uses a privileged
generator oracle separately from five fitted one-step candidates.
No independent empirical holdout, automatic winner, promotion or
causal authority.

WO-08 fresh synthetic stress evaluation exposes failure under
shared innovations and the absence of uniform adaptive superiority.
No externally controlled holdout, model promotion, empirical or
causal validation or operational authority.

The shared-innovation mixture preserves one-step marginals while
varying predictive joint dependence. Exploratory improvements are
not empirical skill or identification of a latent physical cause.
No multi-step or intervention semantics, default replacement or authority.

The disjoint innovation partition mixture is an experimental
conditional one-step law. Fixed contamination and bounded
partition family do not identify physical latent causes or
support overlapping or time-varying factors. No empirical
calibration, multi-step intervention semantics or promotion.

Joint partition-intensity learning is an experimental one-step
conditional law. Known-marginal diagnostics use privileged
generator information. No empirical validation, overlapping
factor inference, dynamic SCM, promotion or causal authority.

The structured marginal mixture is an experimental conditional
one-step response-family comparison. It was not consistently
superior to the flexible reference. Better synthetic partition
mass did not imply improved joint score. No general mechanism
identification, empirical calibration, default replacement or authority.

The joint family-partition mixture is a bounded conditional
one-step predictive comparison. Exact posterior evidence within
its fixed candidate family does not identify a latent physical
mechanism. No default replacement, empirical skill, dynamic SCM,
intervention semantics or causal authority.

Frozen predictive dynamics extends the experimental family-partition
law over one to three steps at two or three axes. Fixed evidence
and alternative hypothesis persistence semantics do not establish
a structural causal mechanism or empirical multi-step forecasts.
No promotion or operational authority.
