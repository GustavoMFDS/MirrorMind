# G-02 - local registry process interruption regression

## Goal and scope

Base `39a48d9b31bc14b8616f4e152cdf781ba1bc9443` integrates M3 and preliminary M4-03. G-02 already tests signed CAS, concurrent writers, and a denied COMMIT followed by reopen. It does not demonstrate recovery after abrupt process termination. Add a test-only probe of the real `LocalIntegratedFenceRegistry.append` transaction using generated keys and temporary fictional SQLite stores. No runtime, database schema, API, capability, dependency, workflow, source-data or external authority changes.

## Acceptance and impact

- In a fresh subprocess, create a committed signed predecessor and a valid witnessed successor. At the actual SQLite COMMIT boundary for the successor, inspect the uncommitted inserted row from that connection and exit abruptly without Python cleanup. A flushed bounded marker and distinct exit code establish the injection point; ordinary exceptions and early exits are not accepted.
- Reopen the same registry in the parent with the same generated public rosters and fictional packet; verify SQLite integrity, exact predecessor and one persisted row, and unchanged local publisher state. Confirm that comparison fails closed while the publisher is ahead, then retry the exact signed successor and verify the complete chain and non-authorizing receipts.
- Preserve original denial, replay, stale-CAS and concurrency regressions. Use bounded subprocess execution and only temporary paths; do not kill unrelated processes. The test is a process-interruption observation on this SQLite/OS/filesystem, not power-loss durability, external trust, cross-file atomicity, deployment or G-04 acceptance.

| Layer | Source | Change |
| --- | --- | --- |
| Registry | [LocalIntegratedFenceRegistry.append](../../../src/mirrormind/modules/evidence/local_integrated_fence_registry.py) | No runtime edits; actual signed append and replay |
| Publisher | [AtomicGovernedPublisher](../../../src/mirrormind/modules/evidence/atomic_governed_publisher.py) | Existing fictional policy snapshot and comparison only |
| Regression | [atomic publisher tests](../../../tests/unit/test_atomic_governed_publisher.py) | New subprocess interruption and restart test |

## Plan and evidence

Use the existing fixture and signing helpers, with a child generated-key fixture. Transfer only bounded public roster and canonical signed successor data via a temporary JSON file; no secret keys serialized. The parent reconstructs the packet and publisher from public metadata, validates signatures through the real registry APIs and verifies the exact persisted rows. Preserve B-01/B-02, B-03/G-04, B-04/B-05/B-06/B-08, M3-05 and release boundaries. No new capability or evidence-map claim ID is promoted; evidence remains test-specific and pending review. Run focused tests, lint, structural guards, then exact-head full local gate. No publication or operational acceptance is authorized by this test.

## Local execution evidence (2026-12-02)

The pre-commit focused crash regression passed in 2.43 seconds (1 selected, 53 deselected); the complete atomic publisher test file passed 54 tests in 8.74 seconds with zero skips. The child exits with code 73 only after inspecting both signed rows inside the actual open append transaction, before executing COMMIT. Parent validates the committed predecessor, SQLite integrity, unchanged publisher bytes and fail-closed divergent comparison; exact successor retry and stale CAS rejection then pass. The SQLite Connection subclass is test-only instrumentation at the real `execute` boundary; no production connection implementation was changed. No independent review, exact-head full gate or hosted CI is claimed at this stage.

## Reconciliation boundary — 2026-12-06

The original PR #135 candidate remains the source of the test-only regression. It is reconciled locally with PR #136 main while retaining the original PR head as an ancestor. The reconciled candidate uses the unchanged exact-head schema-2 local gate; its ignored receipt is named results/local-quality-gate-<final-head>-pr135-reconciliation.json. Read that receipt for the actual result and verify its SHA-256 before relying on it. This document does not transfer the historical 54-test focused result or the older 2,017-test gate to the reconciled SHA.

The regression observes SQLite process exit before COMMIT on a temporary synthetic store. It proves rollback/reopen behavior on the tested local SQLite/OS/filesystem path only. It does not prove sudden power loss, physical-storage durability, cross-file atomicity, external trust, production use, G-04 acceptance or B-06 operational readiness. No runtime implementation or capability is changed.
