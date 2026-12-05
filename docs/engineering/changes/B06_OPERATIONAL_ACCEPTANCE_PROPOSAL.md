# B-06 ? operational acceptance decision protocol

**Status: proposed, not approved.** Base `39a48d9b31bc14b8616f4e152cdf781ba1bc9443`. M3 local synthetic engineering and preliminary M4-03 compatibility are integrated. M3-05 operational acceptance, final M4-03 acceptance, and B-06 remain open. PR #135 is a separate draft with incomplete official CI; no dependency on its candidate. This document does not authorize spending, installation, deployment, live credentials, external data, new endpoints, release or a change to any cap.

## 1. Two distinct acceptance levels

A. **Recommended next step: isolated synthetic qualification.** One owner-controlled single-host environment, fictional inputs only, one sequential fixed worker, optional ledger explicitly enabled, no externally accessible service, no commercial provider, no production identity or customer data. Existing local code can be exercised within its limits. An approved and measured qualification can establish environment-specific experimental evidence only; B-06 stays open.

B. **Operational acceptance:** separately approved target service and operator, real identity lifecycle, authenticated tenant boundaries across every route and store, reviewed infrastructure, enforceable budgets, monitoring and recovery, approved sources and provider if included, license/release review, named workload and accepted SLOs. This needs implementation and independent review beyond A. Do not conflate the two or use synthetic qualification as a release gate substitute.

## 2. Current baseline and proposed synthetic qualification profile

The proposal below is deliberately narrow. Values are recommendations for a later owner decision, not accepted SLOs, not measurements and not production defaults. Do not run a campaign until the owner accepts its profile and evidence plan. No new environment is provisioned by this document.

| Dimension | Current source-backed limit | Proposed qualification |
| --- | --- | --- |
| Execution | One running job, fixed retail.synthetic_decision.v1 | One supervisor, four fictional submitters, four owners in two fictional tenants |
| Capacity | 32 total jobs, 8 per owner | 16 jobs per fresh isolated campaign store, four per owner; never exceed hard limits |
| Payload | 4096 input bytes, 262144 result bytes | Existing validation unchanged |
| Time | 120000 ms job deadline, 45000 ms lease, 30000 ms execution, two attempts | Existing caps unchanged; no timeout increases |
| Storage | Schema v4, 2-second backup contention refusal | Local encrypted-at-rest volume and OS ACLs proposed; new-path backup/restore only |
| Host | No approved target | Propose an existing dedicated single-host test environment, OS/build/CPU/RAM/filesystem/free-space inventory required; target hardware still unselected |
| Provider | No approved live provider | Zero live calls, input/output tokens and paid spend; no network dependency |
| Data | Fictional retail jobs only | No UCI reread, Census acquisition or other real source; no WorldKernel service |

Source: [durable jobs](../../../src/mirrormind/api/durable_jobs.py), [local budgets](../../../src/mirrormind/api/local_budgets.py), [measurement protocol](M3_05_LOCAL_SYNTHETIC_JOB_MEASUREMENT.md). The existing measurement harness does not automatically enable the ledger or provide aggregate process-tree memory. A later separately reviewed harness change is required before claiming the full qualification profile. Do not infer a resource quota from an observed peak.

## 3. Budget and accounting decision

Keep the existing immutable store-bound synthetic policy: exact owner `(issuer, subject, tenant)` and tenant `(issuer, tenant)`, lifetime of that store, no clock reset. Reserve before dispatch in the same transaction, settle verified counters, conservatively forfeit uncertain running attempts, release only work known not to have started, and reserve again for retries. No client can increase policy caps. Persist policy version, refuse mismatch, keep logs free of sensitive identities/payloads. Restore must retain reservations, settled totals and fences.

For the proposed 16-job qualification, each fixed request uses one replication (9 runs, 252 transitions); two attempts per job bound reservations at 18 runs, 504 transitions and 60000 wall-ms. Proposed explicit local policy vector for the campaign: owner (four jobs, two attempts) 72 runs, 2016 transitions, 240000 wall-ms; tenant (eight jobs, two attempts) 144 runs, 4032 transitions, 480000 wall-ms. In both scopes model_calls, input_tokens and output_tokens are zero. These are arithmetic proposal caps, not measured usage, and apply only to this fictional campaign. Confirm the actual reservation vector against the code before freezing a future protocol; any mismatch blocks execution rather than increasing limits. Separate negative quota tests must force denial below the cap, test concurrent owner/tenant contention, duplicate idempotency, timeout, cancel and uncertain retry; these are not successful-job throughput samples. No calendar reset, fake provider usage, monetary conversion or production quota is implied. Live provider and billing remain B-05; production accounting periods, authenticated usage, refund/error semantics and policy rotation need separate approval.

## 4. Pre-registered measurement and failure gates (proposal)

Freeze exact candidate/tree, environment, locked dependency inventory/provenance, fixture/seed schedule, policy version, sample count, metrics and thresholds before any qualification run. Three distinct fresh 16-job cohorts on the same target, no best-of selection, no discarding failures; report per-cohort and combined descriptive statistics, including denominators and nearest-rank p50/p95/max. Stop after an integrity or isolation failure. A missing required metric is NOT_MEASURED, never zero or PASS. Do not claim statistical population tail guarantees from 48 jobs.

| Gate | Proposed criterion (not yet accepted) | Evidence required |
| --- | --- | --- |
| Functional integrity | 16/16 valid terminal successes per normal cohort; no unaccounted job, duplicate terminal result or unexpected retry | Canonical input/result digests, state counts, fenced attempts, semantic health |
| Admission | p95 <= 250 ms under four submitters | Monotonic submit latency, all attempts including rejections |
| Completion | p95 <= 60 s, max <= 120 s including queue | Submission-to-terminal samples, one sequential worker; distinguish timeouts |
| Throughput | >= 0.25 completed jobs/s over measured worker drain | Start/end and success/failure counts; no extrapolation |
| Resources | Candidate ceiling: aggregate process-tree peak <= 512 MiB; enforceable CPU/memory/disk limits must be selected for target before run | Valid aggregate OS measurement and configured limits; current child RSS is not aggregate, CPU time is not CPU quota |
| Backup contention | Refusal <= existing 2 s bound, no installed destination, unchanged source | Monotonic duration, source hash and destination check |
| Fault recovery | No partial or stale result; valid recovery within 90 s of confirmed loss under approved fault case | Actual controlled subprocess termination of a synthetic worker, lease/generation evidence, terminal outcome and elapsed wall time; synthetic clock advance alone insufficient |
| Budget integrity | Zero unreserved usage, no owner/tenant overspend, zero live model counters | Persisted ledger totals before/after recovery; distinct denial tests |
| Isolation | Zero unauthorized reads/writes/dispatch, external egress or secret sentinel leakage in declared probes | Negative authorization tests, host-level egress and file ACL evidence, redacted output inspection |

Prior local 16-job samples are descriptive and SHA-specific. They did not establish this profile or an accepted SLO. The proposed numbers intentionally leave headroom but are not a hardware recommendation or guarantee. If any criterion fails, retain results and classify the gap; no threshold changes after seeing results. Any revised campaign requires a new protocol and owner decision.

## 5. Threat model and operating boundaries

Assets: job inputs/results, issuer-subject-tenant identity, budgets, state/lease fences, backups, signing keys, audit and release integrity. Threats: unauthorized cross-tenant access, stale or forged grants, replay, budget race, invalid worker result, abandoned worker, malicious input, local file tampering, sensitive logging, restore rollback, dependency substitution and unreviewed release. Current trusted fixed worker is not hostile-code isolation; local process cleanup does not establish egress control or hard memory/CPU quotas. Require reviewed dedicated service identity, deny-by-default ACL and egress, bounded resource sandbox, validated artifact provenance, controlled operator access and separate backup/key custody. No real issuer, revocation, public job route or production tenant storage is approved. G-04/B-03 independent authority remains separate; local backup hashes cannot prove external currentness.

## 6. Monitoring, backup and incident policy (proposed)

For synthetic qualification only, use local access-controlled aggregate events and health. Propose 7-day log retention, 7 daily encrypted backup copies, daily backup interval (candidate RPO 24 h), restore drill RTO <= 60 min. No off-host transfer until the owner approves destination, encryption and key custody, ACLs, retention/deletion and data classification. Real identities must never be exported in a diagnostic. Backups do contain identity columns; hashes are not encryption or authenticated provenance. Production RPO/RTO and retention are separate decisions; a daily local copy does not establish disaster recovery. Record validated restore to a new path, semantic health, quotas, job/result digests, ledger and fence consistency. Keep source unchanged; quarantine invalid copies. On isolation, integrity or budget failure stop admission, preserve minimized evidence, revoke affected access if authorized, assess scope, and restore only after operator approval. A failed backup/restore or missing key never becomes PASS. See [local operations](M3_04_REDACTED_OPERATIONS_AND_RECOVERY.md).

## 7. Owner decision and evidence matrix

| Decision | Proposed choice | Required authority / status |
| --- | --- | --- |
| Next scope | A, isolated synthetic qualification only | Owner approval pending |
| Environment | Existing dedicated single host; name OS, CPU/RAM/disk/ACL/resource enforcement | Owner + operator; unselected |
| Budget | Zero paid spend, no model provider; explicit local vector above | Owner; campaign policy unapproved |
| Workload/SLO | Freeze section 4 before execution | Owner + operator; proposed |
| Security and privacy | Reviewed local threat model, synthetic-only, egress denial, identity/storage boundaries | Independent reviewer; unreviewed |
| Backup and retention | Section 6 proposed; no external destination without approval | Owner + operator; unapproved |
| License/release | Review exact dependency and artifact licenses, provenance, notices and release purpose | Rights/release reviewer; no publication |
| Production | Not authorized; define separate scope, target and review | Owner + deployment/security/privacy reviewers |

## 8. Closure sequence

1. Owner chooses qualification scope and approves target, limits and policy. Freeze the campaign and independent review plan.
2. Implement only reviewed missing measurement and isolation instrumentation in a separate candidate; prove limits and negative tests. Preserve all protections and source/provider restrictions.
3. Execute authorized bounded synthetic cohorts and fault probes; record failures and independent review. Qualification status may become accepted for that target only.
4. For production, independently resolve identity lifecycle and service boundaries, provider/source rights as relevant, enforceable resource limits, telemetry, backup/restore and release review. Define production targets and run accepted workload/failure tests on the actual deployment target. No automatic promotion from step 3.
5. Record explicit owner/operator acceptance and independent security/privacy/license review; only then consider closing B-06/M3-05. Final M4-03 acceptance is a separate downstream decision. G-04 remains separately blocked by B-03.

Receipt minimum: protocol digest, exact commit/tree, environment and dependency inventory, scope/policy digest, fixture and seed identities, immutable per-run sample counts and measurements, pass/fail/not-measured per gate, redacted failure evidence, artifact hashes, reviewer decisions and explicit limitations. No credential, raw token, real dataset, personal identity or customer payload. No new capability, runtime or evidence claim from this planning document.

## 9. Owner-authorized preparation slice (2026-12-02)

The owner authorized local preparation only, not qualification execution, deployment, publication, spend, or blocker closure. [Preparation module](../../../scripts/prepare_b06_qualification.py) binds the proposed policy to the reviewed reservation function and two-attempt constant; constructs four fictional principals across two tenants; exports aggregate charges from the validated store transaction; and evaluates numeric proposal thresholds without launching any work. Missing metrics stay NOT_MEASURED, malformed values fail closed, and unknown fields cannot substitute per-child RSS for aggregate memory. Its CLI reports preparation-only status, and intentionally has no campaign executor, authorization switch or environment approval path. The existing descriptive M3-05 harness is unchanged and is not a qualification runner.

[Preparation tests](../../../tests/unit/test_b06_qualification_preparation.py) exercise the exact reservation math, pure proposed thresholds, one actual fixed synthetic worker with explicit ledger, cross-owner and cross-tenant access denial, shared tenant budget refusal, cancellation release, policy mismatch, and backup/restore preservation. Focused pre-commit run: four passed in 3.59 seconds. The single-job test is correctness evidence, not a performance sample or qualification cohort. The new script and tests do not change application runtime, API, capabilities, workflows or dependencies.

Host-level ACL/egress evidence, aggregate process-tree measurement and enforcement, actual timed fault recovery and target inventory remain missing. No synthetic measurement or unit test proves a host sandbox. The numeric evaluator compares proposed thresholds only; it cannot authenticate measurement provenance or grant acceptance. The final campaign specification, target, instrumentation review and owner approval must precede a separate campaign executor. No B-06, M3-05, G-04 or final M4-03 closure.

## 10. Resource evidence and interrupted-claim preparation (2026-12-02)

The preparation module decodes an exact bounded operator-supplied Linux cgroup v2 snapshot (`memory.peak`, `memory.max`, `memory.events`, `cpu.max`, `pids.max`). This is pure parsing, not a host collector or an attestation. Charged cgroup memory includes non-RSS charges; it is not interchangeable with RSS, per-worker peaks or Windows Job Object committed memory. Unlimited limits remain null; malformed/missing fields fail closed. The target-specific memory definition must be selected and approved in the eventual protocol. Group membership, isolation, enforced limits, egress and ACLs remain unverified. No host files, system settings, firewall, services or cgroups are modified.

The preparation-only monotonic interval helper rejects invalid ordering and types. A new unit test uses a real subprocess that commits a claim then exits with code 73 before dispatch, without normal cleanup. A test-only six-second lease is applied in both processes; the parent observes expiry using the real clock (no synthetic clock advance), conservative forfeiture, generation-two fixed-worker recovery and settled ledger. It checks 18 charged runs, 504 transitions and one forfeited/one settled reservation. This is an interrupted-claim correctness test, not loss of an already active worker, target recovery timing, hardware durability or a qualification sample. Existing production constants remain unchanged. A synthetic environment sentinel regression checks the existing minimal worker environment excludes a fictional secret and proxy; this is not OS network or filesystem isolation.

Focused pre-commit preparation suite: 16 passed in 11.31 seconds. All qualification metrics still report NOT_MEASURED. The eventual approved host must provide authenticated/independently reviewed resource evidence, full process membership, enforcement and isolation probes, active-worker fault timing and a frozen protocol. Do not execute qualification cohorts, provision an environment or promote B-06/G-04.

## 11. Dedicated offline preparation image

See [offline image specification](B06_OFFLINE_IMAGE_PREPARATION.md). Existing local Linux engine supports cgroup v2, but required image and wheel artifacts remain unadmitted. Specification only; no download, build, container execution or campaign.
