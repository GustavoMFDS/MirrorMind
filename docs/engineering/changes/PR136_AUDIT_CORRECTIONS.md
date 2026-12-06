# PR #136 audit corrections

## 1. Goal, status, and boundaries

This record documents seven findings against PR #136 candidate
86546e4c8831b115684293c703a22b8e4f540b24 and the REV-136-002 follow-up from
baseline 1e9ac600c7326f6f91018e479beb5b5f3b8cc735. Code remains preparation
only. B-06 operational acceptance, external custody, workload containment,
resource enforcement, event continuity, qualification, and release remain
separate and blocked.

The audit confirmed behavior defects in B-06 image input, late Linux read
acceptance, concurrent controller transitions, first-cycle journal time, and
nested journal-state exposure. The authorization and wheel reviews found no
unsafe promotion; fail-closed behavior and explicit limitations are preserved.

No capability is promoted. The experimental controller is not imported by the
MirrorMind runtime under src, reports all authorization fields false, and
raises from live_execute. Wheel inspection remains byte-only and non-admitting.
No real data, paid service, privileged operation, host change, merge, or
operational cycle is part of this correction.

The repository root Dockerfile remains a separate application-image path and
still uses the mutable tag python:3.11-slim. This audit pins every B-06
preparation image path; it does not change the application's build contract or
claim repository-wide immutable image provenance.

## 2. Acceptance criteria

- Every B-06 image path in this preparation scope uses an immutable digest or
  local image ID; tag-only inputs are rejected.
- Linux observations use bounded, nonblocking opens for pseudo-files, reject
  unexpected file types, and reject data returned after the deadline.
- The integrated Linux smoke uses a fixed one-shot helper and the existing
  bounded process transport. Evidence acceptance and supervisor wait share one
  absolute monotonic deadline; cleanup has separate finite child/pipe waits.
- The helper protocol is bounded, strict, session-bound and non-retrying.
  Unverified cleanup yields BLOCKED, unknown host-read status, recovery-required
  state and permanent invalidation of that session.
- Documentation distinguishes parent acceptance/wait limits from process
  termination and cleanup. It does not claim that Python or Linux can enforce
  a hard syscall or hard real-time deadline.
- Controller transitions serialize on one instance and authority flags remain
  false.
- Journal and in-memory session apply one shared cycle/session clock rule.
- Journal state snapshots share no nested mutable objects with the writer.
- Wheel checks do not claim publisher provenance, license, executable safety,
  target ABI, or admission.
- Exact-head local validation is distinct from earlier receipts and official CI.
- Controlled-process regressions cover response timing, malformed/oversized
  output, identity binding, cleanup uncertainty and session reuse.

### Impact map and capability status

| Layer | File / symbol | Change and evidence |
| --- | --- | --- |
| Build input | `docker/b06/Dockerfile` | Replaced unconstrained base interpolation with fixed Python repository plus digest-only argument; static Dockerfile regression. |
| Direct preparation | `scripts/prepare_b06_direct_image.py` (`BASE`) | Existing local `sha256:` base ID and `--pull=never` contract was rechecked; no planner behavior change. |
| Linux observation | `scripts/prepare_b06_alt06_linux.py` (`_read_text`, `_read_at`, `_read_fd`, `_open_at`, `observe_regular_file`, `_fstat`, `_stat`, `_fstatvfs`) | Nonblocking/no-follow open, file-type checks and before/after deadline validation; fake-clock/descriptor regressions. |
| Offline session and persistence | `scripts/prepare_b06_alt02_contracts.py` (`validate_session_time`, `OfflineSession`) and `scripts/prepare_b06_alt02_journal.py` (`Journal`, `DurableSession`) | Shared first-cycle time predicate, pre-persistence rejection, detached acknowledged snapshot; journal regressions. |
| Experimental controller | `scripts/prepare_b06_direct_controller.py` (`Controller`) | Per-instance transition lock; fictional sequence and barrier-based concurrency regression. |
| Callers and downstream consumers | `src/` runtime | No runtime consumer of the direct controller was found; no API route, capability or user-visible authority change. |
| Tests | `tests/unit/test_b06_build_inputs.py`, `test_b06_build_context.py`, `test_b06_alt06_linux.py`, `test_b06_alt02_journal.py`, `test_b06_direct_controller.py` | The new regressions reproduce each confirmed failure. Existing wheel byte-only tests preserve limitations. |
| External contracts | None | No WorldKernel, external service, Linux host, Docker daemon, or other repository is changed. |

Capability ledger and `GET /v1/capabilities` are unchanged because every modified controller/observer remains outside runtime and no operational capability is added. The findings concern local preparation contracts, not a new forecast, decision, data-ingestion, or authorization capability. Dataset, model-card and decision-trace gates are therefore not applicable.

## 3. Architecture and data flow

~~~mermaid
flowchart TD
    A[B-06 image preparation] --> B[Dockerfile: Python at digest]
    A --> C[Direct planner: local sha256 ID, pull never]
    D[Linux observer] --> E[Deadline check]
    E --> F[Nonblocking, no-follow open]
    F --> G[Regular-file check]
    G --> H[Bounded descriptor read]
    H --> I[Deadline check after return]
    I --> J[Parser and sanitized observation]
    K[DurableSession reconcile] --> L[Shared temporal validator]
    L --> M[Journal intent and decision]
    M --> N[Deep-copied acknowledgement snapshot]
    O[Controller transition] --> P[Instance RLock]
    P --> Q[Fictional status; authority remains false]
~~~

### Image inputs

The B-06 inventory accepts concrete official-Python references only when they
contain a SHA-256 digest. The dedicated recipe fixes the repository to python
and interpolates only BASE_IMAGE_DIGEST. The inert direct planner uses a
sha256 local image ID with --pull=never. These are static preparation
contracts: no Docker build, registry lookup, digest selection, or image
provenance review is claimed.

### Linux observation

[The Linux adapter](../../../scripts/prepare_b06_alt06_linux.py) passes one
monotonic deadline through procfs, cgroup v2, filesystem, and ACL reads.
_read_text uses O_NONBLOCK, O_NOFOLLOW, and O_CLOEXEC, verifies that the opened
descriptor is regular, then delegates to _read_fd. _read_at applies
O_NONBLOCK and O_NOFOLLOW to allowlisted cgroup files. _read_fd checks time
before and after every bounded os.read and does not start another read after a
late return. This rejects stale evidence and avoids FIFO wait semantics. It
cannot interrupt a syscall stuck inside the kernel.

### Journal and controller

[DurableSession](../../../scripts/prepare_b06_alt02_journal.py) validates the
cycle before writing an intent. OfflineSession, Journal._append, and
Journal._scan share validate_session_time. The helper enforces unsigned
monotonic values, the three-second cycle window, the 300-second session cap,
ordering, and strict clock advancement after acceptance. Caller timestamps
remain untrusted measurement metadata.

Journal.acknowledged_state returns copy.deepcopy of the validated internal
state while holding the journal lock. This prevents callers from mutating
nested pending_trace values through an apparently read-only property. It is not
process isolation or an authorization boundary.

The experimental Controller uses a reentrant lock around begin, observe, tick,
finish, abort, recovery, status, and live_execute. Reentrancy is required
because transitions call status while the lock is held. The lock serializes one
object in one process; it is not a cross-process mutex, live containment, or
authority grant.


## 4. Findings, reproductions, impact, and regressions

### REV-136-001 — immutable B-06 image inputs

**Reproduction.** The audited recipe exposed ARG BASE_IMAGE followed by an
unrestricted FROM variable. A supplied tag or registry could replace the
expected base. The static validator accepted a narrower named digest, but did
not constrain the Dockerfile interpolation. The inert direct planner is a
second B-06 path: it uses a sha256 local image ID and --pull=never.

**Impact.** The preparation recipe did not guarantee immutable image identity.
No image was built, so the digest, publisher, provenance, and resulting runtime
remain unverified.

**Correction.** [The B-06 recipe](../../../docker/b06/Dockerfile) now declares
BASE_IMAGE_DIGEST and uses FROM python@sha256:$BASE_IMAGE_DIGEST. The static
test enumerates every FROM line and rejects arbitrary interpolation or mutable
tags. The same test module asserts that the direct planner's base is a
64-hex sha256 image ID present in its fixed create argv.

**Regression.** tests/unit/test_b06_build_inputs.py:
test_docker_recipe_cannot_accept_mutable_or_unreviewed_base_reference and
test_base_reference_has_no_mutable_tag_or_arbitrary_registry.

**Scope limit.** The root application Dockerfile is not the B-06 preparation
path and remains tag-based. A separate reviewed application-image change must
select a valid repository digest and preserve the compose/build contract.

### REV-136-002 — Linux blocking reads and deadlines

**Reproduction.** Before the correction, a fake reader advanced monotonic time
from 10 to 101 while returning bytes under deadline 100. `_read_text` returned
the payload because `_read_fd` did not check time after `os.read`. A second
reproduction path was found during related-module review: `observe_regular_file`
opened its final component without `O_NONBLOCK` before checking file type, so a
FIFO replacement could block before the regular-file refusal.

**Impact.** An observation reported after its deadline could enter the
observation pipeline. A synchronous path open/read could wait on special-file
semantics.

**Correction.** The path reader uses a nonblocking, no-follow descriptor,
checks the opened file type, and checks time after open, fstat, and bounded
read. The cgroup reader and `observe_regular_file` metadata opens also use
`O_NONBLOCK`. A late result raises `TimeoutError` before parsing or accepting
evidence.

**Regressions.** tests/unit/test_b06_alt06_linux.py:
test_linux_reader_rejects_bytes_returned_after_deadline,
test_linux_virtual_file_reads_use_nonblocking_descriptors,
test_linux_text_reader_rejects_nonregular_path_before_read, and
test_linux_file_observer_uses_nonblocking_open_before_type_check.

**Remaining limitation.** These changes reject late results and prevent FIFO
wait semantics, but cannot cancel a synchronous kernel syscall that never
returns. Regular filesystem and kernel metadata operations can still outlive
the reader-local nominal deadline. Section 11 records the added process
boundary for the integrated smoke. The boundary limits evidence acceptance and
supervisor waiting, and requires separate cleanup confirmation; it still cannot
promise physical interruption of a kernel task in uninterruptible sleep. B-06
operational acceptance remains blocked.

### REV-136-003 — experimental evidence and operational authorization

**Reproduction and impact.** Source search found no import of
prepare_b06_direct_controller from src and no runtime route consuming its
fictional completion. Controller.status hardcodes execution_authorized,
campaign_authorized, artifact_admission, actual_enforcement_verified, and
operational_release to false. live_execute raises with a disabled error.
No consumer promotes this evidence into operational authorization.

**Correction.** No runtime change was needed. The full-sequence regression now
asserts every authority and enforcement field remains false and verifies that
live_execute refuses.

**Regression.** tests/unit/test_b06_direct_controller.py:
test_full_sequence_checks_artifact_bytes_and_never_authorizes.

**Boundary.** The source search is a review snapshot, not a permanent proof
against future imports. Any new consumer must be audited and must keep the
capability ledger and authorization system separate.

### REV-136-004 — experimental controller concurrency

**Reproduction.** Two threads were released together and both entered the
controller preflight callback before either transition completed. Both begin
calls returned started, leaving a duplicate transition accepted.

**Impact.** One fictional controller instance could observe overlapping public
state transitions and ambiguous sequence state.

**Correction.** A reentrant per-instance lock covers every public transition
and status read. A second begin sees the first transition's pending/failure
state and fails closed.

**Regression.** tests/unit/test_b06_direct_controller.py:
test_concurrent_begin_calls_serialize_and_fail_closed uses barriers and a
bounded join to make the race deterministic.

**Boundary.** The lock does not coordinate separate processes or instances
and does not make the controller operational.

### REV-136-005 — wheel provenance and executable-content limits

**Finding.** No unsafe wheel execution path was found.
validate_b06_build_context reads bounded ZIP member and RECORD bytes; it never
extracts, imports, loads, installs, or invokes a wheel. Startup-sensitive names
are returned for review, and reports retain abi_verified=false,
provenance_verified=false, and admitted=false.

**Impact.** Hash equality with a lock can establish byte identity for an input,
not publisher identity, license rights, source provenance, target ABI safety,
absence of executable startup behavior, or operational admission.

**Correction.** No code change was needed. Documentation preserves the limits
and links the tests without upgrading a hash match into provenance or safety.

**Regressions.** tests/unit/test_b06_build_context.py:
test_wheel_record_checks_bytes_without_executing_startup_file;
tests/unit/test_b06_build_inputs.py:
test_wheel_inventory_hash_match_is_not_provenance_or_abi_acceptance.


### REV-136-006 — first-cycle journal/session clock divergence

**Reproduction.** With session_started_ns and last_ns at zero, set
started_ns=MAX_WINDOW_NS, now_ns=MAX_WINDOW_NS+250, and
deadline_ns=MAX_WINDOW_NS+300. The first journal intent passed the old
journal condition because it checked window advancement only when a previous
now value existed. OfflineSession rejected the same cycle because
now_ns-last_ns exceeded MAX_WINDOW_NS.

**Impact.** Journal inspection could report a valid pending intent for a cycle
that the integrated in-memory session refused. The durable and in-memory
state machines disagreed at cycle one.

**Correction.** validate_session_time centralizes temporal bounds. Journal
append/scan and OfflineSession reconciliation call it. DurableSession
prevalidates before writing; an invalid first cycle stops without creating a
journal record.

**Regression.** tests/unit/test_b06_alt02_journal.py:
test_first_cycle_journal_clock_matches_integrated_session proves direct
append refusal, integrated refusal, zero accepted cycles, and absence of the
first intent record.

### REV-136-007 — nested mutation through acknowledged_state

**Reproduction.** Append an intent, read acknowledged_state, then assign
pending_trace.started_ns through the returned nested dictionary. A shallow
dict copy changed the writer's internal nested value; the later accept failed
journal transition validation.

**Impact.** A property intended as a read-only acknowledgement snapshot could
poison live writer state and cause a false refusal.

**Correction.** The property returns a recursive deep copy while holding its
lock. Mutating returned nested data no longer changes future journal decisions.

**Regression.** tests/unit/test_b06_alt02_journal.py:
test_acknowledged_state_nested_values_are_detached_from_writer mutates the
nested snapshot, checks the writer remains unchanged, accepts the cycle, and
re-inspects the journal.

## 5. Reproduction and verification

Focused regression command, from the repository root:

~~~powershell
$env:PYTHONPATH = "src;."
python -m pytest -q tests/unit/test_b06_build_inputs.py tests/unit/test_b06_build_context.py tests/unit/test_b06_direct_image.py tests/unit/test_b06_alt06_linux.py tests/unit/test_b06_alt02_contracts.py tests/unit/test_b06_alt02_journal.py tests/unit/test_b06_direct_controller.py
~~~

Linux-reader tests use fake clocks and descriptors. They prove read flags,
late-return rejection, and type refusal, but do not emulate a stalled kernel.
Wheel tests use invented ZIP bytes. Controller tests use fictional evidence.
Journal tests use temporary local files and caller-supplied timestamps. None
proves B-06 operational semantics.

The final local Quality Gate must run on the committed exact candidate. Its
result is recorded only in the SHA-bound local receipt and final handoff; do
not attribute the 554d5cf receipt or hosted smoke to this correction. Official
CI, if separately run, is a distinct evidence class. This document does not
claim CI success.

## 6. Security, failure handling, and maintenance

- Every failure stays fail-closed. Late reads, invalid file types, inconsistent
  clocks, transition races, and mutated snapshots do not produce accepted
  evidence.
- O_NONBLOCK prevents FIFO waiting; O_NOFOLLOW prevents final-component
  symlink substitution. Regular-file reads and metadata syscalls remain
  synchronous and potentially uninterruptible.
- RLock scope is one controller object in one process. It is not an
  interprocess lock, authorization token, resource limiter, or supervisor.
- Journal copy isolation prevents accidental mutation through returned
  references. It does not authenticate callers or provide cross-process
  isolation.
- Image digests fix identity syntax; they do not select a digest, prove registry
  provenance, verify licenses, or attest the generated image.
- Wheel RECORD and hashes detect byte divergence. They do not prove origin,
  ABI, legal rights, code behavior, or safe installation.
- The root application Dockerfile remains outside this B-06 change and is a
  separate mutable-tag review item.
- B-06 remains blocked on effective enforcement, authoritative events,
  contained process lifecycle, independent anchor custody, admitted target,
  recovery evidence, and operational review.

## 7. Learning exercises

1. In test_linux_reader_rejects_bytes_returned_after_deadline, move the fake
   clock threshold and predict whether another chunk is read.
2. Inspect test_linux_text_reader_rejects_nonregular_path_before_read and
   test_linux_file_observer_uses_nonblocking_open_before_type_check. Compare the
   reader and metadata paths, then explain why O_NONBLOCK must precede fstat.
3. In test_first_cycle_journal_clock_matches_integrated_session, remove the
   first-cycle window predicate locally. Compare raw Journal.append and
   DurableSession.reconcile.
4. Mutate a nested pending_trace field in acknowledged_state and predict the
   next journal phase. Compare shallow and deep copy behavior.
5. Run the controller race regression. Explain why RLock is reentrant and why
   it does not coordinate a second process.
6. Compare B-06 digest references, the planner's local sha256 ID, the root app
   tag, and the separate claims of selected digest, provenance, and built-image
   validation.

## 8. Evolution and follow-up

The integrated smoke now uses a supervised one-shot helper and the existing
B-06 bounded process transport. This bounds parent evidence acceptance and
waiting against one absolute monotonic timestamp and gives termination and
pipe cleanup their own finite attempts. It does not create hard real-time
behavior: process creation, signal delivery and Linux uninterruptible tasks may
outlast those attempts. If cleanup cannot be confirmed, the result is BLOCKED,
host-read state is unknown, the session is invalidated and recovery is required.
A thread timeout remains an unsafe substitute because it would leave a stuck
thread and descriptor in the supervisor. The root application image still
needs its separate reviewed base digest and build-contract decision. No B-06
operational blocker is cleared by this correction.

## 9. Evidence-map crosswalk

The reviewed evidence ledger binds each claim to one top-level regression and states what it cannot establish:

| Claim | Regression | Evidence boundary |
| --- | --- | --- |
| `MM-BALT-009` | `test_docker_recipe_cannot_accept_mutable_or_unreviewed_base_reference` | Static recipe inspection; no image build or digest provenance. |
| `MM-BALT-010` | `test_base_reference_has_no_mutable_tag_or_arbitrary_registry` | Reference parsing and inert plan only; no daemon execution. |
| `MM-BALT-011` | `test_linux_reader_rejects_bytes_returned_after_deadline` | Fake clock/descriptor; no stuck kernel syscall. |
| `MM-BALT-012` | `test_linux_virtual_file_reads_use_nonblocking_descriptors` | Synthetic open flags; no live procfs/cgroup enforcement. |
| `MM-BALT-013` | `test_linux_text_reader_rejects_nonregular_path_before_read` | Synthetic file modes; no host device access. |
| `MM-BALT-020` | `test_linux_file_observer_uses_nonblocking_open_before_type_check` | Synthetic FIFO substitution proves O_NONBLOCK is requested before type inspection; no live filesystem race is exercised. |
| `MM-BALT-014` | `test_full_sequence_checks_artifact_bytes_and_never_authorizes` | Fictional controller status; no future consumer guarantee. |
| `MM-BALT-015` | `test_concurrent_begin_calls_serialize_and_fail_closed` | Threads on one controller object; no process coordination. |
| `MM-BALT-016` | `test_wheel_inventory_hash_match_is_not_provenance_or_abi_acceptance` | Hash inventory only; no publisher, ABI, license or admission proof. |
| `MM-BALT-017` | `test_wheel_record_checks_bytes_without_executing_startup_file` | Synthetic wheel bytes; no install/import or executable safety proof. |
| `MM-BALT-018` | `test_first_cycle_journal_clock_matches_integrated_session` | Caller timestamps in temporary journal; no trusted clock provenance. |
| `MM-BALT-019` | `test_acknowledged_state_nested_values_are_detached_from_writer` | Same-process nested mutation; no authorization or cross-process isolation. |
| `MM-BALT-021` | `test_linux_smoke_supervisor_rejects_late_or_missing_result_and_reaps_child` | Controlled child processes prove late/silent helper refusal and cleanup confirmation on the local OS; they do not reproduce kernel uninterruptible sleep or prove Linux hosted behavior. |
| `MM-BALT-022` | `test_linux_smoke_supervisor_rejects_untrusted_helper_responses` | Controlled helpers prove partial, mistyped, semantically inconsistent, mismatched and oversized responses are refused while prior test evidence remains intact; they do not exercise Linux host observers. |
| `MM-BALT-023` | `test_linux_smoke_supervisor_blocks_uncertain_cleanup_without_retry` | Injected cleanup uncertainty proves BLOCKED, recovery-required and one-shot state handling; it does not cause or prove an actual OS termination failure. |
| `MM-BALT-024` | `test_linux_smoke_worker_rejects_malformed_or_oversized_request_before_observation` | Duplicate-key, boolean-version and oversized-whitespace fixtures prove invalid request framing is refused before observation; no compromised process isolation is established. |
| `MM-BALT-025` | `test_linux_smoke_supervisor_rejects_response_validated_at_deadline` | A fake monotonic clock crosses the deadline during schema validation; the parent refuses the frame, without proving hard real-time scheduling or syscall interruption. |

## 10. Independent reproduction

From the repository root, each regression can be selected directly, for example:

~~~powershell
python -m pytest -q tests/unit/test_b06_alt06_linux.py::test_linux_reader_rejects_bytes_returned_after_deadline
python -m pytest -q tests/unit/test_b06_alt02_journal.py::test_first_cycle_journal_clock_matches_integrated_session
python -m pytest -q tests/unit/test_b06_direct_controller.py::test_concurrent_begin_calls_serialize_and_fail_closed
~~~

The focused command in section 5 covers the seven prior findings. Section 11 lists the new deadline and transport regressions. The unchanged repository Quality Gate is the separate exact-HEAD acceptance step.

## 11. REV-136-002 final follow-up — supervised Linux smoke

**Current candidate.** This follow-up starts at baseline
`1e9ac600c7326f6f91018e479beb5b5f3b8cc735`. Earlier gate receipts and the
frozen Windows candidate remain unchanged. This section describes the local
source correction; it is not a Linux-runtime result or operational admission.

**Original failure mode.** The previous `main()` called Linux observers in the
same process that was responsible for checking elapsed time. If a synchronous
kernel call never returned, that process could not reach its post-call check.
The fake-clock regression reproduced only late-returned bytes, not a stuck
syscall. The process helper closes that control-flow gap for the smoke, not the
kernel cancellation gap.

**Implementation and contracts.** `_LinuxSmokeSession` is one-shot
(`ready -> running -> completed|invalidated`). It constructs one absolute
`time.monotonic_ns()` deadline before launching and passes the same value in
the bounded JSON request and to
`prepare_b06_direct_executor._bounded_process`. The fixed `-I -B` bootstrap
imports the repository worker; request content cannot select code, paths,
commands or retries. The request and response use exact schemas; duplicate
fields, partial/multiple frames, oversized output, non-finite or non-numeric
measurements, unsafe controller strings, unknown keys, token/PID mismatch and
late arrival are refused. The child reports its PID and random per-session
token; on Linux the parent compares that PID with the direct child PID returned
by the executor. The parent returns only sanitized fields, never the token,
PID, paths, raw IDs, ACL bytes or exception text.

Evidence acceptance and supervisor waiting share the global deadline. On
refusal, the existing executor attempts to terminate only the owned helper and
waits at most one second; each of its three pipe threads receives a separate
0.1-second join. Successful child reaping and closed pipe readers confirm
cleanup. A termination exception, live reader, wait timeout or unknown
executor state yields `BLOCKED`, `recovery_required: true`,
`host_reads_performed: null`, and terminal invalidation. A confirmed cleanup
after timeout is a failed preflight, not accepted evidence. No automatic retry
exists.

**OS limit.** Parent-side acceptance and wait attempts are bounded in normal
userspace control flow. Python cannot guarantee immediate interruption of
`open`, `read`, `fstatvfs`, process creation, signal delivery or reaping when
the kernel does not return control; Linux may leave an uninterruptible process
alive despite SIGKILL. Therefore no hard end-to-end wall-clock or syscall
deadline is claimed. When child exit or pipe ownership cannot be proven, the
smoke reports BLOCKED and requires external environment recovery. This helper
does not supervise an ALT-06 qualification workload, contain descendants on
Linux, implement enforcement, establish event continuity or clear operational
gates.

**Reproduction.** Run the focused command in
[`B06_ALT06_OPERATIONAL_READINESS.md`](B06_ALT06_OPERATIONAL_READINESS.md#bounded-execution-of-the-read-only-smoke).
The regressions use controlled Python children for timely response, late
response, silence, unexpected exit, partial/invalid/oversized JSON, token and
numeric-deadline type mismatch, semantically incomplete PASS claims, session
reuse and prior-receipt preservation. PASS requires the complete observer field
set, the fixed scope note and evidence that host reads ran. A separate worker
test rejects duplicate-key, boolean-version and over-limit whitespace-padded
requests before any observer runs. Cleanup uncertainty is
injected because deliberately leaving a live process is unsafe; the executor
timeout regression separately launches and reaps a real controlled child.
These tests do not hang the kernel or reproduce an uninterruptible syscall.
The current Windows development host can validate transport and protocol
behavior but cannot validate the Linux observer runtime. A hosted Linux smoke
would be new evidence only for the exact candidate on which it runs.
