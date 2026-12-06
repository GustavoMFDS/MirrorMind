# Learning while building

## B-06 Linux helper deadline exercise

Trace `_LinuxSmokeSession.run()` in
`scripts/run_b06_alt06_linux_smoke.py`. Follow the request token and absolute
monotonic deadline into `_worker_main()`, then through
`_collect_observations()` and back through the bounded executor. Draw the
state transitions `ready -> running -> completed|invalidated`; identify why
the parent, rather than the child, decides whether evidence arrived in time.

Run the tests listed in the
[ALT-06 helper contract](changes/B06_ALT06_OPERATIONAL_READINESS.md#bounded-execution-of-the-read-only-smoke).
Change a controlled fixture to delay past its deadline and check that the
parent rejects its output, attempts termination, and confirms cleanup before
reporting a completed failure. Change it to emit partial or oversized JSON and
observe that no partial report is accepted. Inject an unverified cleanup result
and confirm that the session becomes terminal, reports `BLOCKED`, and requires
recovery. Do not replace these fixtures with a real hung kernel call: neither
Python nor Linux userspace can promise that SIGKILL interrupts an uninterruptible
syscall at a precise wall-clock time.

## B-06 ALT-06/07 investigation exercises

Read the [ALT-06 readiness walkthrough](changes/B06_ALT06_OPERATIONAL_READINESS.md),
[`prepare_b06_alt06_linux.py`](../../scripts/prepare_b06_alt06_linux.py), and
[`test_b06_alt06_linux.py`](../../tests/unit/test_b06_alt06_linux.py). These
tests use bounded synthetic kernel-record strings; none probes Linux or
changes the host.

1. In `parse_proc_stat_starttime`, explain why the final closing parenthesis
   matters and identify the index of field 22 relative to field 3.
2. Extend `parse_mountinfo` with a malformed major/minor device number and
   show that the reader rejects it before producing an identity digest.
3. Trace the before/after checks in `LinuxCgroupV2Observer`. List races they
   catch and races that still require an admitted supervisor/cgroup policy.
4. Compare mode bits with an extended POSIX ACL. Explain what the ACL mask
   limits and why a digest cannot decide whether an owner is trusted.
5. In the [ALT-07 method](changes/B06_ALT07_PERFORMANCE_PROTOCOL.md), derive
   core-equivalents from two `cpu.stat` values and show why the ratio can
   exceed one.
6. Design an external-anchor CAS retry for a timeout. Identify the exact
   condition under which retry is safe and why an ambiguous result freezes the
   session nonce.
7. Explain what `observe_regular_file` proves about journal byte size and why
   its digest and link count do not prove content integrity or exclusive
   custody.
8. Run `python -m scripts.run_b06_alt06_linux_smoke` only on an admitted,
   unprivileged Linux runner. Explain why a listed `cgroup.controllers` value
   and path depth do not reveal inherited parent limits or establish enforcement.
9. Compare `test_linux_smoke_blocks_other_platforms_before_host_probes` with
   `test_linux_smoke_root_guard_records_identity_probe_only`. Explain why the
   first emits `host_reads_performed=false`, while the root refusal reports the
   caller-identity read but leaves adapter checks empty.

10. Trace `test_cgroup_read_error_uses_redacted_attribute_and_errno_code` from
    `_read_at` through `LinuxCgroupObservationError` and `main()`. Then trace
    `test_linux_smoke_reports_safe_cgroup_failure_stage`. Explain what the
    original hosted run proved, what the synthetic tests prove, and what a
    subsequent exact-head Linux run must still establish. Do not treat a
    mocked `EACCES` as the real runner cause or turn `BLOCKED` into success.

11. Run `python -m pytest -q tests/unit/test_b06_alt06_linux.py -k namespaced`.
    Explain why `core_sched.force_idle_usec` is a valid bounded `cpu.stat` key,
    while `core_sched..force_idle_usec` and a three-segment key remain invalid.
    The hosted failure code and this local fixture support the parser fix, but
    do not reveal the exact raw runner row. The later hosted `PASS_READ_ONLY_PREFLIGHT`
    proves only that the hosted runner's read-only observers completed; it does
    not prove enforcement or compatibility with every kernel configuration.

Do not invoke live readers until the target, permissions, anchor, and
single-cycle admission are separately documented. Offline parser tests are
not operational equivalence evidence.

## M4-02 exercise: synthetic risk and paired policies

Read [maintenance guide](M4_SYNTHETIC_MAINTENANCE.md). Work through 28 completed exposure days crossing an age band, and reproduce the seven-day survival product on hand-authored counts. Delay a preceding record in a test fixture and explain abstention. Force a final-day failure and explain why pending repair is not charged. Do not modify or tune the frozen experiment; use separate hand-authored fixtures.


Goal: be able to **explain, change and troubleshoot** this project without outsourcing every step to an AI agent.

## A practical 30–45 minute session
1. Pick one real entrypoint or function from [SYSTEM_MAP](SYSTEM_MAP.md).
2. Open its source and find it in the [symbol catalog](generated/SYMBOLS.md). Read signatures, types, docstrings and all called helpers; don't assume the index captures dynamic calls.
3. Explain inputs, outputs, state changes, exceptions and invariants in your own words.
4. Trace one passing test through the function. Change a small behavior **without AI**, write a test, run it, and review the diff.
5. Ask AI to review your explanation and identify possible omissions, rather than having it write the exercise.
6. Keep a short note: "What I understood / What I can now change / What remains unclear." Only add broadly useful insights to shared docs.

## Python concepts to look up in context
- `def`, `return`, `if`, `for`, comprehensions: control flow and transformations.
- `class`, `self`, `@dataclass`, `@property`: objects, structured state and behavior.
- `typing`, `Optional`, `Protocol`, `->`: type annotations and interfaces (not necessarily runtime validation).
- `try/except/finally`, `raise`: errors, propagation and cleanup.
- `async def`, `await`: cooperative asynchronous code, not automatically parallel CPU execution.
- `with`: context managers and resource lifetime.
- `pytest`: assertions, fixtures, unit versus integration tests.

The catalog captures syntax; use official Python docs, implementation and tests to understand semantics.

## Exercises in increasing difficulty
1. Trace `POST /v1/scenarios/validate` through route, contract and test.
2. Explain how a versioned Pydantic contract validates input and how invalid input is reported.
3. Add a harmless optional validation field in a practice branch, then write tests for old and new payloads.
4. Explain the distinction between a gateway *interface* and a functioning WorldKernel integration.

## OIDC identity and tenant boundary

Use the [OIDC walkthrough](OIDC_API_AUTHENTICATION.md) and trace one
authenticated request through `create_app`, `OIDCAuthenticator.authenticate`,
`_identity_from_claims` and `require_tenant_scope`.

1. Explain why `typ=at+jwt` is checked separately from signature verification,
   why unsupported `crit`/`b64` parameters fail closed and why a token `jku`
   cannot change the configured key source.
2. Change the generated fixture's `X-Tenant-ID` to a tenant absent from the
   signed claim; run `test_oidc_authorizes_signed_tenant_and_required_scope_only`
   and predict the generic 403.
3. Remove the required route scope but keep the identity valid. Explain why
   this produces the same denial body without revealing whether tenant or
   action permission was missing.
4. Remove all OIDC environment settings and run
   `test_oidc_sensitive_routes_fail_closed_when_unconfigured`; public health
   remains available while sensitive operations return 503.

Expected observation: the returned principal is frozen and contains no bearer
token; the two existing workflows still receive only their original typed
inputs. These generated-key tests do not establish real issuer compatibility,
tenant data isolation or production readiness.
5. Draft a future evidence/forecast/simulation flow that keeps observed data, predictions and simulated results distinct, without claiming that it exists.

You should be able to add a contract field, test a route and explain compatibility before agent-led feature work.

## Guided exercise 6 — input validation is not execution (30 minutes)

Read [the contract walkthrough](CONTRACT_WALKTHROUGH.md) and follow
`ScenarioSpec.check_budget` into
`tests/unit/test_contracts.py::test_exceeding_budget_rejected`.
For a nonempty `EvidenceRef.observed_until`, explain why the string
is not an authenticated timestamp or a temporal leakage check.
Trace the HTTP endpoint in [API walkthrough](API_WALKTHROUGH.md).
Write which capabilities are implemented, interface-only or merely
planned according to [the semantic map](SEMANTIC_COVERAGE.md).

## Guided exercise 7 — can this claim be reproduced? (20 minutes)

Choose an ID in [the evidence map](EVIDENCE_MAP.json), open its
guide, source and actual test. Predict the assertion before running
`python -m pytest -q`. Explain how a test could pass while the
accompanying broader prose remains unproved. Document the environment,
limit and next regression you would add.

## Guided exercise 8 — make capability claims falsifiable (30 minutes)

Read [capability promotion gates](CAPABILITY_GATES.md) and
[the reviewed ledger](CAPABILITY_LEDGER.json). Run the focused
`tests/integration/test_api.py::test_live_api_claims_equal_reviewed_capability_ledger`
regression. Explain why `SimulationGateway` is an interface and why
a declared budget and a passing scenario validation do not qualify as
implemented forecasting or world simulation. Identify the precise
provenance and negative tests required for your first M1 feature.

## Guided exercise 9 — synthetic observation gaps are not zero demand (30 minutes)

Read [M1 preflight](M1_DATA_PREFLIGHT.md) and run the standalone
synthetic fixture. Predict the missing day count before comparing
the result with
`tests/unit/test_m1_observation_preflight.py::
test_synthetic_batch_is_bounded_and_reports_gaps_without_imputation`.
Then append one future-dated row and verify its rejection.
Explain why the test only proves **date labels** are bounded
and not historical source availability, license consent,
forecast reliability or simulation safety.

## Guided exercise 10 — what makes a forecast defensible? (45 minutes)

Read the [M1 execution plan](M1_EXECUTION_PLAN.md), the
[dataset card](DATASET_CARD_TEMPLATE.md) and
[forecast model card](FORECAST_MODEL_CARD_TEMPLATE.md).
Explain why the observation date and its first available
date can differ, and design a counterexample demonstrating
temporal leakage despite an apparently valid cutoff.
Before writing a more complex model, specify a
seasonal-naive baseline and **predeclared** holdout.
Explain why no current MirrorMind endpoint can claim
forecast quality from passing ScenarioSpec validation.

## Guided exercise 11 — simulation is not a business decision (30 minutes)

Read the [WorldKernel compatibility gate](WORLDKERNEL_GATEWAY_GATE.md)
and [decision trace template](DECISION_TRACE_TEMPLATE.md).
List which MirrorMind 0.1 scenario fields cannot be sent
unchanged to WorldKernel exchange v1. Predict how an
unsupported intervention, unverified ForecastRef and
world-version mismatch should fail. Distinguish a
conditional simulation outcome from observed sales,
a valid forecast and a human-approved action.

## Guided exercise 10 — rolling-origin forecasts without lookahead (35 minutes)

Read [M1 synthetic temporal backtest](M1_TEMPORAL_BACKTEST.md)
and inspect `examples/m1_temporal_backtest.py:_predict`.
Compute the seven synthetic test-day forecasts and MAEs by hand,
then inspect
`tests/unit/test_m1_temporal_backtest.py::
test_each_one_step_prediction_receives_only_prior_observations`.
Explain why `values[:i]` excludes the target `values[i]`,
and why a rolling one-step assessment must not be advertised
as a fixed-origin seven-day forecast. Finally, contrast a
missing day with a measured zero; the first must trigger
abstention in this demonstration.

## Guided exercise 11 — event time versus availability time (30 minutes)

Read [synthetic as-of availability](M1_AVAILABILITY_PRECHECK.md)
and run the standalone example. Before execution,
predict why January 3 is absent from the January 6
eligible total even though the event occurred before
the cutoff. Trace
`tests/unit/test_m1_availability_preflight.py::
test_unavailable_value_change_cannot_change_eligible_aggregate`.
Change its count and explain why the January 6
aggregate remains unaffected. Then identify the
provenance evidence necessary to verify actual
publication timing for a real-world dataset.

## Guided exercise 12 — do not hide forecast abstentions (35 minutes)

Read [the as-of rolling guide](M1_ASOF_ROLLING_EVALUATION.md).
Predict the three unavailable January origins and
compute the baseline scores on the remaining four
February dates. Read
`tests/unit/test_m1_asof_rolling_backtest.py::
test_all_origins_can_abstain_without_fake_scores`
and explain why a model with 4/7 coverage cannot
be claimed superior to a model scored on all seven
without a carefully aligned comparison. State how
real publication-time evidence would differ
from dates typed into a JSON fixture.

## Guided exercise 13 — immutable does not mean authentic (35 minutes)

Read [the local CSV staging guide](M1_LOCAL_CSV_STAGING.md)
and follow `stage_csv_snapshot` to
`available_as_of`. With the invented fixture,
explain why the Jan 2 value is missing from a Jan 3
as-of view but the Jan 3 recorded **zero** remains.
Then modify one byte while reusing the previous
digest: predict the failure and identify which
source rights and publication dates the check
still cannot establish. Inspect
`tests/unit/test_evidence_snapshots.py::
test_digest_mismatch_fails_before_interpreting_unverified_bytes`
and explain why computing a new digest from an
untrusted file is not proof of publisher identity.

## Guided exercise 14 — staged and evaluated are still not authorized (40 minutes)

Read the [source-method guide](M1_STAGED_ROLLING_BASELINES.md)
and trace `backtest_staged_snapshot` through
`available_as_of`. With the invented weekly fixture,
explain why three of the seven requested one-day
origins abstain and why both baselines score the
**same four targets**. Inspect
`tests/unit/test_staged_rolling_baselines.py::
test_all_forecast_inputs_precede_origin_and_have_available_seven_day_window`
and predict the first and final seven-value input
tuples. Then explain why a zero MAE on repeated
synthetic seasonality is not evidence of licensed
real-world forecasting quality.

## Guided exercise 15 — the right to read is not the right to use (25 minutes)

Read [M5 source due diligence](datasets/M5_ACCESS_REVIEW.md),
then compare the official competition rules and
a third-party archive description. Identify what
would establish authorized **research** use,
what additional terms might control **commercial**
use, and which evidence is missing. Explain why
a SHA-256 match, a publicly downloadable zip or a
Creative Commons license on a *paper* cannot
automatically authorize the underlying data.
Do not download any competition data as part
of this exercise without approved permissions.

## Guided exercise 16 — explain every excluded model-evaluation day

Read [the origin audit section](M1_STAGED_ROLLING_BASELINES.md)
and `src/mirrormind/modules/forecasting/baselines.py`.
For January 29–February 4, predict the seven
nonvalue statuses before reading
`tests/unit/test_staged_rolling_baselines.py::
test_every_requested_origin_has_one_reproducible_nonvalue_audit_record`.
Then remove the final target row or shift its declared
publication past the cutoff. Explain how the
two outcomes differ and why even this precise
diagnostic cannot authenticate a real data source.

## Guided exercise 17 — age of data is not amount of history

Read [the updated staged baseline guide](M1_STAGED_ROLLING_BASELINES.md).
Construct an invented series with one ancient
date and seven recent pre-holdout dates. Predict
why `min_history_days=14` now rejects it even
though the first date is more than two weeks
before holdout. Inspect
`tests/unit/test_staged_rolling_baselines.py::
test_min_history_counts_observations_not_one_ancient_row`.
Lower the threshold to seven and explain why
publication-time abstention is still necessary.

## Guided exercise 18 — bound the read, not only the parser

Read the [bounded stream section](M1_LOCAL_CSV_STAGING.md)
and source `read_staged_csv`. Explain why
`Path.read_bytes()` on a large untrusted file
would allocate bytes **before** the existing
`stage_csv_snapshot` byte cap could reject it.
Read `tests/unit/test_evidence_snapshots.py::
test_partial_stream_reads_continue_until_eof_and_do_not_accept_prefix_hash`.
Change a mocked reader to return one byte at
a time, and verify the final digest still
covers the full input. Explain why this is
not permission to acquire an unauthorized
dataset or send it to an AI model.

## Guided exercise 19 — a CC license is necessary evidence, not a pipeline

Read [the UCI Online Retail source review](datasets/UCI_ONLINE_RETAIL_SOURCE_REVIEW.md)
and compare its original license link with
[the M5 candidate](datasets/M5_ACCESS_REVIEW.md).
Explain why CC BY 4.0 makes the source more
promising for reuse, yet does not waive
attribution, privacy or source-snapshot
integrity. From the UCI feature table, name
which transaction-level fields you would
exclude for a **product-day sales-only**
benchmark. Finally, identify why the
invoice transaction timestamp is not
a cryptographically verified historical
publication timestamp for as-of evaluation.

## Guided exercise 20 — a recorded zero is not an absent observation

Read the [staged quality method](M1_LOCAL_CSV_STAGING.md).
For the invented four-row CSV, predict
`calendar_gap_days`, `explicit_zero_unit_rows`
and `late_published_rows`. Then remove the
Jan 2 `item-A` row and explain why
the gap count changes while the explicit
Jan 3 zero remains. Inspect
`tests/unit/test_evidence_quality.py::
test_quality_report_distinguishes_explicit_zero_from_absent_day`.
Explain why missing internal dates cannot
prove lost customer demand, and why
a complete series needs independent
evidence of expected business operating days.

## Guided exercise 21 — transaction time cannot prove publication time (40 minutes)

Read [the retail projection method guide](UCI_RETAIL_PROJECTION.md)
and follow
`src/mirrormind/domains/retail/uci_transactions.py:
project_uci_retail_rows`.
For three fictional positive lines from the same
product/day plus a cancelled invoice and one
negative return, predict the aggregated positive
quantity and exclusion counts. Read
`tests/unit/test_uci_retail_projection.py::
test_customer_columns_are_not_accessed_or_serialized`
and explain what privacy boundaries the test
does **not** protect upstream.

Next, attempt to identify a trusted `available_on`
for a 2011 `InvoiceDate`. Why does it not exist?
What additional source release history, authorization,
deduplication policy and real-data signoff are required
before such data could be used for a historical
forecast or WorldKernel scenario?

## Guided exercise 22 — inspect a workbook without claiming source approval

Read the [UCI-shaped XLSX guide](UCI_WORKBOOK_READER.md)
and locate `_bounded_read`, `_check_zip_members`
and `read_uci_workbook`.
Explain why ZIP compressed and uncompressed
sizes require separate resource checks and
why even these do not make an arbitrary
malicious workbook safe.
Read `tests/unit/test_uci_workbook.py::
test_bounded_row_and_group_limits_do_not_truncate`.
Construct a two-row **fictional** workbook,
set `max_rows=1`, and explain why
a truncating "success" would be scientifically
misleading. What rights, source hash,
privacy review and publication-time
proof would a real source still need?

## Guided exercise — a checksum is not a data use grant (25 minutes)

Read [the source review packet guide](SOURCE_INTAKE_REVIEW.md),
[the metadata-only module](../../src/mirrormind/modules/evidence/intake_review.py)
and [its tests](../../tests/unit/test_source_intake_review.py).
Change one invented permission reference, keeping the same staged CSV
and snapshot SHA-256. Confirm the *manifest* fingerprint changes but
`ingestion_authorized` remains `false`. Explain why neither digest
is a license, why publication time must be established independently,
and which human source-card checks are still needed.

## Guided exercise — signatures, revocations and stale log replay (35 minutes)

Read [the signed-review guide](SIGNED_SOURCE_REVIEW.md) and
[the test-only signed events](../../tests/unit/test_signed_source_review.py).
Verify a fictional signed approval; then append a revocation and attempt
to resubmit the earlier, valid approval with the **new trusted head**.
Explain why the truncated chain must fail, why a self-supplied head and
public key would defeat that check, why the packet remains unauthorised,
and why signing is not evidence of publisher rights or retrospective vintages.

## Guided exercise — local CAS is not a durable approval registry (35 minutes)

Read the [review registry source](../../src/mirrormind/modules/evidence/local_review_registry.py),
[the trust boundary](LOCAL_REVIEW_REGISTRY.md) and
[its concurrency tests](../../tests/unit/test_local_review_registry.py).
Take two snapshots with the same version and head; attempt two
concurrent signed appends and observe one winning. Then start a new
registry object with the same public key and explain why it has no
memory of the previous revocation. Identify the missing transactional
store, authenticated reviewer identity and independently published
fresh head required before anyone relies on it for real permissions.

## Guided exercise — SQLite transactions and restored-history rollback (40 minutes)

Read the [transactional registry](../../src/mirrormind/modules/evidence/sqlite_review_registry.py),
[method guide](SQLITE_REVIEW_REGISTRY.md), and
[synthetic tests](../../tests/unit/test_sqlite_review_registry.py).
Follow the injected-abort test and explain why the event and updated
head must both disappear after rollback. Then restore a signed older
copy of the database and compare reads with and without the independently
retained later head. Explain why valid older signatures cannot themselves
prove freshness, reviewer rights, source permission or real ingestion.

## Guided exercise — failed commit in the signed-fence registry (20 minutes)

Read [`LocalIntegratedFenceRegistry.append`](../../src/mirrormind/modules/evidence/local_integrated_fence_registry.py),
the [registry operation guide](LOCAL_INTEGRATED_FENCE_REGISTRY.md), and
[`test_registry_commit_denial_rolls_back_insert_and_reopens`](../../tests/unit/test_atomic_governed_publisher.py).
Reproduce the injected failure with:

```bash
python -m pytest -q tests/unit/test_atomic_governed_publisher.py::test_registry_commit_denial_rolls_back_insert_and_reopens
```

Trace the sequence `BEGIN IMMEDIATE` → history replay and signature checks →
`INSERT` → denied `COMMIT` → fixed refusal → rollback in `finally` → close →
reopen. Explain why `db.in_transaction` controls rollback and why checking
the reopened head plus the persisted row count is stronger than checking only
the raised exception. Then identify what this test does **not** establish:
OS-process crash recovery, power-loss behavior, filesystem/hardware durability,
two-file atomicity or a separately operated authority. Do not turn an
injected SQLite authorization decision into a claim of physical crash testing.

## Guided exercise — signed history is not the latest history (35 minutes)

Review [the signed checkpoint verifier](../../src/mirrormind/modules/evidence/head_checkpoints.py),
[its trust guide](SIGNED_HEAD_CHECKPOINTS.md), and
[synthetic tests](../../tests/unit/test_head_checkpoints.py).
Restore a valid older SQLite review history with its older valid signed
checkpoint. Confirm a caller-provided stale sequence floor still accepts it,
then supply a newer trusted minimum and observe rejection. Explain what
independently governed signer keys, monotonic sequence, key rotation and
head publication the real system is missing before permissions can be used.

## Guided exercise — a witnessed chain is not a live authority (40 minutes)

Read [the witness transcript source](../../src/mirrormind/modules/evidence/authority_transcript.py),
[its trust model](AUTHORITY_TRANSCRIPT.md) and
[the synthetic key-handoff tests](../../tests/unit/test_authority_transcript.py).
Omit a witnessed checkpoint after a fictional outage, then supply only
the later receipt; observe a predecessor/sequence refusal. Try a key
change without both old and new signatures. Finally replay a complete
valid transcript using outdated start/end fences: explain why it can
still pass unless an independent authority publishes current fences
and exposes hidden conflicting forks.

## Guided exercise — a signed local operator is not an external authority (40 minutes)

Read the [local publisher source](../../src/mirrormind/modules/evidence/local_checkpoint_publisher.py),
[its trust guide](LOCAL_CHECKPOINT_PUBLISHER.md) and
[synthetic security tests](../../tests/unit/test_local_checkpoint_publisher.py).
Attempt publication with an unsigned operator command, reuse the same
signed proposal after a successful commit, then rotate the witness key
without old and new signatures. Restore a valid older SQLite backup
and explain why independently trusted new heads, authenticated roles,
key custody and witness consistency proofs are still necessary.

## Guided exercise — dual-admin signatures are not effective key revocation (40 minutes)

Read the [operator governance source](../../src/mirrormind/modules/evidence/operator_governance.py),
[governance guide](OPERATOR_GOVERNANCE.md), and
[synthetic tests](../../tests/unit/test_operator_governance.py).
Enroll and revoke a fictional operator with two admin signatures, then
attempt reenrollment with an old ID or reused public key. Reopen a
saved database from before the revocation and explain why the old
state is internally consistent. Identify the cross-database policy
admission race and independent current-head proof needed before
connecting this registry to the publisher.

## Guided exercise — atomic policy admission vs independent authority (40 minutes)

Read the [integrated gate](../../src/mirrormind/modules/evidence/atomic_governed_publisher.py),
[the contract](ATOMIC_GOVERNED_PUBLISHER.md) and
[the race regressions](../../tests/unit/test_atomic_governed_publisher.py).
Enroll a fictional key, publish one checkpoint, sign a second one and
race revocation against publication. Explain why a publication committed
*before* revocation remains legitimate under SQLite's total local order,
while a later attempt fails. Restore a coherent pre-revocation combined
database and explain why external head custody, real identity and
legal source approvals remain necessary despite same-file atomicity.

## Guided exercise — current-state signatures versus actual freshness (35 minutes)

Read the [integrated head-fence verifier](../../src/mirrormind/modules/evidence/integrated_head_fence.py),
[trust guide](INTEGRATED_HEAD_FENCE.md) and
[generated-key regression cases](../../tests/unit/test_atomic_governed_publisher.py).
Copy a fictional combined DB before revocation; sign a fence on both
sides of the revocation. Verify that the old copy disagrees with the
newer supplied signed fence. Then provide the old fence and its old
expected digest, and explain why it can still match without genuine
independent latest-fence custody. Identify the TOCTOU risk of making
this read-only verifier a separate publication-admission precheck.

## Guided exercise — two witnesses do not prove global freshness (40 minutes)

Read the [dual-witness code](../../src/mirrormind/modules/evidence/integrated_fence_transcript.py)
and [threat-model guide](INTEGRATED_FENCE_TRANSCRIPT.md).
Using the synthetic fixtures in
[the combined publisher test suite](../../tests/unit/test_atomic_governed_publisher.py),
sign a two-link chain before and after a policy revocation. Demonstrate
that replacing one witness signature fails, both real competing
successors are **reported** as a supplied fork, and an old database plus
matching old trusted pins can still pass. Explain why a durable,
independently controlled and freshly queried current-head authority
is a different feature from multi-signature verification.

## Guided exercise — second file versus true independent authority (45 minutes)

Review the [registry code](../../src/mirrormind/modules/evidence/local_integrated_fence_registry.py),
[operational trust guide](LOCAL_INTEGRATED_FENCE_REGISTRY.md)
and [synthetic regressions](../../tests/unit/test_atomic_governed_publisher.py).
Sign two successive dual-witness fences, reopen and replay a separate
SQLite journal, and test two concurrent attempts to append from the
same head. Restore only the publisher DB and observe head mismatch;
then restore **both** DBs and explain why a valid old prefix still
passes. Explain why independent hardware, key administration, external
latest pinning and a safe update protocol are distinct unimplemented
requirements, and why this journal is never a publication gate.

## Guided exercise — a fresh signature is not a true latest head (35 minutes)

Read the [challenged HTTPS client](../../src/mirrormind/modules/evidence/remote_fence_head_client.py),
[protocol/trust guide](REMOTE_FENCE_HEAD_CLIENT.md) and
[generated-key fake-response tests](../../tests/unit/test_atomic_governed_publisher.py).
Sign a reply containing a new random nonce and a 70-second UTC
validity window. Reuse that response against a second nonce and
observe refusal. Restore *both* local SQLite files after signing a
newer remote head; verify that a correct newer outside claim
disagrees with the old local registry. Then freshly sign the old
head with the new nonce and explain why a malicious remote signer
still passes. Identify what a genuinely independent deployed
authority and trusted key-custody process must add.

### Exercise: keep fake response time inside local fence validity

Inspect `NOW`, `REMOTE_TIME`, and `signed_integrated_fence` in the test module.
The local fence expires seven days after its synthetic issue date, while the
client normally reads the host UTC clock after a response. Freeze the client's
clock and sign the fake response at `REMOTE_TIME`, then run
`test_remote_https_fetch_uses_fresh_nonce_and_never_calls_real_network`.
Explain why a valid 70-second remote response cannot renew the local fence,
and why `test_separate_registry_rejects_missing_recreate_alias_and_expiry`
must still reject a later `checked_on` date.

## Guided exercise — compose local retail evidence without granting permission (35 minutes)

Read [`evidence_flow.py`](../../src/mirrormind/domains/retail/evidence_flow.py),
the [M1 evidence-flow guide](M1_SYNTHETIC_EVIDENCE_FLOW.md), and
[`test_retail_evidence_flow.py`](../../tests/integration/test_retail_evidence_flow.py).
Trace the CSV fixture through digest verification, the metadata-only review
packet, quality summary and two-date as-of selection. Predict which rows are
present at January 3 and January 5, then move the origin before the first row
and verify the explicit abstention. Next inspect the generated XLSX test and
explain why each positive product-day needs a separate release declaration.
Remove one release and observe the fail-closed error. Finally compare the
typed result with `receipt()`: identify the fields retained for a later local
experiment, the fields omitted from receipts, and the still-false
`ingestion_authorized` and `forecast_eligible` flags. The exercise uses only
invented fixtures and does not establish a real source's rights or vintages.

## Guided exercise — trace a fixed-split retail evaluation (40 minutes)

Read [`evaluation_flow.py`](../../src/mirrormind/domains/retail/evaluation_flow.py),
the [M1 evidence-to-evaluation guide](M1_RETAIL_SYNTHETIC_EVALUATION.md),
the [synthetic fixture card](datasets/SYNTHETIC_RETAIL_RELEASE_EVALUATION.md)
and the [baseline model card](model_cards/SYNTHETIC_RETAIL_RELEASE_EVALUATION.md).
Run the example CLI twice and compare the complete JSON. Before running the
integration test, predict why the seven targets produce two scored origins,
three unavailable-history statuses, one missing target and one unpublished
target. Mutate the final unavailable target and verify the digest changes
while metrics and origin receipts stay fixed. Then set all releases after the
cutoff and explain why no metrics or winner is returned. Finally explain why
the fixture's zero seasonal-naive MAE is not evidence of real predictive
skill, and list the publisher, calendar, holdout and uncertainty evidence
needed before an empirical claim.

## Guided exercise — bind review to an exact result

Read the [decision trace result walkthrough](DECISION_TRACE_RESULT.md) and
[`DecisionTrace`](../../src/mirrormind/core/decision_trace.py). Run
`python -m pytest -q tests/unit/test_decision_trace.py`. Before changing the
fixture, predict which cross-reference validator runs and why an unavailable
cost cannot be encoded as zero. Compute `result_sha256`, create an approved
`HumanReview`, then change one forecast value without changing the digest and
predict the rejection. Explain why this proves local content binding but
does not authenticate a reviewer, data source or simulation.

## Guided exercise — inspect a strict external mapping (35 minutes)

Read the [WorldKernel mapping walkthrough](WORLDKERNEL_MAPPING_WALKTHROUGH.md),
then trace `build_worldkernel_exchange_request` through
`tests/unit/test_worldkernel_mapping.py::test_supported_inventory_scenario_maps_to_exact_v1_request`.
Predict the error for an unlisted world version, `lead_time_days`, a forecast
reference and an operator transition cap below `horizon_days * runs`. Then run
`test_mapping_revalidates_mutated_scenario_before_budget_mapping` and
`test_mapping_preserves_lower_scenario_or_operator_run_ceiling`: trace how a
mutable Pydantic object is revalidated and how the lower run ceiling is chosen.
Explain why the explicit unit object is still an assertion rather than
provenance, why the generated v1 limits are not an independently enforced
server quota, and why a deterministic request is not a simulation result.
Then trace the implemented M1E-02 worker boundary in the same walkthrough:
identify which budgets are enforced outside exchange v1 and which unsupported
budgets reject before process launch.

## Guided exercise — execute one pinned local simulation (40 minutes)

Read the [WorldKernel runtime gate](WORLDKERNEL_GATEWAY_GATE.md),
[`worldkernel_runner.py`](../../src/mirrormind/modules/simulation/worldkernel_runner.py),
[`worldkernel_worker.py`](../../src/mirrormind/modules/simulation/worldkernel_worker.py),
and [M1E-02 change request](changes/M1E_02_WORLDKERNEL_LOCAL_RUNTIME.md).
Install only the optional SHA-pinned extra, then run
`python -m examples.m1e_02_worldkernel_local_runner`. Explain how
`LocalWorldKernelGateway.execute` reaches the strict mapper, why the worker
checks PEP 610 package metadata separately from the `demo-1` world revision,
and how the parent rejects a malformed result before creating a summary.

Run `tests/unit/test_worldkernel_runner.py` and the actual-engine integration
test. Change a fake result's revision, unknown-field set, stdout size and
stderr size; predict the typed failure before running each test. Compare the
fake-worker tests with
`tests/integration/test_worldkernel_runner_engine.py::test_pinned_local_runner_executes_synthetic_inventory_world_deterministically`.
State why only the latter proves execution of the pinned engine. Finally list
what remains unproved: CPU/memory isolation, hostile-code safety, HTTP
execution, source rights, true demand, lead-time behavior, forecast quality
and production suitability.

## Guided exercise — trace chronology, canonical cost digests and resource bounds

Read [the result contract walkthrough](DECISION_TRACE_RESULT.md) and follow
`DecisionTrace.check_trace_references_and_cutoff` into the evidence-ID map and
review-time comparison. Run `tests/unit/test_decision_trace.py`, then inspect
`test_terminal_review_cannot_precede_trace_creation`,
`test_terminal_review_accepts_creation_boundary_and_equivalent_timezone`,
`test_result_digest_is_lossless_and_independent_of_decimal_context`, and the
collection-bound tests. Explain why a reviewer timestamp is compared as an
instant, why `Decimal.normalize()` can round under the active context, and why
the bounds on records/references do not enforce a transport request-size or
rate limit. Reproduce a same-length, valid-looking payload that stays below
every bound and identify which independent data-provenance checks are still
missing.

## Guided exercise 16 — compare synthetic inventory policies (35 minutes)

Read the [M1 policy simulation walkthrough](M1_RETAIL_POLICY_SIMULATION.md),
[`policy_simulation.py`](../../src/mirrormind/domains/retail/policy_simulation.py),
and its [unit tests](../../tests/unit/test_retail_policy_simulation.py) and
[CLI integration tests](../../tests/integration/test_retail_policy_simulation_cli.py).
Run `python -m examples.m1_retail_policy_test_double` twice and compare the
JSON. Before inspecting metrics, predict how fixed-cycle, reorder-point and
profile-aware rules differ when lead time changes. Verify each replication's
demand digest matches across policy and sensitivity rows. Change one cost
coefficient and trace the affected total-cost components. Then explain why the
profile-aware rule and a lower synthetic cost establish neither a valid
forecast nor a realistic or optimal business policy. Set initial stock and
safety stock to zero with a one-day lead time, then inspect the positive
arrival-day profile value and the emitted `modeling_caveats`. Trace the case
through `test_one_day_zero_safety_stock_exclusion_is_exposed_as_caveat`, keep
`test_profile_aware_target_stops_before_arrival_day` intact, and run
`test_inventory_mass_balance_holds_for_every_policy_replication`. Explain why
the caveat documents this implementation boundary without establishing that
the rule is a conventional protection-period policy.

## Guided exercise 17 — keep uncertainty calibration labels disjoint (40 minutes)

Read [`evaluate_retail_residual_envelopes`](../../src/mirrormind/domains/retail/residual_envelope.py),
the [uncertainty walkthrough](RETAIL_RESIDUAL_ENVELOPE.md), the scoped
[M1D-01 change request](changes/M1D_01_DISJOINT_UNCERTAINTY_HOLDOUT.md), and
[`test_retail_residual_envelope.py`](../../tests/unit/test_retail_residual_envelope.py).
Start with `test_holdout_targets_never_enter_later_calibration_windows`:
draw the two date sets for a two-day holdout, then mark day 59 unavailable
until the second holdout origin. Predict whether the day-69 target may be
used as a day-70 calibration residual. Run the focused test and explain why
the answer is still no even though the earlier holdout result is now
published. Trace `release_events`, `_predict_on`, the active residual count
and the maximum-residual heap in the evaluator. Next inspect
`_naive_calibration_oracle` and the adversarial parameterized tests; explain
which implementation choices are independently recomputed and which remain
shared assumptions. Finally identify the exact numerator and denominator,
explain why their ratio is retrospective rather than nominal coverage, and
name the provenance and untouched-holdout evidence still required for a
scientific calibration claim. Reproduce with:

```bash
python -m pytest -q tests/unit/test_retail_residual_envelope.py
```

## Guided exercise — reconcile decision and workflow digest scopes

Read the [M1F-02 walkthrough](M1_RETAIL_SYNTHETIC_DECISION_WORKFLOW.md),
[`synthetic_decision_workflow.py`](../../src/mirrormind/domains/retail/synthetic_decision_workflow.py)
and `tests/unit/test_synthetic_decision_workflow.py`. Run
`python -m examples.m1_retail_decision_workflow --as-of 2011-01-26 --replications 12 --seed 317`.
Before running, draw the diagnostic cutoff, historical holdout and last-seven
forecast window. Predict why `--as-of 2011-01-27` abstains when day 27 is late,
then follow `_eligible_observation_rows` to the release audit. On a successful
run, trace one `ForecastEstimate` from its seven facts to the nine conditional
outcomes. Change only the seed and confirm that the forecast remains fixed
while paired demand-stream digests change. Then run
`test_trace_identity_includes_replications_and_exact_replay_is_stable`, then
compare identical date/seed requests with different replication counts. Trace
the collision through `_decision_identity_sha256` and explain why the request
and versioned artifact digests both contribute to content identity. Run
`test_versioned_artifact_and_workflow_digests_bind_the_complete_response`;
change a nested simulation value in a copy and recompute the outer digest.
Distinguish that envelope digest from `DecisionTrace.result_sha256` and explain
why neither establishes producer identity, source provenance, a stored
revision history or human approval. Finally run
`test_profile_aware_policy_modeling_caveats_are_bound_into_trace` and trace the
arrival-day demand caveat to the affected outcome. Explain why an experimental
HTTP route with no authentication, body-size limit, rate limit or concurrency
control must not be exposed publicly even though its domain fields are
bounded.

## Guided exercise — inspect the WorldKernel policy world

Read the [M1E-04 policy-world walkthrough](WORLDKERNEL_POLICY_WORLD.md),
[`worldkernel_policy_world.py`](../../src/mirrormind/domains/retail/worldkernel_policy_world.py),
the [strict policy mapper](../../src/mirrormind/modules/simulation/worldkernel_policy_mapping.py),
and [`test_worldkernel_policy_world.py`](../../tests/unit/test_worldkernel_policy_world.py).
Run the focused commands in that guide and then run
`test_pinned_engine_policy_gateway_matches_synthetic_reference` with the exact
optional WorldKernel commit installed. Trace one WorldKernel event: prove
that the handler draws demand once, advances all three policies over each
lead-time case, and preserves the shared M1E-03 day transition. Deliberately
change the registered revision and one final inventory counter in fake-worker
fixtures; identify the exact parent validation that rejects each. Explain
why the in-process test double remains the parity oracle but its values are
not substituted for returned engine state. Finally inspect the API route and
verify that HTTP cannot inject this local comparator. A passing exact-engine
test still does not establish source rights, policy optimality, hostile-code
isolation, CPU/memory quotas or production safety.

## Guided exercise — trace the selected engine and parity evidence

Read the [v2 decision-trace contract](DECISION_TRACE_RESULT.md),
[M1F-03 change request](changes/M1F_03_ENGINE_EXECUTION_PROVENANCE.md),
[synthetic workflow walkthrough](M1_RETAIL_SYNTHETIC_DECISION_WORKFLOW.md)
and [`test_worldkernel_policy_world_engine.py`](../../tests/integration/test_worldkernel_policy_world_engine.py).
Run the default command and then the explicit `--engine worldkernel` command
from the walkthrough. In each JSON result, explain the selected source,
`policy_test_double_invoked` and `policy_test_double_result_selected`. In the
engine run, follow each outcome's execution references to the selected-output
record and parity-oracle record. Confirm their contract references, equal
metric digests and the WorldKernel package, commit, world, revision, result
schema and raw worker digest in the selected provenance reference. Run
`test_trace_rejects_execution_evidence_from_a_different_engine_contract`,
`test_trace_rejects_dangling_execution_evidence_references`,
`test_trace_rejects_parity_evidence_with_a_different_selected_result_digest`
and the execution chronology tests. Set `produced_at` after, before and equal
to `created_at`; express equality with a second timezone offset. Explain why
only a later instant fails and why these logical timestamps do not authenticate
the machine clock.
Explain why the v1 example still validates as v1, why v2 records are separate
from historical input evidence and why exact parity against shared rules is
not independent scientific validation.

## Guided exercise — understand the UCI event-time boundary (35 minutes)

Read [`uci_event_time.py`](../../src/mirrormind/domains/retail/uci_event_time.py),
the [event-time research guide](M1_UCI_EVENT_TIME_RESEARCH.md), the [synthetic
dataset card](datasets/SYNTHETIC_UCI_EVENT_TIME_CARD.md), the [model
card](model_cards/SYNTHETIC_UCI_EVENT_TIME.md), and
[`test_uci_event_time.py`](../../tests/unit/test_uci_event_time.py). Run the
generated CLI twice and compare JSON. Trace how fit dates freeze the product
cohort, then predict how a missing declared date affects target and history
abstentions. Change a product-day value on a declared complete date; contrast
the resulting zero assumption with removing that date from the coverage
declaration. Mutate a holdout value and verify validation metrics stay fixed.
Finally locate where `InvoiceDate` becomes an event day and explain why a
verified publication vintage requires a distinct source contract. Do not use
real UCI rows in this exercise.

## Guided exercise — evaluate aggregate Census vintages without lookahead

Read the [synthetic evaluation walkthrough](CENSUS_VINTAGE_EVALUATION.md),
[model card](model_cards/SYNTHETIC_CENSUS_VINTAGE_EVALUATION.md),
[aggregate-vintage protocol](CENSUS_ALFRED_VINTAGE_PROTOCOL.md) and
[implementation](../../src/mirrormind/domains/retail/census_evaluation.py).
Run both CLI splits and the focused regressions:

    .\.venv\Scripts\python.exe -m examples.m1_census_vintage_evaluation --split validation
    .\.venv\Scripts\python.exe -m examples.m1_census_vintage_evaluation --split holdout
    .\.venv\Scripts\python.exe -m pytest -q tests/unit/test_census_vintage_evaluation.py tests/integration/test_census_vintage_evaluation_cli.py

Trace the December and January validation origins. For each, list the release
dates admitted by the strict issue cutoff, the 12 complete history months, the
lag-12 target and first-estimate label. Move a historical revision to the
second origin's issue date and predict why it leaves the history fingerprint
unchanged. Remove one month and identify the exact abstention count. Change a
target first-estimate value and explain why metrics change while the output
still omits that value and its forecast. Finally explain why a higher or lower
fictional error is not evidence about Census accuracy, source permission,
archive coverage or the proposed UCI product-level study.
Run `test_trailing_mean_and_metrics_ignore_ambient_decimal_context` under both
ROUND_DOWN and ROUND_UP and trace the `Decimal` to `Fraction` conversion.
Append a revision dated before its known first estimate, then on the same date;
identify the chronology error versus the date-only ambiguity error. Remove an
estimate but retain a later revision, compare `unanchored_revision_count`, the
full input hash and origin feature hashes, and explain why history remains
missing. Finally run the public WAPE overflow and positive-metric underflow
regressions; explain why they raise `ValueError` instead of serializing
infinity, NaN or zero. Then run
`test_representable_rmse_does_not_underflow_while_scaling_mean_square` and
trace how `_sqrt_metric_float` rescales an exact rational before taking its
square root. The explicit count changes the experimental result envelope to
schema v2.

## Guided exercise — select an aggregate vintage without lookahead

Read the [Census/ALFRED protocol](CENSUS_ALFRED_VINTAGE_PROTOCOL.md),
[synthetic adapter walkthrough](CENSUS_VINTAGE_ADAPTER.md),
[fixture card](datasets/SYNTHETIC_CENSUS_VINTAGES.md) and
[`census_vintages.py`](../../src/mirrormind/domains/retail/census_vintages.py).
Run `python -m pytest -q tests/unit/test_census_vintages.py`. Draw the
reference month, first-estimate publication date, monthly revision date and
target-release cutoff for the first regression. Predict which `Decimal` is
selected, then move the revision to the cutoff date and explain why it is
excluded. Add two same-day records for one month; explain why input order
cannot safely break the tie. Remove one reference month and verify it remains
absent rather than becoming zero. Finally mutate a record's value without
changing its digest string and identify the missing byte-verification layer.
Explain why this normalized synthetic selector proves neither a real source
vintage nor permission, and why UCI `InvoiceDate` cannot supply
`published_on`.
Add an anchored revision dated before its first estimate and verify chronology
rejection; set both dates equal and explain why the date-only ambiguity guard
also rejects it.

### Regression extension — period-close lower bound

Move a first estimate's publication date into its reference month and run
`test_evaluator_rejects_first_estimates_published_before_reference_month_closes`.
Then move it to the first day of the following month and explain why the
normalized boundary still does not authenticate the official release date.

## Guided exercise — review a temporal source without acquiring its data

Read the [Census/ALFRED protocol](CENSUS_ALFRED_VINTAGE_PROTOCOL.md), the
[Census MARTS archive](https://www.census.gov/retail/marts/historic_releases.html),
the [annual revision archive](https://www.census.gov/retail/mrts/historic_releases.html),
the [current methodology](https://www.census.gov/retail/marts/how_surveys_are_collected.html),
the [release schedule](https://www.census.gov/retail/release_schedule.html),
and the [FRED Services terms](https://fred.stlouisfed.org/legal/terms/).
Without opening a release file or calling an API, identify which metadata proves
that an archive index exists and which evidence is still needed to prove each
month's first release, original bytes and local retention rights. Explain why
an API key does not grant the rights of a third-party series owner and why the
current Services terms apply to ALFRED and prohibit storage/cache/archive,
while API-specific terms also prohibit software/AI-development access and
API-associated storage. State why FRED/ALFRED is currently a NO-GO data route
for MirrorMind's reproducible development study unless written permission or
changed terms expressly cover these uses. Separate this conclusion from the
still-open rights review for direct Census artifacts.

Then add `methodology_edition` to a hypothetical source manifest. Trace the
documented April 2025 removal of nonemployers through the proposed time series:
state why publication-date eligibility alone cannot prove that values on both
sides have the same population definition, and design a fail-closed choice
between a reviewed comparability analysis, separate reporting by edition, or
abstention. Review the owner's proposed source package: original Census
MARTS files only, one verified national seasonally adjusted total, internal
research with attribution, access-controlled local storage, 30-day retention
of value-bearing artifacts and deletion, and no redistribution. Explain why
each item requires approval before acquisition. Keep the exercise metadata-
only; do not retrieve Census values, create an API key, or call the evaluation
an empirical pilot.

Finally, pre-register a chronological 60/20/20 development/validation/locked-
holdout split and the fixed 1/3/6-month baselines before looking at scores.
Explain why date-only publication values require strict-before selection,
why same-day correction metadata without orderable timestamps requires
abstention, and why fewer than 60 matched holdout origins per horizon supports
descriptive metrics only under the proposed 12-month moving-block bootstrap.
These are proposed acceptance criteria, not executed evidence.

## Guided exercise: fingerprint formatting and numeric replay

Read [the Census walkthrough](CENSUS_VINTAGE_EVALUATION.md), then compare
`str(Decimal("1.00E+20"))` with `format(Decimal("1.00E+20"), "G")`
under local Decimal contexts with capitals 0 and 1. Run
`test_scientific_notation_fingerprints_ignore_decimal_capitals` and
explain why exact Fraction arithmetic alone did not guarantee identical
normalized-input fingerprints. Inspect the stored uppercase-default digest;
no source-byte authenticity or empirical accuracy follows.

## Guided exercise — adjacent-date validation and safe lint changes

Read the [as-of rolling guide](M1_ASOF_ROLLING_EVALUATION.md),
`_require_contiguous_days` in
[`m1_asof_rolling_backtest.py`](../../examples/m1_asof_rolling_backtest.py),
and the tests `test_contiguous_day_guard_preserves_pairwise_boundary_semantics`,
`test_contiguous_day_guard_rejects_a_gap_without_imputing_a_day` and
`test_missing_event_day_not_imputed_even_with_publication_metadata`.
Predict the number of adjacent pairs for an empty list, one date, and three
dates. Compare that with `itertools.pairwise` and the former
`zip(days, days[1:])` expression. Explain why the Ruff RUF007 autofix is
marked unsafe in general, why it is equivalent for this sorted `list[date]`
input and Python 3.11 minimum, and why a missing day must raise instead of
being represented as zero demand. Re-run the three regressions and
`ruff check examples`; confirm imports and lint cleanup did not change any
forecast, output or authorization contract.

## Guided exercise — verify scope-first evidence retrieval (35 minutes)

Read the [M2 evidence retrieval walkthrough](M2_EVIDENCE_RETRIEVAL.md),
[`contracts.py`](../../src/mirrormind/modules/retrieval/contracts.py),
[`index.py`](../../src/mirrormind/modules/retrieval/index.py) and
[`fictional_fixture.py`](../../src/mirrormind/modules/retrieval/fictional_fixture.py).
Trace how `EvidenceAccessContext` filters documents before `_token_spans`
builds the index. Run
`python -m pytest -q tests/unit/test_evidence_retrieval.py` and predict what
the denied-record test would observe if tokenization moved before filtering.
For one result, verify that the cited Python string slice equals the excerpt
and recompute SHA-256 over its UTF-8 bytes. Run
`test_contract_rejects_same_length_excerpt_tampering` and
`test_contract_rejects_wrong_well_formed_excerpt_digest`; explain why the
contract detects excerpt/digest mismatch but cannot authenticate a source
when both values are replaced. Inspect the injection-like fixture and explain
why it remains `untrusted_evidence` without creating an instruction or tool
call. Finally change the fixed demo scope in a practice branch and explain why
this tests a local input boundary rather than identity or authorization.

## Guided exercise — sign a current-head challenge in process (35 minutes)

Read the [G-01 service walkthrough](REMOTE_FENCE_HEAD_SERVICE.md), the
[shared wire protocol](../../src/mirrormind/modules/evidence/remote_fence_head_protocol.py),
the [responder](../../src/mirrormind/modules/evidence/remote_fence_head_service.py)
and
[`test_atomic_governed_publisher.py`](../../tests/unit/test_atomic_governed_publisher.py).
Run all six `test_remote_head_service_*` selectors. Trace the request nonce
from the raw query into `SignedRemoteFenceHead`, the canonical signing
message and the existing client verifier. Change one query field and predict
whether the responder calls the store. Then reuse a protected public key as
the service signer and explain why initialization fails. Finally, list the
transport, durable storage and operational evidence that these tests do not
provide. Make a fake clock raise `RemoteFenceHeadClockError` and verify the
bodyless 503. Then make the clock and store raise `RuntimeError`; explain why
those programming failures propagate rather than being mislabeled as routine
service outages. Describe how a future HTTP adapter can map an unexpected
exception at its transport boundary without broad catches inside the typed
responder.

Then run both G-03 `loopback_https` tests. Follow the request from
`fetch_and_compare_remote_head` through the test-only TLS listener and back to
`LocalIntegratedFenceRegistry.compare_local`. Explain how the fixture uses a
generated CA and scoped DNS mapping while preserving the production URL and
TLS checks, and why neither the success receipt nor a valid remote signature
grants evidence permissions.


## Guided exercise — reject ambiguous worksheet cell payloads

Read the [bounded UCI workbook walkthrough](UCI_WORKBOOK_READER.md) and trace
`_iter_worksheet_rows` in [`uci_xlsx_xml.py`](../../src/mirrormind/domains/retail/uci_xlsx_xml.py).
The parser runs this iterator twice: first to discover only referenced shared
strings, then to decode selected values. Run
`test_duplicate_scalar_values_fail_in_both_worksheet_passes`,
`test_mixed_scalar_and_inline_payloads_fail_in_both_worksheet_passes`, and
`test_valid_inline_rich_text_runs_remain_one_stock_code` from
[`test_uci_workbook.py`](../../tests/unit/test_uci_workbook.py). Explain why
counting `<v>` structure matters even when the first pass does not capture
scalar text, why mixed `<v>` and `<is>` representations are ambiguous, and
why multiple ordered rich-text runs inside one valid `<is>` payload remain
supported. Verify that a failed cell produces a fixed redacted error and that
excluded `Description` text remains outside character callbacks. These
synthetic tests establish parser behavior only; they do not establish source
rights, private-workbook anomalies, archive completeness or hostile-file
isolation. Do not reread the private workbook or infer empirical quality.

## Guided exercise — conservatively classify UCI invoice prefixes

Trace `_normalize_uci_workbook_invoice` in
[`uci_workbook.py`](../../src/mirrormind/domains/retail/uci_workbook.py), then
run `test_uci_non_c_alpha_invoice_prefixes_are_counted_and_excluded` and
`test_all_single_ascii_letter_prefixes_have_one_aggregate_exclusion_class` in
[`test_uci_workbook.py`](../../tests/unit/test_uci_workbook.py). Explain why
only uppercase `C` plus six ASCII digits is a cancellation, why lowercase `c`
and other one-letter prefixes must not silently become sales, and why the
reader retains one aggregate unverified-prefix count instead of individual
IDs or per-prefix counts. Follow the excluded sentinel through
`_project_uci_retail_rows` and confirm that excluded rows bypass `StockCode`
normalization and product-day grouping. Then read
`test_synthetic_local_xlsx_file_to_product_day_projection` in
[`test_uci_workbook_flow.py`](../../tests/integration/test_uci_workbook_flow.py)
to verify that excluded quantities do not change category-day values.

Finally, explain how removing rows could change a fitted category cohort,
coverage denominators, zero-valued targets and forecast metrics. The approved
private UCI call exceeded its fixed 250,000-group budget before producing a
complete projection, so neither the full exclusion count nor those effects
were measured. These fixtures prove the classifier and aggregation boundary;
they do not prove full-source compatibility or empirical forecast quality.


## Exercise: inspect a local decision report

Follow the [report walkthrough](PORTFOLIO_DEMO.md), compare selected case metrics with original JSON and explain the difference between display selection and a new seeded workflow execution.

## Guided exercise — audit the bounded fictional retrieval evaluator (40 minutes)

Read the M2-02 section of the [retrieval walkthrough](M2_EVIDENCE_RETRIEVAL.md),
then trace `run_retrieval_evaluation` in
[`evaluation.py`](../../src/mirrormind/modules/retrieval/evaluation.py),
`InMemoryEvidenceIndex.build` and `search` in
[`index.py`](../../src/mirrormind/modules/retrieval/index.py), and the fixed
cases in [`fictional_fixture.py`](../../src/mirrormind/modules/retrieval/fictional_fixture.py).
Run `python -m pytest -q tests/unit/test_evidence_retrieval_evaluation.py`
and `python -m pytest -q tests/integration/test_m2_evidence_retrieval_evaluation_cli.py`.
For each case, hand-compute recall, relevant-query hit rate, correct
abstention, citation support and scope compliance from numerator and
denominator counts. Explain why a zero denominator is `null`, while
`abstention_rate` is always defined for a nonempty case set.

Inspect the out-of-scope and unknown-hit regressions. Follow how their IDs and
refs are replaced by aggregate counts, then explain why this redaction test
does not create authentication or prevent a caller from mislabeling real data
as a fictional fixture. Inspect the lineage and exact-span tests; identify
which source reference, code-point offsets and UTF-8 digest each check binds.
Run `python -m examples.m2_evidence_retrieval_evaluation` twice and compare
the stable query-free JSON. Finally, change a gold label to a visible but
irrelevant document and predict which metric numerators change. Do not infer
real-corpus quality, confidence calibration or production authorization from
the fixture's perfect scores.

## Guided exercise — trace a bounded scripted tool call (45 minutes)

Read the [M2-03 orchestration walkthrough](M2_TOOL_ORCHESTRATION.md), then
trace `AgentRunRequest` through `run_bounded_tool_orchestration`, the immutable
`ToolRegistry.invoke`, the existing fictional retriever and the M1F-02
decision adapter. Run
`tests/unit/test_bounded_tool_orchestration.py::test_injection_like_evidence_cannot_expand_the_tool_registry`
and
`tests/unit/test_bounded_tool_orchestration.py::test_unobserved_citation_is_refused_as_unsupported_evidence`.
Explain which boundary each regression proves and why neither proves that a
live model follows instructions or that a citation semantically entails a
summary. Then corrupt a valid `AgentDraft` and `AgentTurn` with
`model_copy(update=...)` and run
`test_provider_turn_revalidates_nested_draft_fields_before_consumption`,
`test_provider_turn_revalidates_nested_status_and_citation_invariants`,
`test_provider_turn_revalidates_nested_tool_call_before_dispatch`, and both
`test_provider_turn_with_missing_*_payload_fails_closed` tests. Explain why
dumping the exact model to plain Python data before strict reconstruction
re-runs field and model validators, and verify malformed tool calls are
refused before a tool attempt is counted. Then inspect the provider-mode
failure test, attempt to mutate the registry, and run
`python -m examples.m2_bounded_tool_orchestration` twice to compare query-free
receipts. Inspect the private `_SyntheticWorkflowResult`
`TypedDict` against the M1F-02 return construction. Explain why it assists
static checking but does not add runtime validation, and locate the Pydantic
checks that still define the runtime contract. The exercise uses fictional
inputs and establishes no identity, provider attestation, approval, network
isolation or action authority.

## Exercise: fixture reuse without temporal leakage

Run the synthetic workflow reuse regression and trace the two calls through
separate fresh BytesIO streams. Explain why shared immutable bytes do not
imply a shared release audit. Compare full result hashes at different cutoffs
and after a day-35 mutation; no real source is needed.

## Exercise: sparse BM25 frequency lookup

Trace the query terms through binary search of the sorted tuples, then
calculate inverse document frequency for one visible term. Explain why
filtering a query to one collection must not change corpus-wide IDF.
Run the bounded corpus regression and inspect complete result hashes; compare
a common term and an unknown term without inferring real-data quality.

For compact retrieval, explain why BM25 needs total token count rather
than distinct term count, and why the earliest source occurrence among
matched terms suffices for the unchanged excerpt window. Compare a
reversed query and a casefold-expanding word with the citation regression.

### Exercise: exact paired Census errors

Read [the descriptive walkthrough](CENSUS_VINTAGE_EVALUATION.md) and
`test_descriptive_receipt_exact_pairs_and_v2_compatibility`. Recompute
the 20 - 115/6 difference with Fraction, then remove the target label
and observe a missing row, not a zero error. Explain why a holdout label
and a report digest do not establish independent observations, locked
selection or calibrated confidence.

### Exercise: predeclared split boundaries
Use `test_frozen_split_binds_schedule_and_preserves_abstention` to
inspect the 6/2/2 partition. Move an earlier target publication to the
next split's issue date and observe rejection. Explain why a digest
comparison is not independent registration or a one-use holdout lock.

### Exercise: reproduce an experiment receipt
Read [the experiment walkthrough](CENSUS_VINTAGE_EVALUATION.md) and
`test_experiment_rejects_rehashed_forgery`. Modify one paired loss and
rehash the payload; compare its bytes to the actual replay. Explain why
a declared revision and caller-retained digest are not code attestation
or independent preregistration.

### Exercise: local replay and persistent metadata
Run `test_journal_external_digest_edit_requires_replay` and
`test_journal_abrupt_exit_and_recovery`. Explain why atomic persistence
and exact local replay do not establish independent custody or execution
attestation. See [Census evaluation guide](CENSUS_VINTAGE_EVALUATION.md).

### Exercise: complete fictional experiment
Use prepare then run with a caller-owned journal twice. Compare summary
and receipt hashes. Explain why a self-generated demo commitment is
not independent preregistration and lower descriptive MAE is not a
statistical winner.

### Exercise: inspect a fictional experiment
Generate the [local observatory](../../examples/m1_census_research_observatory.py)
twice to new paths. Compare file hashes, inspect horizon metrics and
receipt provenance. Explain why a reproducible report cannot establish
independent registration or statistical superiority.

### Exercise: descriptive comparison across fictional scenarios
Compare both baselines on the four fixed fixtures using the same horizon.
Explain the difference between zero error, unavailable metrics, scored-origin
coverage and inferential coverage. These designed scenarios are not
independent stochastic samples; no pooled statistical conclusion follows.

### Exercise: compare designed scenarios
Generate the all-scenarios observatory with both splits. Inspect metrics
by horizon, then each scenario's manifest and receipt. Explain why
identical schedules do not make these independent samples.

### Exercise: stored metadata versus replay
Run two fictional experiments in the same caller-owned journal. Generate
the [history report](../../examples/m1_census_research_history.py) before
and after explicitly replaying a stored split. Explain why a unique
commitment is not a count of executions or a timestamp.

### Exercise: one-factor sensitivity
Compare exact paired mean differences across the fixed trend, volatility
and shift grids. Explain why a sign change is descriptive, why levels
across axes are not comparable physical scales, and why this grid cannot
establish calibration or a universal model winner.

### Exercise: common-sample model comparison
Run the [five-model catalog](../../examples/m1_census_model_comparison.py).
Compare the two regime fixtures: only the added break occurs inside
validation. Explain why shared history and exact paired losses matter
and why deterministic comparisons do not establish statistical superiority.

### Exercise: exact discrete probability
Run the [probability tests](../../tests/unit/test_census_probability.py).
Compare CRPS computed by pairwise absolute differences and squared
CDF differences. Explain why inverse discrete quantiles can give
coverage above the nominal interval level, and why wide intervals
alone do not establish useful predictive uncertainty.

### Exercise: reproduce a probabilistic study
Use prepare and run in the [probability study](../../examples/m1_census_probability_study.py).
Compare coverage, width and CRPS for each group. Explain why oracle
knowledge is privileged and why exact replay is not statistical calibration.

### Exercise: inspect predictive distributions
Generate the [probabilistic observatory](../../examples/m1_census_probability_observatory.py).
Compare the fixed example PMFs, quantiles and realized displacement with
aggregate CRPS, coverage and width. Explain why a single example cannot
establish calibration and why the oracle is a privileged reference.

### Exercise: evaluate dependence
Run the [bivariate tests](../../tests/unit/test_census_bivariate.py).
Compare the independent projection with positive and negative joint
laws sharing both marginals. Explain why marginal scoring alone cannot
distinguish them and why joint Brier excess depends on the reference.

### Exercise: reproduce dependence estimates
Run the [bivariate study](../../examples/m1_census_bivariate_study.py).
Compare matched marginal CRPS, joint Brier and reference excess under
stable association, independence and a change in dependence. Discuss
why the oracle is privileged and why association is not causal effect.

### Exercise: inspect joint versus marginal predictions
Generate the [bivariate observatory](../../examples/m1_census_bivariate_observatory.py).
Compare joint matrices and the exact marginal tables of the matched
independent and joint methods. Equal marginals need not imply equal
joint events or covariance. No causal conclusion follows.

### Exercise: conditional paired-state propagation
Run the [joint Markov tests](../../tests/unit/test_census_joint_markov.py).
Compare direct path enumeration with integer mass propagation. Change
the schedule mid-horizon and explain how the output differs from
independent-in-time convolution. A supplied transition structure
does not establish real-world causal effects.

### Exercise: learn paired transition laws
Run the [temporal estimator tests](../../tests/unit/test_census_temporal_models.py).
Compare independently smoothed own-axis and cross-axis binary
conditionals with the full previous-pair estimator. Explain the effect
of missing contexts and why predictive dependence is not causal identification.

### Exercise: compare temporal structure
Run the [temporal study](../../examples/m1_census_temporal_study.py)
and compare joint scores for iid, own, cross and full conditional
laws. Discuss missing contexts, structural changes and why predictive
association alone does not establish causality.

### Exercise: inspect temporal transition laws
Generate the [temporal observatory](../../examples/m1_census_temporal_observatory.py).
Compare own and cross rows and the resulting conditional cumulative
joint PMFs. Inspect the six oracle steps and explain the limitations
of fitting a stationary law across a structural change.

### Exercise: exact lineage decomposition
Run the [network3 tests](../../tests/unit/test_census_network3.py).
Trace each initial axis through a bijective changing parent map and
compare convolved cumulative-vector laws with full joint propagation.
Explain why shared parents break conditional lineage independence.
Compare exact distributions before measuring performance.

### Exercise: uncertain predictive structures
Run the [structure tests](../../tests/unit/test_census_network_structure.py).
Compare sequential Beta-Bernoulli evidence and closed-form
likelihood, then compare the factored one-step mixture to enumeration
of all 64 parent graphs. Explain why the one-step identity does not
justify repeated posterior-averaged transitions as exact multistep
Bayesian prediction.

### Exercise: persistent versus frozen uncertainty
Run the [persistent study](../../examples/m1_census_network_bayes_study.py).
Compare hypothetical posterior updates with repeated mean rows.
Explain the independent priors and why overlapping synthetic
targets do not establish statistical superiority.

### Exercise: modular posterior projection
Use the [modular engine](../../src/mirrormind/domains/retail/census_modular.py)
to compare a disconnected module product with a joint query.
Explain why first-step ancestor pruning is exact under independent
local priors and why a candidate port is not a proven causal edge.

### Exercise: sampled and exact modular queries
Compare [sampling](../../src/mirrormind/domains/retail/census_modular_sampling.py)
with exact subset PMFs at horizons one and two. Explain the difference
between Monte Carlo error and model misspecification. Compare
streamed event looks with deterministic prefix replays.

### Exercise: modular interventions
Use the [intervention engine](../../src/mirrormind/domains/retail/census_modular_interventions.py)
to compare a forced first transition with an observed first transition.
Explain why shared simulation randomness does not identify an
individual counterfactual. Compare paired and independent variances.

### Exercise: structural nonidentification
Use the [counterfactual engine](../../src/mirrormind/domains/retail/census_counterfactual.py)
to compare the flip and threshold laws on the same factual trajectory.
Explain why equal transition likelihoods do not identify the
response-type coupling, and why extrema over independent occurrence
parameters occur at vertices of the bounded box.

### Exercise: modular candidate port evidence
Use [port learning](../../src/mirrormind/domains/retail/census_port_learning.py)
to compare inclusion probabilities with and without an external-parent
penalty. Explain why a restricted candidate scope cannot disprove
an unlisted edge and why a high posterior is not causal evidence.

### Exercise: finite reset mixture
Use the [adaptive engine](../../src/mirrormind/domains/retail/census_modular_adaptive.py)
to compare candidate inclusion with the fixed-history engine.
Explain why prefix and suffix share a boundary but no transitions,
and why a mixture need not outperform the best fixed window.

### Exercise: integrated synthetic observatory
Run the [World Observatory](../../examples/m1_census_world_observatory.py)
and compare stable and shifted histories. Identify which outcomes are
exact, sampled, experimental or conditional on a supplied SCM.
Explain why candidate inclusion does not prove causality and why
conditional sampling precision does not establish model adequacy.

Compare the observatory's joint heatmaps with their tables. Explain
why equal intensity scales matter, and why no sampled occurrence
does not establish a structurally impossible outcome.

### Exercise: configurable world laboratory
Use the [World Laboratory](../../examples/m1_census_world_lab.py)
to vary candidate scopes while preserving generator and seed.
Distinguish predictive assumptions from generator truth, sampling
error from model uncertainty, and contrasts from causal claims.

### Exercise: temporal exploration
Run the [temporal example](../../examples/m1_census_world_timeline.py)
and compare the fixed and adaptive candidate probabilities around
the annotated generator shift. Explain why a retrospective score
cannot be used to select the model before its target is observed.

### Exercise: matched model hypotheses
Use the [hypothesis example](../../examples/m1_census_world_hypotheses.py)
to distinguish predictive Brier scores from structural recovery.
Explain why a privileged generator reference is not a fitted candidate
and why one exploratory comparison does not justify model promotion.

### Exercise: stress evaluation
Compare the [stress example](../../examples/m1_census_world_validation.py)
across independent and common-shock worlds. Explain why accurate
marginal probabilities need not imply accurate joint probabilities,
and why paired path means do not establish independent-origin tests.

### Exercise: shared errors
Use the [shared-innovation engine](../../src/mirrormind/domains/retail/census_shared_innovations.py)
to compare joint distributions with identical marginal probabilities.
Explain why a nested common-error law cannot generally represent
two independently shocked groups.

### Exercise: multiple predictive shock groups
Compare the [partition engine](../../src/mirrormind/domains/retail/census_innovation_partitions.py)
with the single-factor mixture. Explain why posterior pair
co-membership need not identify a physical cause and why the
number of partitions grows rapidly.

### Exercise: separate dependence and marginal errors
Compare the [intensity diagnostic](../../examples/m1_census_innovation_intensity.py)
under learned and known marginals. Explain why a better joint
score with privileged marginals does not by itself establish
a better deployable model or physical latent identification.

### Exercise: compact response hypotheses
Compare the [structured marginal diagnostic](../../examples/m1_census_structured_marginals.py)
across signed-product and asymmetric context generators. Explain
why compact inductive bias and family posterior probability
do not establish general predictive or causal superiority.

### Exercise: joint predictive evidence
Compare the [joint family diagnostic](../../examples/m1_census_joint_family.py)
under equal, marginal-evidence and joint-evidence weights.
Explain why exact conditional Bayes updating does not establish
empirical calibration, physical mechanism identification or
guaranteed improvement in finite realized samples.

### Exercise: temporal hypothesis semantics
Use the [frozen dynamics pilot](../../examples/m1_census_frozen_dynamics.py)
to compare persistent and redrawn predictive mixtures. Explain
why equality of one-step laws does not imply equal trajectory
laws and why a frozen predictive kernel is not a causal SCM.

## Guided exercise — joint lag structure and intensity (45 minutes)

Read the [Issue #118 P3-C protocol](changes/M1C_04_ISSUE_118_P3C.md),
[model card](model_cards/ISSUE_118_P3C_SYNTHETIC.md),
[`candidate_models`](../../scripts/research/issue118_p3c.py) and the
focused [regressions](../../tests/unit/test_issue118_p3c.py). Verify the 124
hypotheses by counting one intercept plus, for each of 41 non-empty parent
sets of size one through three, one context family and two signed-relation
polarities. Derive the size-balanced prior from that construction. For one
context, calculate the integrated Beta(1,1) evidence
`r! s! / (r+s+1)!` and predictive positive probability `(r+1)/(r+s+2)`;
compare it with `beta_bernoulli_evidence` and `fit_node`.

Trace the sequence `generate_path` → `forecast_at_origin` → `fit_node` →
`fit_joint_family` → `_joint_law` → the exact-oracle metrics. Explain why the
64-state product conserves fitted marginals yet fails the shared same-step
shock scenario, and why posterior mass on the known synthetic parent set is
not causal identification. Run the future-mutation, sparse-oracle and
canonical-parent regressions. Compare the full-24 and recent-12 paired path
means; origins overlap, there are only four generated paths per scenario, and
the protocol supplies no confidence intervals. Conclude why a replayable
synthetic result can still be a no-promotion result.

## Guided exercise — render a decision run and abstention (35 minutes)

Read the [offline report walkthrough](PORTFOLIO_DEMO.md) and run its success
and `2011-02-04` abstention commands. Compare M1 `workflow_result_sha256` with
the digest embedded in the successful M2 draft. Trace the same request values
through `build_report`, `ScriptedSyntheticProvider` and the existing registered
decision tool. Run
`tests/integration/test_portfolio_demo.py::test_abstention_payload_and_renderer_guard_handle_missing_success_fields`
and explain why the renderer checks `trace` and `simulation.result` before
touching success-only fields. Inspect the fixed `tool_failed` refusal and
describe which detail is intentionally omitted. Finally run
`test_agent_preview_escapes_both_embedded_payloads` and state why source-level
payload/guard tests do not certify a real browser DOM or accessibility.

### Complete joint pool exercise
In [test_census_joint_pool.py](../../tests/unit/test_census_joint_pool.py),
start with four equally weighted two-axis laws. Compute the posterior
weights for the first state by hand, then mix one eighth uniform weight
back in. Compare the pool's marginal with the weighted sum of expert
marginals. Contrast pooling complete distributions with reconstructing a
joint law from averaged marginals. The latter need not preserve dependence.
The exercise establishes numerical mechanics, not improved real forecasts.

In [test_census_joint_experts.py](../../tests/unit/test_census_joint_experts.py),
derive the Beta(1,1) predictive probability for a constant-positive
24-state history, then compare the 12-state recency component. Explore
why joint distributions with matched marginals can disagree. The locked
six-axis reference checks all issued masses, but only at one origin.

In [test_census_joint_sequence.py](../../tests/unit/test_census_joint_sequence.py),
compare an issuance with a manual fit/issue/observe loop. Change the
target at index 48 and check that the issued PMFs at 48 are unchanged
while the next adaptive weights may differ. Distinguish a next-step
rolling forecast from a rollout of unobserved future states.

Compare the PMF-only implementation with the full rational fit in
[test_census_joint_exact.py](../../tests/unit/test_census_joint_exact.py).
Prove that multiplying each hypothesis likelihood by the same positive
constant cancels in the normalized posterior. The optimization exploits
that identity rather than relaxing accuracy.

Use the offline joint-pool laboratory mode with two axes and two
updates. Compare the three weight strategies and observed Brier scores;
then run with zero updates and confirm uniform initialization.
The last PMF is a one-step issuance, not a simulated future trajectory.

### Frozen joint trajectory exercise
Start with the [P4 source walkthrough](CENSUS_JOINT_TRAJECTORY.md), then
In [test_census_joint_trajectory.py](../../tests/unit/test_census_joint_trajectory.py)
compare the three H1 laws, then the H3 path laws. Sum complete path
probabilities to recover terminal and cumulative projections. Explain why
mixing transition kernels before multiplication differs from mixing whole
path laws after multiplication. No hypothetical state changes the learned
posterior. The H5 reference is synthetic and does not establish real skill.

Use the offline trajectory mode to compare redrawn and persistent reports
on identical synthetic observed histories. Confirm equal history digests
and weights, and check path law differences at H5. Future observation and
score fields must remain null.

### Joint structure/intensity learning exercise
Read the frozen [P4-E change request](changes/M1C_04_ISSUE_118_P4E_RECOVERY.md),
then trace the [study runner](../../scripts/research/issue118_p4e.py) into
`fit_predictions`. Reproduce the
[report](evidence/issue118_p4e_synthetic_recovery.json) and inspect its
[diagnostic card](model_cards/ISSUE118_P4E_SYNTHETIC_RECOVERY.md).

1. Derive the one-transition law for a partition by assigning one
   Bernoulli(1/2) draw to each block, then mixing with independent axes.
2. Explain why the moderate pair case can score better than fixed intensity
   while assigning little posterior mass to the exact partition/intensity.
3. Explain why the matched global `3/4` generator still loses to the fixed
   baseline in all 96 expected-Brier comparisons.
4. Compare parameter recovery only for the four in-family generators. For
   out-of-grid and switching cases, use score differences as misspecification
   diagnostics, not latent-parameter recovery.
5. Regenerate the JSON and verify its hash. Change one seed label locally and
   observe the digest failure; do not alter the frozen v1 protocol or call a
   new output a replay match.

These exercises demonstrate finite synthetic behavior. They do not identify
physical dependencies, support model promotion or replace a temporal holdout
on authorized real observations.

### P4-E report packaging

The scientific payload is independent of its chosen output filename.
The CLI binds the evidence basename before serializing the summary; the
default protocol digests remain stable. A custom summary digest may differ
because the file reference differs, while identical replicate bytes retain
their digest. Verify the referenced file, not merely the printed digest.

Static type checks are separate from the local pytest/structural gate.
An explicit variadic WeightedKernels annotation allows all three frozen
mixture semantics without treating the redrawn singleton as the only
permitted tuple shape. This does not change predictive behavior.

## P5-INT-01 exercise

Derive the two evidence denominators for n=2 transitions and verify that the expanded prior assigns exactly half to each map group. Trace [the structural residual implementation](CENSUS_STRUCTURAL_RESIDUAL.md), then compare its eight exact probabilities to the sequential reference. Explain why a longer memory is not a lag2 predictor.

## P5-INT-02 exercise

Use an invented short prefix and calculate one fixed-share update by hand. Explain why the final row is unscored, and why pooling PMFs differs from pooling marginal probabilities. See [multiscale walkthrough](CENSUS_STRUCTURAL_MULTISCALE.md).

## P5-INT-03 exercise

Use three invented normalized eight-state PMFs and calculate a hazard-conditioned mixture with h=1/4; update family weights and hazard weights only after a target is observed. Explain why adaptation is not causal identification and why lag2 is still missing. See [walkthrough](CENSUS_DICTIONARY_POOL.md).

## P6 temporal context exercise

Follow [temporal context posterior](CENSUS_TEMPORAL_CONTEXT.md); derive the Beta(1,1) evidence and compare the independent sequential reference with the integer LCM implementation. Explain why independent output laws cannot identify shared residuals.

## P6 structured function exercise

Follow [structured temporal functions](CENSUS_TEMPORAL_FUNCTIONS.md); derive integrated match evidence and compare explicit truth-table evaluation with XOR bit counts. Explain why complement-equivalent functions cannot identify residual polarity separately.

## P6 temporal pool exercise

Follow [temporal pool](CENSUS_TEMPORAL_POOL.md); derive the fixed-share recurrence and explain why mixing complete joint laws differs from multiplying pooled marginals.

## Guided exercise — design a second domain without changing core

Read the [M4-01 proposal](changes/M4_01_SYNTHETIC_MAINTENANCE_SELECTION.md),
then open core/contracts.py, core/decision_trace.py,
modules/simulation/gateway.py, modules/simulation/worldkernel_mapping.py
and the retail policy simulator.

1. Mark which fields are generic envelopes and which encode inventory
   semantics. Explain why a generic dict[str, Any] does not validate a
   maintenance domain.
2. Trace a retail ScenarioSpec through the allowlisted mapper. Identify the
   exact rejection that should occur for a maintenance world today.
3. Sketch a frozen, extra-forbid MaintenanceScenarioV1 using only synthetic
   daily inputs. Include separate observation and availability times, units,
   bounded horizon/runs and explicit policy IDs.
4. Derive seven-day event risk from a discrete daily hazard and explain which
   records are available at each forecast origin.
5. List the unit and integration regressions needed to prove no look-ahead,
   paired innovations, state isolation, trace provenance, deterministic
   replay and abstention.
6. Explain why matching synthetic outputs do not establish real equipment
   reliability, causal effects, policy optimality or permission to actuate.

The exercise describes planned work, not currently executable maintenance
code. Do not invent test results or add an API capability for a proposal.

## Exercise: local versus hosted quality evidence

Read the ordered ten-check manifest in
[local_quality_gate.py](../../scripts/local_quality_gate.py). Use the
mocked regression tests to examine a changed tree, timeout or dirty
checkout. Explain why installed distribution metadata and a public
lock hash do not prove installed wheel provenance. Trace the coverage
artifact from the required Python 3.11 CI job. See
[local quality gate](LOCAL_QUALITY_GATE.md).

## Exercise: exact shared temporal statistics

Manually encode three binary training rows as bit masks, intersect
a parent mask with a target mask and count matches. Derive grouped
normalization from individual rational weights, and compare against
the public fit. Shift the oldest bit out and append a new observation
only after issuing its predictive law. Check the warmup and final
unscored issuance. See [temporal functions](CENSUS_TEMPORAL_FUNCTIONS.md)
and [temporal pool](CENSUS_TEMPORAL_POOL.md).

## OIDC optional NumericDate exercise

Inspect `_identity_from_claims` in `src/mirrormind/api/auth.py` and `test_oidc_rejects_invalid_access_token_profile` in `tests/integration/test_api.py`. Explain why a valid signature does not establish claim shape, and why validating an optional claim when present differs from requiring it. Run the focused tests using generated keys only. This exercise does not prove provider interoperability.

## M3-01 resource authorization exercise

Read [the scoped local composition](changes/M3_01_RESOURCE_AUTHORIZATION_AND_JOB_HANDOFF.md). Trace a signed principal through the test-only route, the explicit grant and filtered BM25 index. Explain why tenant membership and a route scope alone do not imply collection access, and why queued work will need separate execution authority.

## M3-02 worker-containment and recovery exercise

Read the [M3-02 walkthrough](changes/M3_02_DURABLE_SYNTHETIC_JOBS.md), then
inspect `_worker_argv`, `_ProcessTree`, `LocalJobSupervisor.run_once`,
`synthetic_job_worker.main`, `JobStore._claim` and `_complete_claim`.

1. Compare `sys.executable`, `sys._base_executable`, the `Popen.pid` and
   `os.getpid()` in a Windows venv. Explain how a launcher PID mismatch could
   leave the Python child outside a Job Object assigned after launch.
2. Run `test_worker_argv_uses_direct_interpreter_process` and explain why its
   Windows assertion would fail with the old venv-shim command.
3. Run `test_supervisor_crash_reaps_worker_and_restart_recovers_lease`. Trace
   the parent guard, exact child PID, process termination, lease expiry,
   queued transition, second claim and generation-2 completion.
4. Change the response's job ID or generation in a disposable test and predict
   which protocol/fencing check rejects it. Do not add a command parameter to
   production composition.

These tests demonstrate a local fixed fictional workload and one Windows
process path. They do not prove a network sandbox, hostile-code containment,
Linux portability, multi-host lease semantics or operational readiness.

## M3-02 platform-specific API typing exercise

Read the PR #134 correction section in the [M3-02 walkthrough](changes/M3_02_DURABLE_SYNTHETIC_JOBS.md). Compare `_WindowsCtypesApi`, `_WindowsMsvcrtApi`, their accessors and the `os.name` branches in `_create_windows_job`, `_child_resource_usage` and `_WorkerLock`.

1. Run whole-package mypy with `--platform linux` and `--platform win32`, using `--python-version 3.11`. Explain why each target sees a different set of symbols and why a successful Linux type check does not execute a process.
2. Run `test_windows_native_api_adapters_are_platform_guarded`. On Windows, confirm the loader, last-error accessor, `locking`, `LK_NBLCK` and `LK_UNLCK` exist. On a non-Windows host, confirm both adapters fail closed.
3. Follow `LocalJobSupervisor.run_once` into `_ProcessTree` and `_WorkerLock`. Explain why `WinDLL` and the CRT byte lock remain necessary, and why replacing either with a superficially portable API would change the containment or exclusion contract.
4. Inspect the official Python API run and Repository Quality run recorded in `LOCAL_QUALITY_GATE.md`. Separate a previous-head Ubuntu test pass from the local static correction and from hosted validation of the corrected descendant.

Expected observation: both static platform targets pass; local Windows supervisor regressions execute; no claim of hosted validation or production isolation follows.

## M3-03 budget boundary exercise

Read the [M3-03 budget ledger](changes/M3_03_SERVER_ENFORCED_BUDGETS.md). Trace `LocalBudgetPolicy` into `JobStore.submit`, `_claim`, `reserve_model_allowance` and `_complete_claim`. Explain how `BEGIN IMMEDIATE` serializes capacity checks, why owner scope includes issuer/subject/tenant while tenant scope includes issuer/tenant, and why an uncertain generation is forfeited rather than refunded. Run `test_concurrent_budget_reservations_cannot_overspend_owner_scope` and `test_budget_recovery_forfeits_usage_and_fences_fake_provider_settlement`. Contrast these synthetic counters with `ExecutionBudget`, WorldKernel operator limits and test-double agent turns; none are billed-provider evidence.

## M3-04 operational metadata and recovery exercise

Read the [operations and recovery walkthrough](changes/M3_04_REDACTED_OPERATIONS_AND_RECOVERY.md).
Use `test_supervisor_emits_redacted_structured_event` and
`test_supervisor_redacts_execution_exception_text_from_event` to enumerate
the event fields and prove an exception sentinel is reduced to a fixed
outcome. Explain why adding job IDs or exception strings creates a privacy
risk. Inspect the exact schema-v4 tables and trace `health_snapshot()` through `_connection()`, `_validate_job_rows()` and `_validate_job_collection()`. Follow `backup_to()` through the read snapshot, monotonic lock deadline, SQLite online backup, semantic copy validation and atomic no-overwrite install; follow `restore_from()` into a new store with the matching policy. Explain why an online
database copy is not an encrypted or tamper-proof backup, and why the restore
test does not establish off-host recovery.

## M3-05 measurement exercise

Read the [local synthetic measurement protocol](changes/M3_05_LOCAL_SYNTHETIC_JOB_MEASUREMENT.md).
Run one iteration and then the documented 16-iteration sample on a clean
committed candidate with distinct receipt names. The dirty-tree guard must
reject before work is submitted. Verify the SHA and scope in each JSON file.
Explain nearest-rank percentiles for small samples and inspect the sample counts/scope for CPU and memory. Sum database, WAL and SHM bytes. Verify the bounded contention outcome preserves source and leaves no destination; trace the recovery time to generation-2 success. Explain why four concurrent submitters do not mean four workers and why a sequential worker sample cannot be a production SLO.

## M4-03 compatibility exercise

Read the [M4-03 acceptance record](changes/M4_03_COMPATIBILITY_ACCEPTANCE.md). Trace both CLI entrypoints and the denial sentinel in the runner regression. Explain why a valid ScenarioSpec is not an authorized engine mapping and why PEP 610 pin metadata, source release byte equality and installed-wheel compatibility are distinct claims.

## B-06 local preparation (unpublished)

Read [B-06 preparation instrumentation](../../scripts/prepare_b06_qualification.py): distinguish a validated charged reservation from billing, a numerical comparison from acceptance, and an unavailable host metric from zero.

Compare cgroup-charged memory with process RSS and distinguish parsed limits from verified enforcement. Explain why interruption after a committed claim but before dispatch is different from termination of an active worker.

## B-06 offline image preparation

Read [B-06 offline image specification](changes/B06_OFFLINE_IMAGE_PREPARATION.md): distinguish a lock hash, actual artifact hash, target ABI, provenance and executed build evidence.

## B-06 context validation (preparation only)

[B-06 staged-context validator](../../scripts/validate_b06_build_context.py) illustrates the difference between a trusted Git blob, staged byte equivalence, wheel internal integrity and provenance.

## B-06 builder isolation preparation

[B-06 isolation preparation](changes/B06_BUILDER_ISOLATION_PREPARATION.md) distinguishes a rule plan, a journaled mutation, actual network enforcement and independently verified restoration. A simulated rollback is not host evidence.

A durable intention is not observed ownership. [B-06 journal model](../../scripts/prepare_b06_isolation_journal.py) preserves uncertainty instead of inferring a successful rule mutation after controller loss.

A [fictional recovery coordinator](../../scripts/prepare_b06_isolation_adapter.py) can reopen a journal but is not independent of the shared fake backend or host clock.

Separate-process recovery from persisted state is distinct from an autonomous watchdog with live privileges, independent recovery and enforced timing. See [B-06 isolation preparation](changes/B06_BUILDER_ISOLATION_PREPARATION.md).

Autonomous fixture supervision is not independent privileged host recovery. See [preparation exit criteria](changes/B06_BUILDER_ISOLATION_PREPARATION.md).

An observed CIM instance and fingerprint do not by themselves establish journaled ownership or atomic Windows compare-and-delete. See [operational source limitations](changes/B06_BUILDER_ISOLATION_PREPARATION.md).

Separate authenticated bytes, trusted checkpoint, actual durable file custody and privileged dispatch; none follows automatically from the others. See [B-06 journal preparation](changes/B06_BUILDER_ISOLATION_PREPARATION.md).

Checkpoint authentication, immutable local files, independent anti-rollback custody and actual privileged recovery are distinct requirements. See [B-06 isolation preparation](changes/B06_BUILDER_ISOLATION_PREPARATION.md).

Avoid conflating no-pull and container-network isolation with daemon-wide egress prevention. See [direct preparation limitations](changes/B06_OFFLINE_IMAGE_PREPARATION.md).

A deterministic verified transfer archive and a bounded fictional deadline do not establish actual container custody, storage quota or runtime termination. See [B-06 transfer preparation](changes/B06_OFFLINE_IMAGE_PREPARATION.md).

A matching inspection is not proof of image contents, runtime enforcement, or daemon-wide offline behavior. See [direct preparation exit gates](changes/B06_OFFLINE_IMAGE_PREPARATION.md).

Distinguish a hard cap on exported bytes from a hard cap on the container writable layer. A monitored disk budget has residual risk and requires explicit review.

Owner approved a monitored preparation budget subject to independent review. Qualification hard resource bounds remain unchanged; monitor and recovery decisions are not operational evidence.

Completing a fictional nine-step sequence does not establish operational readiness, image contents or actual resource enforcement. See [direct controller preparation](changes/B06_OFFLINE_IMAGE_PREPARATION.md).

Exercise: in [direct intent tests](../../tests/unit/test_b06_direct_intent.py), compare a committed create intent before abrupt process exit to a validated create completion. Explain why neither an unkeyed digest chain nor a confirmed fictional ID authorizes recovery or proves rollback resistance.

Exercise: compare the two client verifier outcomes in [client tests](../../tests/unit/test_b06_direct_client.py): matching bytes with no extra runtime metadata versus matching bytes with telemetry metadata. Explain why neither identifies the process serving the named pipe.

Exercise: in [profile regressions](../../tests/unit/test_b06_direct_profile.py), inject a fictional inherited variable or extra credential file and contrast the new explicit environment with inventory refusal. Explain why neither proves Windows ACL or daemon isolation.

Exercise: use [descriptor tests](../../tests/unit/test_b06_direct_custody.py) to compare a read-only grant, an inheritance-only ACE, and an ancestor delete-child grant. Explain why even a clean DACL screen is not proof of exclusive token access, resistance to privileged processes, or authenticated persistence.

Exercise: run the [admission comparison regressions](../../tests/unit/test_b06_direct_admission.py) on fixture stages; mutate the receipt, source, destination or inventory. Explain why deterministic bytes are necessary but insufficient for provenance or operational admission.

Exercise: use [host volume regressions](../../tests/unit/test_b06_direct_host_storage.py) to distinguish caller-available space from total free space, and compare same-volume and separate-volume budget requirements. Explain why a candidate VHDX path is not a daemon binding.

Exercise: use [VHDX geometry tests](../../tests/unit/test_b06_direct_vhdx.py) to distinguish virtual size, physical file length, sector/block geometry and unknown guest free bytes.

Exercise: replay a detach with an unchanged daemon ID through the [generation tests](../../tests/unit/test_b06_direct_generation.py); explain why log completeness and a trusted classification source are separate prerequisites from the pure state machine.

Exercise: run the [HCS fixture tests](../../tests/unit/test_b06_direct_hcs.py) and explain why checking an event cursor and anchor is distinct from independently authenticating the log, why the entire target VM is conservatively fenced, and why historical samples cannot establish current capacity.

Exercise: run [cursor regressions](../../tests/unit/test_b06_direct_cursor.py), including abrupt process exit and failed persistence, and distinguish persisted intent from completed observations, NTFS descriptor screening from independent custody, and file flush from power-loss guarantees.

Exercise: run [supervisor fixtures](../../tests/unit/test_b06_direct_supervisor.py), and distinguish bounded output and late-result refusal from a hard cancellation deadline, HCS log bracketing from continuous attestation, and host capacity from actual guest capacity.

Exercise: run [guest adapter fixtures](../../tests/unit/test_b06_direct_guest.py). Explain the difference between a passive running-state check and a lease; compare actual historical decoding with simulated dispatch and a real stopped-state refusal.

Exercise: run [endpoint epoch fixtures](../../tests/unit/test_b06_direct_endpoint.py) and distinguish PID reuse from process creation time, file hashes from loaded process image attestation, and repeated point-in-time pipe observations from continuous runtime authority.

Exercise: run [persistent worker fixtures](../../tests/unit/test_b06_direct_hcs_worker.py). Compare cold and warm passive query latency and distinguish bounded request/response framing from process-tree containment and operational authorization.

Exercise: run the [Windows job regressions](../../tests/unit/test_b06_direct_job.py). Distinguish verified job membership before worker dispatch, normal termination and timeout, kill-on-close semantics, and the separate problem of work performed outside the process tree.

The [job fixtures](../../tests/unit/test_b06_direct_job.py) also test one-shot transport timeout, a successful child leaving a descendant, exact binary input and isolated cwd/env, and assignment refusal. These exercise actual Windows process containment, not Docker service cancellation.

The job and guest fixtures now distinguish a reproduced live-descendant refusal from an unattributed historical failure. The stage-label tests cover initial WSL and endpoint, first daemon, guest, host and second daemon failure; the Windows diagnostic-failure fixture verifies that cleanup remains mandatory.

Exercise: run [host worker regressions](../../tests/unit/test_b06_direct_host_worker.py), comparing real Windows file/volume observations in separate versus warmed processes. Compare identity and conservative capacity screening, not exact free-space counters across time. Host-only timing is not a full acquisition guarantee.

The [endpoint worker fixtures](../../tests/unit/test_b06_direct_endpoint_worker.py) verify sequential requests, repeated native invocation via a fake, no query before a valid frame, approval and epoch refusal. Compare a full backend hash in separate versus persistent processes without connecting to Docker; distinguish measured proxy cost from actual endpoint acquisition.

The [WSL worker fixtures](../../tests/unit/test_b06_direct_wsl_worker.py) exercise distinct fresh list responses, invalid frames, exact binding and refusal on an unexpected job member count. The guest fixture retains eleven guards. Compare real passive list queries and a separately labeled combined proxy; an elapsed proxy below the deadline does not establish full-cycle feasibility.

The Windows job fixtures now exercise forced primary lookup failure with actual native fallback on a disposable live descendant, forced dual failure, path redaction and verified zero-active cleanup. The historical WSL survivor still lacks a proven identity. No grace period or retry is introduced.

The Windows job tests exercise suspended creation, assignment and deadline refusal before target execution, stdio handle allowlisting, binary input and environment, nonzero exit, timeout and surviving descendants. Passive WSL timing is separate from guest acquisition; it does not prove a historical survivor cause.

The natural-drain fixtures use disposable Windows descendants to distinguish successful natural exit from timeout, nonzero root exit and invalid bootstrap opt-in. A marker proves the naturally exiting descendant completed without forced termination. These fixtures do not establish the behavior of actual WSL auxiliary processes.

Four deterministic simulated Win32 cleanup API fault cases cover one-shot and persistent transport termination/accounting errors. The stronger persistent resource-cleanup assertions reproduced two baseline failures before the fix; both now pass. Fake handles and kernel functions never call Windows or Docker. Existing disposable real-process fixtures remain separate evidence.

Deterministic fixtures compare timed and untimed metrics and dispatch order for both one-shot and persistent worker modes, validate fixed stage durations, partial refusal without retry, invalid sinks, endpoint drift after a normal return and deadline refusal after a complete trace. Fixture timings validate the instrumentation, not real WSL performance. Historical aggregate latency alone cannot identify a specific slow collector.

Diagnostic arithmetic and journal authority are distinct. A 30-cycle synthetic session verifies the cap and per-position duplicate-label disambiguation. Tests distinguish a partial trace, pre-metric HCS refusal, late metric refusal, malformed or late diagnostics after journal acceptance, and external journal advancement. These are synthetic timing tests, not real performance measurements. The optional wrapper assumes serialized use and a functioning monotonic clock; in-memory records are not durable evidence.

Synthetic acquisition tests exercise exclusive trace persistence, exact cursor prefix binding, 30 attempts, failures before dispatch and after cursor acceptance, torn writes, substituted outcomes, external cursor progress and actual abrupt child exits during acquisition and after cursor acceptance. Readback and fsync are local evidence, not authenticated custody, anti-rollback, atomic handle binding or power-loss proof. Independent acceptance, live profiling and durable operational recovery remain unverified.

The repeated offline persistence benchmark used 180 synthetic cycles with real local file I/O per version, deterministic fixture clocks and instrumented wall-clock timing. Durable mean decreased from 266.91 to 237.11 ms; paired incremental cost from 214.10 to 182.92 ms (14.56%). Across each 30-cycle durable run, full cursor validations remained 420, fsync calls remained 120 and intermediate diagnostic _load calls fell from 8130 to 3600. Comparison is to a historical baseline with the same method, not randomized version interleaving or live collector qualification.

## Guided exercise — B-06 platform evidence versus operational proof

Start with [the ALT-02/ALT-05 change walkthrough](changes/B06_ALT02_PLATFORM_CONTRACTS.md), the [cross-platform matrix](B06_PLATFORM_EQUIVALENCE.md), and tests under `tests/unit/test_b06_alt02_*` / `test_b06_alt03_linux.py`.

1. Follow `DurableSession.reconcile()` from normalization through `intent`, `OfflineSession`, and `accept`. Explain why the cursor advances only after the terminal row is acknowledged.
2. Run `test_tail_substitution_is_detected_by_supplied_anchor` with and without `expected_anchor`. Identify what a hash chain detects internally and what only an independently retained external reference detects.
3. Compare `test_integrated_flush_failure_is_uncertain_and_poisoned` with `test_integrated_fsync_failure_keeps_unacknowledged_outcome_uncertain`. Explain why visible bytes do not make an unacknowledged result complete.
4. Change a normalized resource value in a fixture and check `normalized_evidence_digest`. Trace how cycle time, identity/generation, source, policy, event count and cursor delta enter the decision record.
5. Inspect `FixtureLinuxIdentityProvider`, `FixtureLinuxCgroupV2Observer`, and `evaluate_posix_acl_fixture`. For each, list inputs that are fixtures and host facts that remain unverified.
6. Read the ALT-04 matrix row for process termination. Explain why `cgroup.kill` and a Windows job object cannot be treated as equivalent merely because both can terminate descendants.

Expected learning outcome: tests prove bounded local contracts and fail-closed behavior; they do not prove Linux observation, privileged controls, separate anchor custody, power-loss durability or B-06 operational acceptance.

## PR #136 audit investigation exercises

Read [the audit correction walkthrough](changes/PR136_AUDIT_CORRECTIONS.md), the relevant scripts, and the tests it cross-references.

1. In `test_docker_recipe_cannot_accept_mutable_or_unreviewed_base_reference`, explain why a digest-shaped build argument pins the expected reference syntax but still does not identify a selected publisher or built image.
2. In `test_linux_reader_rejects_bytes_returned_after_deadline`, distinguish rejecting a late return from bounding syscall duration. Explain why a timed-out Python thread would not cancel a blocked syscall.
3. Trace the three admission facts in `test_full_sequence_checks_artifact_bytes_and_never_authorizes`. Find the disabled live-execution entry point and verify no `src/` caller imports the fictional controller.
4. Use `test_concurrent_begin_calls_serialize_and_fail_closed` to explain lock scope, reentrancy and why a second process requires another coordination contract.
5. Compare wheel RECORD/hash integrity with publisher provenance, license, ABI and execution safety. Identify which facts the preparation code reports false.
6. Run `test_first_cycle_journal_clock_matches_integrated_session`; compare journal append/scan with `OfflineSession` and `DurableSession` using the same first-cycle times.
7. Mutate a nested field returned by `Journal.acknowledged_state` and inspect why the internal phase remains unchanged.

## G-02 process interruption

Read the [G-02 process interruption regression](changes/G02_PROCESS_CRASH_RECOVERY.md) and explain why checking an open transaction before abrupt exit differs from a denied COMMIT or normal exception, and why comparing two local files is not external trust.
