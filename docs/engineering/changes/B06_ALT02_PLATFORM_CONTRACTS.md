# B-06 ALT-02: platform-neutral preparation contracts

Status: experimental offline preparation, included in the published-for-review PR #136 branch `agent/b06-alt02-platform-contracts` at initial head `f4211ab6170c1a7206fce3eca6d5e9e1e65666ff`. This record documents the ALT-02 contract/journal slice; it does not grant B-06 operational-cycle acceptance, platform installation, spending or release.

## Goal and non-goals
Preserve the Windows implementation and its exact-head evidence. Define a separate offline contract for infrastructure observations before selecting a Linux backend. Do not translate HCS-specific identities into invented Linux identities. Do not alter existing runtime, API, capability ledger, policy limits, Windows journal formats, or operational gates. ALT-02's schema-2 journal is a separate offline evidence format.

## Follow-on change request — ALT-R03/R04/R05 and ALT-03 through ALT-05

### Current behavior
ALT-02 contracts and the version-2 offline journal are implemented in this candidate. The journal can compare a caller-retained anchor containing directory identity, header digest, record count and tail digest; without that external reference, a rewritten or truncated valid prefix can remain structurally valid. Failed writes poison the writer and keep acknowledged state separate from readback state. The review reproduced one diagnostic defect: before this correction, failed structural inspection was mislabeled `unavailable_no_external_anchor` even when `DurableSession.status` had supplied its acknowledged anchor. The corrected status now distinguishes scan failure, and regressions bind accepted evidence and caller time parameters to the terminal decision trace.

### Desired behavior and motivation
Distinguish “no anchor supplied” from “inspection failed before the supplied anchor could be compared”; neither state may imply rollback protection. Keep the writer fail-closed after short writes, flush failures or fsync failures, including when a complete record is visible but unacknowledged. Prove that normalized evidence, identity/generation, source/policy, cursors and temporal parameters are bound into the accepted decision trace. This follows the external adversarial review findings ALT-R03, ALT-R04 and ALT-R05.

### Out of scope
No changes to the preserved Windows candidate, its 2,619-test/10-check evidence, production runtime/API, capability ledger, policy limits or operational gates. No Linux host I/O, cgroup mutation, process dispatch, socket transport, ACL mutation, Docker/WSL setup, data acquisition, spending, Linux qualification, or operational acceptance. PR publication and the read-only hosted smoke were separately authorized and are documented in the ALT-06 record. An external anchor is only useful while independently retained; this work does not provide separate custody or physical power-loss guarantees.

### Implementation acceptance criteria
- [x] Valid tail substitution and truncation mismatch a previously retained external anchor; absence of an anchor is reported distinctly.
- [x] Structural-inspection failure is not reported as absence of an anchor; status remains uncertain, incomplete, and non-resumable.
- [x] Short write, flush, and fsync failures poison the writer and cannot advance the acknowledged cursor or produce `safe_complete` / resume authority.
- [x] An accepted row is reproducibly bound to normalized evidence digest, identity/generation, source/policy, cycle, cursor delta and caller time window; sensitive free text is not serialized.
- [x] ALT-03 remains fixture-only and fail-closed for live controls. ALT-04 records semantic differences and evidence state per control. ALT-05 exercises bounded positive, adverse, concurrency and interruption cases without representing fixtures as host evidence.

The unchanged ten-check local gate is the final exact-SHA closeout action after the local commit. Its receipt and checkpoint are stored under ignored `results/`; this tracked walkthrough does not duplicate counts or imply hosted CI. Do not edit tracked files after that gate.

### Impact map
| Layer | Relevant file/symbol | Change? | Evidence / tests |
| --- | --- | --- | --- |
| Offline contracts | `scripts/prepare_b06_alt02_contracts.py::OfflineSession` | No | Existing contract regressions |
| Journal/state | `scripts/prepare_b06_alt02_journal.py::inspect`, `Journal`, `DurableSession.status`, `DurableSession.reconcile` | Diagnostic distinction and explicit trace invariants | ALT-R03/R04/R05 regressions |
| Linux fixtures | `scripts/prepare_b06_alt03_linux.py`, `scripts/b06_linux_cgroup.py` | No live adapter; retain strict fixture boundary | ALT-03 invalid-input and blocked-control tests |
| Tests | `tests/unit/test_b06_alt02_journal.py`, `tests/unit/test_b06_alt03_linux.py` | Add audit regressions | Exact test functions recorded in `EVIDENCE_MAP.json` |
| Documentation | `B06_PLATFORM_EQUIVALENCE.md`, system map, debugging, learning, handoff, backlog, blockers, atlas | Complete the source walkthrough and matrix | Documentation guards |
| API/capabilities/external contracts | Existing API, capability ledger, HCS/WorldKernel contract | No | No public route or capability changes |

### Capability and evidence boundary
No user-visible capability changes: the work remains offline, experimental preparation. `GET /v1/capabilities` and `CAPABILITY_LEDGER.json` must remain unchanged. Test receipts establish fixture behavior only; they do not prove Linux kernel observation, enforcement, external anchor custody, physical durability, Windows/Linux operational equivalence or B-06 acceptance.

### Implementation and validation plan
1. Reproduce the status-label defect and inspect existing anchor, fault-injection and evidence-binding regressions.
2. Apply the smallest correction and add tests that fail on the prior diagnostic and trace behavior.
3. Update the full ALT-02 source walkthrough plus ALT-03/04/05 evidence and learning material; preserve negative evidence and frozen Windows receipts.
4. Run relevant tests/lint and documentation guards; review all staged and untracked changes.
5. Create a local commit and run the unchanged ten-check local gate once against that exact commit. Preserve the JSON receipt and SHA-256 without changing tracked files afterward.

## Acceptance criteria
- Separate immutable identity, event, resource, enforcement, process and custody evidence contracts with explicit platform and generation binding.
- Reject malformed, stale, incomplete, mismatched or ambiguous evidence; no automatic rebind or retry. Preserve the existing 3-second acquisition bound and 1000-event limit where applicable. The one-second target is not an achieved SLO.
- Keep observed resources separate from enforced limits. Synthetic records cannot authenticate OS observations or confer execution authority.
- Positive and adverse offline fixtures; no actual Docker, WSL, Linux or process dispatch from this slice.
- Existing Windows source and tests unchanged; new source and tests linked from repository atlas; regenerate catalog and run documentation guards and exact-head local gate before review.

## Impact map
| Layer | Existing reference | Proposed change |
| --- | --- | --- |
| Identity and events | scripts/prepare_b06_direct_generation.py, prepare_b06_direct_hcs.py | New experimental contract only |
| Acquisition | scripts/prepare_b06_direct_supervisor.py | No existing caller changes |
| Observation and enforcement | scripts/prepare_b06_direct_monitor.py | Separate evidence types, no OS enforcement |
| Process and custody | scripts/prepare_b06_direct_job.py, prepare_b06_direct_custody.py | No existing dispatch changes |
| Persistence | scripts/prepare_b06_direct_cursor.py, prepare_b06_direct_profile_journal.py | No schema changes |
| API and capabilities | existing application | No externally visible change |

## Risks and recovery
Platform event completeness cannot be inferred from synthetic sequence numbers. Linux process, namespace, filesystem and daemon identity semantics require separate review. A claimed enforcement flag is not proof of enforcement. On uncertainty stop; preserve original candidate and evidence. No independent review or operational acceptance implied.

## Evidence
The original implementation increments below are historical. The reviewed PR #136 candidate also contains the bounded schema-2 journal, Linux fixture adapters, read-only observers and cross-platform evidence matrix documented in [B-06 platform equivalence](../B06_PLATFORM_EQUIVALENCE.md). The initial hosted smoke reached identity/procfs then failed inside the cgroup observer. A later diagnostic run reported `cgroup_cpu_stats_invalid`; the parser correction was followed by `PASS_READ_ONLY_PREFLIGHT` on code head `554d5cf` (run #47581298318). The runner raw `cpu.stat` row remains undisclosed. Exact local gate evidence remains SHA-bound under ignored `results/`. This ALT-02 record does not establish external anchor custody, physical durability, operational equivalence, independent review or B-06 acceptance. These names remain preparation interfaces, not a public API.

## Increment 1
Six protocol declarations and immutable evidence records added. Only identity and event-window structural validation implemented; other evidence records are not validated or authenticated yet. Directed pytest: 16 passed in 0.11 s; directed Ruff passed. No live execution or review.

## Increment 2
Added structural resource, claimed enforcement, cleanup and custody validators with shared identity and deadline checks. Directed pytest: 53 passed in 0.13 s; directed Ruff passed. These validators check records only, not their provenance or actual OS enforcement. Cross-record acquisition orchestration remains unimplemented.

## Increment 3
OfflineAcquisition and OfflineSession reconcile supplied records against a pinned identity, policy, cursor and time budget. The two event windows must agree; measurements must lie between them. A refusal is sticky in memory, not durable across restarts. No collectors are dispatched. Directed pytest: 70 passed in 0.15 s; directed Ruff passed. No actual enforcement or operational authorization.

## Increment 4
Serialized in-memory session reconciliation and status snapshots using a process-local lock; added strict window identity type check. Five added regressions cover 30 sequential cycles, concurrent duplicate submission, event bound, accepted-prefix retention and forged equality. Directed pytest 75 passed; initial import ordering lint failure corrected. No cross-process locking or durable recovery is provided.

## ALT-R03/R04/R05 journal walkthrough

The journal is deliberately separate from the frozen Windows candidate's
existing journal formats. It records only bounded, normalized offline
reconciliation; it does not dispatch a collector or make an operating-system
claim.

```mermaid
sequenceDiagram
  participant C as Caller-supplied records
  participant D as DurableSession
  participant S as OfflineSession
  participant J as Journal
  participant F as Local files
  C->>D: acquisition + started/deadline/now
  D->>D: normalize fixed fields and hash evidence
  D->>J: append intent(trace, prior cursor)
  J->>F: exclusive canonical write + flush + file fsync
  J->>F: bounded readback and state reconciliation
  D->>S: validate identity, event windows, resources, policy and time
  alt accepted
    S-->>D: next cursor
    D->>J: append accept(evidence digest, event count, cursor delta)
  else rejected
    S-->>D: fixed refusal
    D->>J: append refuse(no cursor advance)
  end
  J-->>D: acknowledged state only after checked write
```

### Components and contracts

| Component | Responsibility | Input/output and dependency |
| --- | --- | --- |
| `Identity`, `Window`, `Resources`, `Enforcement`, `ProcessReceipt`, `Custody` | Frozen, typed normalized records; each has a pinned identity and bounded fields | Caller-supplied dataclasses; validators use digest and integer checks from the existing direct-image helpers |
| `OfflineSession` | Reconcile matching event windows, generation, resource thresholds and the time budget | `OfflineAcquisition` plus monotonic start/deadline/current timestamps; returns no execution authority |
| `normalized_evidence()` | Serialize a fixed allowlist, reject oversized evidence, and omit free text/raw identifiers | `OfflineAcquisition` to at most 128 KiB canonical JSON in memory; journal stores only SHA-256 and bounded event count |
| `Journal` | Exclusive single-use intent/decision log, canonical record validation, hash chaining and readback reconciliation | New directory below caller-selected parent; existing `_directory`, `_write`, `_read_regular` helpers |
| `JournalAnchor` / `inspect()` | Compare a scan against a previously retained directory identity, header digest, record count and tail digest | The caller must retain and pass the anchor independently; a missing anchor cannot detect a rewritten valid prefix |
| `DurableSession` | Order intent, structural evaluation and terminal decision; expose acknowledged and observed state separately | Composition of `OfflineSession` and `Journal`; no reopen or automatic-resume method |

`Journal.__init__()` creates an exclusive directory, captures its device/inode,
and writes a canonical header pinned to platform identity, generation, source,
policy, initial cursor, monotonic start and resource thresholds. For each
cycle, `DurableSession.reconcile()` normalizes the input first, then records an
`intent` before invoking the in-memory evaluator. A successful evaluation must
advance the cursor by exactly the event count included in that evidence digest;
an invalid record produces a fixed refusal and cannot advance the cursor.

Each row contains a `decision_digest` over its fixed decision fields and a
`previous` hash of the entire preceding row. `_scan()` enforces canonical
serialization, header pinning, sequential filenames, exact row schemas,
intent/terminal phase order, trace equality, monotonic time, cursor continuity
and bounded inventory. `Journal.append()` rescans against its last acknowledged
state before writing, uses exclusive file creation, then rescans after the
write. It changes acknowledged state only when the new record count and tail
match the expected row hash. A lock serializes threads in one writer; exclusive
directory creation prevents a second process from becoming another writer.

### ALT-R03: tail integrity and truncation

`JournalAnchor` includes the directory device/inode, canonical header digest,
number of non-header records and final chain digest. The anchor must be copied
outside the journal by a separate custodian before it can detect rollback
across process restart. With an expected anchor, replacing a valid tail or
truncating to an earlier valid prefix yields `supplied_anchor_match: false`.
Without one, `inspect()` reports `unavailable_no_external_anchor`; the
remaining prefix may still be structurally valid. `DurableSession.status`
holds only an in-process last-acknowledged anchor. If a damaged file prevents
the scan from completing, it reports
`unavailable_structural_inspection_failed`, not a successful comparison.

### ALT-R04: uncertain local persistence

`scripts/prepare_b06_direct_cursor.py::_write` opens each destination with
exclusive creation, checks the byte count, flushes and calls file `fsync`.
Any exception poisons the writer and records the failing phase. A full row may
be visible even when flush or fsync raises; therefore `DurableSession.status`
reports acknowledged state separately from structural readback, marks the
outcome `uncertain`, and keeps `safe_complete` and `resume_authorized` false.
Short writes may make the journal unparseable; that is also uncertainty, not a
reason to delete or repair it automatically. The parent directory is not
fsynced and this implementation cannot confirm physical persistence across
power loss or storage-controller behavior. It provides no reopen or resume
path.

### ALT-R05: decision and evidence linkage

`CycleTrace` binds cycle number, start/deadline/observation time, identity and
generation digests, source and policy digests, normalized evidence digest and
event count. Both the intent and terminal row must carry identical trace
fields. The terminal row additionally binds cursor-before/cursor-after and a
fixed acceptance/refusal outcome. The accepted cursor delta must equal the
trace event count; every row's decision digest and the preceding-row hash make
substitution visible to an independently held anchor. Evidence fields are
serialized deterministically from dataclasses only. Digests preserve
integrity linkage, not source authenticity, privacy by themselves, or an
independent trust boundary.

### Bounds, failures and recovery

| Bound/state | Behavior | Why |
| --- | --- | --- |
| 300 cycles / 601 files including header | Refuse excess inventory | Keeps directory enumeration and scan work bounded |
| 4 KiB per journal member | Refuse oversize header or row | Bounds each read and canonical record |
| 1,000 events per window; 128 KiB normalized evidence | Refuse excess before persistence | Preserves existing window ceiling and caps in-memory canonicalization |
| 3 seconds per acquisition window; 5 minutes per session horizon | Reject late or oversized temporal windows | Prevents caller-controlled evidence from claiming an unbounded interval; not an I/O deadline or SLO |
| Intent persisted, terminal write not acknowledged | Keep last acknowledged cursor unchanged; report pending/uncertain as applicable | The state transition is not complete just because the in-memory evaluator returned |
| Structural scan fails | Preserve bytes and anchor; report integrity failure and no resume authority | Automatic repair could erase evidence about a partial write or tampering |

The test suite uses canonical fixtures, controlled fault injection and real
short-lived subprocesses. It does not emulate power loss, test a physical
storage controller, or validate external anchor custody. See the per-function
evidence map and the ALT-05 matrix in [B-06 platform equivalence](../B06_PLATFORM_EQUIVALENCE.md).

### Reproduction and learning

From the repository root in the reviewed Python environment:

```powershell
$env:PYTHONPATH = 'src'
python -m pytest -q -p no:cacheprovider tests/unit/test_b06_alt02_contracts.py tests/unit/test_b06_alt02_journal.py
```

Useful regressions are `test_tail_substitution_is_detected_by_supplied_anchor`,
`test_truncated_history_is_detected_by_count_and_tail`,
`test_integrated_acceptance_trace_binds_evidence_and_time_context`,
`test_integrated_flush_failure_is_uncertain_and_poisoned`,
`test_integrated_fsync_failure_keeps_unacknowledged_outcome_uncertain`, and
`test_abrupt_subprocess_exit_leaves_read_only_pending_state`. Read each test's
fixture and assertions: they prove the named local behavior only.

Exercises:

1. Recompute a valid replacement tail and compare inspection with and without
   an externally saved `JournalAnchor`; explain why a hash chain alone cannot
   recognize a restored valid prefix.
2. Inject a flush failure after intent and compare acknowledged state to
   structural state. Explain why a complete-looking `accept` row is not an
   acknowledged cursor or a physical durability guarantee.
3. Change one resource value while retaining the same timestamps. Verify the
   normalized evidence digest changes while raw free text remains absent.
4. Change `deadline_ns` or `generation_digest` in only the terminal row.
   Identify the trace comparison and decision digest that reject it.
5. Extend the journal only after specifying how a new status distinguishes
   no external anchor, inspection failure, mismatch and unconfirmed physical
   persistence.

Diagnostic statuses are intentionally distinct: `unavailable_no_external_anchor`
means no caller-retained reference was provided; `unavailable_structural_inspection_failed`
means the current bytes could not be scanned and compared; `mismatch_supplied_anchor`
means a completed scan disagreed with the supplied reference; `uncertain` means
the writer cannot claim the latest state as safely acknowledged. None grants
resume authority.

## PR #136 temporal consistency and snapshot isolation review

The later adversarial audit found that the first durable cycle had a weaker time-window predicate than the in-memory session: when no prior `now_ns` existed, the journal could admit an intent whose `now_ns - last_ns` exceeded the cycle window. `validate_session_time` now supplies one predicate to in-memory acceptance and journal append/scan; `DurableSession.reconcile` checks it before writing. Reproduce with `tests/unit/test_b06_alt02_journal.py::test_first_cycle_journal_clock_matches_integrated_session`. Caller timestamps remain untrusted.

`Journal.acknowledged_state` now returns a deep-copied snapshot while holding the lock. `test_acknowledged_state_nested_values_are_detached_from_writer` mutates a nested `pending_trace` value and proves the writer can still accept and inspect the original transition. This protects against accidental same-process aliasing; it is not authorization or process isolation. The full finding-by-finding audit is in [PR136 audit corrections](PR136_AUDIT_CORRECTIONS.md).
