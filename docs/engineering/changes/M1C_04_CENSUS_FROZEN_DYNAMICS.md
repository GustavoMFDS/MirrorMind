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

## Execution record
Pilot schedule locked in 67539c1b07b64e74a1457da1715530355fcf8aee.
16 paths, 32 queries, 96 score pairs; exact canonical replay matched.
Report digest: 5e0b36a0e41eb058df8218e2fb0db56c74308fc7df8672736f142578e2d9fdc5.

| Scenario | H | Persistent terminal / cumulative | Redrawn terminal / cumulative | Oracle terminal / cumulative | Cumulative TV |
|---|---:|---:|---:|---:|---:|
| independent | 2 | 0.813107 / 0.917069 | 0.813241 / 0.917363 | 0.875000 / 0.953125 | 0.00097304 |
| independent | 3 | 0.883352 / 0.944796 | 0.883449 / 0.944938 | 0.875000 / 0.925781 | 0.00162845 |
| ring | 2 | 0.863337 / 0.924908 | 0.862313 / 0.924137 | 0.915558 / 0.931992 | 0.00259396 |
| ring | 3 | 0.877549 / 0.908203 | 0.877155 / 0.907821 | 0.869477 / 0.915534 | 0.00273757 |
| shared_ring | 2 | 0.624278 / 0.711796 | 0.625016 / 0.711971 | 0.531250 / 0.652344 | 0.00146388 |
| shared_ring | 3 | 0.721704 / 0.824104 | 0.721710 / 0.824067 | 0.507812 / 0.711914 | 0.00199358 |
| shared_parity | 2 | 0.629996 / 0.663405 | 0.630403 / 0.663437 | 0.625000 / 0.800781 | 0.00005607 |
| shared_parity | 3 | 0.768548 / 0.909814 | 0.769969 / 0.909665 | 0.625000 / 0.974121 | 0.00047340 |

Four of eight group means favor each fitted semantics on cumulative
Brier. Mean cumulative TV is below 0.003 in every group; no model
promotion. These are small exploratory synthetic samples, not an
independent holdout or a guarantee of close laws in other settings.
Ten new tests passed, and 24 focused tests passed in total.
