# B-06 ALT-06 Linux operational readiness

**Current hosted-readiness checkpoint — 2026-12-05.** PR #136 code head
`554d5cfbeabf1d0cfceca54bda049afc534c9723` passed its exact-head local gate and
the official hosted read-only smoke. The smoke reported
`PASS_READ_ONLY_PREFLIGHT` on Ubuntu 26.04.1 / Python 3.11.18 after identity,
procfs, stable cgroup-v2, required-controller, filesystem and permission
observers completed. This is compatibility/observation evidence only. No
operational target has been admitted; enforcement, events, process containment,
external custody, recovery and B-06 acceptance remain unverified. The initial
failure and parser correction are retained in the evidence sections below.

**State: preparation only.** The first GitHub-hosted Linux smoke observed identity/procfs, then failed
closed inside the cgroup observer. No dedicated qualification target has been
admitted, no operational cycle was run, and no B-06 operational acceptance is
claimed. This protocol does not authorize host
configuration, service installation, event-rule changes, process execution,
campaigns, publication, or release.

## 1. Change request and acceptance boundary

### Current behavior

ALT-02 defines typed evidence, a bounded schema-2 journal, and structural
reconciliation. ALT-03 supplies fixture identity/event/cgroup/ACL analysis;
the live enforcer, supervisor, and custody verifier fail closed. ALT-04 is a
semantic comparison matrix, and ALT-05 evidence is local synthetic evidence.
The earlier preparation checkpoint was branch `agent/b06-alt02-platform-contracts`,
HEAD `11cfdf86341535bf6a3b3f9ddfdcf32d0fd81dd1`, tree
`45e768eb03e977b127de4137048151fc334df026`, based on the frozen Windows
candidate `f017d48ad37ee8b8b6473998d8dc4078dd44f648`. Its exact-head local gate
passed 2,776 tests, zero skips and 10/10 checks on Python 3.13.5; this is
historical evidence and does not validate PR #136. Receipt
`results/local-quality-gate-11cfdf86341535bf6a3b3f9ddfdcf32d0fd81dd1-b06-alt06-prep.json`
has SHA-256 `E05CF24825F1D72EFF209569F4F51E7809904BDC0BCD301E31E4C881F3D3CCFF`
and `official_github_actions_status=not_checked_by_this_script`. The older
2,744-test receipt remains bound to `a10a4d15d8a1cc6fbc2e529734b707ebdeeab499`
(tree `5cb6fd2503a006ba844c5cd7b41b124aea454b3c`) with SHA-256
`63905D15988C64E684B5401B2DEC2BFC9ECF7965188A31C48221E1D427B1894E`; neither
receipt validates the later smoke-preparation descendant.

### Desired behavior

Provide a safe, reviewable route from offline Linux fixtures to a future,
explicitly admitted Linux qualification. Add read-only live collectors for
process/environment identity, cgroup-v2 measurements, filesystem capacity,
and local POSIX ACL metadata. Keep event acquisition, resource writes, process
control, and external custody blocked until their security contracts and
target environment are accepted.

### Motivation

The fixture adapters prove parsing and structural rules, not that the kernel,
filesystem, or supervisor enforced a property. The next safe increment is to
collect real read-only observations while preserving the distinction between
observed configuration and effective enforcement.

### Non-goals

- No changes to ALT-02 schemas, journal version, Windows candidate, or public
  MirrorMind API/capability ledger.
- No Docker/WSL/VM/runner installation or host changes.
- No real data, secrets, commercial providers, paid services, or new
  workflow. The existing required Ubuntu API job is the only smoke integration;
  preserve its permissions, checks, and fail-closed outcome.
- No event socket, audit-rule installation, cgroup write, process launch or
  termination, qualification campaign, or operational release.
- No production SLO or performance claim.

### Acceptance criteria

- [x] Confirm exact baseline SHA/tree, clean worktree, ancestry and existing
  receipt without rerunning the old gate.
- [x] Classify each of the six ALT-02 protocols by actual implementation.
- [x] Add bounded read-only Linux collectors that fail closed on unsupported,
  ambiguous, changing, or unrepresentable state.
- [x] Add focused parser and invalid-input regressions without pretending they
  exercise a Linux kernel.
- [x] Run the complete 10-check gate on the exact starting HEAD and preserve its
  receipt separately from the older a10a4d15 receipt.
- [x] Add the sanitized read-only smoke to the existing Ubuntu API job;
  no redundant workflow was added.
- [x] Execute the first official hosted smoke and preserve its actual result;
  it failed closed inside the cgroup observer after identity/procfs checks.
- [x] Reproduce the bounded `cpu.stat` parser rejection locally, accept the
  supported dotted statistic grammar without relaxing counter bounds, and
  verify the corrected read-only smoke on hosted Linux. The exact raw runner
  row remains unavailable; do not claim byte-level reproduction.
- [x] Compare zero-spend infrastructure choices and document a concrete,
  reviewable ALT-06 and ALT-07 procedure.
- [ ] Select and admit a Linux target; verify real event completeness,
  effective enforcement, containment, custody, recovery, and independent
  evidence. These require external owner/operator action and are not satisfied
  by this preparation.

### Impact map

| Layer | File / symbol | Change | Evidence / boundary |
| --- | --- | --- | --- |
| Existing contracts | [`prepare_b06_alt02_contracts.py`](../../../scripts/prepare_b06_alt02_contracts.py): six Protocols, `Identity`, `Resources`, `JournalAnchor` | Reused unchanged | Existing ALT-02 tests; schema 2 remains unchanged |
| Existing fixtures | [`prepare_b06_alt03_linux.py`](../../../scripts/prepare_b06_alt03_linux.py): fixture providers and blocked live controls | Reused unchanged | Existing ALT-03 tests; fixtures are not kernel evidence |
| Read-only implementation | [`prepare_b06_alt06_linux.py`](../../../scripts/prepare_b06_alt06_linux.py): `LinuxProcfsIdentityProvider`, `LinuxCgroupV2Observer`, `observe_filesystem`, `observe_regular_file`, `inspect_posix_custody` | Added, not wired to API/worker | Parser regressions plus hosted `PASS_READ_ONLY_PREFLIGHT` on code head `554d5cf`; no enforcement or operational parity |
| Regression tests | [`test_b06_alt06_linux.py`](../../../tests/unit/test_b06_alt06_linux.py) | Added | Parser, bounds, malformed-input, platform guards, and safe error-stage redaction |
| Read-only smoke | [`run_b06_alt06_linux_smoke.py`](../../../scripts/run_b06_alt06_linux_smoke.py) | Added; called from the existing `ci.yml` Ubuntu test job | Run #47581298318 returned `PASS_READ_ONLY_PREFLIGHT`; sanitized report contains no raw PID, boot ID, namespace value, owner ID or path. It is not enforcement or qualification evidence |
| Operational protocol | This document | Added | Human admission and target-specific evidence still required |
| Performance method | [ALT-07 protocol](B06_ALT07_PERFORMANCE_PROTOCOL.md) | Added | One-second sampling is a target, not achieved performance |
| Downstream | API, worker, capabilities, existing Windows branch | No change | No new public capability or operational authority |

## 2. Component audit and readiness classification

The six ALT-02 interfaces are not interchangeable. The new module adds only
read-only preparation surfaces; it deliberately does not adapt those surfaces
into a stronger `Custody`, `Enforcement`, or `ProcessReceipt` claim.

| Contract | Existing implementation | Preparation added here | Required before acceptance |
| --- | --- | --- | --- |
| `IdentityProvider` | `FixtureLinuxIdentityProvider` maps caller-supplied boot/PID/namespace/storage values; no procfs reads | `LinuxProcfsIdentityProvider` reads boot UUID, process start ticks, namespace identities, and a no-symlink storage directory, then reuses the existing digest mapping | Run on an admitted Linux target; verify process roles and image/runtime identity are represented by approved evidence |
| `EventCollector` | `FixtureLinuxEventCollector` replays a supplied `Window` | None; remains blocked | Select an authoritative source, prove scope/sequence/loss accounting and actor attribution; do not treat inotify alone as complete |
| `ResourceObserver` | Cgroup parser and fixture adapter consume supplied files. ALT-02 `Resources` means free/used bytes, not CPU/memory | `LinuxCgroupV2Observer` provides CPU, memory, PID, OOM, available-controller names and relative hierarchy depth; `observe_filesystem` provides filesystem-wide bytes | Smoke checks readable controller availability and stable membership only. Parent limits/delegation and effective enforcement still require target review; never map global bytes into per-session `Resources` |
| `ResourceEnforcer` | `BlockedLinuxResourceEnforcer` raises `LinuxAdapterBlocked` | None; remains blocked | Approved numeric limits, writable delegated subtree, parent-limit review, controller-enabled proof, containment tests, rollback and recovery |
| `ProcessSupervisor` | `BlockedLinuxProcessSupervisor` raises `LinuxAdapterBlocked` | None; remains blocked | Atomic start inside the admitted cgroup, pidfd or equivalent stable process handles, bounded stop/kill, descendant cleanup, restart/fencing tests |
| `CustodyVerifier` | Fixture ACL evaluator plus `BlockedLinuxCustodyVerifier` | `inspect_posix_custody` reads every path component with no-follow directory opens and hashes ownership/mode/ACL facts | Owner-approved access policy, live filesystem review and independent external anchor; local metadata alone never verifies custody |

The read-only cgroup collector checks target PID start time, mount namespace,
membership path, and selected mount identity before and after sampling. It also
reads and rechecks the leaf `cgroup.controllers` list, recording its names and
path depth relative to the selected cgroup mount. This establishes that the
listed controller interfaces are available at that cgroup; it does not read
all ancestor ceilings or prove a writable delegated subtree. It reports
`enforcement_status="not_verified"`. Cgroup v2 resource files are
hierarchical; parent limits and enabled controllers affect the effective
budget, so a leaf's `cpu.max`, `memory.max`, or `pids.max` cannot by itself
prove the bound that a workload experiences. See the [kernel cgroup v2
documentation](https://docs.kernel.org/admin-guide/cgroup-v2.html).

`memory.current` and `memory.peak` are cgroup-charged quantities; they are not
process RSS. `cpu.stat` supplies accumulated usage, while `cpu.max` expresses
a configured quota. `pids.current` counts cgroup tasks. The collector does
not reset high-water counters, write controllers, enumerate untrusted files,
or claim all descendants remained members after the sample. Any uncertain
read or identity drift fails closed.

`inspect_posix_custody` observes path components, device/inode, owner IDs,
mode bits, and access/default ACL xattrs. It returns only digests and counts;
raw owner IDs and ACL bytes are kept in memory only and are not logged. An
unsupported ACL xattr, symlink, path traversal, mount change, or incomplete
read refuses the observation. POSIX ACL masks affect named-user/group
permissions, so mode bits alone are not enough; the [ACL reference](https://man7.org/linux/man-pages/man5/acl.5.html)
defines the mask and default-ACL rules. This inspector does not determine
which owner/group is trusted, does not inspect every open file descriptor,
and does not create independent custody.

The Linux kernel exposes process `starttime` as field 22 of `/proc/PID/stat`;
the parser locates fields after the final closing parenthesis because the
command name can itself contain spaces and parentheses. See [`proc_pid_stat(5)`](https://www.man7.org/linux/man-pages/man5/proc_pid_stat.5.html).

### Candidate event source for owner review

The leading candidate is the **Linux Audit kernel subsystem with `auditd`**,
using an owner-reviewed, narrow ruleset for the disposable worker boundary.
Audit records have event serials that can group related records; the collector
must preserve the complete event, rule-set digest, audit daemon generation,
and kernel `lost`/backlog status. `auditctl(8)` exposes status and configuration
of the kernel auditing system and reports lost records/backlog. The runbook
must sample status before and after, require zero new lost records, detect
daemon/rule changes, and stop on queue loss or a gap in the collector's
accepted source cursor. Event serials group related records; a global serial
gap is not by itself proof of loss when rules intentionally exclude unrelated
events. Treat it as a gap only if the admitted rule set guarantees a contiguous
stream for the scoped operations. It must not reset counters or alter rules
during a session. See [`auditctl(8)`](https://man7.org/linux/man-pages/man8/auditctl.8.html)
and [Ubuntu's audit event grouping overview](https://ubuntu.com/server/docs/how-to/security/auditd/).

This is a proposal, not an approved source or a claim of completeness. Audit
rules require privileged configuration and can omit events through their
filters; rule coverage must be derived from a threat/event matrix and reviewed
against the exact kernel/build workload. Avoid capturing command arguments,
account names, or customer content; retain only event fields needed to prove
scope and actor attribution. The kernel's `lost` counter covers kernel audit
queue loss, not every failure of user-space forwarding or external persistence.
Those boundaries need separate heartbeat, sequence, and anchor evidence.

| Candidate | Strength | Limitation | Disposition |
| --- | --- | --- | --- |
| Kernel Audit + `auditd` | Kernel-origin event records and explicit status/lost/backlog counters; can cover process and filesystem syscalls selected by rule | Privileged, system-wide policy surface; rules can filter relevant activity; loss can occur in kernel queue or forwarding; record payload may expose identifiers | Preferred source proposal, pending owner/operator threat review and target-specific coverage test |
| `fanotify` | Kernel filesystem notifications and optional PID file-descriptor information on supported kernels | Scope is filesystem marks; permission mode can block processes; event queue can overflow; no proof of unrelated process/network or all filesystem behavior | Not sufficient as sole ALT-06 source; possible supplemental monitor only after review |
| `inotify` | Simple, low-privilege directory-change notification | Nonrecursive watches, queue overflow drops events, weak process attribution | Rejected as authoritative source; may be a developer convenience only |

`fanotify(7)` documents queue-overflow events and process identity limitations;
these must be treated as stop conditions, not recoverable gaps. See
[`fanotify(7)`](https://www.man7.org/linux/man-pages/man7/fanotify.7.html).

## 3. Architecture and data flow

```mermaid
flowchart LR
  P[procfs boot, PID, namespace] --> I[LinuxProcfsIdentityProvider]
  M[process mountinfo and cgroup membership] --> C[LinuxCgroupV2Observer]
  C --> CM[hashed CPU, memory, PID and OOM snapshot]
  F[no-follow filesystem path] --> FS[statvfs snapshot]
  A[ancestor directory FDs and POSIX ACL xattrs] --> ACL[local ACL observation]
  I --> D[ALT-02 identity digests]
  CM --> E[ALT-07 sanitized measurements]
  FS --> E
  ACL --> E
  K[authoritative event stream] --> X[BLOCKED: source and loss semantics]
  W[approved cgroup writes] --> Y[BLOCKED: no target/limits/admission]
  Q[contained process start/stop] --> Z[BLOCKED: no supervisor implementation]
  J[external append-only anchor] --> R[BLOCKED: no custodian/service]
```

The readers are standalone preparation code. They are not imported by the
public API or worker. Inputs are bounded ASCII kernel records and exact
absolute paths; outputs contain bounded integers and SHA-256 digests. The
existing ALT-02 `Identity` type is produced by feeding collected facts through
the existing fixture digest mapper, preserving its versioned representation.
The new resource records remain separate types because the old `Resources`
contract cannot faithfully represent both host-wide storage and cgroup CPU or
memory.

## 4. Infrastructure decision

No candidate environment was inventoried or changed during this work. The
recommendation is therefore conditional: **use an already-provisioned,
owner-controlled dedicated native Linux host or isolated Linux VM, if one
exists and can meet every gate below**. Do not create one under this mission.

| Option | Requirements / access | Security and evidence | Cost / limits | Assessment |
| --- | --- | --- | --- | --- |
| Existing dedicated Linux host with Docker Engine | Owner confirms host; Linux admin establishes a disposable service identity and delegated cgroup v2 subtree. Prefer rootless engine if it supports all required controllers | Direct Linux kernel/procfs/cgroup behavior; must be dedicated, clean, no secrets or unrelated workload. Rootful Docker daemon access is effectively privileged and must not be shared with untrusted PR jobs | Zero incremental cost only if already available. Docker rootless resource flags require cgroup v2 plus systemd; otherwise resource settings can be ignored. See [Docker rootless resource limits](https://docs.docker.com/engine/security/rootless/tips/) | Best fit if it already exists and owner can provision safely; not verified available |
| Existing dedicated Linux machine without Docker | Same as above; a systemd transient service can be evaluated for atomic containment, but implementation and unit policy still require review | Strongest direct host semantics; larger blast radius if shared or misconfigured | Zero incremental cost only if already available; no Docker dependency if cgroups/systemd are sufficient | Preferred for direct kernel qualification when existing and dedicated |
| Existing Linux VM on a provisioned KVM/QEMU/other hypervisor | Owner provides exact VM image, kernel, cgroup delegation and console/recovery access | Avoids the problematic VHDX path if it is already stored as another supported image format. Proves guest behavior only, not hypervisor or physical power-loss guarantees | Zero incremental cost only if already provisioned; guest CPU/storage metrics are virtualized | Good isolated fallback; no VHDX dependency; availability unknown |
| GitHub-hosted Linux runner | Public repository's active `ci.yml` already has an Ubuntu test job; candidate adds the read-only smoke there, with no redundant workflow. Standard public Linux runners are documented as free and use fresh VMs except the single-CPU container runner | Smoke can verify real Linux reader compatibility, procfs/cgroup-v2 visibility, controller names/depth, filesystem metadata and ACL observations. It cannot establish ancestor delegation, event completeness, effective enforcement, containment, independent anchor custody, or storage durability. See [runner selection](https://docs.github.com/en/actions/how-tos/write-workflows/choose-where-workflows-run/choose-the-runner-for-a-job) and [secure use](https://docs.github.com/en/actions/reference/security/secure-use) | Run #47581298318 on hosted Ubuntu 26.04.1 completed the read-only smoke, including cgroup-v2 and filesystem/permission observers. Its evidence is one ephemeral runner only; an operational cycle still needs separate admission | Recommended for free compatibility and read-only adapter checks only; not an ALT-06 operational target |
| Self-hosted Linux runner | Admin registration, runner token, outbound connectivity, lifecycle automation and isolated clean machine | GitHub warns self-hosted runners do not guarantee fresh ephemeral VMs and public-repository PRs can compromise the runner. See [secure use](https://docs.github.com/en/actions/reference/security/secure-use) | Hardware may already exist, but registration and maintenance have real operational cost | Not recommended for this public repository's untrusted PR workflows |
| Native dual boot / new VM / new Linux install | Boot, disk, hypervisor, or OS changes | High blast radius and changes the host; outside authorization | May create cost or recovery burden | Prohibited in this mission |

### Minimum target requirements

1. Native Linux or a dedicated Linux guest with a recorded kernel, architecture,
   boot ID digest, mount namespace, filesystem and exact image/runtime digest.
2. Unified cgroup v2 mount; systemd or another reviewed manager; `cpu`,
   `memory`, and `pids` controllers available and delegated through the full
   parent hierarchy. Resource values and all inherited parent limits must be
   captured before any cycle.
3. Dedicated unprivileged worker identity; independent supervisor/custodian
   identity; no credentials, customer data, shared writable mounts, Docker
   socket access, or unrelated jobs in the worker boundary.
4. A local filesystem with verified no-follow path traversal, ACL inspection,
   flush/fsync behavior, and the required anchor reconciliation semantics.
   Network filesystems and unknown mount options block qualification until
   separately reviewed.
5. An independently administered append-only anchor service or ledger,
   tested from the admitted target. No signing key or delete permission is
   available to the workload.
6. A selected event source with explicit coverage and a measurable loss/gap
   counter. Inotify is insufficient as the sole authoritative source: its
   queue can overflow/drop events and directory watches are not recursive.
   See [`inotify(7)`](https://www.man7.org/linux/man-pages/man7/inotify.7.html).
7. Explicit numeric resource ceilings and a separate written admission for
   the one-cycle smoke test. No value is proposed here.

## 5. Independent anchor custody design

### Authority and storage

Keep the external anchor on a control-plane machine or owner-controlled
append-only service separate from the Linux target and its backup volume. The
anchor service owner controls retention and signing keys. The runtime identity
may append and read/reconcile a session but may not delete, rewrite history,
reset a sequence, or create another session using an invalidated nonce. The
worker itself receives no anchor credentials; a small supervisor can make
only narrowly authenticated append/read requests.

No external service is selected, configured, or contacted by this candidate.
An owner-operated local service on a separate existing host is acceptable if
it has independent storage and an auditable custodian identity. A cloud service
would require separate no-cost, permission, retention, and threat-model review;
no paid dependency is assumed.

### Versioned record and mutation rules

The external entry binds the existing `JournalAnchor` fields plus:

- anchor schema version and project/mission namespace;
- fresh random session nonce and environment-generation digest;
- monotonically increasing anchor sequence;
- journal directory identity, header digest, record count, and chain-tail
  digest;
- previous external sequence and digest;
- intent/terminal state and idempotency key; and
- custodian signature or authenticated service receipt with immutable record
  ID/version.

Append is compare-and-swap against the expected previous sequence/digest.
Idempotency keys are unique within a session and cannot be reused with a
different payload. The external service retains invalidation/tombstone entries
so a closed, failed, or ambiguous session nonce can never be reopened. The
runner cannot supply its own replacement public key or choose a lower
sequence.

### Rollback, substitution, and uncertain persistence

On start/recovery, compare the complete local journal anchor to the latest
external entry. Reject a lower record count/sequence, changed header, changed
tail at the same sequence, changed directory identity, unknown nonce, missing
history, or conflicting external head. Local journal structure is not a
substitute for this comparison.

For a new record, first persist the local record through the journal's
write/flush/fsync protocol; then submit its exact resulting anchor with
compare-and-swap and idempotency key. If the external request times out, query
that key and expected version. Retry only if the service proves the operation
was absent and the expected predecessor is still current. If persistence at
either side is uncertain, freeze the writer/session and preserve both states
for a custodian. Never repair by overwriting the local journal or resetting
the remote sequence. Recovery creates a new nonce only after reconciliation
and explicit operator sign-off.

This ordering prevents the remote service from acknowledging an unflushed
local record, but cannot prove power-loss durability of the target's storage.
That requires a separately admitted crash/power-loss test on the target.

## 6. Executable review protocol ALT-06

This is a manually controlled runbook, not a campaign executor. Commands and
adapter calls below are reviewable instructions for a later admitted host;
they were not run in this preparation. All output must be minimized and
redacted. Retain hashes and aggregate results, not raw process/user identifiers.

### 6.1 Prerequisites and exact candidate

Before admission, the operator records:

- exact Git SHA and tree, clean worktree, artifact/image digest, protocol
  version, lockfile digest, Python/runtime version, and independent reviewer;
- selected host/VM, hardware/virtualization boundary, kernel, architecture,
  boot UUID digest, `systemd` version, mount IDs, filesystem type/options,
  and current time source;
- worker/supervisor/custodian identities and namespace digests;
- cgroup v2 membership and all parent controllers, `cpu.max`, `memory.max`,
  `pids.max`, parent limits, and delegation owner; and
- external anchor address/name, custodian, authenticated identity, retention,
  compare-and-swap semantics, prior head, and a successful read-only query.

If any item is absent, contradictory, or cannot be captured without exposing
secrets, status is **BLOCKED**. Do not infer it from a fixture, Docker flag,
or prior receipt. No target values or limits are filled in by this document.

### 6.2 Environment identity and custody preflight

1. Verify the operator-approved host fingerprint and exact SHA/tree through an
   independent channel; do not accept an identity supplied only by the worker.
2. Inspect procfs boot/PID/namespace and storage identity with
   `LinuxProcfsIdentityProvider(daemon_pid, supervisor_pid, storage_root)`.
   Re-read and require stable values. Record only the returned digests.
3. Run `inspect_posix_custody(storage_root, deadline_ns)` and require all
   path components to be readable without symlinks or mount drift. Independently
   review raw ACLs/owners on the host; the adapter's digest is not a trust
   decision.
4. Read the external anchor head, confirm the session nonce has never existed,
   and retain signed receipt ID/version plus expected predecessor. Do not
   create a new anchor until admission.
5. Verify the worker cannot read secrets, host sockets, Docker socket, external
   network, or writable paths outside its dedicated cgroup and data directory.

### 6.3 Linux protections

1. Confirm the unified cgroup-v2 mount and target PID membership with
   `LinuxCgroupV2Observer(target_pid).observe(deadline_ns)`.
2. Independently verify the target is in the expected cgroup and that CPU,
   memory, and PID controllers are available at each relevant ancestor. A
   readable leaf file is not proof that its limit is effective.
3. Verify enforcement using a target-specific, owner-approved negative test
   only after admission. Capture configured and observed values, kernel
   rejection/OOM counters, and the parent hierarchy. Never change ceilings
   during an admitted session.
4. Verify process containment through the selected supervisor. New work must
   enter the cgroup before executing untrusted payload. Obtain stable process
   handles (pidfd where supported) and prove the entire process subtree is
   empty after stop. A PID list alone is vulnerable to reuse; see
   [`pidfd_open(2)`](https://www.man7.org/linux/man-pages/man2/pidfd_open.2.html).
5. Verify event-source continuity and its loss counter from before the first
   operation through terminal cleanup. Any queue overflow, audit loss, cursor
   gap, watch replacement, source restart, or unclassified event stops the run.
   If Audit is admitted, preserve the same ruleset digest and event serial
   range; query status read-only and do not reset the `lost` counter.

### 6.4 Stop conditions

Stop immediately and classify **FAIL** if a protection is bypassed, a process
escapes its cgroup, a prohibited write/network request succeeds, evidence is
modified, the external anchor conflicts, or an unauthorized side effect is
observed. Stop and classify **BLOCKED** if a prerequisite cannot be proven
before the first cycle. During a run, stop and classify **FAIL** on identity or
generation drift, event loss/gap, uncertain fsync/anchor result, unexpected
OOM/limit event, resource ceiling breach, evidence mismatch, or non-empty
process tree after cleanup. Preserve the first failure and do not retry in the
same session.

### 6.5 One-cycle smoke test

Only after separate explicit admission, execute one no-network synthetic
no-op in a newly created, disposable cgroup. Use no customer data, secrets,
commercial provider, real build payload, or external side effect. Record the
pre-run anchor, intent, process identity, events, cgroup sample, local journal
fsync result, post-run cgroup sample, cleanup proof, terminal journal anchor,
and external compare-and-swap receipt. Require zero unexplained events and an
empty cgroup before reporting the smoke result.

### 6.6 Optional campaign of at most 30 cycles

This phase requires a second, explicit admission after the smoke report has
been reviewed. Hard cap is 30 sequential synthetic cycles, one at a time, in a
fresh bounded session. A cycle gets a unique deterministic cycle index and
idempotency key; no automatic retry or resume is allowed. The approved
resource ceilings and event source are frozen for the entire run. Stop on the
first stop condition. Do not expand the cap or convert it to parallel jobs.

### 6.7 Recovery after failure

1. Freeze the session and stop admission of new work. Do not reuse its nonce.
2. Preserve the local journal, receipt hashes, external anchor history, exact
   host/boot identity digests, and sanitized supervisor output read-only.
3. Ask the independent custodian to compare the expected CAS predecessor,
   idempotency key, and remote head. Do not reset either store.
4. Reconcile uncertain local fsync or remote timeout as **unknown** unless a
   durable receipt proves the outcome. Never infer success from a client
   timeout or a structurally valid journal.
5. A new session requires a fresh nonce/generation, reviewed cleanup, and
   operator sign-off. No code path resumes a failed session.

### 6.8 Required evidence package

- exact candidate SHA/tree and protocol version; image/runtime and dependency
  digests; signatures from the independent reviewer;
- sanitized host/kernel/cgroup/storage identity digests and capture times;
- cgroup parent hierarchy, controller availability, configured ceilings and
  measured values before/during/after;
- event source/version, cursor range, dropped/lost counters and proof of
  continuous collection;
- local journal schema/header/tail/count, fsync outcomes, external anchor
  sequence/CAS receipt IDs, and recovery reconciliation;
- process-start/stop and empty-subtree proof, cleanup durations, and any
  failed attempts; and
- a signed PASS/FAIL/BLOCKED decision, exact scope, limitations, reviewer,
  operator, and no-release statement.

Do not include raw PIDs, usernames, secrets, command arguments, customer
payloads, environment dumps, or unredacted ACL entries. Keep the source
evidence under owner-approved retention and access control.

### 6.9 Objective result rules

| Result | Rule |
| --- | --- |
| **PASS — scoped ALT-06 evidence only** | Exact candidate and environment are admitted; all required collectors and protections are verified on the target; anchor history is reconciled; every admitted cycle terminates with zero unexplained loss, escape, persistence ambiguity, or cleanup residue; reviewer signs the exact evidence package. This is not production acceptance or release. |
| **FAIL** | A protection, integrity, continuity, limit, identity, cleanup, or recovery criterion is violated; retain evidence and freeze the session. |
| **BLOCKED** | Admission, environment, controller delegation, event source, anchor, owner-approved limits, independent review, or required evidence is missing/ambiguous; no operational claim is made. |

## Hosted Linux evidence — PR #136 initial exact head

The first official run for `f4211ab6170c1a7206fce3eca6d5e9e1e65666ff` was
[Python API CI #47571947395](https://github.com/GustavoMFDS/MirrorMind/actions/runs/47571947395),
test job `145836559582`. Runner reported Ubuntu 26.04.1 (`ubuntu-26.04`) and
Python 3.11.18. Checkout, lock verification, hashed dependency installation,
editable package installation, and `pip check` succeeded. The smoke exited 2
with this sanitized report:

```json
{"checks":{"identity_observation":true,"procfs_available":true},"failure_class":"RuntimeError","host_reads_performed":true,"operational_controls":{"event_collection":"not_implemented","independent_anchor":"not_configured","operational_acceptance":"not_run","process_containment":"not_verified","resource_enforcement":"not_verified"},"reason_code":"read_only_observer_unavailable","result":"BLOCKED","schema_version":1,"scope":"read_only_linux_adapter_smoke"}
```

The source sets the cgroup stage immediately after identity; no cgroup output
was present, so the failing call was `LinuxCgroupV2Observer.observe`. The
emitted report did not contain an errno or an internal stage, and the exact
kernel/filesystem cause is therefore **unknown** at this checkpoint. The
workflow was scheduled, provisioned a hosted runner and reached the failing
test step; logs provide no billing-failure evidence. Ruff, coverage and
artifact upload were skipped because the required smoke step failed; the
Python 3.12/3.13 compatibility jobs and the other observed workflows
succeeded. This is a failing required-check result, not a Linux PASS.

The local follow-up adds `LinuxCgroupObservationError`, whose reason codes
contain only a reviewed cgroup pseudo-file name and symbolic errno (or fixed
parser categories), plus smoke-level `failure_stage`. It never exposes
exception messages or paths. `test_cgroup_read_error_uses_redacted_attribute_and_errno_code`
and `test_linux_smoke_reports_safe_cgroup_failure_stage` exercise synthetic
permission errors. They prove redaction and stage propagation only; they do
not reproduce the hosted environment. Run the next exact-head workflow and
use its safe code to decide whether a code defect exists or the runner lacks
a required observation. Keep exit 2 for unavailable required evidence; do
not weaken the workflow or attribute the issue to billing without evidence.

The reviewed evidence map tracks the two synthetic regressions as MM-BALT-006 and MM-BALT-007; each claim states that it does not reproduce the hosted runner condition.

## Follow-up hosted Linux evidence — PR #136 code head `554d5cf`

### Diagnostic, reproduction and correction

The first hosted run for initial head `f4211ab` failed closed with
`read_only_observer_unavailable`; it did not report an errno or stage. The
follow-up diagnostic run for `f455129` reported only
`cgroup_observation_rejected`. The next diagnostic run
[#47580290235](https://github.com/GustavoMFDS/MirrorMind/actions/runs/47580290235)
for `26e8c76` reported `cgroup_cpu_stats_invalid` at
`cgroup_v2_observation`.

The exact runner `cpu.stat` row was not included in the sanitized report. Local
red/green reproduction showed `_parse_key_values` rejected the bounded key
`core_sched.force_idle_usec`, which Linux cgroup-v2 can emit when core
scheduling statistics are enabled ([kernel source](https://code.googlesource.com/linux/torvalds/linux/%2B/f24ba334afafc70c3149e9db9c0cf8ecc6d52a09/kernel/cgroup/rstat.c)).
The parser now accepts at most one bounded namespace separator and continues to
reject malformed or multi-dot names. Duplicate keys and 63-bit counter bounds
are unchanged. Regression
[`test_cgroup_stats_accept_namespaced_kernel_keys_and_reject_bad_names`](../../../tests/unit/test_b06_alt06_linux.py)
reproduces the parser failure and checks malformed forms. This establishes the
code defect and safe grammar correction, not the exact raw row observed on the
runner.

The reviewed evidence map records this regression as `MM-BALT-008` and cites
the top-level pytest function
`test_cgroup_stats_accept_namespaced_kernel_keys_and_reject_bad_names`.
It proves bounded acceptance and rejection behavior on synthetic input; it does
not establish byte-level equivalence with the hosted runner row or general
compatibility across Linux kernels.

### Corrected hosted smoke

Official [Python API CI run #47581298318](https://github.com/GustavoMFDS/MirrorMind/actions/runs/47581298318)
ran on hosted Ubuntu 26.04.1 / Python 3.11.18. The smoke output was
`PASS_READ_ONLY_PREFLIGHT`: identity/procfs observation succeeded, cgroup-v2
membership was stable, required `cpu`, `memory` and `pids` controllers were
present, and filesystem and path-permission metadata were read. The report's
operational-control fields remained not implemented, not configured, not
verified or not run. Runner IDs, paths, ACL rows and raw capacity values are
not copied into this record.

The Python 3.11, 3.12 and 3.13 CI jobs each passed 2,759 tests, skipped 30
Windows Job Object tests for platform reasons, and emitted one warning. Ruff,
coverage and artifact upload completed in the 3.11 job. All applicable checks
succeeded; `deploy` and `release-rehearsal` were conditionally skipped. The
exact-head local receipt on `554d5cf` records 2,789 tests, zero skips and all
ten checks; its SHA-256 is
`0DE836997458C0D6BBA4EA41C7102E2967024A74D304EDD42BD2749C3C944B99`. Local
and hosted evidence remain distinct and SHA-bound.

This hosted PASS is limited to a read-only smoke on one ephemeral public runner.
It does not prove that every cgroup-v2 kernel exposes the same stat keys, that
limits are effective through ancestors, or that any write, event, process,
custody, recovery or operational contract works. B-06 operational acceptance
remains blocked.

## 7. Verification, security, and maintenance

### Reproduce offline evidence

From the repository root in an already provisioned development environment:

```powershell
python -m pytest -q tests/unit/test_b06_alt06_linux.py
python -m ruff check scripts/prepare_b06_alt06_linux.py scripts/run_b06_alt06_linux_smoke.py tests/unit/test_b06_alt06_linux.py
python -m scripts.run_b06_alt06_linux_smoke
```

The smoke command is read-only and unprivileged. Windows returns `BLOCKED`
before probing the host. On Linux it calls only the existing identity, cgroup,
filesystem, regular-file, and ACL readers; no cgroup write, process launch,
socket, network request, audit rule, or temporary file is used. The existing
`.github/workflows/ci.yml` Python 3.11 Ubuntu job invokes the same command after
dependency setup. Its full pytest step already runs the parser regressions.
The first hosted run is documented below; do not conflate it with the local gate.

`main()` in the smoke script checks the platform before touching Linux paths,
then checks the caller's effective UID before starting any observer. Root is
refused after that single UID read; the report sets
`host_reads_performed=true` but leaves `checks` empty. An unprivileged Linux
run passes one shared monotonic deadline through the existing adapters.
`_emit()` writes one compact JSON object to stdout and returns the process exit
code; it creates no report file and uses no network. The report includes only
booleans, bounded controller names, numeric capacity/size/count values, a
trust classification, stable reason codes and exception class names. The
diagnostic descendant also emits a fixed stage and an allow-listed error code;
it never serializes exception messages. The original f4211ab smoke run predates
those fields. Reports never serialize identity objects, PIDs, boot IDs,
namespaces, UIDs, GIDs, paths or ACL entries.

| Result | Exit | Meaning |
| --- | ---: | --- |
| `PASS_READ_ONLY_PREFLIGHT` | 0 | All observers returned and `cpu`, `memory`, and `pids` appeared in the target leaf's controller list. No enforcement or operational acceptance follows. |
| `FAIL` | 1 | An observer rejected malformed or unstable input, or its shared deadline expired. Preserve the reason code and exception class; do not retry inside this command. |
| `BLOCKED` | 2 | Non-Linux platform, missing effective-identity API, root caller, missing procfs, unavailable observer, or missing required controller. No operational claim follows. |

The `test_linux_smoke_blocks_other_platforms_before_host_probes` regression
proves the Windows exit path performs no host probe. The
`test_linux_smoke_root_guard_records_identity_probe_only` regression proves
root is refused before any adapter probe and reports the single effective-UID
read accurately. Neither executes Linux procfs, cgroupfs, filesystem or ACL
readers.

The regression selectors are `test_proc_stat_starttime_uses_final_parenthesis_and_field_22`,
`test_mountinfo_decodes_paths_and_selects_most_specific_mount`,
`test_unified_cgroup_requires_one_safe_v2_membership`,
`test_cgroup_counters_parse_limits_without_claiming_enforcement`,
`test_posix_acl_xattr_decodes_base_acl_and_named_entry_mask`, and the
parameterized malformed-input tests. They prove bounded parsing, canonical
identity/mount selection, ACL format validation, and fail-closed platform/path
guards. They do **not** execute Linux procfs, cgroupfs, ACL syscalls, event
collection, enforcement, process cleanup, durability, or external custody.

The starting candidate's exact-head gate passed **2,776 tests, zero skips and
10/10 checks** in 363.37 seconds. Receipt
`results/local-quality-gate-11cfdf86341535bf6a3b3f9ddfdcf32d0fd81dd1-b06-alt06-prep.json`
has SHA-256 `E05CF24825F1D72EFF209569F4F51E7809904BDC0BCD301E31E4C881F3D3CCFF`;
the old `a10a4d15` receipt remains unchanged and separately hashed above. After
adding controller parsing and both smoke platform guards, the focused ALT-03 +
ALT-06 suite reported **59 passed, zero skipped**. The
`test_linux_smoke_blocks_other_platforms_before_host_probes` regression proves
the Windows path returns `BLOCKED` before the effective-identity probe and
marks `host_reads_performed=false`; it does not validate Linux behavior. These
results are not Linux execution or hosted CI. The final smoke-preparation
descendant requires its own exact-head local gate receipt.

### Failure behavior and limitations

Live methods require Linux and refuse unsupported platforms. Reads are bounded
and sanitize I/O/parser failures; target PID reuse, cgroup membership drift,
mount replacement, malformed kernel values, symlinks, or deadline expiry
refuse the sample. The deadline is checked around blocking OS calls; it cannot
preempt a kernel/filesystem read that itself blocks. An operator must use a
disposable target and independently bound the overall protocol.

The adapters are measurement surfaces only. The current work has not observed
one real Linux host, proved effective parent/child cgroup limits, selected an
event source, killed a process tree, tested power-loss behavior, or contacted
an anchor. No capability ledger change is appropriate because no API or
user-facing capability is exposed.

### Learning and investigation

1. Explain why `/proc/PID/stat` parsing must find the last `)` before counting
   to field 22. Break the test by using the first `)` and observe the failure.
2. Use the mountinfo fixture to show how the most-specific mount ID prevents a
   storage path from being bound to its parent filesystem.
3. Compare `cpu.max` with `cpu.stat`; identify which is configuration and
   which is accumulated use. Explain why neither alone proves a parent limit.
4. Add an invalid ACL mask/order fixture and show which invariant rejects it.
5. Describe what evidence a remote CAS anchor adds over a local hash chain,
   and why an unknown write result must freeze rather than reset the sequence.
6. Reproduce a cgroup pseudo-file EACCES with a monkeypatch and confirm that
   the smoke reports only an allow-listed file/errno and stage. Compare that
   synthetic result with the first hosted run, which lacked this diagnostic;
   do not claim the mock explains the runner failure.

### Maintenance and next steps

Any future live test must run only after target admission and must not add
host writes to unit tests. Keep parsers pure and bounded; add a test for every
new accepted kernel format. Any new resource field requires a versioned
contract rather than overloading ALT-02 `Resources`. Replace a blocked adapter
only with a real kernel-backed implementation and exact-target evidence;
never remove the blocked behavior to make a test pass.

### Bounded execution of the read-only smoke

PR #136 REV-136-002 moves the existing Linux readers behind a one-shot helper
process. `main()` performs only platform/effective-UID admission checks and
creates `_LinuxSmokeSession`; its `run()` method makes a random 128-bit
session token, creates a strict JSON request, and calls the existing
`prepare_b06_direct_executor._bounded_process`. The command is fixed to the
current Python executable, isolated mode, bytecode suppression, and a short
bootstrap that imports this repository's worker entrypoint. The child cannot
choose a command or request a retry. The helper's request validator rejects
duplicate JSON keys, unknown fields, non-hex tokens, excessive bytes and an
expired monotonic deadline before any observer runs.

`_worker_main()` calls `_collect_observations(deadline_ns)`, which contains
the same read-only identity, cgroup-v2, filesystem, file metadata and custody
observers described above. It emits one JSON line with protocol version,
session token, helper PID, shared deadline, observation exit code and sanitized
report. The parent caps stdout at 64 KiB, stderr at the executor's existing
bound, rejects partial/multiple frames, duplicate keys, unrecognized report
fields, unsafe controller names and any report that could carry raw paths or
identifiers. A `PASS_READ_ONLY_PREFLIGHT` also requires every expected observer
field, the fixed scope note, and `host_reads_performed=true`; the deadline is
checked again after complete parsing and validation. On Linux the helper PID
must match the owned direct child PID. The
worker command is fixed and its observed call graph does not create processes.
No process-group kill is used; termination targets only the process object the
parent launched.

| Clock/state | Contract | Observable result |
| --- | --- | --- |
| Evidence acceptance | Parent rejects a report at or after its absolute `time.monotonic_ns()` deadline, checking after complete frame decoding and schema validation | Late report is not emitted as accepted |
| Supervisor wait | `_bounded_process` uses the same absolute deadline; it does not extend it when launch starts | Deadline refusal is terminal; no retry |
| Process termination | On refusal, executor attempts to terminate its owned child/job; Linux helper cleanup waits at most 1 second | If termination was attempted but exit is not confirmed, return `BLOCKED` |
| Pipe cleanup | Three pipe threads each receive a bounded 0.1-second join after termination | A live reader means ownership is uncertain and recovery is required |
| Recovery | Every session transitions from `ready` to `completed` or `invalidated`; a terminal session cannot run again | No automatic restart can reuse the prior token or evidence |

The parent emits `host_reads_performed: null` for helper errors because
observers may have read host state before a timeout or malformed response.
This unknown value must not be interpreted as false. Exit 0 means a valid
read-only preflight passed; exit 1 means a completed read was refused or failed;
exit 2 means the result is blocked or not trustworthy. All outcomes remain
preflight only.

The OS may delay process creation, signal delivery, or reaping. In particular,
a SIGKILL does not make Linux guarantee immediate exit for a process stuck in
uninterruptible kernel sleep. The one-second wait and pipe joins are bounded
supervisor attempts, not a hard wall-clock guarantee. If the child or its pipe
owners cannot be confirmed gone, the smoke returns `BLOCKED`, marks recovery
required and invalidates the session; an operator must inspect/recover the
environment before starting another smoke. This does not contain a real
qualification workload, establish resource enforcement, or clear B-06.

Focused regressions use isolated controlled Python children:

- `tests/unit/test_b06_alt06_linux.py::test_linux_smoke_supervisor_accepts_bound_helper_result_and_is_one_shot`
- `tests/unit/test_b06_alt06_linux.py::test_linux_smoke_supervisor_rejects_late_or_missing_result_and_reaps_child`
- `tests/unit/test_b06_alt06_linux.py::test_linux_smoke_supervisor_rejects_untrusted_helper_responses`
- `tests/unit/test_b06_alt06_linux.py::test_linux_smoke_supervisor_rejects_response_validated_at_deadline`
- `tests/unit/test_b06_alt06_linux.py::test_linux_smoke_worker_rejects_malformed_or_oversized_request_before_observation`
- `tests/unit/test_b06_alt06_linux.py::test_linux_smoke_supervisor_blocks_uncertain_cleanup_without_retry`
- `tests/unit/test_b06_alt06_linux.py::test_linux_smoke_worker_binds_response_to_request_and_helper_process`
- `tests/unit/test_b06_direct_executor.py::test_bounded_process_uses_absolute_deadline_and_reports_cleanup`

Run `python -m pytest -q tests/unit/test_b06_alt06_linux.py tests/unit/test_b06_direct_executor.py`
to reproduce the protocol tests. They do not hang the kernel, run a Linux
observer in CI tests, or prove behavior on a Linux host. A platform check of
the fixed bootstrap on Windows only proves it imports and refuses before Linux
reads; Linux runner validation must be performed on the exact published head
and remains separate from B-06 operational acceptance.

## 8. Primary references

- [Linux cgroup v2 kernel documentation](https://docs.kernel.org/admin-guide/cgroup-v2.html)
- [Linux `/proc/PID/stat` manual](https://www.man7.org/linux/man-pages/man5/proc_pid_stat.5.html)
- [Linux POSIX ACL manual](https://man7.org/linux/man-pages/man5/acl.5.html)
- [Linux inotify manual and limitations](https://www.man7.org/linux/man-pages/man7/inotify.7.html)
- [Linux pidfd manual](https://www.man7.org/linux/man-pages/man2/pidfd_open.2.html)
- [Linux Audit control manual](https://man7.org/linux/man-pages/man8/auditctl.8.html)
- [Linux fanotify manual](https://www.man7.org/linux/man-pages/man7/fanotify.7.html)
- [Ubuntu audit event grouping overview](https://ubuntu.com/server/docs/how-to/security/auditd/)
- [Docker rootless resource-control requirements](https://docs.docker.com/engine/security/rootless/tips/)
- [GitHub runner selection](https://docs.github.com/en/actions/how-tos/write-workflows/choose-where-workflows-run/choose-the-runner-for-a-job)
- [GitHub secure use of self-hosted runners](https://docs.github.com/en/actions/reference/security/secure-use)

## PR #136 bounded Linux reads — cooperative deadline limitation

This section describes reader-local deadline checks. The integrated smoke now
runs those observers in a supervised helper through the existing bounded
executor; parent acceptance, supervisor wait, process termination and cleanup
are separate as described in the [smoke helper contract](B06_ALT06_OPERATIONAL_READINESS.md#bounded-execution-of-the-read-only-smoke).
The helper bounds the parent's wait attempt but cannot guarantee a hard syscall
deadline or immediate Linux process exit.

The follow-up audit passes a monotonic deadline into path and descriptor reads. `O_NONBLOCK | O_NOFOLLOW | O_CLOEXEC`, a regular-file check, and before/after time checks prevent FIFO wait semantics, final-component symlink substitution, and acceptance of bytes returned after the deadline. Regressions are `test_linux_reader_rejects_bytes_returned_after_deadline`, `test_linux_virtual_file_reads_use_nonblocking_descriptors`, `test_linux_text_reader_rejects_nonregular_path_before_read`, and `test_linux_file_observer_uses_nonblocking_open_before_type_check` in `tests/unit/test_b06_alt06_linux.py`. Python cannot cancel a synchronous `open`, `fstat`, `read`, or `fstatvfs` already blocked in the kernel; these readers therefore do not establish a hard execution-time bound or operational readiness. See the [PR #136 audit record](PR136_AUDIT_CORRECTIONS.md).
