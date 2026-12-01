# Synthetic maintenance dataset card (review draft)

Status: proposed, not generated or validated. Protocol SHA-256: `5fd2856344706014867d51f7f7c238f7b0bef89c2368fba6e4558e0b0f7f7482`.

## Purpose and provenance

Two generated fictional cohorts of 64 assets, 182 daily records each, at most 11,648 records per cohort. Fixed band hazard and misspecified continuous age/parity hazard are separate scenarios, with seeds 317 and 811. All identifiers and dates are invented; no real-source rights, telemetry, operational data, or source authentication are claimed. No network or equipment interface is permitted. Retain the protocol, aggregate local reports, seeds, digests and approved tests; no raw dataset persistence by default.

## Schema and chronology

Strict bounded integers and booleans; asset/day keys unique; explicit UTC observation and availability timestamps. Day i covers [epoch+i, epoch+i+1), epoch 2020-01-01 UTC. Observation at end, publication after 0-2 days. Initial age = asset index modulo 90 completed exposure days. Operate one day or spend one full day in corrective repair; failure at operating-day end triggers next-day repair; reset age at repair completion. Available adjacent records agree on state. Full-history checks must not disclose future values to the estimator. Hash inputs and integer threshold comparison are specified in the protocol.

## Evaluation

Days 0-83 initial training history, 84-125 diagnostic phase, 126-181 test phase. Seven-day windows do not overlap per asset. At origin, require immediately preceding available record, operating-ready state and adequate exposure. Labels are extracted separately by day 184; a first confirmed failure needs complete preceding operating history; negative requires seven observed operating failure-free days. Incomplete or competing history is unknown. Never encode unavailable records as zero. Report all 384 diagnostic and 512 test asset-origin pairs per cohort, eligibility, reasons for abstention and label availability. Rolling prefix can use earlier test-period records when available; this is prequential, not an untouched fixed-fit holdout.

## Limitations and planned verification

Artificial hazard, fixed delay and reset assumptions, no real population, sensor drift, competing risks, or operating constraints. No real reliability, causal or safety claims. Planned tests: canonical hash vectors, strict schema, duplicate rejection, exact state transitions, two-clock cutoff, future mutation isolation, label gap handling, replay, bounds. No tests or dataset results claimed by this card.
