# Exploratory frozen predictive dynamics protocol

Extend the existing two-family fixed-partition predictive mixture
to a bounded finite-state transition system. Two or three binary
axes, 48 observed states, query one or two ordered axes and horizon
one to three. Use the joint family-partition posterior learned by
the preceding one-step engine. Fit the marginal families on the
last 24 observed states. Evaluate each family at all binary input
states with the same fixed training evidence (no replacing the last
observation, refitting, or learning from simulated futures).
Within each family and partition, construct the previous 3/4
block-law plus 1/4 independent transition kernel. Compare persistent
hypothesis (draw once per trajectory) and redrawn hypothesis
(draw at each transition, using fixed issuance weights).
Compute exact terminal state and projected cumulative-sum laws.
One-step joint parity required for both. Verify probability mass,
projection, and explicit path enumeration. Distinguish the two
semantics constructively. These are frozen conditional predictive
dynamics, not a dynamic posterior that learns from simulated states,
a structural causal model, or evidence of empirical multi-step skill.
No interventions, external data or default promotion.

Fresh pilot to be evaluated after implementation: three axes,
independent fair signs, lag-one ring with independent flips, lag-one
ring with common flip, parity with common flip. Four paths per
scenario, fixed new seeds, one origin, horizon 2 and 3; compare
persistent, redrawn and privileged generator law. Report both
terminal and projected cumulative Brier, no promotion. Specify
exact seed schedule and query before running pilot.

## Pilot schedule (fixed before execution)
Scenarios in order: independent, ring, shared_ring, shared_parity.
Four paths per scenario, seeds 410001+10*i+j, j=0..3, 64 states.
Initial signs fair; SHA256 of "frozen-v1:seed:t:a", first byte mod 4.
Independent fair signs at all transitions. Ring mode uses previous
(a-1) mod 3; parity uses self times that predecessor. Copy mode
with probability 3/4, otherwise flip; shared cases use draw axis 0
for all children. Three singleton modules, all six external ports.
Origin 55, 48 observations ending at 55; ordered axes (0,2),
horizons 2 and 3. Compare persistent, redrawn, and privileged
true joint generator via explicit path enumeration. Terminal and
projected cumulative Brier, total variation between fitted semantics.
32 matched queries, 96 model score pairs. Exact score digests use
hex rational integers; report means rounded at 1e-8. Paired
persistent-minus-redrawn differences descriptive only. No tuning.
