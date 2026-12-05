# B-06 cross-platform preparation and equivalence map

## Scope and status

This guide documents the offline ALT-02 through ALT-05 candidate on branch
`agent/b06-alt02-platform-contracts`. The Windows recovery candidate at
`f017d48ad37ee8b8b6473998d8dc4078dd44f648` is frozen and separately validated;
its receipt is not evidence for this branch. This work does not implement a
Linux host collector, privileged control, campaign, service, deployment or
release. The candidate is not a Windows/Linux operational-equivalence claim.

The current Linux machine interfaces were investigated against upstream
kernel and Linux man-pages documentation. Tests run on a Windows host with
synthetic fixtures; no Linux kernel, Docker daemon, WSL, cgroup tree, ACL or
process tree was exercised.

## Component boundaries

```mermaid
flowchart LR
  subgraph Frozen[Preserved Windows candidate]
    WH[Windows identity and event adapters]
    WJ[Existing direct journal and recovery checks]
    WH --> WJ
  end
  subgraph Offline[ALT-02 shared preparation contracts]
    C[Typed identity, event, resource, enforcement, process and custody records]
    S[OfflineSession structural reconciliation]
    J[Single-use Journal and read-only inspect]
    C --> S --> J
  end
  subgraph Linux[ALT-03 Linux fixtures only]
    I[FixtureLinuxIdentityProvider]
    E[FixtureLinuxEventCollector]
    R[Existing cgroup v2 fixture decoder]
    A[POSIX ACL fixture assessor]
    X[Disabled enforcer, supervisor and custody adapter]
    I --> C
    E --> C
    R --> C
    A --> X
  end
  J --> P[ALT-05 adversarial offline tests]
  X -. always blocked .-> P
```

The diagram separates existing Windows operations from offline contract
reconciliation. The Linux fixtures construct typed values from supplied
fixtures; they do not probe a host or claim they came from a kernel. The three
blocked Linux control classes raise a fixed exception before any write or
process action.

## ALT-02 contracts and execution

`scripts/prepare_b06_alt02_contracts.py` defines frozen `Identity`, `Window`,
`Resources`, `Enforcement`, `ProcessReceipt`, `Custody` and
`OfflineAcquisition` records plus six protocols. The validators check exact
types, digest syntax, sequence continuity, source and generation equality,
observation time bounds, configured storage thresholds, cleanup claims and
custody ambiguity. `OfflineSession` reconciles two matching event windows,
measurements captured between those windows, and the initial/final identity.
It is an in-memory structural evaluator: records are caller supplied and it
does not authenticate kernel observations or grant execution authority.

The `DurableSession` composes that evaluator with `Journal`. A journal header
hash binds the platform identity digest, generation digest, source digest,
policy digest, starting cursor, starting monotonic timestamp and local
resource thresholds. Each cycle has an `intent` row and a terminal `accept`
or `refuse` row. Rows bind cycle number, cursor before/after, start/deadline/
observation timestamps, identity/generation/source/policy digests, normalized
evidence digest, bounded event count, fixed refusal code and prior-row hash.
The decision digest is computed over the fixed row fields; the chain digest
links to the previous row. Acceptance requires the cursor delta to equal the
event count committed in the trace and remain within the existing 1,000-event
bound.

`normalized_evidence()` serializes only the fixed dataclass schema. It keeps
no event prose, paths, credentials or free-form identifiers. It rejects an
oversized normalized payload before hashing. `normalized_evidence_digest()`
is deterministic for the same typed record. The digest preserves linkage; it
does not make untrusted source data authentic.

`JournalAnchor` carries the journal directory device/inode, header digest,
record count and tail digest. `Journal.last_acknowledged_anchor` exposes the
last writer-acknowledged value so a caller can store it elsewhere. `inspect()`
always performs a bounded, double structural scan. Without an expected anchor
it explicitly reports `unavailable_no_external_anchor`; a rewritten chain or
truncated valid prefix can therefore remain structurally valid. With a
caller-supplied anchor, a tail substitution, truncation or directory
replacement changes the comparison result. This detects rollback only while
the caller retains the expected anchor outside the journal under a separate
custody boundary. This branch does not create that boundary, authenticate the
anchor or persist it independently.

The shared `_write` primitive creates a new exclusive file, writes the
canonical record, flushes it and calls file `fsync`. Every append exception
poisons the writer. A write or `fsync` exception can occur after all bytes
became visible; `DurableSession.status` then separates acknowledged state from
the state found by structural inspection and reports `persistence_outcome` as
`uncertain`. It never treats the unacknowledged row as an accepted result.
Inspection always reports `physical_persistence_confirmed: false`: a local
readback and file `fsync` do not prove survival across power loss, controller
cache behavior or directory-metadata loss. The helper does not fsync the
parent directory. The journal has no reopen or automatic-resume path; a fresh
writer cannot take an existing directory.

The complete journal is capped at 300 cycles, 601 files including its header,
4 KiB per member, 1,000 events per cycle and 128 KiB for normalized evidence.
Inspection refuses gaps, noncanonical bytes, bad digests, invalid phase order,
clock regressions, context drift, oversized files and excess inventory.

## ALT-03 Linux fixtures and fail-closed controls

### Identity

`LinuxIdentityFixture` requires a canonical boot UUID, daemon and supervisor
PID plus `/proc/<pid>/stat` start-time ticks, device/inode pairs for PID,
mount, cgroup, network and user namespaces, and storage device/mount/root
identity values. `FixtureLinuxIdentityProvider.identify()` hashes the boot
value as generation, the process and namespace tuple as runtime identity, and
the device/mount/root tuple as storage identity. Raw PIDs and namespace values
are not returned in the ALT-02 `Identity` object.

Linux PID values are namespace-relative, and the same numeric PID can refer to
different processes in different PID namespaces. `/proc/<pid>/stat` field
22 is process start time in clock ticks after boot; using it alongside PID
helps distinguish reuse within one boot. Namespace device/inode references
identify a namespace object while observed; an inode alone does not prove
which process is being monitored or keep that namespace alive. A boot UUID is
a generation label, not an authentication credential. The fixture has no
independent kernel source and must not be used as a live host identity.

### Events

`FixtureLinuxEventCollector` delegates to the ALT-02 `validate_window()`
contract for cursor continuity, classification, identity, deadline and
completeness flags. Linux does not supply a universal event stream equivalent
to the Windows source. An eventual source must name its kernel interface,
prove coverage of the protected object set, define overflow/rotation behavior,
and expose a durable cursor or fail closed. The fixture validates only its
supplied sequence; it cannot detect an event source that silently omitted a
change.

### Resources and cgroups v2

The pre-existing `linux_cgroup_observation()` parser now lives in the pure
`scripts/b06_linux_cgroup.py` module so both the qualification proposal and
ALT-03 fixture wrapper can use the same implementation without importing job
service modules. It accepts exactly the supplied `memory.peak`, `memory.max`,
`memory.events`, `cpu.max` and `pids.max` members, limits each text member to
4 KiB, and rejects malformed values. `FixtureLinuxCgroupV2Observer` binds its
parsed summary to the typed identity digest, source digest and sample time.
The observed fields remain Linux-specific; they are not coerced into the
ALT-02 storage `Resources` record because cgroup memory is not host free/used
storage.

Important cgroup v2 differences are retained in the contract:

- Controllers may be unavailable until supported, enabled in the parent and
  exposed to the child. Resource controls are hierarchical and top-down.
- `memory.max` is a hard limit with OOM behavior, but the kernel documents
  circumstances in which usage may temporarily exceed it. `memory.peak` is
  cgroup-charged memory, including charges beyond process RSS.
- `cpu.max` is a quota/period pair; `max` means unlimited. `cpu.stat` contains
  cumulative usage counters, while `cpu.max` alone does not measure CPU used.
- `pids.max` controls task creation; the kernel documents its PID controller
  values as TIDs. `pids.current` includes descendants and can exceed the limit
  after organizational changes. This existing snapshot parser records only
  the configured maximum, not current process membership.
- `cgroup.kill` kills the cgroup subtree and handles concurrent forks and
  migrations, but requires a writable non-root cgroup and does not work for a
  threaded cgroup. ALT-03 does not write it.

The parser accepts operator-supplied text only; the source, membership,
controller enablement, ancestor limits and sample freshness are not
authenticated. Values of `max` are preserved as `None`, never turned into a
finite limit. `membership_verified`, `enforcement_verified`, `egress_verified`,
`acl_verified` and `eligible_for_acceptance` remain false.

### Enforcement, process supervision and custody

`BlockedLinuxResourceEnforcer`, `BlockedLinuxProcessSupervisor` and
`BlockedLinuxCustodyVerifier` implement only a fail-closed boundary. Their
methods raise `LinuxAdapterBlocked`; none opens cgroupfs, launches a process,
signals a PID or changes ACLs.

`evaluate_posix_acl_fixture()` is a pure parser/assessor, not the blocked
custody adapter. It requires the base `user_obj`, `group_obj` and `other`
entries, requires a `mask` when named user/group entries exist, checks
duplicate qualifiers and verifies ACL mode-bit correspondence. The effective
group-class permission is intersected with the ACL mask; looking only at
`group_obj` would therefore misread an extended ACL. The fixture refuses
default ACLs because inheritance needs an ancestor-policy review. It reports
only an assessment and evidence digest; it always leaves operational custody
and acceptance false. It cannot verify a live owner, parent-directory access,
mount options, user-namespace ID mapping, open file handles or filesystem
behavior.

For a future Unix-domain control channel, a pathname socket and its containing
directory permissions require review; Linux pathname socket permissions are
not portable POSIX authorization. Abstract sockets ignore file permissions.
Linux peer credentials can add an identity signal but do not replace tenant
authorization. A network namespace is not a complete egress policy by itself.
No Linux socket, firewall, namespace or ACL setup exists in this candidate.

### Time

ALT-02 accepts monotonic nanosecond values and bounds each window to three
seconds; Neither ALT-03 nor ALT-06 chooses or calls a Linux clock. Linux
`CLOCK_MONOTONIC` does not count suspended time, while `CLOCK_BOOTTIME` does.
The eventual protocol must state whether host suspend consumes a deadline,
bind all measurements to one clock domain, and reject boot/generation changes.
No wall-clock value is substituted for a monotonic deadline.

## ALT-06 native read-only Linux adapters

`prepare_b06_alt06_linux.py` adds bounded, read-only Linux observations.
`LinuxProcfsIdentityProvider` reads boot/process/namespace and storage identity
facts and maps them through the existing ALT-03 digest representation.
`LinuxCgroupV2Observer` samples selected cgroup v2 CPU, memory, PID and OOM
counters after checking PID start time, mount namespace, membership and mount
identity before and after the read. It also captures the stable leaf
`cgroup.controllers` set and relative hierarchy depth; it does not walk parent
ceilings or establish delegated write authority. `observe_filesystem()` reads filesystem-wide
capacity counters; `observe_regular_file()` checks regular-file metadata without
reading the file contents; `inspect_posix_custody()` hashes owner, mode and
access/default ACL metadata across no-follow path traversal. These are local
implementations, not Linux qualification evidence.

Only the cgroup and procfs parsers, bounds, malformed-input and non-Linux/path
guards were exercised in the focused Windows run. No live Linux syscall was
executed. Identity and resource readers remain `IMPLEMENTED_NOT_VERIFIED`;
filesystem and ACL observations remain `PARTIAL` until an admitted Linux target
confirms filesystem, namespace, ACL and mount semantics. The new readers neither
write cgroups nor launch/stop processes. They do not implement an authoritative
event source, enforcement, process supervision, control transport, egress
denial, independent anchor custody, or a custody trust decision. The event
collector remains fixture-only. Custody observation is not custody
verification.

The focused regressions include
`test_proc_stat_starttime_uses_final_parenthesis_and_field_22`,
`test_cgroup_controller_list_is_sorted_and_bounded`,
`test_cgroup_controller_list_rejects_invalid_values`,
`test_mountinfo_decodes_paths_and_selects_most_specific_mount`,
`test_cgroup_counters_parse_limits_without_claiming_enforcement`,
`test_live_adapter_platform_guard_fails_closed_off_linux`, and
`test_live_adapter_paths_reject_traversal_before_open`,
`test_linux_smoke_blocks_other_platforms_before_host_probes`, and
`test_linux_smoke_root_guard_records_identity_probe_only` in
[`test_b06_alt06_linux.py`](../../tests/unit/test_b06_alt06_linux.py). They prove
parsing and fail-closed input behavior only; they do not prove observations on a
Linux kernel or operational equivalence.

## Cross-platform security matrix

The status column describes the **narrow local artifact**. `VERIFIED_OFFLINE`
means tests passed for deterministic local code/fixtures; it never means
operational Linux equivalence. `IMPLEMENTED_NOT_VERIFIED` means code exists but
the required execution evidence is absent. `PARTIAL` means the available
contract covers only some of the control. `BLOCKED` means required live
authority or target evidence is absent. `UNSUPPORTED` means the mechanism
cannot represent the required contract without redesign.

| Security objective | Windows reference in frozen candidate | Linux mechanism and semantic difference | Current ALT-03/ALT-06 evidence | State / operational parity |
| --- | --- | --- | --- | --- |
| Host and generation identity | HCS identity and generation snapshots in direct B-06 source | Read-only boot UUID, process start ticks, namespace and storage facts mapped into existing digests; source authenticity remains unproven | Hosted smoke #47581298318 completed one live identity observation; parser regression remains synthetic | `PARTIAL`; one ephemeral-host read verified; operational identity parity `BLOCKED` |
| Daemon and workload identity | Existing direct worker/runtime identity contracts | Read-only provider rechecks PID start ticks and namespace identity; image/runtime role authorization remains absent | Hosted smoke #47581298318 completed its read-only identity observer; role authorization remains absent | `PARTIAL`; one ephemeral-host read verified; authorized workload identity `BLOCKED` |
| Storage identity | Windows volume and directory identity checks in direct source | Read-only path and mount metadata are sampled; filesystem identity semantics are target-specific | Hosted smoke #47581298318 completed the identity observer; target-specific storage semantics remain unproven | `PARTIAL`; one ephemeral-host read only; target parity `BLOCKED` |
| Complete change window | Existing Windows generation/cursor acquisition path | No authoritative Linux event stream is selected; overflow and event-source coverage differ | `FixtureLinuxEventCollector` reuses sequence validator | `BLOCKED`; event-source completeness and live adapter absent |
| Resource observation | Frozen Windows measurement and resource contracts | Read-only cgroup v2 observer samples CPU, memory, PID and OOM counters; filesystem observer is global, not per-session | Hosted smoke #47581298318 completed the cgroup observer and found required controllers; bounded parser regression is `test_cgroup_stats_accept_namespaced_kernel_keys_and_reject_bad_names` | `PARTIAL`; one ephemeral-host observation; parent limits and enforcement remain `BLOCKED` |
| Hard CPU/memory/process enforcement | Windows native process/job controls tested on the frozen host | cgroup v2 controls require supported/enabled controllers, delegated writable tree and ancestry checks | No cgroup write adapter; fixed blocked exception | `BLOCKED` |
| Descendant termination | Windows job assignment/kill paths in the frozen candidate | `cgroup.kill` is a cgroup-tree operation; threaded-cgroup and delegation semantics differ from a process handle | No Linux process dispatch or signal | `BLOCKED` |
| File and journal custody | Windows direct custody and checkpoint source | Read-only path walk observes owner/mode/ACL facts; trust policy, open handles and independent anchor remain absent | Hosted smoke #47581298318 read permission metadata; its trust decision was `not_made`; no independent anchor was consulted | `PARTIAL`; one ephemeral-host metadata read; custody verification `BLOCKED` |
| Local control transport | Existing Windows direct image/transport contracts | Pathname UNIX socket ACLs differ from abstract sockets; peer credentials are connection-time evidence | No Linux socket implementation | `BLOCKED` |
| Egress denial | Existing fixed offline build settings are not host-wide egress proof | Network namespace isolates a network stack but requires an independent deny policy and verified membership | No adapter or namespace mutation | `BLOCKED` |
| Deadline and suspend behavior | Existing fixed monotonic window contract | `CLOCK_MONOTONIC` excludes suspend; `CLOCK_BOOTTIME` includes it | Offline time-bound tests only | `PARTIAL`; host clock parity `BLOCKED` |
| Journal rollback and recovery | Existing Windows direct journals have their own cursor/custody evidence | ALT-02 local hash-chain compares a caller-retained external anchor; no resume path exists | Tail, truncation, replacement, crash, write, flush, fsync and concurrency regressions | `VERIFIED_OFFLINE` for local model; external anchor custody `BLOCKED` |

Windows column references the preserved candidate only. Its 2,619-test,
10-check result remains bound to `f017d48...`; the ALT-02/03 result has its own
exact-head receipt. One successful hosted read-only smoke is limited to the
ephemeral runner and does not establish platform equivalence or B-06 acceptance.

## Reproduction and expected observations

From an activated repository environment, set `PYTHONPATH=src` and run:

```powershell
$env:PYTHONPATH = 'src'
python -m pytest tests/unit/test_b06_alt02_contracts.py tests/unit/test_b06_alt02_journal.py tests/unit/test_b06_alt03_linux.py tests/unit/test_b06_qualification_preparation.py -q -p no:cacheprovider
ruff check scripts/b06_linux_cgroup.py scripts/prepare_b06_alt02_contracts.py scripts/prepare_b06_alt02_journal.py scripts/prepare_b06_alt03_linux.py tests/unit/test_b06_alt02_contracts.py tests/unit/test_b06_alt02_journal.py tests/unit/test_b06_alt03_linux.py
```

`test_tail_substitution_is_detected_by_supplied_anchor` and
`test_truncated_history_is_detected_by_count_and_tail` demonstrate comparison
against an earlier supplied anchor. `test_integrated_fsync_failure_keeps_unacknowledged_outcome_uncertain`
shows that a fully visible but unacknowledged acceptance is not promoted to
the acknowledged cursor. `test_abrupt_subprocess_exit_leaves_read_only_pending_state`
uses an actual child process that exits with code 73 after persisting intent;
the parent can inspect the pending record but cannot resume it.

The focused adversarial evidence is organized by the failure each test makes
observable:

| Acceptance claim | Regression selectors | What the test demonstrates | Limitation |
| --- | --- | --- | --- |
| ALT-R03 tail integrity (`MM-BALT-001`) | `test_tail_substitution_is_detected_by_supplied_anchor`; `test_truncated_history_is_detected_by_count_and_tail`; `test_directory_replacement_is_detected_by_embedded_identity` | A rewritten valid chain or shorter valid prefix disagrees with the retained directory/header/count/tail reference; directory replacement changes the pinned local identity | The test caller keeps the anchor in memory; it does not create a separately administered or restart-persistent anchor custodian |
| ALT-R04 write uncertainty (`MM-BALT-002`) | `test_short_write_leaves_structurally_invalid_journal`; `test_flush_failure_is_uncertain_and_poisoned`; `test_fsync_failure_after_complete_write_is_not_acknowledged`; `test_integrated_flush_failure_is_uncertain_and_poisoned`; `test_integrated_fsync_failure_keeps_unacknowledged_outcome_uncertain`; `test_integrated_write_failure_before_effect_leaves_pending` | Short writes, flush/fsync exceptions and failed terminal writes poison the writer, preserve the pending/uncertain state and do not grant completion or resume authority | Faults are injected in-process; no power-cut, filesystem crash-consistency or storage-device cache behavior is exercised |
| ALT-R05 decision trace (`MM-BALT-003`) | `test_integrated_acceptance_trace_binds_evidence_and_time_context`; `test_evidence_digest_is_deterministic_and_minimizes_storage`; `test_cursor_delta_must_match_bound_evidence_event_count` | Canonical evidence digest, identity/generation/source/policy, caller time parameters, cycle and cursor delta agree between intent and accept | A matching digest is not an attestation of the source's truth or origin |
| ALT-05 serialization / concurrency / interruption | `test_competing_threads_cannot_create_two_intents`; `test_competing_processes_have_one_exclusive_journal_creator`; `test_abrupt_subprocess_exit_leaves_read_only_pending_state`; `test_integrated_thirty_cycles_bind_evidence_and_acknowledged_cursor` | The local writer bounds repeated cycles, serializes same-process writers, excludes a second process and leaves an interrupted cycle pending for inspection | Subprocesses are short-lived local test processes; this does not validate hostile Linux process containment or independent recovery |
| ALT-03 Linux fixture boundary (`MM-BALT-004`, `MM-BALT-005`) | `test_linux_fixture_identity_binds_boot_process_namespaces_and_storage`; `test_cgroup_fixture_observer_reuses_existing_parser_without_claiming_enforcement`; `test_posix_acl_fixture_applies_mask_to_group_class_permissions`; `test_live_linux_controls_remain_blocked_and_fail_closed` | Supplied fixtures are normalized, the existing parser is reused, ACL masks are applied and unimplemented controls fail closed | No Linux host was read or changed; identity, event completeness, cgroup membership, ACL custody and enforcement remain unverified |

The focused claim IDs in `EVIDENCE_MAP.json` point to individual top-level
selectors above. Their explicit limitations are part of the claim, not
optional context.

`test_linux_fixture_identity_binds_boot_process_namespaces_and_storage`,
`test_cgroup_fixture_observer_reuses_existing_parser_without_claiming_enforcement`
and `test_posix_acl_fixture_applies_mask_to_group_class_permissions` check
the fixture-level Linux semantics. `test_live_linux_controls_remain_blocked_and_fail_closed`
checks that live resource, process and custody methods refuse to run. None of
these tests creates a Linux process, reads a real cgroup, sets ACLs or
validates a Linux kernel.

## Troubleshooting

- `rollback_detection=unavailable_no_external_anchor`: `inspect()` completed
  a structural scan without a caller-retained anchor. A valid rewritten or
  truncated prefix remains possible; do not interpret it as rollback
  protection.
- `rollback_detection=unavailable_structural_inspection_failed`: the current
  bytes could not be scanned, so the in-process acknowledged anchor could not
  be compared. Preserve the bytes and stop; this is not the same state as an
  inspection with no anchor.
- `supplied_anchor_match=false`: the directory identity, header, count or tail
  differs. Stop; preserve both the anchor and bytes for review.
- `persistence_outcome=uncertain`: the writer is stopped. Preserve files and
  do not retry, reopen or report the latest structural acceptance as complete.
- `memory_max_bytes`, `cpu_quota_us` or `pids_max` is `None`: the supplied
  snapshot says unlimited. Do not coerce it to a proposed budget.
- `LinuxAdapterBlocked`: the method would need live kernel control or trusted
  observation that this candidate intentionally does not provide.
- Missing or unsupported cgroup controller files: do not infer support from
  a similar pathname; capture an approved target's controller availability in
  a separately reviewed protocol.

## Learning and evolution exercises

1. Trace `DurableSession.reconcile()` through intent, `OfflineSession`, and
   acceptance. Explain why it writes intent first and why a failure after the
   session mutates but before durable acceptance returns `uncertain`.
2. Modify only a test fixture so an acceptance cursor advances by two while
   its evidence event count is one. Explain which validation rejects it and
   why the row is not acknowledged.
3. Remove the expected anchor from the tail-substitution test. Explain why a
   rewritten but internally consistent hash chain can still pass structural
   inspection and what separate custody is needed to detect rollback.
4. Given `cpu.max="max 100000"` and `pids.max="max"`, explain why these are
   absence of hard caps, not measured zero usage.
5. Add a named ACL entry with write permission and a mask without write.
   Verify its effective group-class rights and contrast the group mode bits
   with `group_obj`.
6. Propose a Linux event source and list its completeness, overflow, identity,
   persistence, permission and restart guarantees before implementing it.

## Maintenance boundaries

Keep platform-specific facts in explicit typed records. Extend the generic
contract only when a new version can faithfully represent the semantics and
all existing callers/tests can migrate without guessing. Before enabling live
Linux collection, separately review privileged file access, cgroup delegation,
controller hierarchy, namespace membership, egress policy, ACL ancestry,
event-source loss, monotonic suspend policy, independent journal-anchor
custody and process teardown on the target kernel. ALT-06/ALT-07 and any
operational campaign remain separate approvals.

## Primary technical references

- [Linux kernel cgroup v2 documentation](https://docs.kernel.org/admin-guide/cgroup-v2.html) — controller enablement, hierarchy, `cpu.max`, `cpu.stat`, memory limits, `pids.max`, and `cgroup.kill`.
- [Linux `namespaces(7)`](https://man7.org/linux/man-pages/man7/namespaces.7.html) and [Linux `pid_namespaces(7)`](https://man7.org/linux/man-pages/man7/pid_namespaces.7.html) — namespace references, visibility and namespace-relative PIDs.
- [Linux `proc_pid_stat(5)`](https://man7.org/linux/man-pages/man5/proc_pid_stat.5.html) — process start time field 22.
- [Linux `statx(2)`](https://man7.org/linux/man-pages/man2/statx.2.html) — mount IDs and support-mask behavior.
- [Linux `acl(5)`](https://man7.org/linux/man-pages/man5/acl.5.html) — ACL mask and mode-bit correspondence.
- [Linux `unix(7)`](https://man7.org/linux/man-pages/man7/unix.7.html) — pathname and abstract socket permission differences and peer credentials.
- [Linux `clock_gettime(2)`](https://man7.org/linux/man-pages/man2/clock_gettime.2.html) — `CLOCK_MONOTONIC` and suspend-aware `CLOCK_BOOTTIME`.

## ALT-06/07 preparation update — 2026-12-05

The current baseline SHA/tree and prior receipt are recorded in the
[ALT-06 readiness protocol](changes/B06_ALT06_OPERATIONAL_READINESS.md). That
receipt does not cover the new preparation code or documentation.

The existing six ALT-02 protocols remain unchanged. New standalone read-only
code collects procfs identity, cgroup v2 resource measurements, filesystem
capacity, single-file metadata/size, and POSIX ACL/ownership metadata. It is
not imported by the API or worker and was not invoked against Linux.
`LinuxCgroupV2Observer` and `observe_filesystem` deliberately do not implement
ALT-02 `Resources`: one is CPU/memory/PID cgroup data, the other is
filesystem-wide usage rather than per-session storage. `observe_regular_file`
measures one file's size without reading its content; it is not total
session-storage accounting. The local ACL inspector does not implement
external custody. Event collection, resource enforcement, and process
supervision remain fail-closed.

The infrastructure comparison, no-install/no-host-change constraints,
independent anchor design, manually executable ALT-06 preflight/smoke/recovery
protocol, and objective result rules are in the [ALT-06 document](changes/B06_ALT06_OPERATIONAL_READINESS.md).
The one-second sampling objective and phase/CPU/memory/storage/contention/
concurrency/recovery method are in the [ALT-07 document](changes/B06_ALT07_PERFORMANCE_PROTOCOL.md).

No host was inventoried or selected; no Linux operation, external service,
event source, campaign, or performance measurement occurred. B-06, B-08, the
frozen Windows candidate, and all owner/operator gates remain unchanged.
