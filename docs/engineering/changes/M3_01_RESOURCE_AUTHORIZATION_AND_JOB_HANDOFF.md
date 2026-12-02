# M3-01 resource authorization and M3-02 handoff - proposal

Status: M3-01 local resource authorization is integrated in PR #133 at main `334dbcbe25a3a48057230f3b29cff0b2228a0bd3`. This proposal's implementation remains experimental: no real issuer provisioning, online revocation, production tenant store, public job route or deployment acceptance. M3-02 is a separately owner-approved local design and implementation; see [its current walkthrough](M3_02_DURABLE_SYNTHETIC_JOBS.md). PR #132/M4-03, G-04 and operational release remain separate. Preserve MM-026, existing route/CLI compatibility, B-01/B-02/B-04/B-05/B-06/B-08, Census option B, UCI #352 stop and the no-paid-spend boundary.

Sections 1–6 retain the original preimplementation proposal baseline; statements there about missing resource authorization or job persistence are historical. The accepted local implementation is recorded in sections 7 onward and the M3-02 guide.

## 1. Baseline behavior and concrete gap at proposal time

- [API composition](../../../src/mirrormind/api/app.py) installs only system, scenario and synthetic retail decision routers. [OIDC auth](../../../src/mirrormind/api/auth.py) returns frozen `AuthenticatedPrincipal(issuer, subject, tenant_id, scopes)` after signature, membership and route-scope checks. The existing routes do not read tenant-owned resources or persist jobs. The class is a trusted in-process value, not proof of authentication when constructed by arbitrary Python code.
- [Retrieval contracts](../../../src/mirrormind/modules/retrieval/contracts.py): `EvidenceAccessContext` contains caller-declared `principal_id` and allowed collection IDs. [Index](../../../src/mirrormind/modules/retrieval/index.py) filters documents by both collection and principal before indexing; its statistics are scoped to that visible corpus. It has no issuer/tenant authority of its own. The [fixture](../../../src/mirrormind/modules/retrieval/fictional_fixture.py) uses `demo-researcher` and `demo-reviewer`, not authenticated identities.
- [Orchestration](../../../src/mirrormind/modules/agents/orchestrator.py) accepts `AgentRunRequest` (caller-declared), a local test-double provider and a trusted registry seam. [Synthetic tools](../../../src/mirrormind/modules/agents/synthetic_tools.py) use a fixed fictional retrieval index and local retail workflow. There is no `AgentExecutionContext` implementation on this baseline despite the historical proposal referring to it. Request tool allowlists limit a local run but do not grant resource access.
- No job store, resource ACL, tenant provisioning, HTTP retrieval/tool route, authenticated private source, live provider or operational environment exists. Do not expose the fixed demo principal as a service identity.

## 2. Recommended minimal increment (requires owner design acceptance)

Use a server-owned, immutable, bounded synthetic grant snapshot at the local composition boundary; not a tenant database, general policy language, external identity provider, public service or administrator API. Derive access only from a principal passed by the trusted verified boundary plus exact matching grants. Use structured `(issuer, subject, tenant_id)` keys, never subject alone, delimiter concatenation, user-supplied principal IDs, inferred tenant roles or wildcard grants. Unknown principal/resource/action and malformed config deny. Use explicit per-resource/per-operation grants with exact tenant partition; require both code-owned operation scope and resource grant. For fictional retrieval, partition the corpus by tenant first and project the authorized collection IDs and an opaque fixture principal ID into the existing `EvidenceAccessContext` before building the index. Document ACLs remain a second restriction, not an alternative grant. Use collision-free configured opaque identifiers in the prototype; enforce unique identity mapping. Do not treat a hash as anonymization.

For local tool orchestration, the server-owned composition must construct only the registry of allowed fixed handlers and bind any evidence handler to that same authorized tenant corpus; provider names, arguments, citations, query filters and the caller's requested tool list cannot widen permission. Do not reuse `build_fictional_index()`'s global demo identity for an authenticated service adapter. No live provider or arbitrary code/plugin execution. Denial occurs before retrieval/indexing or tool invocation. No raw bearer/claims in outputs, traces, logs or storage. Preserve existing local contracts and defaults; no HTTP route additions in this increment.

The snapshot is read-only and request-scoped for this experiment; do not promise online revocation, tenant provisioning, durable grant updates, cross-process authorization or hostile-code isolation. Later persistence and revocation design must be separately reviewed. The current issuer's signed membership and token expiry are distinct from local resource grant decisions.

Alternatives considered: token scopes only (insufficient for same-tenant resource separation); a full external policy engine or persistent RBAC/ABAC service (unnecessary coupling before resource/job contracts are reviewed). Recommend the narrow immutable exact-grant model for the local prototype only. No new dependency or release authority.

## 3. Acceptance criteria for implementation

- [ ] Exact grant and required scope permit the declared fictional resource; wrong issuer/subject/tenant, missing scope, missing grant, unknown resource/action and malformed or duplicate config deny before handler entry.
- [ ] Two synthetic tenants may reuse local resource names without sharing data, identifiers, citations, BM25 corpus statistics or grant ownership. Same subject under different issuer/tenant is distinct; same-tenant unrelated subjects deny. Query/request body/provider output cannot supply identity, grant or corpus partition.
- [ ] Empty grant set denies. Explicit query collection filters cannot enlarge the server-selected context. Existing per-document ACLs still narrow access. No identity/permission fields leak into result, trace or logs; no raw token is retained.
- [ ] Tool requests outside the intersection of code-owned registry, authorized grants and requested subset deny without handler/provider side effects; malformed scopes and arguments fail closed. Use fixture sentinels and invocation counters. Existing CLI behavior remains unchanged.
- [ ] Generated-key OIDC route regressions and pure retrieval/tool tests remain green; no capability promotion until actual service boundary exists and is tested. Full exact-head gate and separate review/publication/merge decisions required.

## 4. M3-02 handoff (historical design sketch)

M3-02 depends on M3-01 and M1F-02. The next design must bind job ownership to server-derived issuer/subject/tenant, opaque job ID and versioned validated input, never caller-provided ownership or a persisted bearer token. Propose owner-only job reads/cancellation in the first synthetic slice; any delegation needs explicit policy. Reauthorize every API access; use non-enumerating resource denial and no foreign job existence oracle. A queued job must not acquire indefinite permission from a stale request token: require a reviewed execution grant/recheck and define expiry/revocation behavior before dispatch. A denied or unavailable authority must not launch work. Distinguish local synthetic execution from operational authorization. Limit persistence to fictional job metadata and outcomes, retention and deletion explicit. No private evidence or live calls.

For the future job proposal, compare bounded local SQLite transactions versus a deployed queue only after requirements are agreed. Specify idempotency namespace and request digest conflict, state transitions, atomic claim, cancellation versus completion race, execution lease/fencing, bounded recovery, deadline, output validation/size and failure injection. Do not claim exactly-once external effects; all initial handlers must be pure fictional workloads. M3-03 budgets and M3-04 telemetry/recovery depend on this contract; B-06 still gates production targets/hosting and final M3-05 acceptance.

## 5. Impact map and implementation order

| Surface | Proposed increment | Verification |
| --- | --- | --- |
| Existing OIDC principal | Reuse verified boundary; no JWT profile changes | [API regressions](../../../tests/integration/test_api.py) |
| New local resource authorizer | Exact bounded immutable synthetic grants; no new public route | New negative/positive tests against actual composition |
| Retrieval and tool composition | Tenant-partitioned fixtures and scoped handler registry, not core contract rewrite | [Retrieval tests](../../../tests/unit/test_evidence_retrieval.py), [orchestration tests](../../../tests/unit/test_bounded_tool_orchestration.py), new cross-tenant sentinel tests |
| Job contracts/store | Separate M3-02 proposal after this boundary is reviewed | No job claim yet |
| Docs/ledger | No capability change at proposal stage; update references when source changes | Existing catalog, atlas, evidence, capabilities guards |

After explicit design acceptance, implement the smallest local slice, add independent negative test cases before source changes, document actual results and limitations, and run the exact-head gate. No new real-data, model-card or release claim. Rollback of this proposal is documentation-only; no state migration. At proposal time, this document did not close M3-01 or authorize M3-02 persistence, public endpoints or operational release. PR #133 now integrates the M3-01 local resource authorization slice. M3-02's owner-approved internal synthetic implementation is documented separately and remains subject to exact-head validation and review; no public endpoint or operational release is authorized.

## 6. Baseline verification (2026-12-01)

Local Python 3.13.5 on protected main 68e7ce5: tests/integration/test_api.py, tests/unit/test_evidence_retrieval.py and tests/unit/test_bounded_tool_orchestration.py: 64 passed, no skips, one existing Starlette/httpx deprecation warning in 9.22s. This confirms the existing narrow behavior, not the proposed resource authorization. No new runtime code or source data used.

## 7. Implemented local boundary

The owner accepted this exact proposal and authorized the local implementation only. [ResourceAuthorizer](../../../src/mirrormind/api/resource_authorization.py) owns a validated copy of an immutable, bounded snapshot: at most 64 grants, 16 issuer/tenant partitions, 100 fictional documents per partition, 16 collections and two fixed tools per grant. The strict models reject malformed or duplicated identities, opaque ACL IDs, partitions, unknown collections/tools, foreign ACL references, cross-partition document/source identifier collisions and non-`synthetic://` source references. Reused collection names are local to a partition. Opaque fixture IDs are not anonymization. Configured inputs are trusted operator values; fictional labels are not evidence of actual source rights.

The `search` path matches the complete verified issuer/subject/tenant tuple and requires `evidence:read`; it rejects empty grants, invalid queries and any requested collection outside the grant before building the index. The existing per-document ACL further narrows visibility before BM25 statistics. The `run` path requires `tools:execute`, an explicit nonempty subset of granted fixed tools, plus `evidence:read` and nonempty collection grants for retrieval and `decisions:execute` for the existing synthetic retail decision handler. It rejects the entire requested set before invoking the provider. The scope names for the new local composition are code-owned; no new public route or token-profile modification. The selected registry uses a scoped evidence handler and the original typed decision handler, not the global demo corpus. Provider tool names and arguments cannot add handlers or tenant selectors. The default CLI registry remains behaviorally unchanged. No changes to core contracts, API schemas, package version, optional WorldKernel pin or capability ledger.

```mermaid
flowchart LR
  P[Trusted verified request principal] --> A[Exact grant and scope check]
  S[Operator-owned fictional snapshot] --> A
  A --> T[Issuer and tenant partition]
  T --> I[Collection and document ACL before indexing]
  A --> R[Fixed requested permitted registry]
  I --> R
  R --> O[Existing untrusted results and review draft]
  A --> D[Uniform forbidden on denial]
```

The [unit regressions](../../../tests/unit/test_resource_authorization.py) cover partition-specific citations and score equality under foreign-corpus changes, same-subject distinct issuers, same-tenant ACL denial, empty/malformed/duplicate grants, unapproved scopes and collection filters, invalid constructed values, copied snapshot input isolation, fixed requested-tool subset, and provider attempts to invoke unregistered tools or supply tenant fields. The [test-only OIDC route](../../../tests/integration/test_api.py) obtains its principal through the real signed-token dependency, denies ungranted subjects and signed-but-ungranted tenants, and confirms no public route is added. It uses generated keys and no network. This is real local composition, not a durable or deployed ACL system, authenticated private evidence, or proof that arbitrary Python code cannot forge a principal or mutate objects. The snapshot lifetime is the local request/run; there is no online revocation, provisioning, session persistence or cross-process authorization. M3-02 remains a separate design; do not persist request scopes as indefinite execution authority.

Focused suite: 99 passed, zero skips, one existing Starlette/httpx deprecation warning (3.48s), Ruff clean across src/tests, mypy 119 source files clean. Initial red phase lacked the new module; initial 29 tests passed after implementation; import ordering and FastAPI test annotation lint issues were corrected, then the extended tests passed. Exact-head full gate remains pending at this checkpoint. No review exception, publication, merge, provider/network use, paid spend or operational release authorized.

Rollback: normal revert of the isolated local composition, registry refactor, tests and docs; no stored state or public API migration.

### Curated evidence selectors

| Evidence ID | Regression | Limitation |
| --- | --- | --- |
| MM-RESOURCE-001 | `test_partition_precedes_index_and_preserves_document_acl` | Fictional partition and document filtering precede indexing; foreign corpus change preserves local result and scores. Not deployed tenant isolation. |
| MM-RESOURCE-002 | `test_denied_identity_or_scope_never_builds_index` | Selected wrong identity/scope fixtures deny before indexing; caller principal must come from trusted verified boundary. |
| MM-RESOURCE-003 | `test_requested_subset_of_granted_tools_never_reaches_other_handler` | Local test-double cannot invoke unrequested fixed tool or global demo identity; not a sandbox. |
| MM-RESOURCE-004 | `test_decision_tool_cannot_widen_existing_decision_scope` | Decision tool requires existing decision scope in addition to tool permission. |
| MM-RESOURCE-005 | `test_local_resource_composition_consumes_verified_oidc_principal` | Generated-key test-only route composes real JWT verification with local ACL; no public route or real issuer. |
