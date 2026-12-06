# Debugging and recovery playbook

## PR #136 Linux smoke deadline and cleanup

The smoke has two evidence outcomes after its fixed worker starts:

- `helper_wait_deadline_expired` with `cleanup_confirmation: verified`: the
  parent refused late/missing evidence and confirmed direct-child/pipe cleanup.
  The session is terminal. Do not retry within that session; start a new smoke
  only after checking that no previous helper remains.
- `helper_cleanup_unverified` with `recovery_required: true`: child termination,
  reaping, or pipe ownership could not be proven. Treat the environment as
  BLOCKED; inspect the process/runner state and recover it before another
  attempt. The report keeps no raw PID and sets `host_reads_performed: null`
  because the child may have completed some host reads before failure.

`helper_response_incomplete`, `helper_response_invalid`,
`helper_response_oversized`, and `helper_identity_mismatch` reject the
entire helper report. They never preserve partial output as evidence and do not
trigger an automatic retry. A passing read-only preflight says nothing about
enforcement or operational acceptance. Process wait and pipe joins are bounded
attempts; they cannot prove a hard syscall deadline if Linux holds a task in
uninterruptible sleep. See the detailed [ALT-06 helper contract](changes/B06_ALT06_OPERATIONAL_READINESS.md#bounded-execution-of-the-read-only-smoke).

## B-06 ALT-06 cgroup `cpu.stat` parser diagnosis — 2026-12-05

Run [#47580290235](https://github.com/GustavoMFDS/MirrorMind/actions/runs/47580290235)
on code head `26e8c76` safely reported `cgroup_cpu_stats_invalid` at
`cgroup_v2_observation`. It did not expose the runner's raw `cpu.stat` row, so
the exact host input remains unknown. A local regression reproduced the parser
rejecting `core_sched.force_idle_usec`, a bounded dotted key emitted by Linux
cgroup-v2 code when core scheduling stats are enabled
([upstream kernel source](https://code.googlesource.com/linux/torvalds/linux/%2B/f24ba334afafc70c3149e9db9c0cf8ecc6d52a09/kernel/cgroup/rstat.c)).

`_CGROUP_STAT_KEY_PATTERN` now permits one bounded `namespace.key` pair. The
regression `test_cgroup_stats_accept_namespaced_kernel_keys_and_reject_bad_names`
checks this input and rejects leading, trailing, repeated or excessive dots.
Duplicate-key and numeric-counter bounds remain enforced. This is a reproduced
parser defect and a compatible documented kernel spelling; it does not prove
the runner contained that exact row.

Follow-up [run #47581298318](https://github.com/GustavoMFDS/MirrorMind/actions/runs/47581298318)
completed the read-only smoke as `PASS_READ_ONLY_PREFLIGHT`; all GitHub Actions
workflows and applicable checks for code head `554d5cf` succeeded. The result
establishes read-only observation compatibility on that ephemeral hosted runner
only. It says nothing about enforcement, parent limits, event completeness,
process containment, independent custody or operations. Do not publish raw
runner identifiers or measurements from its report.

## Historical initial B-06 ALT-06 Linux observation refusal

The first hosted execution of the smoke on PR #136 (run
[47571947395](https://github.com/GustavoMFDS/MirrorMind/actions/runs/47571947395))
reached the cgroup observer after identity/procfs checks, then emitted only
`read_only_observer_unavailable`; the log contained no OS errno. The diagnostic
follow-up reports a fixed `failure_stage` and allow-listed `failure_code`.
`cgroup_attribute_<known-file>_<errno>` identifies a single pseudo-file open or
read refusal; `cgroup_io_<errno>` identifies another cgroup I/O failure;
`cgroup_observation_rejected` identifies a bounded invariant/parser refusal.
These codes contain no host path or original exception text. The first run
proves a hosted cgroup-observer refusal, not the underlying kernel cause, a
billing problem, or a successful Linux smoke. Keep exit 2 and the required CI
check intact until the cause is understood.

The preparation-only readers in `scripts/prepare_b06_alt06_linux.py` are
Linux-specific and read-only. A `live B-06 adapter requires Linux` refusal on
Windows is expected; do not disable the platform guard. On Linux, a sanitized
`... observation failed closed` error means an input, identity, mount,
membership, ACL, or bounded read could not be trusted. Inspect the target
locally without printing raw PIDs, ACLs, usernames, or environment values.

The read-only smoke returns `BLOCKED` on non-Linux, root invocation, or when
required observers are unavailable. Non-Linux returns before any host probe;
root returns after reading only the caller's effective UID, before any Linux
adapter read. A `PASS_READ_ONLY_PREFLIGHT` means only that the selected
readers worked and `cpu`, `memory`, and `pids` appeared in the target's
`cgroup.controllers`; it does not prove parent ceilings or enforcement.
Exit codes are 0 for `PASS_READ_ONLY_PREFLIGHT`, 1 for observer rejection or
deadline expiry, and 2 for a blocked precondition. Inspect `reason_code` and
`failure_class`; the JSON intentionally excludes raw environment identifiers.

For cgroup refusals, verify the target process start-time is stable, its mount
namespace matches the observer, `/proc/PID/cgroup` has one unified `0::`
entry, the cgroup2 mount root contains that membership, and all required
files are readable. `cpu.max`/`memory.max`/`pids.max` are configuration
observations only; inspect every parent controller and limit separately.
Never change `cgroup.subtree_control` as a debugging step.

For custody refusals, check that every absolute path component is a directory
opened without following symlinks, the mount table remains stable, and the
filesystem exposes readable access/default ACL metadata. Missing or
unsupported ACL metadata is not proof of safe permissions. The digest does not
replace an external anchor or owner-approved policy. See the
[ALT-06 stop and recovery procedure](changes/B06_ALT06_OPERATIONAL_READINESS.md).

## B-06 ALT-07 measurement anomalies

Do not smooth a missed one-second sample or convert failed resource reads to
zero. Record actual monotonic intervals, missing ticks, counter resets,
identity changes, and `unknown_persistence` separately. A negative cgroup CPU
delta or a changed cgroup path invalidates that interval; a high-water memory
counter belongs to the cgroup lifetime and is not reset by the observer. See
the [ALT-07 measurement method](changes/B06_ALT07_PERFORMANCE_PROTOCOL.md).

## M4-02 candidate debugging

Follow [maintenance guide](M4_SYNTHETIC_MAINTENANCE.md): validate both clocks, immediate predecessor and exposure counts before risk; check planned/corrective service and pending repairs before costs. Compare protocol and report digests on a mismatch; never adjust frozen parameters to improve observed metrics. No operational writes to recover.


This guide is a **method**, not an automated repair service.

## Evidence-first procedure
1. Define the observed symptom, expected behavior, runtime configuration and a safe reproducer. Preserve the failing input's schema, not private payloads or credentials.
2. Capture timestamp, version/commit, relevant feature flags, sanitized logs, a correlation/job ID if one exists, and stack trace.
3. Find the entrypoint in [SYSTEM_MAP](SYSTEM_MAP.md), then the symbol in the [generated catalog](generated/SYMBOLS.md). Follow callers, state mutations, contracts and related tests.
4. Generate competing root-cause hypotheses. Confirm or falsify with a focused test; never assume the AI-generated explanation is correct.
5. Fix the smallest relevant location, add a regression test for the observed failure, and run relevant broader tests.
6. Document the verified root cause, remediation, limitations, safe rollback and monitoring. Update the associated runbook in the PR.

## Incident note template
```text
Symptom:
Commit/version and environment:
How to reproduce (safe):
Observed / expected:
Relevant modules and stacktrace:
Evidence for root cause:
Mitigation / rollback:
Fix and regression test:
What is still unknown:
```

Never paste secrets, access tokens, user records, raw customer datasets or private prompt contents into agent context or public documentation.

## MirrorMind starting points
- Scenario-validation error: `api/routes/scenarios.py` → `core/contracts.py`; inspect `tests/unit/test_contracts.py`.
- Service/router mismatch: `api/app.py`, `api/routes/system.py`, `tests/integration/test_api.py`.
- Missing capability: check `GET /v1/capabilities` and [ROADMAP](../ROADMAP.md) before diagnosing a future feature as broken.
- Integrating WorldKernel: inspect `modules/simulation/gateway.py` and versioned contracts. An interface is not live execution.

## Linux mypy reports missing Windows API attributes

A Linux `python -m mypy --warn-unused-ignores src/mirrormind` run may report `[attr-defined]` for `ctypes.get_last_error`, `ctypes.WinDLL` or `msvcrt.locking` in `api/job_supervisor.py`. This is a static platform-stub mismatch, not proof of a failed Windows runtime call: the original code had runtime OS branches, while Linux stubs intentionally omit Windows exports.

Use the exact failing official log for PR #134 [Repository Quality run 46799110467](https://github.com/GustavoMFDS/MirrorMind/actions/runs/46799110467) and the current source walkthrough. The fix is intentionally local: `_WindowsCtypesApi` and `_WindowsMsvcrtApi` define only used members, and accessors guard the platform before applying a narrow cast. Do not add ignores, skip mypy, widen configuration, replace `WinDLL`, or remove the runtime guard.

From the candidate checkout, verify both type environments and the adapter test:

    python -m mypy --warn-unused-ignores --python-version 3.11 --platform linux src/mirrormind
    python -m mypy --warn-unused-ignores --python-version 3.11 --platform win32 src/mirrormind
    python -m pytest -q tests/unit/test_durable_jobs.py::test_windows_native_api_adapters_are_platform_guarded

The mypy commands check static names and branch types only. The Windows test and composed supervisor tests exercise native calls on Windows; neither substitutes for actual Linux subprocess validation. The prior published PR head's Ubuntu API tests are recorded separately from the local correction. No hosted result should be inferred for a descendant that was not pushed or run.

## OIDC API authentication failures

Start with the [OIDC walkthrough](OIDC_API_AUTHENTICATION.md) and inspect
`api/auth.py:OIDCSettings.from_environment`,
`OIDCAuthenticator.authenticate` and `require_tenant_scope` in that order.
Do not copy a bearer token, full claims or private identity data into logs or
incident notes.

| Symptom | Likely boundary | Safe check |
| --- | --- | --- |
| Sensitive POST returns 503 `identity verification is not configured` | No complete verifier was installed | Confirm all three base env names are present: issuer, audience and JWKS URI. Do not use placeholder URLs. |
| App creation reports incomplete OIDC configuration | Partial env tuple | Set or remove the full tuple together; partial config must not enable anonymous routes. |
| 401 `invalid bearer token` | Access-token type, signature, issuer, audience, date, key id or claim shape | Check `at+jwt`, RS256, exact issuer/audience, signed required claims, issuer clock and JWKS key id. Never print the token. |
| 403 `forbidden` | Tenant selector or required scope not present in the signed claims | Compare `X-Tenant-ID` exactly with the signed tenant claim; check `scenarios:validate` or `decisions:execute`. Body fields cannot widen access. |
| 503 `identity verification is temporarily unavailable` | Fixed JWKS URI could not be reached, redirected, or returned malformed/over-limit keys | Check outbound TLS/DNS, endpoint status and JWKS size/key count. Preserve fail-closed behavior; do not bypass verification. |

Reproduce without an external issuer with
`tests/integration/test_api.py::test_oidc_jwks_transport_failure_is_unavailable`
or the generated-key OIDC cases. These prove local error mapping only, not
real IdP connectivity or key rotation in a deployment.

## Decision trace validation or review-digest mismatch

Run the focused synthetic tests in
[`test_decision_trace.py`](../../tests/unit/test_decision_trace.py), then
follow the nested model and `DecisionTrace.check_trace_references_and_cutoff`
in [`decision_trace.py`](../../src/mirrormind/core/decision_trace.py). Check
record IDs and type-specific local references first, then timezone-aware
cutoff/availability fields, cost status and review digest. The references and
timestamps are caller assertions; do not log private payloads or infer source
rights, model execution, engine execution, reviewer identity or authorization
from a passing validation.
For a v2 execution-time error, compare every
`execution_evidence[].produced_at` with `created_at` as a timezone-aware
instant. A later instant fails; an equivalent offset for the same instant
passes. Generated timestamps are logical fixture metadata, not process
wall-clock evidence.
- For planned evidence/agents, design permission-bound provenance, error handling and budget limits before implementing.
- For the local M2-03 tool loop, inspect [`modules/agents/orchestrator.py`](../../src/mirrormind/modules/agents/orchestrator.py), [`registry.py`](../../src/mirrormind/modules/agents/registry.py), the [source walkthrough](M2_TOOL_ORCHESTRATION.md) and [`test_bounded_tool_orchestration.py`](../../tests/unit/test_bounded_tool_orchestration.py). A `provider_not_authorized` refusal means the self-declared local test-double mode was absent, malformed or could not be read; it is not a live-provider authentication decision. For `invalid_provider_turn`, run the `test_provider_turn_revalidates_*` and `test_provider_turn_with_missing_*_payload_fails_closed` selectors; inspect `_revalidate_provider_turn` to confirm the exact `AgentTurn` is dumped to plain data and reconstructed before `kind` or nested fields are consumed. `model_copy(update=...)` bypasses Pydantic validation, so an outer type check is insufficient. Keep the report fixed and query-free; do not log the invalid object or exception detail. For `tool_not_registered` or `tool_not_allowed`, compare the fixed registry names with the caller allowlist. For input/output failures, inspect only the strict model and fixed refusal code; never log arguments, excerpts or exception text. Citation membership proves only that the reference occurred in a prior retrieval result, not that the draft is supported.
- If package typing fails in M2-03, run `python -m mypy --warn-unused-ignores src/mirrormind` and compare `_SyntheticWorkflowResult` in `modules/agents/synthetic_tools.py` with the returned fields in `domains/retail/synthetic_decision_workflow.py`. The `TypedDict` is a static description only; runtime protection remains in `DecisionTraceV2`, the output Pydantic model and `ToolRegistry.invoke`. Keep those validators intact; annotations must not replace runtime validation.
- For fictional UCI-shaped retail projection failures: trace [`domains/retail/uci_transactions.py`](../../src/mirrormind/domains/retail/uci_transactions.py), [reviewed method guide](UCI_RETAIL_PROJECTION.md) and [unit regressions](../../tests/unit/test_uci_retail_projection.py). Do not copy customer IDs or invoice descriptions into bug reports.
- For bounded local XLSX input failures: inspect [`domains/retail/uci_workbook.py`](../../src/mirrormind/domains/retail/uci_workbook.py), [the workbook guide](UCI_WORKBOOK_READER.md) and [ZIP/schema tests](../../tests/unit/test_uci_workbook.py). Never paste original workbook bytes or customer fields in an issue.
- For event-time UCI evaluation failures: inspect [`domains/retail/uci_event_time.py`](../../src/mirrormind/domains/retail/uci_event_time.py), the [fixed-protocol walkthrough](M1_UCI_EVENT_TIME_RESEARCH.md), and [synthetic regressions](../../tests/unit/test_uci_event_time.py). Separate target-date coverage from seven-day history coverage; only synthetic declared-complete dates may justify a zero in the fixture. The result is never point-in-time evidence.
- For the approved UCI #352 local preflight: compare the sanitized [snapshot manifest](datasets/UCI_ONLINE_RETAIL_352_SNAPSHOT_MANIFEST.json) with [`uci_workbook.py`](../../src/mirrormind/domains/retail/uci_workbook.py), the [OOXML scanner](../../src/mirrormind/domains/retail/uci_xlsx_xml.py) and [reader regressions](../../tests/unit/test_uci_workbook.py). The corrected call stopped at `product-day group count exceeds local budget` above 250,000 groups; discard the incomplete in-memory projection. MM-024 confirms the current invoice classes but does not change the rows accepted or product-day group count from that attempt. Do not chunk, sample or raise the ceiling. For `invalid UCI workbook invoice number`, use synthetic fixtures only and report a redacted format class, never the identifier. Never log workbook cells, category keys, local paths or parser exceptions.
- Current invoice-policy diagnostic: MM-024 confirms exact six-digit IDs enter normal processing; only uppercase `C` plus six digits is cancellation; other one-letter ASCII prefixes use one aggregate unverified class. Reproduce the exclusion behavior with `tests/unit/test_uci_workbook.py::test_uci_non_c_alpha_invoice_prefixes_are_counted_and_excluded`; verify the full ASCII grammar and identifier-redaction boundary with `tests/unit/test_uci_workbook.py::test_all_single_ascii_letter_prefixes_have_one_aggregate_exclusion_class`. Check that excluded quantities do not enter category-day units in `tests/integration/test_uci_workbook_flow.py::test_synthetic_local_xlsx_file_to_product_day_projection`. Exclusions may affect the cohort, coverage denominators and scores, but the real attempt did not produce complete counts or metrics. Do not inspect the private workbook or report a source exclusion count.
- For duplicate OOXML cells or ambiguous values, use generated fixtures only. `test_duplicate_quantity_cell_is_rejected_instead_of_overwriting_original` covers repeated coordinates; `test_duplicate_scalar_value_does_not_overwrite_original_quantity` and `test_duplicate_scalar_values_fail_in_both_worksheet_passes` cover repeated `<v>` elements, including the shared-string index scan. `test_mixed_scalar_and_inline_payloads_fail_in_both_worksheet_passes` covers conflicting `<v>`/`<is>` forms for inline and shared-string cells; `test_valid_inline_rich_text_runs_remain_one_stock_code` is the compatibility control. Existing error/unknown-type and malformed-number tests cover decoding. Inspect `_iter_worksheet_rows` payload cardinality and capture state; the excluded Description callback must remain disabled. Errors intentionally omit workbook values; never dump source XML or cell contents into logs.
- For a point-in-time evaluation that selects a later source revision too early: compare `reference_month` with `published_at`, verify the immutable vintage manifest/hash, then check the official release schedule and the source review's ALFRED real-time boundary. Do not manufacture `available_on=InvoiceDate`; if a release timestamp or vintage is missing, abstain or exclude that origin.
- For synthetic Census vintage-selection failures: inspect [`census_vintages.py`](../../src/mirrormind/domains/retail/census_vintages.py), the [adapter walkthrough](CENSUS_VINTAGE_ADAPTER.md) and [`test_census_vintages.py`](../../tests/unit/test_census_vintages.py). Check strict `< target_release_on`, publication on or after the first day following `reference_month`, the `(reference_month, published_on)` ambiguity key and release-ID date/digest consistency. The period-close rule is only a lower bound; the adapter validates digest syntax but never verifies source bytes, the actual release schedule or rights.

- For missing or mismatched review packets: inspect [`modules/evidence/intake_review.py`](../../src/mirrormind/modules/evidence/intake_review.py), [the review guide](SOURCE_INTAKE_REVIEW.md) and [synthetic tests](../../tests/unit/test_source_intake_review.py). Share only sanitized refs/digests, never proof documents or raw rows in issues; references alone do not authorize use.

- For mismatched signed review chains: inspect [`review_decisions.py`](../../src/mirrormind/modules/evidence/review_decisions.py), [review security boundary](SIGNED_SOURCE_REVIEW.md) and [adversarial regressions](../../tests/unit/test_signed_source_review.py). Check key IDs, dates and independently anchored log heads without printing private keys, source IDs or reviewer evidence. A valid signature does not grant ingestion.

- For stale review writers in one process: inspect [`local_review_registry.py`](../../src/mirrormind/modules/evidence/local_review_registry.py), [the CAS limits](LOCAL_REVIEW_REGISTRY.md) and [concurrency tests](../../tests/unit/test_local_review_registry.py). Never assume a restart preserves the latest head, or infer permission from a local revision.

- For persistent review history failures: inspect [`sqlite_review_registry.py`](../../src/mirrormind/modules/evidence/sqlite_review_registry.py), [SQLite safety boundaries](SQLITE_REVIEW_REGISTRY.md) and [transaction regressions](../../tests/unit/test_sqlite_review_registry.py). Never expose raw SQLite databases containing review IDs; compare only sanitized revisions and independently provisioned heads. A correct local head is not an independent authority.

- If signed checkpoint verification refuses a restored SQLite database: inspect [`head_checkpoints.py`](../../src/mirrormind/modules/evidence/head_checkpoints.py), [checkpoint trust guide](SIGNED_HEAD_CHECKPOINTS.md) and [fictional replay tests](../../tests/unit/test_head_checkpoints.py). Do not use a checkpoint uploaded by the requester as a trusted freshness anchor, and never print private signing keys or source documents.

- For missing witness publications, rotation failures or stale head fences: inspect [`authority_transcript.py`](../../src/mirrormind/modules/evidence/authority_transcript.py), [witness protocol and limitations](AUTHORITY_TRANSCRIPT.md) and [fictional recovery tests](../../tests/unit/test_authority_transcript.py). Never assume a caller-supplied chain is current, or emit private key material/source IDs in issues.

- For publication CAS conflicts, missing operator role or local rollback: inspect [`local_checkpoint_publisher.py`](../../src/mirrormind/modules/evidence/local_checkpoint_publisher.py), [the local publisher trust guide](LOCAL_CHECKPOINT_PUBLISHER.md) and [synthetic transactional tests](../../tests/unit/test_local_checkpoint_publisher.py). Never log private signing keys or copy a publisher SQLite database with metadata into issues. The journal cannot attest to its own globally current head.

- For operator policy enrollment or revocation incidents: inspect [`operator_governance.py`](../../src/mirrormind/modules/evidence/operator_governance.py), [its trust and TOCTOU limits](OPERATOR_GOVERNANCE.md) and [synthetic regressions](../../tests/unit/test_operator_governance.py). Do not mistake an active policy record for effective publisher authorization or log private key material; the databases are not atomically coupled.

- For the **integrated** publisher refusing an operator after a revocation or reporting stale policy heads: inspect [`atomic_governed_publisher.py`](../../src/mirrormind/modules/evidence/atomic_governed_publisher.py), [same-file transaction contract](ATOMIC_GOVERNED_PUBLISHER.md) and [concurrent revocation tests](../../tests/unit/test_atomic_governed_publisher.py). The legacy publisher intentionally refuses integrated files. Keep original source IDs and signed keys out of debug logs; local transactions do not prove external freshness.

Useful local checks:
```bash
python -m pytest -q
python -m ruff check src tests
```
Do not assert connectors, agents, forecasts or simulations are operational without implementation and tests.
## Supplied signed integrated-fence mismatch or rollback suspicion

Inspect [the fence contract](INTEGRATED_HEAD_FENCE.md), the
[verifier source](../../src/mirrormind/modules/evidence/integrated_head_fence.py)
and the [fictional rollback test](../../tests/unit/test_atomic_governed_publisher.py).
Record whether the separately pinned expected current sequence/digest
came from a genuinely independent trusted process. An old coherent
database may pass if those external values are stale. Never log
private signing keys, source-row payloads or customer identifiers.
A passing fence comparison cannot authorize a later publish.

## Dual-witness combined-fence continuity or conflict error

Follow the [transcript guide](INTEGRATED_FENCE_TRANSCRIPT.md)
and [generated-key fixture regressions](../../tests/unit/test_atomic_governed_publisher.py).
Check that anchor digest/sequence and exact expected latest digest
were obtained **separately** from the local publisher, that each link
signs the previous digest, and that both witness key IDs/public keys
are distinct from the authority key and each other. If two fully
signed same-predecessor successors conflict, preserve both original
records as evidence; do not silently choose a branch. Failure to
receive a competing record is **not** evidence that none exists.
Do not treat a successful offline chain check as live publication
admission or ingest permission.

## Separate signed-fence registry mismatch / disaster recovery

Use the [registry guide](LOCAL_INTEGRATED_FENCE_REGISTRY.md)
and [synthetic rollback tests](../../tests/unit/test_atomic_governed_publisher.py).
Check the identity marker (one packet and configured Ed25519 signing
rosters), signed event ordering, both witness signatures, CAS head and
actual publisher snapshot. Preserve original signed transition JSON
and both DB files for forensic comparison. If the governed DB alone
was restored, the intact separate journal can detect its older
policy/publication heads. If the registry was also restored or its
last valid event was removed, **do not claim** independent freshness.
Never repair by silently inserting unsigned records or granting
publish/ingestion permission. A publisher write may race a registry
comparison because there is no two-file transaction.

If `append` returns `signed registry append aborted without commit`, inspect
the exact local database error only in a synthetic test; the public error is
intentionally fixed. Run
`test_registry_commit_denial_rolls_back_insert_and_reopens` to inject a
SQLite authorizer denial at `COMMIT` after `INSERT`, then reopen the registry
and confirm the head and row count remain at the prior state. A successful
regression covers this deterministic in-transaction abort only. It is not
evidence for abrupt process death, power loss, damaged storage or independent
durability. Preserve both database files and signed inputs if a real local
failure occurs; do not manually append or delete unsigned records.

## Challenged HTTPS current-head read fails or remote signer disagrees

Inspect the [protocol and threat model](REMOTE_FENCE_HEAD_CLIENT.md)
and [generated-key fake-transport and loopback HTTPS regressions](../../tests/unit/test_atomic_governed_publisher.py).
Require an explicit trusted HTTPS domain with its fixed path;
validate outbound CA/hostname and firewall separately, without
disabling TLS checks or enabling redirects. A signed response must
echo **the current random request nonce**, the correct source-review
hash, the exact endpoint/service key and a 1–120-second UTC
validity interval. A remote/local sequence or digest mismatch is
not automatically evidence of attack: the remote service can be
ahead, behind, stale or falsely signing a head. Preserve minimal
hash evidence and verify each side with independent operators.
Never log signer private keys or source rows, retry with stale
pins, bypass on outage or use read receipt to authorize publishing.
No live authority is deployed in the project. The
`test_remote_head_client_completes_loopback_https_round_trip_without_grants`
and `test_remote_head_client_rejects_loopback_https_mismatch_expiry_and_outages`
selectors bind only a test listener to loopback and use a temporary CA. If
they fail, inspect the fixture's SAN, scoped DNS mapping, listener teardown and
frozen clock; do not disable certificate validation or change the production
endpoint allowlist. Their local success does not establish external TLS or
remote authority operations.

If the fake HTTPS regression reports that the **local integrated fence** is
expired while its signed response is fresh, compare the fixture's
`issued_on`/`expires_on` range with the client's `checked_on`. The local fence
and remote response have independent validity windows. Freeze both the
client-side test clock and fake response to the same `REMOTE_TIME`; do not
extend the production check or relax expiration handling. The separate expiry
regression `test_separate_registry_rejects_missing_recreate_alias_and_expiry`
must continue to reject an expired local fence.

## Local retail evidence-flow failures

For a failed M1 composite preflight, reproduce with
[`tests/integration/test_retail_evidence_flow.py`](../../tests/integration/test_retail_evidence_flow.py)
and read the [flow contract](M1_SYNTHETIC_EVIDENCE_FLOW.md). Confirm the
caller-opened stream is binary and bounded, calculate its SHA-256 locally,
and compare it to both the expected digest and `SourceReviewDeclaration`.
Then isolate the format helper: CSV uses strict schema/two-date rules;
XLSX uses the optional workbook parser, caller calendar and explicit release
tuple. A missing CSV slice is a normal abstention. A workbook calendar gap or
missing release is invalid input, not evidence of zero sales. Do not dump raw
rows, references or workbook XML while diagnosing. Matching hashes and
synthetic release declarations never prove rights or real publisher
availability.

## Retail evidence evaluation abstains or rejects a cutoff

Reproduce the complete fictional path with
[`examples/m1_retail_synthetic_evaluation.py`](../../examples/m1_retail_synthetic_evaluation.py)
and the [evaluation guide](M1_RETAIL_SYNTHETIC_EVALUATION.md). If the
evaluator raises that the cutoff must match the evidence-flow audit, compare
`evaluation_on` with `flow.release_audit.origin_on`; rebuild the flow at the
intended cutoff rather than changing or inferring release dates. For a valid
abstention, inspect `origin_receipts` and distinguish
`target_missing_not_zero`, `target_unpublished_at_evaluation` and
`required_history_unavailable`. Never treat any of these as zero sales.
The evaluator reuses `backtest_declared_retail_releases`; inspect that
helper and its unit tests for product-day validation and seven-day history
rules. Do not log the typed projection or identifiers while debugging. A
stable fixture digest and matching cutoff still do not verify publisher
availability, source rights or demand completeness.

For a synthetic as-of backtest rejected for a calendar gap, inspect
`_require_contiguous_days` in
[`m1_asof_rolling_backtest.py`](../../examples/m1_asof_rolling_backtest.py).
It checks successive parsed dates with `itertools.pairwise`; missing dates
must keep producing `ValueError("missing event-date record; do not impute demand")`.
Run `python -m pytest -q tests/unit/test_m1_asof_rolling_backtest.py` and
compare the empty/singleton/consecutive helper cases with the public
`test_missing_event_day_not_imputed_even_with_publication_metadata` case.
Do not repair a fixture by filling an absent date with zero: zero is an
observed count, while a gap means no record. This synthetic check proves
calendar labels only, not source availability or authorization.

## WorldKernel request mapping rejects a retail scenario

Read the [mapping walkthrough](WORLDKERNEL_MAPPING_WALKTHROUGH.md) and
[`worldkernel_mapping.py`](../../src/mirrormind/modules/simulation/worldkernel_mapping.py).
Run `python -m pytest -q tests/unit/test_worldkernel_mapping.py`. Check the
exact `world_type`/`world_version` allowlist, explicit `item`/`day`/`order`
unit context, required starting stock and daily demand, and the separately
configured operator ceilings. Interventions and evidence/forecast references
are intentionally unsupported. The existing `examples/retail-scenario.json`
fails mapping because it has an intervention and omits daily demand; do not
add hidden defaults to make it pass. This module only constructs a request.
It does not verify remote package identity, run the simulation, enforce
`timeout_seconds`, model-call/output-token limits, worker quotas, wall-clock or
memory limits, or validate result payloads. A future adapter must enforce
budgets absent from exchange v1 or reject before execution.

## Retail residual diagnostic abstains for insufficient calibration

Inspect [`residual_envelope.py`](../../src/mirrormind/domains/retail/residual_envelope.py),
the [fixed split rules](RETAIL_RESIDUAL_ENVELOPE.md) and
[`test_retail_residual_envelope.py`](../../tests/unit/test_retail_residual_envelope.py).
Read `calibration_target_window_start/end` first: calibration labels are a
fixed interval immediately before `holdout_target_window_start`. At each
origin, a target in that interval contributes only after its declared release
is available and its own seven feature dates pass their own-origin checks.
Late releases, missing positive-line dates or unavailable feature history can
reduce the active residual count; a later holdout outcome cannot refill the
calibration interval. The correct response is an explicit abstention or a
reviewed change to the window/minimum settings, never zero imputation or
reusing holdout labels. Verify the exact `evaluated_origins` denominator and
keep `nominal_coverage` and `calibrated_prediction_interval` unset. The
synthetic diagnostic does not authenticate releases or establish empirical
coverage.

## Synthetic decision workflow abstains or a digest/identity is unexpected

Reproduce with
[`examples/m1_retail_decision_workflow.py`](../../examples/m1_retail_decision_workflow.py)
and follow the [M1F-02 walkthrough](M1_RETAIL_SYNTHETIC_DECISION_WORKFLOW.md).
Compare `as_of` with the historical `evaluation_cutoff` and the seven dates in
`forecast.history_start/history_end`. Inspect
`forecast_evidence_receipt.release_audit`; distinguish absent dates from
declared releases after the cutoff. An abstention must have no forecast, no
trace and no policy invocation, while retaining artifact digests and the
whole-response digest. Its decision identity is null because no trace exists.

On success, verify `trace_sha256` against the serialized M1F-01 trace, then
check `artifact_digests`, `decision_identity_sha256` and
`workflow_result_sha256` as separate scopes. The identity includes the
validated request and five versioned artifact digests, so changing only the
replication count must change the identity. The workflow digest includes the
trace and outer response fields and excludes only itself. Recompute it after a
copy is modified. The digests detect content changes but do not prove producer
identity, provenance or approval. Use
`test_trace_identity_includes_replications_and_exact_replay_is_stable` and
`test_versioned_artifact_and_workflow_digests_bind_the_complete_response` to
reproduce the reviewed cases.

For trace references, follow each forecast's seven `fact_refs` and each
outcome's forecast/assumption references. Check that profile-aware outcomes
carry the comparison's `modeling_caveats`, including the one-day lead-time
arrival-day demand exclusion. The HTTP route is experimental and has no
authentication, request body-size limit, rate limit or concurrency control;
do not expose it publicly. A digest is not a signature.

For an explicit WorldKernel run, check `simulation.selected_result_source`,
`simulation.policy_test_double_invoked` and
`simulation.policy_test_double_result_selected` independently. The expected
values are `worldkernel_policy_world`, `true` and `false`. In `trace`, find one
`selected_output` and one `parity_oracle` record. Every outcome must reference
both, name the selected engine contract and preserve equal result digests. The
selected record's provenance reference includes the package version, exact
source commit, registered world/revision, result schema and raw worker digest.
If these values disagree, reject the response and inspect the gateway metadata
before changing either engine.

## Synthetic retail policy comparison differs from its expected fixture

Reproduce with
[`examples/m1_retail_policy_test_double.py`](../../examples/m1_retail_policy_test_double.py)
and read the [M1 policy simulation walkthrough](M1_RETAIL_POLICY_SIMULATION.md).
Run `tests/unit/test_retail_policy_simulation.py` and
`tests/integration/test_retail_policy_simulation_cli.py`. Compare the request
seed and profile first, then verify that the per-replication demand digest is
identical across every policy and lead-time scenario. Trace day ordering in
`_simulate_replication`: due orders arrive at day start, demand is fulfilled,
holding cost is charged, and the policy places an order at day end. If a
one-day lead-time run with zero stock and safety stock orders zero despite a
positive arrival-day profile value, inspect the result's `modeling_caveats`
and `_order_quantity` interval `[day + 1, arrival_day)`. This is the current
toy convention; the output must not be described as a standard or optimized
order-up-to policy. Check `test_one_day_zero_safety_stock_exclusion_is_exposed_as_caveat`
and `test_inventory_mass_balance_holds_for_every_policy_replication` before
changing that behavior. A mismatch is a local deterministic behavior change,
not evidence about actual retail stock or costs. Never pass this result to the
WorldKernel mapper as if it were an engine receipt.

## WorldKernel policy-world execution fails or differs from the reference

Reproduce only with the generated fixture and explicit local opt-in:

```powershell
python -m examples.m1_retail_decision_workflow --as-of 2011-01-26 --replications 2 --seed 317 --engine worldkernel
python -m pytest -q tests/unit/test_worldkernel_policy_world.py tests/integration/test_worldkernel_policy_world_engine.py
```

Trace `LocalWorldKernelRetailPolicyGateway.compare` through the strict policy
mapper, fixed `worldkernel_worker.py`, `_validate_exchange_result_envelope`
and `_validate_policy_world_state`. Confirm the installed distribution's
`worldkernel` version, PEP 610 repository and commit; this checks declared
metadata, not installed-file integrity. A missing or mismatched package must
fail with a sanitized error, never fall back to the test double. For an
operator rejection, inspect the 28-day horizon, replication count and
fan-out-adjusted transition ceiling before looking at subprocess output.

For a seed mismatch, compare the WorldKernel run index rule `seed + run_index`
and verify that exactly one random demand draw is shared across all nine
policy/lead-time states each day. For an inventory mismatch, recompute the
state balance and verify every demand value against `_build_demand_streams`.
Then compare all returned policy metrics with the reference result. The
gateway rejects drift; do not patch the returned result from reference
values. Check `worldkernel_execution.result_sha256` only as a content digest,
not as a signature. Timeouts and output overflow remain local process limits,
not CPU/memory isolation. The API route is expected to use the test double
and must not launch this worker.

## API `test_health` hangs before application code

First record the exact interpreter, dependency versions, head, command and
whether the failure is a timeout or a stack-backed wait. Never increase the
test timeout, skip the health test or change application code based only on a
stalled test. In the 2026-11-25 restricted Windows execution, Python 3.13.5's
faulthandler stack stopped in `socket.accept` while AnyIO/Starlette created
the asyncio fallback self-pipe. This supports a loopback-socket restriction
in that execution context, not an application diagnosis and not a proven
cause for the older `8f906b8` timeout. PR #57's independent exact-head
checkout passed `test_health` and the complete local gate; preserve both
observations. Use the owner-approved exact-clean-head gate in an already
authorized local environment and report its full commit. Do not call a local
pass GitHub Actions success.

## OIDC `TestClient` hangs in restricted Windows loopback context

Reproduce the focused local case with the exact interpreter and dependency
environment recorded in [the gate diagnosis](LOCAL_QUALITY_GATE.md#local-pytest-timeout-and-oidc-diagnostic-2026-12-01):

```powershell
python -X faulthandler -m pytest -vv -x -o faulthandler_timeout=10 `
  tests/integration/test_api.py::test_oidc_rejects_invalid_access_token_profile
```

In the 2026-12-01 restricted Windows run, the test thread waited in
Starlette/AnyIO `TestClient._portal_factory` while its worker blocked in
`socket.accept` → `socket._fallback_socketpair` →
`asyncio.proactor_events._make_self_pipe`. The test fixture uses an in-memory
JWKS client; request handling and token validation are not reached. Python
3.12 and 3.13 both reproduced the minimal background-thread event-loop stall.
A separate read-only loopback TCP probe was denied by the restricted host,
supporting an environment loopback boundary as the cause of this focused
hang. Hosted Ubuntu checks do not validate this Windows-specific behavior.

Treat this as a local runner limitation, not an OIDC authentication failure.
The full pytest gate timed out without per-test progress, so do not claim that
the focused case exclusively explains the full duration. Never increase the
gate/test timeout, skip the test, weaken checks, or terminate unrelated
processes. Inspect stale test processes by exact command and parent chain;
stop only a confirmed stale process owned by the reproduction. Run the full
gate only under the established authorized local procedure, and record its
exact commit and receipt separately from hosted CI.

## Synthetic Census vintage evaluation abstains or rejects an origin

Inspect the normalized selector, the evaluation walkthrough and
tests/unit/test_census_vintage_evaluation.py. Check that each origin's own
first estimate was published before issued_on and on or after the first day
following its reference month; each target first estimate follows the issue
date, and all 12 consecutive reference months are present in the as-of view. A
publication dated inside its reference month is invalid chronology, even when
the issue cutoff would otherwise make it visible. The lower bound does not
verify an official release timestamp. A missing month is an abstention, never a zero. An unrelated
future reference month is a contract error; a target already published by
issue is not a future outcome. Compare the per-origin vintage fingerprint and
sanitized selector receipt before assuming a later revision affected a score.
If a revision precedes its known first-estimate date, expect chronology
rejection; a same-day collision is ambiguous at date-only precision. When the
first-estimate anchor is absent, inspect `unanchored_revision_count` and ensure
that row changes the full-input fingerprint but not the per-origin feature
fingerprint or missing-history abstention. To diagnose metric drift, rerun the
same records under Decimal precision 2 with `ROUND_DOWN` and `ROUND_UP`; exact
`Fraction` means/aggregates must be identical. For `ValueError` from metric
conversion, inspect the bounded coefficient/exponent domain and distinguish
WAPE overflow from positive-result float underflow. Do not replace either with
infinity, NaN or zero. If only the mean-square is below float range, inspect
`_sqrt_metric_float`: it scales the exact rational by a power of two before
converting the mantissa, so a representable RMSE remains available. The result
is schema v2 because it carries the explicit unanchored count.
The normalized-input fingerprint is not a publisher-byte digest, and no
diagnosis resolves source rights, archive completeness or empirical validity.

## Census metrics replay but lineage hashes differ

Check the exact normalized records, including Decimal scale and signed
zero. The evaluator uses explicit uppercase general formatting in
`_record_payload`; ambient Decimal capitals must not affect the v2 replay.
Run the scientific-notation fingerprint regression in
[the Census guide](CENSUS_VINTAGE_EVALUATION.md). Historical lowercase-context
hashes are superseded; do not silently rewrite stored receipts.

## Fictional evidence retrieval misses or returns an unexpected citation

Reproduce with [`examples/m2_evidence_retrieval.py`](../../examples/m2_evidence_retrieval.py)
and the [M2 retrieval walkthrough](M2_EVIDENCE_RETRIEVAL.md). For an empty
result, inspect query tokenization and the fixed collection/principal scope
before changing the ranker. For a scope regression, run
[`test_evidence_retrieval.py`](../../tests/unit/test_evidence_retrieval.py)
and verify filtering still precedes tokenization and score construction.
For a citation mismatch, compare the reported Python code-point slice and
recompute SHA-256 over its UTF-8 bytes. `RetrievedEvidence` rejects a changed
excerpt with the old digest and a different well-formed digest. Replacing both
excerpt and digest can still create a self-consistent untrusted envelope; the
digest is not source provenance. Never log denied IDs, hidden content or raw
queries. BM25 scores are ranking values, not relevance probabilities, and a
caller-declared scope is not authentication.

## In-process challenged-head responder returns an error

The experimental [G-01 responder walkthrough](REMOTE_FENCE_HEAD_SERVICE.md)
describes `RemoteFenceHeadResponder.respond`; it is not an HTTP route. For
400/405/406, inspect the method, fixed path, exact `Accept` value and raw
`nonce=...&packet_sha256=...` ordering in the generated request test. A 404
means no current record was found for the packet scope or the store returned
a different packet digest. A bodyless 503 means a typed store/clock
operational error, invalid record or invalid returned clock was observed.
Store adapters must translate expected unsafe/unavailable reads to
`RemoteFenceHeadStoreError`; clock adapters must translate expected time
service failures to `RemoteFenceHeadClockError`. Inspect sanitized adapter
diagnostics locally, never expose exception text or source rows in a response.
Unexpected programming exceptions propagate to the in-process caller. The
responder does not advance or repair state; use the generated-key round-trip
and adverse cases in
[`test_atomic_governed_publisher.py`](../../tests/unit/test_atomic_governed_publisher.py).
If the client rejects a 200 response, verify the configured service key,
request nonce, packet/snapshot digest and UTC validity against its existing
verifier. Do not infer an attack or independent freshness from a mismatch.

## Offline report fails to generate or render

Check the bounded workflow options and unused output path, then inspect the embedded M1 result and (when requested) M2 report. For a missing-history status, compare `trace` and `simulation.result` presence with the abstention object; `renderWorkflow` must take its fallback before any success-only access. Optional M2 preview rejects more than three replications; a tool failure is the fixed `tool_failed` refusal and omits raw exception detail. Reproduce both paths with `tests/integration/test_portfolio_demo.py::test_abstention_payload_and_renderer_guard_handle_missing_success_fields` and read the [report guide](PORTFOLIO_DEMO.md). Do not infer zeros, bypass the cutoff or overwrite earlier reports.

## Fictional retrieval evaluation reports a metric or citation mismatch

Reproduce with `python -m examples.m2_evidence_retrieval_evaluation` and
[`test_evidence_retrieval_evaluation.py`](../../tests/unit/test_evidence_retrieval_evaluation.py).
First check that the declared gold labels resolve inside both the case access
scope and query collection filter; a rejected label should produce a generic
error without echoing its ID. Compare `expected_relevant_document_count` with
`relevant_retrieved_document_count` before reading `recall_at_k`, then inspect
the query-level counts separately. For no-answer cases, distinguish a truly
empty retrieval from an unexpected visible hit; an empty gold set does not
make every returned result correct.

If citation support is lower than lineage match, compare the Python
code-point slice, excerpt string and UTF-8 SHA-256. If lineage match is low,
compare collection/source/snapshot refs with the visible fixture. Scope
violations include unknown or out-of-scope IDs and must appear only as
aggregate counts; the redaction regressions do not prove authentication. A
result containing more hits than `top_k` is a contract violation. Preserve the
unchanged `bm25_lexical_v1` ranking and use only generated fixtures. The report
contains verified refs but no query or excerpt; its fixed `fictional_fixture`
label is caller supplied, so it is not a control against passing private data.
Never paste private queries or user records into this evaluator or its logs.

## Synthetic workflow fixture performance

If timings regress, profile the fixture generator separately from the reader
and policy engine. The two cutoff audits must remain independent. Compare
complete output hashes before claiming a speedup; never reuse a parsed
release audit from a different cutoff or cache real-source bytes.

## Local BM25 search performance

Distinguish corpus construction from repeated searches on one immutable index.
Profile diverse and repeated synthetic vocabularies separately; compare full
result digests (scores, ties, excerpts and citations), not only hit counts.
The bounded corpus regression covers the previous implementation's output
without a timing threshold. Do not widen limits or expose denied documents.

When comparing compact-index memory, allocate the generated corpus before
starting tracemalloc and measure build separately from searches. Check
Unicode casefold and earliest-offset regressions before changing token
representation. Traced allocations are not total process RAM.

### Census descriptive report: missing loss row or abstained inference

Inspect the nested v2 origin/horizon status and selected-vintage digest;
a missing target or unpublished history never receives a loss. Verify
the complete descriptive digest excluding its own field. An inference
abstention is intentional even with enough observations: no temporal
interval protocol is calibrated or approved. Never remove it to force a
winner. See [evaluation](CENSUS_VINTAGE_EVALUATION.md).

### Census schedule mismatch or cross-split publication rejection
Compare the full predeclared origin schedule to the retained digest, not
just the requested split. Check the last six-month target and the next
split's first origin/issue date. A missing or same-day earlier target
cannot qualify. Do not regenerate an expected digest to pass a failed
comparison; preserve the original experiment plan.

### Census experiment commitment or replay mismatch
Compare the retained specification and expected hash before evaluating;
inspect normalized manifest, schedule and declared revision separately.
Do not rehash a changed commitment or rewrite a submitted receipt to
force acceptance. Reproduce with the original fictional inputs, exact
protocol and canonical encoding. A digest match is not source authority.

### Census journal conflict or incompatible database
Use the original committed fictional records and canonical receipt for
explicit replay. Preserve a conflicting digest rather than overwriting it.
Check application ID, version and schema objects if the path is rejected;
do not migrate or delete an unrelated database. A plain read is not replay.

### Fictional runner failure
Check the declared revision, retained digest and absolute path.
No success JSON is emitted on failure; earlier committed splits may
remain. Reproduce with the original inputs and split rather than deleting
the journal or recomputing a commitment after seeing scores.

### Observatory generation failure
Check the declared revision, selected split and unused absolute .html
output path. An existing report is not overwritten. Missing metrics are
unavailable rather than zero. The output is not a historical journal.

### Scenario commitment mismatch
Use the same allowlisted scenario and declared revision in prepare and
run. A different scenario changes the input manifest, even though its
schedule is identical. Do not recompute the commitment after seeing results.

### Comparative observatory
Use --scenario all with a new absolute HTML output path. If a scenario
fails, no success report is written. Inspect individual scenarios with
the same declared revision; do not pool or replace missing results.

### History replay mismatch
Check the existing absolute journal path, selected commitment and recorded
split. A stored digest may be syntactically valid but fail explicit replay.
Do not replace the original receipt or recreate the journal to make replay
pass. Current code may differ from the declared revision. Unknown fixtures
are not reconstructed. Use a fresh HTML output path.

### Sensitivity report failure
Check the fixed grid, declared revision and explicit split. A shared zero
baseline has one identity; do not count repeated cells as replications.
Use a new absolute HTML path. No external inputs or automatic retries.

### Five-model comparison mismatch
Check the retained method commitment, normalized manifest and declared
revision. The legacy loss parity check must pass before reporting a
common pair. An unavailable 13th historical month excludes all models;
do not substitute zero or change the sample. No holdout execution.

### Probability input rejection
Check sorted unique support, positive integer weights, canonical GCD,
mass and horizon bounds. Normalize explicitly with canonical_pmf;
do not silently clip or drop invalid probability mass. Markov rows
must cover every reachable state. Coverage under a supplied reference
law is not evidence that the law is correct.

### Probabilistic study replay mismatch
Check the declared revision, retained study commitment and exact
canonical report bytes (without stdout newline). Do not rehash changed
metrics to force agreement. The oracle is a privileged reference,
not a deployable method. No automatic holdout evaluation.

### Probability observatory failure
Check the declared revision and a new absolute HTML output path. A
replay mismatch prevents report creation. Observed and reference coverage
are distinct; neither proves operational calibration. Exact rational
scores appear in expandable details.

### Joint probability input rejection
Check sorted distinct support pairs, canonical positive weights, axis
bounds and total mass. Independent projection can exceed the joint mass
bound even when the original law is valid; reject rather than approximate
or silently clip. An out-of-support observation within the allowed
displacement bounds has zero predicted mass, not an invalid score.

### Bivariate study replay
Check the declared revision and retained design digest. Verify exact
canonical receipt bytes, not a rehashed altered report. Compare joint
and matched product within each scenario and horizon; equal marginal
scores are expected, not evidence of equal joint predictions.

### Bivariate observatory
Use a new absolute HTML output path. Replay mismatch prevents output.
The matrices use a common probability scale and exact fractions;
missing cells are zero probability, not missing observations.

### Joint Markov schedule rejection
Check the exact paired start state, immutable nested tuples, one to
six matrices, state ordering and four nonnegative integer weights per
row with positive total. A zero-weight transition is valid; an
all-zero row is not. The starting state is excluded from cumulative
displacement. The engine validates inputs before arithmetic and
returns an immutable canonical PMF, without a cache.

### Temporal estimator input rejection
Check that history consists of exactly 24 immutable paired sign states
and horizon is 1, 3 or 6. Conditional models use 23 transitions.
Unseen contexts are uniform because of pseudocounts. Own-axis and
cross-axis source indexing differ; inspect the exact row probabilities
rather than comparing unnormalized weights. No public cache.

### Temporal study replay
Check the declared revision, retained commitment and exact canonical
receipt. Switch transition 53 affects the forecast from origin 52;
origins before the change can target across the change. Oracle has
privileged future schedule access. No public cache is exposed.

### Temporal observatory
Use a new absolute HTML output path. Replay mismatch prevents output.
Rows represent previous states and columns next states; every row
sums to one exactly. Oracle matrices are privileged per-step laws,
not estimated parameters or observed future outcomes.

### Three-axis propagation
Check ordered signs (-1,+1), immutable schedules, one to six steps,
eight nonempty integer rows for joint matrices, or bijective parents
and three binary conditional laws for lineage propagation. Zero
transitions are valid, all-zero rows are not. Expand a factor step
with factor_matrix and compare canonical output. No automatic dispatch.

### Local parent estimation
Use exact tuples of eight or 24 binary triples, with graph labels
None or integer axes 0..2. Boolean or float axes are invalid.
Equal evidence ties resolve to the first label in fixed order.
The conservative evidence rule is not an empirical confidence level.
Averaging integrates one future state only, not a persistent random
graph or parameter trajectory over multiple steps.

### Persistent Bayesian study
Use observed history lengths 8 or 24 and horizons 1..3. Hypothetical
updates are branch-local. Actual future states must not enter fitting.
At one step integrated and frozen coincide; later they need not.
Verify retained commitment and canonical receipt before interpretation.

### Modular exact queries
Use complete disjoint modules, directed candidate ports and ordered
distinct query axes. Closure errors mean the bounded exact contract
cannot answer; do not silently prune allowed parents or substitute
marginal means. Fraction results are local, not wire payloads.

### Modular sample precision
Provide an explicit seed and bounded sample budget. Sample PMFs
are empirical. Event estimates stream fixed looks; abstained means
the requested conditional sampling tolerance is not met. Do not
reinterpret intervals as real-world forecast confidence.

### Modular interventions
Schedules must contain unique future-step/axis pairs and binary
values. Forced values must not update local posterior evidence.
Compare empty schedules with exact observational predictions.
Paired contrast intervals cover only conditional simulation error
under ideal iid pairs and a single fixed look.

### Structural counterfactuals
Supply a canonical three-child graph and complete natural factual
trajectory. Distinguish retrospective factual conditioning from
prospective prediction. An ambiguous interval does not authorize
a directional claim. Exact bounds apply only to the stated class.

### Candidate port posterior
Check declared directed ports, complete partition, observed history
and exact rational external penalty. Unlisted ports are not evaluated.
MAP subsets and posterior inclusion mass do not establish causality.

### Adaptive modular evidence
Use exactly 48 observed states and the existing bounded scope.
Check normalization of each child's reset and parent-subset
posteriors. A reset posterior is conditional on fixed candidate
hypotheses, not a calibrated change detector.

### Integrated world report
Use a new output directory. Keep JSON beside HTML. Exact replay
compares canonical bytes from fixed fixtures; it is not external
authentication. Distinguish prospective and retrospective sections,
and sampling error from structural/model uncertainty.

### World laboratory configuration
Launch with --serve explicitly and use the printed 127.0.0.1 URL.
Check directed candidate ports, matching thresholds, bounded schedule
triples and explicit exact/sampled method. Unsupported closure fails
closed. Stop the local example with Ctrl+C; do not expose it publicly.

### Temporal report
Check observed end equals issuance origin and target start follows it.
The target must never enter the issuance function. Reset mass is not
calibrated change detection; overlapping windows do not establish
independent evaluation. Use bounded exact report replay.

### Hypothesis comparison
Use a new output directory. Compare identical observed windows and
targets. Do not rank undefined structural metrics as zero, compare
the privileged oracle as deployable, or treat overlapping origins
as independent observations. Replay canonical output locally.

### WO-08 stress replay
Use a new output directory and run the module from the repository
root. Preserve the locked protocol and report digest. Common shock
is deliberate misspecification, not a fixture bug. Do not tune
after inspection and call the same evaluation a holdout.

### Shared innovation mixture
Use 48 observed states, at most six axes, valid modular scope and
strict rational marginals. Check exact mass and marginal invariance.
The grid is a predictive mixture weight, not a latent causal probability.

### Innovation partitions
Use two to six binary axes and 48 observations. Check partition
coverage, prior normalization, full support and marginal
invariance. The posterior is conditional on fixed contamination
and a restricted hypothesis family.

### Partition-intensity diagnostic
Check the 24 historical predictive updates, exact prior normalization,
singleton uniqueness, marginal invariance and fixed-mode parity.
Supplied diagnostic predictions require caller-owned provenance.
Known generator marginals are privileged, not learned forecasts.

### Structured marginal diagnostic
Check exact flexible-reference parity and independent sequential
family evidence. Keep privileged marginal reference separate
from a correlated joint oracle. Improved partition posterior
mass need not imply lower predictive Brier loss.

### Joint family diagnostic
Verify fixed within-family parity, equal prior, 24 past-only
predictive updates, normalization of both family weight rules
and full-support joint laws. Distinguish independent marginal
evidence from full partition likelihood. Supplied predictions
require caller-owned temporal provenance.

### Frozen predictive dynamics
Check one-step parity, fixed evidence, exact probability mass,
and path enumeration. Persistent and redrawn semantics differ
after one step; neither learns from simulated outcomes. Pilot
scores are descriptive synthetic results, not independent evidence.

### Issue #118 P3-C replay, sparse oracle or structure diagnostic
Run `uv run --no-sync --extra dev python -m pytest -q tests/unit/test_issue118_p3c.py`
from the repository root, then invoke
`uv run --no-sync --extra dev python scripts/research/issue118_p3c.py --output $env:TEMP\issue118-p3c-unique.json`
with a new output path each time. The CLI uses exclusive creation and prints
the canonical report and source SHA-256 values; it writes aggregate metrics,
never generated paths. Two accepted full runs both produced report digest
`98cf396b3c277696511f0aebb6ae51590b38b2f64c8af5eb4db4e11d821448db`.

The first complete scoring attempt stopped with `KeyError` when an exact truth
PMF omitted impossible states but `_brier_excess` indexed them as if listed.
Omitted truth states now have probability zero; candidate predictions must
still cover all 64 states. The regression is
`test_brier_scoring_treats_omitted_oracle_states_as_zero_probability`.
Three later report files with digest `6fc7f38b...` are superseded: cyclic
parent tuples were not canonical before the diagnostic compared tuple keys,
which hid true structure mass for wraparound parent sets. The fix sorts parent
axes; `test_cyclic_true_parent_sets_use_canonical_axis_order` and
`test_parity_three_diagnostics_assign_mass_to_the_true_structure` pin it.
An earlier diagnostic average over symmetric polarities was also removed;
the report now gives the conditional Beta mean for the exact true hypothesis.
Do not cite metrics from either the incomplete attempt or the superseded
digest. Accepted protocol, full tables and interpretation are in the
[P3-C record](changes/M1C_04_ISSUE_118_P3C.md) and
[model card](model_cards/ISSUE_118_P3C_SYNTHETIC.md).

### Complete joint pool: numerical rejection
For the opt-in [joint pool](../../src/mirrormind/domains/retail/census_joint_pool.py),
inspect each expert's canonical state order, positive finite float
probabilities, normalization and update count. If multiplication loses support,
the update raises rather than clipping probabilities. Preserve the original
immutable state and investigate the upstream law; do not silently substitute
a different prediction. This is a local research primitive, not a recovery
or authenticated receipt service.

For expert composition, check the exact 48-state binary history and the
fixed 24-state cutoff. An all-axis context scope is intentional in this
specific experiment. Compare the frozen six-axis regression before changing
family priors, recency windows or intensity fitting. Exact rational fitting
is potentially expensive; do not silently replace it with an approximation.

For the sequence runner, check that target index 48 uses exactly the
first 48 observations and uniform weights; compare prefixes when testing
a suspected look-ahead. The final step has no observed target.
The cap is 96 observed states, not 97; the 97th state can be used
externally for scoring the final issuance. Do not mistake a valid binary
tuple for authenticated chronology.

If the integer-scaled fit rejects a probability scale, inspect marginal
denominators, block partition support and intensity-grid assumptions.
Compare against the existing full rational fit; do not add a numerical
fallback. The explicit joint-pool replay checks a fixed six-axis path.

For the offline joint laboratory mode, check the four required JSON
string fields and the 0-8 update budget. Duplicate fields are rejected.
A final step has no observed score. Compare report and history digests
only on the same configuration and implementation; a digest is not
authenticated provenance or empirical evidence.

### Frozen joint trajectory diagnostics
For [predict_frozen_joint](../../src/mirrormind/domains/retail/census_joint_trajectory.py),
use the [P4 source walkthrough](CENSUS_JOINT_TRAJECTORY.md), then check history,
ordered projection axes, explicit strategy and semantics.
A one-step parity or probability audit failure is an error, not a reason
to substitute a different prediction. Zero individual component masses
are valid; the pooled complete law must have positive support. Compare the
locked H5 test against the frozen P4-B report before changing semantics.

For the offline trajectory configuration, verify exactly eight string fields,
the 2-3 axis and 1-5 horizon bounds, and distinct ordered projection indices.
A large H5 report is expected (32768 paths at three axes). The report is
unscored; do not substitute simulated future states for actual evidence.

### Joint structure/intensity recovery study
Reproduce the frozen [P4-E study](changes/M1C_04_ISSUE_118_P4E_RECOVERY.md)
from the repository root with:

```powershell
$env:PYTHONPATH = "src"
uv run --no-sync --extra dev python scripts/research/issue118_p4e.py `
  --output docs/engineering/evidence/issue118_p4e_synthetic_recovery.json
uv run --no-sync --extra dev python -m pytest -q `
  tests/unit/test_issue118_p4e.py
```

Compare both summary and replicate JSONL SHA-256 values and scenario IDs
with the [diagnostic card](model_cards/ISSUE118_P4E_SYNTHETIC_RECOVERY.md).
If the digest differs, first verify Python source revision, the protocol ID,
canonical state order, seed labels and report newline/encoding. Do not update
the expected digest to make a failure disappear; inspect changed laws and
metrics, create a new protocol version, and preserve the old output.

For a probability mismatch, verify the generator separately: one
Bernoulli(1/2) value per partition block, independent values across blocks,
then the declared mixture with independent axes. Check every law sums exactly
to one and each axis remains at marginal `1/2`. For parameter recovery,
separate posterior mass on the partition, intensity and joint pair. A good
held-out score does not prove the latent pair was identified. Out-of-grid and
switching scenarios have no parameter recovery claim. All six results remain
synthetic; none authorizes empirical evaluation or model promotion.

### P4-E custom output evidence link

For a custom --output path, the P4-E summary's replicate_results_file must
equal the basename of the actual sibling JSONL. Resolve it relative to the
summary directory and compare its bytes against replicate_results_sha256.
The focused regression test_p4e_custom_output_links_actual_replicate_file
exercises a custom multi-suffix basename in a fresh directory.

P4 hosted quality checks include whole-package mypy and strict retrieval
mypy beyond the temporary six-check local gate. If the frozen trajectory
kernel accumulator or mixture branches fail inference, check the explicit
nested row and WeightedKernels annotations rather than changing weights,
formulas or suppressing diagnostics.

## P5-INT-01 exact structural prediction

For mismatched mass, inspect residual XOR, bit order and common likelihood/predictive denominators before changing priors. Run `python -m pytest -q tests/unit/test_census_structural_residual.py`; compare sequential Fraction oracle and frozen P5-E fixture. Never clip a failed mass check or infer source/causal authority. See [walkthrough](CENSUS_STRUCTURAL_RESIDUAL.md).

## P5-INT-02 multiscale

For weight mismatches check transition versus state counts, target index, and update AFTER issuing. Compare fixed-share 1/16 (not P3's 1/8) and all four full PMFs. Run `python -m pytest -q tests/unit/test_census_structural_multiscale.py`; see [walkthrough](CENSUS_STRUCTURAL_MULTISCALE.md). Initial Ruff import sorting and mypy tuple inference diagnostics corrected without changing predictive behavior.

## P5-INT-03 dictionary pooling

For mismatches check expert order, generic joint-before-factorized ordering, hazard prior before issuance, and hazard likelihood from the actually issued conditional law. Run `python -m pytest -q tests/unit/test_census_dictionary_pool.py`; compare frozen P5-F fixture and [walkthrough](CENSUS_DICTIONARY_POOL.md). Never renormalize away a failed support check.

## P6 temporal context

See [temporal context posterior](CENSUS_TEMPORAL_CONTEXT.md). Verify exact tuple bounds, five-state warmup, parent index ordering, size priors and count chronology before comparing predictive laws. No source or causal authority.

## P6 structured functions

See [structured temporal functions](CENSUS_TEMPORAL_FUNCTIONS.md). Check canonical table order, complement semantics, bitsets and Beta evidence before comparing PMFs.

## P6 temporal pool

See [temporal pool](CENSUS_TEMPORAL_POOL.md). Inspect issuance-time weights and suffix target counts; never update before observation or score the final target.

## M4 maintenance proposal diagnostics — planned only

There is no maintenance runtime to debug yet. For future M4-02 work, first
inspect core/contracts.py::ScenarioSpec,
modules/simulation/gateway.py::SimulationGateway and
modules/simulation/worldkernel_mapping.py::build_worldkernel_exchange_request.
The current engine mapping is inventory-specific; an unsupported maintenance
world should be rejected rather than coerced into retail fields.

Use the [M4-01 proposal](changes/M4_01_SYNTHETIC_MAINTENANCE_SELECTION.md)
to design the adapter and tests. When implemented, debug temporal failures by
printing only aggregate origin/availability counts, not asset payloads.
Compare each forecast prefix against available_at <= origin, and each
seven-day label against a fully elapsed future window. For simulator
mismatches, replay the same seed and compare policy state copies, daily
hazards, maintenance transitions and integer downtime accounting. A matching
digest proves byte-stable replay only; it does not prove model validity,
authenticity, safety or action authority.

## Revision-bound quality receipt

Inspect the first failed check, tree SHA, integrity status and durations
in [the local gate](LOCAL_QUALITY_GATE.md). A failed dependency check
does not authorize an installation; inspect the reviewed environment.
A dirty checkout or changed inventory invalidates the receipt. Compare
hosted jobs separately; coverage moved to the required Python 3.11 test
job, not removed. Do not relax the coverage floor or required checks.

## Temporal mask or grouped-law mismatch

For an issuance at t, compare the rolling preparation with
`_prepare_history(history[max(0,t-w-5):t], TRIPLE)`. Inspect the
oldest-bit shift at 96 targets and the canonical parent order.
Compare the grouped exact PMF with the full public function fit before
float conversion or weight mixing. On a mismatch stop the regression
run, preserve the receipt and input identity, and do not relax the
comparison tolerance or reuse old gate evidence. See
[temporal pool](CENSUS_TEMPORAL_POOL.md).

## OIDC optional NumericDate regression

A signed token with a malformed optional `nbf` previously passed the route because PyJWT coerces some values to integers. Check the signed claims after signature verification: the same bounded NumericDate predicate applies to `nbf` when present. The regression expects generic 401 for boolean, string, negative, null, nonfinite and future values, and retains a valid past `nbf` and omission. No live issuer is contacted.

## M3-01 resource denial

Run `python -m pytest -q tests/unit/test_resource_authorization.py tests/integration/test_api.py`. Check exact issuer, subject, tenant, code-owned scope and grant; inspect trusted fictional partition configuration locally without logging identities or credentials. Unknown resources and malformed requests deny before indexing or provider entry; never widen permissions to make a fixture pass. See [scope and limits](changes/M3_01_RESOURCE_AUTHORIZATION_AND_JOB_HANDOFF.md).

## M3-02 worker and lease recovery

Run the focused local regressions from the checkout root:

    python -m pytest -q tests/unit/test_durable_jobs.py::test_worker_argv_uses_direct_interpreter_process
    python -m pytest -q tests/unit/test_durable_jobs.py::test_supervisor_crash_reaps_worker_and_restart_recovers_lease

For the Windows process-containment issue, compare the command selected by
`job_supervisor._worker_argv()` with `sys._base_executable`. A virtualenv
launcher may have a PID different from the Python child PID; if a child is
started through that shim, a Job Object assigned to only the launcher may not
own the workload process. The supported Windows command starts the base
interpreter and adds the active venv `site-packages` path before running the
fixed worker module. The regression checks the direct command and confirms the
PID captured by `_ProcessTree` equals the child Python `os.getpid()`.

After supervisor termination, expect the worker to be reaped by the OS process
boundary/parent guard. A still-running SQLite row remains `running` until its
lease expires; `JobStore.get()` then settles it back to `queued` (or fails it
when attempts are exhausted). A restarted supervisor claims generation 2 and
persists only a matching response. If it reports `invalid_output` or
`worker_failed`, inspect fixed status codes and the test's bounded protocol;
never print stdout, stderr, token values or the SQLite payload to logs.

The Windows reproduction does not establish Linux behavior, power-loss
durability, multi-host locking or hostile-code isolation. Do not reset a
corrupt DB, extend the lease, enlarge deadlines or weaken the gate. See
[M3-02](changes/M3_02_DURABLE_SYNTHETIC_JOBS.md).

## M3-03 budget rejection

Run the simulator fail-closed regression and local ledger regressions:

    python -m pytest -q tests/unit/test_worldkernel_runner.py::test_local_runner_rejects_nonzero_model_budgets_before_execution
    python -m pytest -q tests/unit/test_durable_jobs.py -k 'budget'

The first parameterized test proves nonzero `max_model_calls` and
`max_output_tokens` are refused before `Popen`. The ledger tests use an explicit
`LocalBudgetPolicy` and fake counters to verify owner/tenant scopes, concurrent
reservation, settlement, recovery and fencing. If a budget test reports
`local synthetic budget exhausted`, inspect the supplied policy, exact scope
key and persisted generation charges before changing a limit. A zero or absent
policy does not imply production capacity. The agent orchestrator's three-turn
cap remains a test-double invocation count, not provider billing/token usage;
no commercial provider is called. See [M3-03](changes/M3_03_SERVER_ENFORCED_BUDGETS.md).

## M3-04 local events, health and restore

Run `python -m pytest -q tests/unit/test_durable_jobs.py -k 'health_snapshot or backup or restore or redacted_structured_event or exception_text or logging_failure'`.
Inspect event attributes, not worker stdout/stderr; only a fixed outcome,
attempt and bounded elapsed milliseconds are emitted. Health errors are raised as unavailable or semantically invalid store failures; a successful snapshot reports `schema_status=supported` and schema v4 without owners or job IDs. A direct SQL file that violates quotas, idempotency, state/fence or ledger invariants must fail closed. Backup uses a two-second lock deadline; run `test_backup_contention_is_bounded_and_preserves_source_and_destination` to verify source bytes remain identical and no partial destination is installed. The exception-text regression injects a synthetic secret in a
process-launch failure and verifies only the fixed failure code is logged.
For restore failures, compare source and destination paths first: source
must be a valid exact schema, destination must be a new local path, and any
invalid row/digest prevents installation. Never overwrite or delete the live
database to make a restore test pass. See the [M3-04 operations walkthrough](changes/M3_04_REDACTED_OPERATIONS_AND_RECOVERY.md).

## M3-05 synthetic job measurement

Use a clean committed candidate, then run
`uv run --no-sync --extra dev python scripts/measure_local_synthetic_jobs.py --iterations 16`.
The receipt is written under ignored `results/` and names the current SHA. A
nonzero exit is a recorded workload failure, not a timing outlier to discard.
Report sample count and platform with every percentile. v2 measures up to four concurrent submitters but retains one sequential worker; it also records CPU/available memory, database/WAL/SHM bytes, backup lock refusal and synthetic lease-recovery time. No accepted latency goal exists; do not infer multi-worker capacity, SLO or Linux behavior. See the [M3-05 protocol](changes/M3_05_LOCAL_SYNTHETIC_JOB_MEASUREMENT.md).

## M4-03 compatibility regressions

Run `python -m pytest -q -rs tests/integration/test_maintenance_cli.py tests/unit/test_worldkernel_runner.py` to investigate cross-domain or worker launch regressions. Inspect unexpected import errors and distinguish absent engine skips from actual pinned-engine execution. A maintenance mapping must reject before worker launch; do not relax the allowlist. See [M4-03 acceptance](changes/M4_03_COMPATIBILITY_ACCEPTANCE.md).

## B-06 local preparation (unpublished)

Run `python -m pytest -q -rs tests/unit/test_b06_qualification_preparation.py` for preparation regressions. The preparation CLI prints status only; do not interpret missing aggregate memory or fault-recovery evidence as a pass. See [B-06 proposal](changes/B06_OPERATIONAL_ACCEPTANCE_PROPOSAL.md).

The cgroup snapshot decoder is deliberately pure; missing or invalid counters must not become zero. The interrupted-claim test uses a six-second test-only lease and real elapsed time, not the production lease or an active-worker failure.

## B-06 offline image preparation

Run `python scripts/check_b06_build_inputs.py` and `python -m pytest -q -rs tests/unit/test_b06_build_inputs.py` for static preparation only. No command invokes Docker. A missing image or wheel is a blocker, not permission to download.

## B-06 context validation (preparation only)

Use `python -m pytest -q -rs tests/unit/test_b06_build_context.py` to exercise the static context validator. A matching wheel hash/RECORD or source manifest is not an ABI, provenance or build authorization.

The exact setuptools wheel contains `setuptools/script (dev).tmpl`. Only archive members accept literal parentheses; staged paths retain the original stricter alphabet. See the offline image protocol for the preserved acquisition and reinspection limitations.

## B-06 builder isolation preparation

Read [B-06 reversible isolation procedure](changes/B06_BUILDER_ISOLATION_PREPARATION.md) before any future firewall work. The pure planner refuses remote-only operation, unrelated WSL work, name collisions and ambiguous rollback. A local recovery operator and separately reviewed watchdog are mandatory.

The [journal tests](../../tests/unit/test_b06_isolation_journal.py) exercise real process exit around fictional SQLite transitions. They do not establish Windows firewall recovery.

[B-06 adapter regressions](../../tests/unit/test_b06_isolation_adapter.py) cover lost create/remove responses before and after fictional writes, with no automatic retry.

[Cross-process recovery regressions](../../tests/unit/test_b06_isolation_process_recovery.py) preserve uncertain create/remove outcomes and foreign fixture rules; no automatic retry or live firewall evidence.

[Supervisor tests](../../tests/unit/test_b06_isolation_supervisor.py) exercise a real short fixture timeout without any live firewall interaction. Do not infer operational deadline enforcement.

[PowerShell preparation tests](../../tests/static/Test-B06WindowsIsolationPreparation.ps1) validate source guards and fictional comparisons. Do not remove live guards to diagnose real firewall behavior.

An HMAC-valid old journal can be replayed without an independently trusted current head. B-06 requires that external binding; the fictional tests are not proof of deployed key/checkpoint custody.

A valid HMAC on an older journal or checkpoint does not establish freshness. B-06 requires an independently trusted current head and rejects authenticated history/clock rewrites; no host-level recovery is proved.

[Direct-image protocol tests](../../tests/unit/test_b06_direct_image.py) reject altered plans, path escape and incomplete fictional evidence. No container behavior is demonstrated.

[Direct transfer tests](../../tests/unit/test_b06_direct_transfer.py) reject malformed archives and terminal sequence failures. Actual Docker readback compatibility and process termination remain untested.

A timed-out local Docker CLI is not evidence that the daemon stopped its operation. See [locked transport tests](../../tests/unit/test_b06_direct_executor.py) for the narrower immediate-child fixture evidence.

Docker CLI --storage-opt help is not proof of quota support for the observed containerd snapshotter. See [B-06 storage decision](changes/B06_OFFLINE_IMAGE_PREPARATION.md).

The monitored preparation budget is not a hard quota. A reported SizeRw is not physical backing-store allocation. See [monitor tests](../../tests/unit/test_b06_direct_monitor.py) for fictional boundary cases.

The unified controller refuses incomplete or stale fictional evidence and latches failure without retry. See [integration tests](../../tests/unit/test_b06_direct_controller.py); actual daemon cancellation and durable intent remain unverified.

For B-06 direct preparation, a pending [intent journal](../../scripts/prepare_b06_direct_intent.py) record, uncertain commit, invalid chain or SQLite sidecar is a refusal, not permission to retry. Preserve the files; reconcile exact daemon/object IDs under independent operator authority. Do not delete a rollback journal to force inspection. The journal is not authenticated custody or proof of live operation.

A matching client binary and context digest is not sufficient to activate B-06. The observed context includes GODEBUG and OTEL metadata; the [client verifier](../../scripts/prepare_b06_direct_client.py) reports their presence without exposing the endpoint and refuses binding. Do not edit the real Docker context or interpret metadata as proof of network activity.

An unexpected file, directory, link or changed byte in a [B-06 exclusive profile](../../scripts/prepare_b06_direct_profile.py) causes refusal. Preserve the profile and any partial preparation; do not overwrite it, copy personal Docker configuration or treat a sanitized proposed environment as an enforced sandbox.

The read-only B-06 descriptor survey found inherited Authenticated Users mutation grants on the D: profile and ancestor paths. Preserve the profile and do not modify inherited ACLs of the repository or volume. A fresh restricted custody root and a reviewed token/ancestor policy are needed before activation; the classifier is not Windows AccessCheck.

The dedicated custody root was created with a protected DACL and tested using current administrator and derived restricted tokens. Preserve the nonsecret probe and receipts. A matching archive or successful access probe is not independent custody approval; refuse any drift or unexpected destination and do not copy or dispatch without the scoped review.

If the B-06 stage copy primitive fails, preserve the session destination and reconcile it; never retry into an existing directory. No operational copy or Docker execution is authorized by fixture success.

Get-VHD could not query the expected Hyper-V WMI class on the observed Windows host. Do not attach disks, enable Hyper-V or start WSL to bypass this read-only observation. Host volume capacity is not VHDX filesystem capacity or active daemon identity.

The information-only Virtual Disk API succeeded where Get-VHD WMI failed. Do not interpret a 1 TiB virtual disk size as usable free space; physical file length and caller-available host capacity remain separate. No disk attachment is needed for this metadata query.

A Docker API identity can remain stable after WSL guest storage disappears. Check the HCS attachment event, controller/slot, guest process epoch and current event cursor; never infer continuity from a responding API. The observed detach at HCS record 11135 stopped the idle trial; Resource Saver remains an unverified explanation. Do not auto-rebind after refusal.

For B-06 HCS inspection, use the read-only collector with an existing cursor and exact VM GUID. Compare the anchor hash with a previously retained observation. A gap, unavailable/disabled log, changed tail, target VM event or exceeded deadline is a refusal, not permission to rebind. Historical replay of actual event 11135 used a synthetic clock; it is not live monitoring evidence.

For a B-06 cursor journal, inspect the exact header pin and ordered canonical records read-only. A pending intent or partial record is uncertain; never reopen for writing, auto-recover, or infer success. A terminal refusal retains the last accepted cursor. The hash chain detects inconsistencies, not a privileged rewrite or rollback of a coherent history.

The fixed Windows PowerShell executable can legitimately have multiple hard links due to system servicing. The supervisor permits those links only for the fixed regular system binary after checking ancestors and absence of reparse points; evidence and collector scripts retain the single-link restriction. A failed historical fixture is retained, never resumed.

When docker-desktop WSL is stopped, the adapter returns before Docker info or guest shell dispatch. A passive list query is not an instruction to wake WSL. Retain the historical detach and obtain a fresh reviewed attachment epoch before a live measurement exercise. Do not substitute historical capacity or silently change suspension settings.

Do not select a Docker backend process by name alone: two backend PIDs may be present. Only a named-pipe observation identifies its server. A changed PID, creation time, executable identity or missing endpoint refuses the acquisition; a stopped WSL must be refused before opening the pipe. A detached generation is retired, even if the daemon ID later matches.

The Docker backend executable may exceed the client limit. The backend-only digest uses a distinct fixed 192 MiB limit; do not broaden the default client or evidence bounds. If passive timing consumes the three-second window, refuse; do not assume an active query is faster.

A persistent HCS worker is disposable: close it after a refusal, timeout, malformed response or changed source. Never restart it automatically to continue a rejected observation. Its transport reaps the immediate child; descendant pipe ownership may remain uncertain.

If the Windows job assignment fails, do not release the bootstrap or retry the observation. If job termination, zero-active query or pipe cleanup fails, report uncertain cleanup; do not infer success. The earlier immediate-child-only limitation still applies to the shared one-shot transport and non-Windows fixture path.

The shared one-shot transport refuses job assignment failure, timeout, surviving descendants and uncertain cleanup. The Windows bootstrap gate is binary so input bytes are not translated. A nominal child exit code of zero does not override a surviving job member.

For an unexpected surviving job process, inspect the fixed acquisition-stage label, executable basename, active count and best-effort member snapshots. PID membership and wait-state observations are point-in-time diagnostics, not stable identity or proof of a kernel accounting race. A diagnostic failure does not bypass termination. Preserve the terminal session and never retry it.

A host-stage deadline refusal can be investigated using the persistent host worker. Cold startup is not free; do not include a cached observation or weaken the original deadline. Reconcile each fresh response, preserve path and source pins, and close the worker on refusal. Source pin checks cover three named modules, not every transitive import or loaded executable identity.

For repeated endpoint latency, warm the fixed worker outside the cycle without native dispatch before authorization. A hash-only proxy measures process overhead and full-file hashing, not live pipe behavior. Never replace fresh observations with cached identity; refuse on mismatch, expired deadline or transport failure. Source pins are not complete loaded-image or transitive dependency attestation.

A passive WSL worker refusal closes the job, including contained descendants. The outer request deadline bounds acceptance, not necessarily cleanup duration. Job member count is a point-in-time check, not comprehensive identity attestation. The base interpreter lacks packaging, so worker-side listing code intentionally needs only the standard library. Do not install dependencies to make the passive worker run. Combined passive proxy omits daemon, guest, journal and native endpoint costs.

For WSL guest-binding survivor refusals, inspect qerr, nativeerr, openerr and waiterr (Win32 numeric errors), bootstrap PID and cleanup=empty. The fallback uses K32GetProcessImageFileNameW and redacts the path to an allowlisted basename. Unknown image remains unknown when neither API resolves it. Existing process-creation/termination auditing was disabled during the thirty-cycle refusal; do not infer an image from a reused PID or enable auditing without separate approval.

Direct guest transport refusals use direct_pid rather than bootstrap PID; preserve the original survivor and cleanup diagnostics. No retry or fallback. The direct implementation uses CPython private _winapi and temporarily inheritable stdio handles; callers must avoid concurrent broad-inheritance creation. A controller crash before assignment could leave a suspended, undispatched process. A successful passive list does not reproduce the live guest lifecycle.

The direct guest trial observed wslhost.exe and conhost.exe still running at root/pipe completion. A natural drain is not a process-name exception: any member still active at expiry causes refusal and mandatory termination. Initial member diagnostics are retained on refusal; a successful result records job_drain_initial_active and job_drain_ns. Terminating a job never converts a refusal into success. Initial generation binding must explicitly use direct_launch=True and await_job_exit=True; no fallback. Historical cause is not proven until actual guest evidence supports it.

For persistent worker cleanup failures, job_empty_verified remains false when termination, accounting, or job handle closure fails. A bounded wait and safe thread/pipe cleanup are still attempted after the job close attempt. Treat the propagated exception as refusal; secondary cleanup exceptions may retain the first error in exception context. Do not retry closed transports or infer successful cleanup from closed=True alone.

For a separately authorized profiling trial, pass a new empty timings list to guest.measure per cycle. Capture ordered rows outside the transport; returned=True is not acceptance, since subsequent validation or deadline checks may refuse. Refusal may yield a partial trace. Rows contain no command output, identifiers, exception payloads or paths. Do not treat sums as exact end-to-end elapsed time: setup, inter-stage checks and diagnostic overhead remain outside the recorded intervals.

Use ProfileSession only in fixture tests or a separately reviewed and authorized diagnostic harness. Check stopped and records after every invocation, including exceptions; audit=REFUSED with reported_accepted=True means the supervisor returned acceptance but diagnostics are inconsistent. Do not rerun or change the accepted journal. A missing metric phase or first finish gap remains null. Caller must separately persist the trace and reconcile the journal; a valid trace alone is not acceptance evidence.

For a diagnostic persistence interruption, retain both sibling directories and the independently retained diagnostic header digest. Read-only profile_journal.inspect reconciles the cursor chain with the diagnostic prefix; a missing completion may coexist with a cursor acceptance. Never reopen for writing, reconstruct missing timing rows or infer rejection from missing diagnostics. A malformed/torn record refuses inspection; preserve its bytes and inspect the original cursor independently. Persistence costs occur outside the measured ProfileSession cycle and affect subsequent finish gaps.

Diagnostic cursor snapshot mismatch still refuses reconciliation. Both snapshots perform the complete existing inventory, canonical byte and transition validation; any observed discrepancy is terminal for the diagnostic session. The optimization does not make the snapshots atomic or establish independent anti-rollback protection.

## B-06 ALT-02 offline journal diagnostics

Run the fixture regressions with `PYTHONPATH=src`:

```powershell
python -m pytest -q -p no:cacheprovider tests/unit/test_b06_alt02_contracts.py tests/unit/test_b06_alt02_journal.py
```

- `rollback_detection=unavailable_no_external_anchor` means inspection scanned a structurally valid prefix but the caller supplied no previously retained anchor. A valid tail rewrite or truncation can still pass that scan.
- `rollback_detection=unavailable_structural_inspection_failed` means inspection could not decode the current journal, so its last-acknowledged in-process anchor could not be compared. Preserve the files; do not classify this as “no anchor” or repair the bytes.
- `rollback_detection=mismatch_supplied_anchor` means the complete scan differs from the supplied directory/header/count/tail anchor. Stop and preserve both values.
- `persistence_outcome=uncertain` means some write/flush/fsync or post-write check failed. The writer is poisoned; never retry, reopen or treat structural readback as acknowledgement.
- `physical_persistence_confirmed=false` is permanent in this design. A successful file `fsync` and readback do not prove parent-directory durability or power-loss survival.

If the local AppContainer returns Windows error 5 while a synthetic backup test calls `os.link`, preserve that as a runner boundary. Do not change the backup implementation or skip the test; use the repository's unchanged local gate in an approved execution context and retain both receipts.

ALT-03 methods ending in `_fixture` consume supplied values only. `LinuxAdapterBlocked` is an intentional fail-closed result, not a test failure to work around. See the [cross-platform matrix](B06_PLATFORM_EQUIVALENCE.md) before interpreting fixture output as OS evidence.

## PR #136 audit regressions

Use [the audit walkthrough](changes/PR136_AUDIT_CORRECTIONS.md) to investigate the seven findings against baseline `86546e4`. For a late Linux read, run `test_linux_reader_rejects_bytes_returned_after_deadline`, then compare `O_NONBLOCK` and regular-file checks in `prepare_b06_alt06_linux.py`; the test rejects late-returned bytes but cannot reproduce a syscall that never returns. For cycle-one mismatch, run `test_first_cycle_journal_clock_matches_integrated_session` and trace `validate_session_time` through `Journal._append`, `_scan`, and `DurableSession.reconcile`. For state mutation, run `test_acknowledged_state_nested_values_are_detached_from_writer` and inspect the deep-copy boundary under the journal lock. For controller races, run `test_concurrent_begin_calls_serialize_and_fail_closed`; `RLock` is per object and process. Image/wheel static checks do not build or install artifacts.

## G-02 process interruption

For the [G-02 process interruption regression](changes/G02_PROCESS_CRASH_RECOVERY.md), run python -m pytest -q -rs tests/unit/test_atomic_governed_publisher.py -k process_exit_before_commit. Exit 73 and the flushed marker must occur only after the actual uncommitted successor is visible in the child connection. If not, retain the failure; do not reinterpret an early exception as crash recovery.
