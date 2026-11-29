# Change request — M3-01 authenticated identity and tenant authorization

> **Status: owner decision required before implementation.** This proposal
> records the current contract gap and a recommended design. It does not add
> authentication, authorize a provider, choose a deployment, or change API
> behavior.

## 1. Goal in plain language

**Current behavior.** `src/mirrormind/api/app.py` mounts health, capabilities,
scenario-validation and synthetic-decision routers without authentication
dependencies. The synthetic decision route accepts a typed request and runs
generated evidence. `EvidenceAccessContext` in
`modules/retrieval/contracts.py` is explicitly a caller-declared scope, not an
identity or grant. `AgentExecutionContext` in `modules/agents/contracts.py`
likewise represents a caller-declared local run. There is no tenant store,
job API, identity provider, authentication middleware or authorization test
suite. These facts are confirmed by the route and contract source; this is not
a claim that a deployment is exposed to the Internet.

**Desired behavior.** For any future service use, establish a trusted principal
at the API boundary, derive tenant scope from server-verified membership, and
enforce the principal's permission before evidence reads, tool execution,
decision-report access and future job operations. Anonymous local synthetic
use must remain clearly separate from a deployable service profile.

**Why.** M3-01 requires a reviewed identity/tenant model and cross-tenant deny
tests before persistent jobs, provider calls or private evidence can be safely
added. Today, caller-provided scope must not be mistaken for authenticated
authorization.

**Out of scope.** No real identity-provider credentials or network calls, no
tenant database, no persistence/jobs, no live LLM, no real-source ingestion,
no business writes or approvals, and no production-readiness claim. WorldKernel
remains an optional independent dependency.

### Owner decision requested

| Option | Trust boundary | Tradeoff |
| --- | --- | --- |
| **A — OIDC bearer token verified by MirrorMind (recommended)** | The API validates a signed JWT against an operator-configured issuer, audience and pinned/discovered JWKS endpoint; tenant membership and roles come only from configured claims issued by that trusted issuer. | MirrorMind can reject invalid identity itself. Requires issuer/audience and claim-mapping decisions, a reviewed JWT dependency, key-rotation policy and an explicit migration from the current unauthenticated API. |
| **B — trusted gateway assertion** | A selected ingress authenticates users and forwards a signed principal assertion over a protected service-to-service boundary. MirrorMind verifies the assertion and rejects direct untrusted headers. | Keeps provider-specific OIDC outside the package, but requires an actual gateway, network policy, key custody and verified stripping of spoofable headers. None exists in this repository today. |
| **C — defer M3-01** | Keep the API local-only and do not deploy or expose decision/data routes. | Preserves existing local behavior but leaves M3-01 incomplete and blocks M3-02/M2-04 service use. |

The recommended starting point is A with a required `sub`, `iss`, `aud`, an
operator-configured tenant-membership claim and an operator-configured role or
scope claim. Request-body fields, query parameters and arbitrary
`X-User`/`X-Tenant` headers must never create identity or membership. The
owner must decide the claim names/semantics and whether the existing HTTP
routes may become authenticated-only. Do not add these choices to
`DECISIONS.md` until they are approved.

## 2. Acceptance criteria after approval

- [ ] Every sensitive HTTP read, tool call, decision execution and later job
  operation receives an immutable, server-created principal; public health or
  capability metadata is explicitly allowlisted and contains no user data.
- [ ] Missing, malformed, expired, wrong-issuer, wrong-audience, wrong-key,
  unknown-tenant and insufficient-role inputs fail closed with stable 401/403
  responses and no secret or token reflection.
- [ ] The verifier accepts only configured algorithms and issuer/JWKS sources;
  token-controlled key URLs, algorithms and tenant IDs are rejected.
- [ ] Authorization derives `EvidenceAccessContext` from the authenticated
  principal and server-owned membership, never from client-declared scope.
- [ ] M2 tools receive only the minimum authorized principal context; no raw
  bearer token reaches a tool, provider prompt, trace, persistent record or log.
- [ ] Cross-tenant read and execution tests deny access even when a caller
  changes body fields, citation references or scope-like headers.
- [ ] Local CLI workflows remain offline and synthetic. A service profile
  cannot silently fall back to anonymous mode; local test credentials are
  generated fixtures and never production defaults.
- [ ] The compatibility impact and migration for currently unauthenticated
  routes are documented before any behavior change.
- [ ] `GET /v1/capabilities` describes only implemented auth behavior after
  delivery; this proposal makes no capability-ledger change.

## 3. Impact map — confirmed surfaces and proposed changes

| Layer | Relevant file/symbol | Change after approval | Evidence / tests |
| --- | --- | --- | --- |
| Entrypoint | `src/mirrormind/api/app.py:app` | Add configured authentication/authorization dependencies or middleware. | `tests/integration/test_api.py` currently checks route behavior without an identity contract; add valid/invalid token cases. |
| HTTP routes | `api/routes/decisions.py:compare_synthetic_retail_decisions`, `api/routes/scenarios.py:validate_scenario`, `api/routes/system.py` | Protect sensitive operations; explicitly classify public metadata endpoints. | Existing route functions have no auth dependency; add per-route allow/deny regressions. |
| Retrieval contract | `modules/retrieval/contracts.py:EvidenceAccessContext`, `modules/retrieval/index.py:InMemoryEvidenceIndex.search` | Keep scope filtering but source the scope from a trusted principal/membership resolver. | Current docstring says “not an authenticated identity”; add same-tenant and cross-tenant index tests. |
| Tool orchestration | `modules/agents/contracts.py:AgentExecutionContext`, `modules/agents/orchestrator.py` | Pass a minimal authorized context to registered tools; never trust provider text for access. | Existing execution context is caller-declared; extend `test_bounded_tool_orchestration.py` with tampered/missing-principal cases. |
| Future job boundary | No job store or job route exists | M3-02 must carry stable principal/tenant IDs without storing bearer tokens. | No job acceptance can be claimed in M3-01; add propagation tests with the job implementation. |
| Public contracts/docs | `CAPABILITY_LEDGER.json`, `api/routes/system.py`, `SYSTEM_MAP.md`, retrieval/orchestration docs | Update only when behavior is implemented and independently tested. | `capabilities.py`, catalog, atlas and evidence guards; capability claim must match live API. |
| External project | WorldKernel | No change. | The auth boundary is owned by MirrorMind and does not alter the versioned gateway. |

Confirmed call path today:

```mermaid
flowchart LR
  C[HTTP caller] --> A[FastAPI app]
  A --> R[Decision route]
  R --> W[Synthetic workflow]
  T[Caller-declared retrieval scope] --> I[In-memory evidence index]
```

Proposed OIDC path, if selected:

```mermaid
flowchart LR
  C[Bearer token] --> V[Configured JWT verifier]
  V --> P[Immutable principal: issuer, subject]
  P --> M[Server membership and role resolver]
  M --> Z[Per-operation authorization]
  Z --> R[Decision or fixed tool]
  Z --> I[Scope-filtered evidence]
  R --> O[Trace without raw token]
```

The principal is a request-scoped authorization input, not proof of source
rights, forecast quality, business approval or WorldKernel trust. A signed
identity establishes who the configured issuer authenticated; it does not
grant access to arbitrary tenant data unless the server's membership policy
also permits it.

## 4. Constraints, risks and compatibility

- **Compatibility:** requiring auth on current POST routes is a behavior
  change. The owner must choose whether these experimental routes stay
  explicitly local-only during migration or become authenticated-only before
  any service exposure. Do not weaken authorization to preserve a public
  unauthenticated endpoint.
- **Key discovery:** under option A, issuer and JWKS locations come from
  trusted configuration, never from a token. Network failures, unknown keys,
  stale keys and clock errors fail closed. Tests use a generated local key and
  stubbed key set; they make no external request.
- **Claims:** subject identifiers are issuer-scoped. Tenant and role claim
  names, normalization, bounds, duplicate handling and membership revocation
  semantics require an approved mapping. Empty/malformed memberships deny.
- **Privacy:** never log tokens or full claims. If audit attribution is later
  required, use a separately reviewed minimized identifier; do not add
  identity fields to DecisionTrace by inference.
- **Operational limits:** token verification does not provide rate limiting,
  durable job isolation, key custody, monitoring, backups, or deployment
  acceptance. Those belong to M3-02–05 and B-06.
- **Dependency:** no JWT library is currently declared as a runtime
  dependency. If option A is approved, compare maintained libraries and
  algorithms, pin the supported interface, and keep cryptographic validation
  tests; do not hand-roll JWT verification.
- **Source boundary:** authentication is not a grant of Census/UCI rights or
  permission to read either real-data snapshot.

## 5. Implementation and verification plan after the decision

1. Confirm option, route compatibility, tenant-membership source and role
   semantics; record the accepted choice in `docs/DECISIONS.md`.
2. Complete a focused threat-model pass for token forgery, replay/expiry,
   key rotation, claim confusion, tenant crossover, header spoofing and
   sensitive logging.
3. Add the immutable principal and verifier contracts, then route-level
   dependencies and a server-owned authorization policy. Keep policy separate
   from FastAPI so direct unit tests can prove deny behavior.
4. Derive retrieval scope from verified membership and pass only a minimal
   principal to tools. Do not persist raw tokens or invent job behavior.
5. Add regression tests before green implementation tests: missing/bad token,
   wrong issuer/audience, expiry, unknown key, malformed claims, tenant
   crossover via body/header, insufficient role, and no token in output/log.
6. Update `SYSTEM_MAP.md`, `DEBUGGING.md`, `LEARNING.md`, API/retrieval/tool
   walkthroughs, the atlas, and capability/evidence maps only for verified
   behavior. Regenerate symbols if source paths change.
7. Run the documented exact-head local gate; report generated-fixture tests
   separately from any later live identity-provider or deployment evidence.

### Reproducible examples to add with implementation

- A generated test issuer signs a short-lived token with `iss`, `aud`, `sub`,
  tenant membership and a role. A valid token may invoke the authorized
  synthetic route; the same token with a different tenant is denied.
- Replacing its signature, issuer, audience or expiry yields an authentication
  denial. Adding `X-Tenant: another-tenant` or a body `tenant_id` cannot widen
  access.
- A missing or unavailable configured key set returns a generic denial and
  produces no token/claim text in logs.

These examples are acceptance specifications, not results already executed.

## 6. Evidence and learning record

- **Current implementation evidence:** `app.py` mounts the three routers;
  route functions have no authentication dependencies. Retrieval and agent
  context docstrings explicitly mark caller-declared scope. No auth or
  cross-tenant regression currently exists.
- **Tests after implementation:** add named top-level test functions to
  `tests/integration/test_api.py`, a focused security-module test, and
  orchestration/retrieval regressions. The evidence map must cite those exact
  files and function names with limitations.
- **Security/limitations:** no credentials or provider keys are part of this
  proposal. Synthetic authorization tests cannot establish real IdP
  configuration, secure deployment, key custody or production identity
  operations.
- **Learning exercise:** trace `POST /v1/decision-workflows/retail/synthetic`
  from `app.py` to its handler and workflow. Then trace how a caller can
  currently construct `EvidenceAccessContext`. After implementation, repeat
  the trace and identify the exact function that converts verified claims to
  tenant scope; explain why the JSON body and provider response cannot do it.
- **Diagnosis and evolution:** distinguish 401 (no valid authenticated
  principal) from 403 (principal lacks tenant/action permission), keep public
  health separate, and test key-rotation failure without revealing whether a
  user or tenant exists. When M3-02 adds jobs, bind the immutable principal's
  issuer/subject and tenant authorization version to the job, never the raw
  bearer token.

**Implementation evidence:** none; awaiting owner decision.
