# M3-04 redacted operations and local job recovery

Status: scoped local implementation validated on exact code candidate
`3ee7bbda2055afb29ff9f12367329d9a61d1a1fb`; final documentation descendant
requires its own gate. Operational acceptance remains separate. This change
adds no public health endpoint, deployed service, secret store or production
acceptance. Local SQLite backups contain owner identifiers already present
in the job database and must remain in operator-controlled storage.

## 1. Goal and current behavior

M3-04 requires redacted operational events, health visibility, secret-safe
handling and a tested recovery procedure. The local M3-02 job supervisor
currently sanitizes job failures into fixed receipt codes and strips inherited
environment variables from its child, but it emits no operational events and
has no aggregate health or backup/restore interface. The SQLite store has
strict schema checks, owner isolation and bounded rows, but copying its file
while active is not a validated backup procedure.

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

`JobStore.health_snapshot()` reads counts in one schema-checked transaction
and reports the supported database schema version. An unsupported schema
fails closed before a snapshot is returned. It is an internal diagnostic,
not an authenticated API response or a complete service health signal; the
app does not compose the job store into `/health`.

`JobStore.backup_to(path)` uses SQLite's online backup API to a temporary file
in the target directory, validates integrity, exact schema and every stored
job/result, enforces the database-size bound derived from existing row/value
limits, then installs the new file without replacing an existing target.
`JobStore.restore_from(backup, new_path, authority)` repeats those checks and
opens only a new destination path. Backup/restore receipt includes the
database schema version, row count and a content hash; it omits owner data.
The hash detects
accidental copy changes but is not a signature or tamper-proof audit.
Both paths reject symlinks, unresolved parent paths and Windows UNC/network
paths; the destination must not exist. `os.link` installs the validated
temporary snapshot atomically without an overwrite race.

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
4. Health reads group rows by the database's constrained state enum; no row
   identity is returned.
5. Backup opens the source read-only, uses SQLite's consistent snapshot API,
   validates the temporary copy and refuses a pre-existing destination.
6. Restore accepts only the known schema and validates each canonical input,
   result digest and state invariant before opening the new store.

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
`test_supervisor_emits_redacted_structured_event`,
`test_supervisor_redacts_execution_exception_text_from_event` and
`test_supervisor_logging_failure_does_not_change_job_outcome`. Each uses local
synthetic fixtures or temporary SQLite files.
Evidence map entries: `MM-OPS-001` (aggregate health), `MM-OPS-002`
(backup/restore), `MM-OPS-003` (allowlisted event fields) and `MM-OPS-004`
(exception-text redaction). `MM-OPS-005` covers fail-closed health reads when
the database schema version is unsupported.

Expected recovery result: `health.schema_status` is `supported`, both health
and backup receipts identify database schema version `3`, and restored state
counts/results match the source. If backup or restore raises, the source file
remains intact and the chosen destination remains absent; no rollback replaces
the live database. An interrupted temporary copy is not evidence of a valid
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
