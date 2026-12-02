# M3-04 redacted operations and local job recovery

Status: local-only operations implementation; exact-SHA local validation is recorded separately from operational acceptance. The final documentation descendant receipt is results/local-quality-gate-m3-consolidated-final.json. This change adds no public health endpoint, deployed service, secret store or production acceptance. Local SQLite backups contain owner identifiers already present in the job database and must remain in operator-controlled storage.

## 1. Goal and current behavior

M3-04 adds redacted operational events, aggregate health and local backup/restore to the implemented fixed M3-02 worker. `LocalJobSupervisor` emits an allowlisted terminal event after cleanup. `JobStore.health_snapshot()` and `_copy_job_database()` now validate the complete semantic store, including collection-wide invariants and optional budget history; they are not count-only or schema-only diagnostics. A copy is accepted only after SQLite integrity, source snapshot, full semantic validation and destination validation succeed.

The local increment is limited to:

1. allowlisted structured supervisor events containing fixed event/outcome
   codes, attempt and elapsed milliseconds only;
2. an internal aggregate health snapshot containing state counts and schema
   status, with no route or owner breakdown;
3. a bounded SQLite online backup and restore-to-new-path operation that
   refuses overwrite, rejects invalid schema/corrupt rows and validates the
   copied database before returning;
4. a synthetic-only runbook and tests using temporary local databases.

No job ID, issuer, subject, tenant, idempotency key, request/result payload,
token, scope, environment value or exception text enters the event record.

## 2. Architecture and contracts

`LocalJobSupervisor` is the only event emitter. It records one terminal
execution outcome after cleanup, using a fixed vocabulary such as `succeeded`,
`worker_failed`, `invalid_output`, `timed_out`, `fenced` or
`completion_rejected`. The logger receives numeric attempt/duration fields and
no caller-controlled strings. Logging failure must not change job state.

`JobStore.health_snapshot()` validates exact schema v4, every job/result, global and owner quotas, idempotency uniqueness, the single-running invariant and all configured budget reservations inside one transaction before counting states. It reports only aggregate counts and the schema version. It is an internal diagnostic, not an authenticated API response or a complete service health signal; the app does not compose the job store into `/health`.

`JobStore.backup_to(path)` opens the source read-only, validates the source snapshot and full semantic contract, and copies through SQLite's online backup API into a temporary file in the target directory. The copy uses a 100 ms busy timeout, checks a monotonic two-second deadline, validates SQLite integrity and the full v4 contract again, then installs only to a new path. `JobStore.restore_from(backup, new_path, authority)` validates the source, optional persisted local budget policy, destination copy and reopened store. Backup/restore receipts include schema version, row count and content hash, but omit owner values. The hash detects accidental copy changes; it is not a signature or tamper-proof audit. Both paths reject symlinks, unresolved parent paths and Windows UNC/network paths; `os.link` installs atomically without overwrite. A busy/locked source returns one sanitized bounded refusal, preserves source bytes and leaves no destination.

```mermaid
flowchart LR
    S[Local supervisor] --> E[Allowlisted structured event]
    DB[SQLite job store] --> H[Aggregate health snapshot]
    DB --> B[SQLite online backup]
    B --> V[Integrity + schema + row validation]
    V --> N[New backup path]
    N --> R[Restore to a different new path]
```

## 3. Data and failure flow

1. Supervisor claims a fenced job and launches the fixed worker as before.
2. Every execution branch selects a fixed outcome code; exception contents and
   worker stderr are discarded.
3. Process cleanup and persistence complete before the structured event is
   emitted. Event fields are validated and bounded by code-owned types.
4. Health validates each row and collection-wide invariant before grouping
   rows; no identity is returned.
5. Backup uses a read-only snapshot, bounded SQLite busy handling and a
   monotonic two-second deadline, then validates the temporary copy and refuses
   a pre-existing destination.
6. Restore accepts schema v4 and validates each canonical input, result digest,
   owner/global quota, idempotency key, running count, state/fence and optional
   budget history before opening a new store.

If a backup or restore fails, source remains unchanged and the destination is
not installed. Operators must treat an interrupted temporary file as
untrusted and remove it only after confirming its exact generated path. The
runbook never recommends deleting or replacing the source database.

## 4. Security, privacy and limitations

- Logs omit identity, job identifiers, keys, user data, tokens, exception
  strings and worker output. There is intentionally no cross-job correlation
  identifier; operational aggregation is coarse.
- Health counts can reveal workload volume. It remains an internal local
  method until an authenticated route and tenant-filtered response are
  separately reviewed.
- A backup copies issuer/subject/tenant columns and synthetic request/result
  values. Store it under the same operator-controlled access policy as the
  source. SQLite is not encrypted here; filesystem permissions and retention
  need environment acceptance.
- A hash is not an authenticated backup, independent witness, freshness proof,
  encryption, or tamper protection. The restore test is local database
  integrity evidence, not a certified disaster-recovery exercise.
- No metric backend, trace exporter, alerting, retention policy, key service or
  deployment is added. B-06 remains open.

## 5. Acceptance criteria

- [x] Tests prove logs contain fixed structured fields and exclude identity,
  idempotency key, secret sentinel, payload and exception details.
- [x] Health returns all known states including zeros, exact total, supported
  database schema version and no owner/job identifiers; invalid or unavailable
  stores fail closed.
- [x] Backup and restore use actual SQLite files, preserve valid receipts and
  results, and do not overwrite an existing path.
- [x] Corrupt, unsupported-schema, oversized or semantically invalid source
  stores are refused before a destination is installed.
- [x] Recovery walkthrough states commands, expected output, rollback and
  evidence boundaries; synthetic tests remain the only automated data.
- [x] No public capability or production claim is added.

## 6. Impact map

| Layer | File/symbol | Planned change | Verification |
| --- | --- | --- | --- |
| Supervisor | `api/job_supervisor.py::LocalJobSupervisor._execute` | Emit fixed structured outcomes after cleanup | `test_supervisor_emits_redacted_structured_event`; `test_supervisor_redacts_execution_exception_text_from_event` |
| State health | `api/durable_jobs.py::JobStore.health_snapshot` | Counts by constrained state plus database schema version | `test_job_health_snapshot_is_aggregate_and_complete` |
| Backup | `api/durable_jobs.py::JobStore.backup_to` | Snapshot and validate new path | `test_job_store_backup_and_restore_round_trip` |
| Restore | `api/durable_jobs.py::JobStore.restore_from` | Validate backup and restore to a new path | Same real-file regression plus tamper cases |
| Tests | `tests/unit/test_durable_jobs.py` | Privacy, corruption, no-overwrite and reopen cases | Focused job suite |
| Docs | System map, debugging, learning, evidence map and runbook | Explain contracts and limits | Local documentation guards |

## 7. Reproduction and learning

Focused tests:

```powershell
uv run --no-sync --extra dev python -m pytest -q tests/unit/test_durable_jobs.py
```

Within a trusted local composition that has already created `store` and
`authority`, the operator calls are:

```python
health = store.health_snapshot()
receipt = store.backup_to(backup_path)  # destination must be new
restored = JobStore.restore_from(backup_path, restore_path, authority)
assert restored.health_snapshot() == health
```

The regression tests are `test_job_health_snapshot_is_aggregate_and_complete`,
`test_job_health_snapshot_fails_closed_when_store_disappears`,
`test_job_health_snapshot_fails_closed_on_unsupported_schema`,
`test_job_store_backup_and_restore_round_trip`,
`test_job_store_backup_refuses_overwrite_and_corrupt_restore`,
`test_job_store_restore_rejects_oversized_and_unknown_schemas`,
`test_job_store_restore_rejects_semantically_corrupt_rows`,
`test_health_backup_and_restore_reject_owner_quota_overflow`,
`test_health_backup_and_restore_reject_multiple_running_jobs`,
`test_job_health_and_backup_reject_invalid_identity_or_idempotency`,
`test_health_backup_and_restore_reject_invalid_terminal_state`,
`test_backup_contention_is_bounded_and_preserves_source_and_destination`,
`test_supervisor_emits_redacted_structured_event`,
`test_supervisor_redacts_execution_exception_text_from_event` and
`test_supervisor_logging_failure_does_not_change_job_outcome`. Each uses local
synthetic fixtures or temporary SQLite files. Additional collection regressions cover
global quota overflow, persisted idempotency uniqueness, invalid identity/state, and
corrupt budget totals through health, backup, and restore.
Evidence map entries: `MM-OPS-001` (aggregate health), `MM-OPS-002`
(backup/restore), `MM-OPS-003` (allowlisted event fields) and `MM-OPS-004`
(exception-text redaction). `MM-OPS-005` covers fail-closed health reads when
the database schema version is unsupported.

Expected recovery result: `health.schema_status` is `supported`, both health
and backup receipts identify database schema version `4`, and restored state
counts/results and policy match the source. A schema-v3 source must first use
the explicit copy migration in the M3-02 guide; no in-place migration occurs.
If validation or backup raises, the source bytes remain unchanged and the
chosen destination remains absent; no rollback replaces the live database. An interrupted temporary copy is not evidence of a valid
backup and must be handled only by its exact generated path.

Run `test_job_store_backup_and_restore_round_trip` with `-vv` and inspect the
temporary source, backup and restored databases through the public
`JobStore` methods. Modify a copied row without updating its digest and verify
restore refuses it. Use `caplog` in the redaction test to inspect structured
record attributes, not only the rendered message.

## 8. Operations and future work

The local restore procedure is: stop the trusted local supervisor; create a
new backup path with `backup_to`; record the receipt hash separately; restore
to a different new path; open the restored store and compare aggregate health
and owner-authorized receipts. Never overwrite the live store during a test.
Keep the backup only as long as the local experiment requires and delete it
under the operator's approved retention policy.

Before production use, separately approve encryption/key handling, filesystem
ACLs, backup retention, independent/off-host storage, RPO/RTO, health access,
alert thresholds, log destination/redaction verification and a real
restore-drill environment. These are not satisfied by the local implementation.


## 9. Full semantic health and bounded backup details

### Invariant execution path

`JobStore._connection()` opens an explicit SQLite transaction, verifies the exact schema-v4 table definitions, and calls `_validate_job_rows()` before exposing the connection to health, admission, claim, result, cancellation or other operations. `_validate_job_rows()` reads at most `MAX_JOBS + 1` records. `_receipt()` revalidates canonical JSON and digest, job ID/kind, identity via `ResourceGrant`, idempotency-key format, timestamps, attempt/generation, lease, failure code and result envelope. `_validate_job_collection()` enforces no more than 32 global rows, no more than 8 per `(issuer, subject, tenant)`, unique `(issuer, subject, tenant, kind, idem)` keys and at most one running row. `validate_budget_storage()` checks policy, generation history, reservation status, usage vectors and owner/tenant aggregates when a local policy exists.

This division matters because a row may be valid alone while the database is not: the independent review's nine-job example passed the former row-only backup validator. The collection pass turns global facts into explicit checks. Health uses the same pass before returning counts; backup validates source and destination; restore repeats checks before installing or opening the new path. Tests that edit real temporary SQLite files reproduce invalid identity, duplicate idempotency, invalid terminal state, excess owner/global rows and multiple running jobs. Each test checks health, backup and restore fail closed and that no target is installed.

### Lock contention and preservation

`BACKUP_TIMEOUT_SECONDS` remains 2.0 seconds; no approved workload or database-size limit changes. The source connection is read-only with `timeout=0.1`. `Connection.backup()` copies in 256-page steps; the callback checks `time.monotonic()` and the method normalizes SQLite busy/locked errors to `local job database backup timed out`. Copy work uses a same-directory temporary file removed in `finally`; the final hard link is atomic and refuses an existing destination. The lock regression holds a real `BEGIN EXCLUSIVE` transaction, measures the refused operation, verifies source SHA-256 is unchanged and asserts destination absence. This bounds SQLite contention in the supported local path; it is not a general disk-I/O or host scheduling SLO.

Run the adversarial subset with:

```powershell
uv run --no-sync --extra dev python -m pytest -q `
  tests/unit/test_durable_jobs.py -k 'owner_quota_overflow or multiple_running_jobs or invalid_identity_or_idempotency or invalid_terminal_state or backup_contention or global_quota'
```

All fixtures are synthetic local rows and temporary database files. The tests establish the described local refusal behavior, not encryption, independent integrity attestation, off-host recovery, crash durability or operational RPO/RTO.

### Evidence map selectors

- `MM-OPS-006` — `tests/unit/test_durable_jobs.py::test_global_quota_is_revalidated_on_health_backup_and_restore`.
- `MM-OPS-007` — `tests/unit/test_durable_jobs.py::test_health_backup_and_restore_reject_multiple_running_jobs`.
- `MM-OPS-008` — `tests/unit/test_durable_jobs.py::test_job_health_and_backup_reject_invalid_identity_or_idempotency`.
- `MM-OPS-009` — `tests/unit/test_durable_jobs.py::test_sqlite_unique_constraint_rejects_duplicate_persisted_idempotency_key`.
- `MM-OPS-010` — `tests/unit/test_durable_jobs.py::test_backup_contention_is_bounded_and_preserves_source_and_destination`.
- `MM-OPS-011` — `tests/unit/test_durable_jobs.py::test_health_backup_and_restore_reject_invalid_terminal_state`.
