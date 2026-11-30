# Change request — M3-01 authenticated identity and tenant authorization

> **Status: owner-selected OIDC profile implemented experimentally; independent review pending (2026-11-30).**
> The MirrorMind API now has a strict, configurable token-verification design
> and authenticated-only behavior for its two sensitive POST routes. This
> change remains experimental until a real issuer, deployment and the future
> retrieval/tool boundaries receive separate review.

## 1. Goal in plain language

**Previous behavior.** `src/mirrormind/api/app.py` mounted health, capabilities,
scenario-validation and synthetic-decision routers without authentication
dependencies. The synthetic decision route accepted a typed request and ran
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

### Accepted owner decision and implementation profile

The owner selected **OIDC bearer tokens validated inside MirrorMind** and
approved the existing sensitive POST routes becoming authenticated-only. The
implementation uses one operator-configured issuer, audience and HTTPS JWKS
URI, plus configurable tenant and scope claim names. Its default profile is
RFC 9068 access-token typing (`at+jwt`), RS256, the required registered access
token claims, a `tenant_ids` array and a space-delimited `scope` string. Route
scopes are code-owned: `scenarios:validate` and `decisions:execute`.

`X-Tenant-ID` selects one tenant from the verified claim; it cannot add
membership. JSON fields, query parameters, `X-User`, and other headers do not
create a principal or grant access. Health, capability and static OpenAPI
metadata stay allowlisted. The implementation decision is recorded as MM-026; it does not
choose a provider or authorize external credentials.

## 2. Acceptance criteria and current status

- [x] Existing sensitive HTTP POST routes create an immutable request
  principal from a signed issuer subject and a tenant selected from its signed
  membership claim; public health/capability/OpenAPI responses expose no principal.
- [x] Missing/invalid bearer tokens return generic 401; tenant or scope denial
  returns generic 403; an unconfigured verifier, failed JWKS transport or
  unsafe/over-limit JWKS response returns generic 503. Responses do not
  reflect token/claim content.
- [x] Only fixed RS256, the configured issuer/audience and configured HTTPS
  JWKS endpoint are accepted. Token-provided algorithms and key URLs are
  ignored/rejected; JWKS fetches are bounded to 256 KiB/32 keys and reject
  redirects; the tenant selector must match signed membership. The app
  composition root does not accept a replaceable verifier client; local
  injection is confined to tests.
- [ ] No HTTP retrieval or tool route exists yet. Existing in-process
  `EvidenceAccessContext` and `AgentExecutionContext` remain explicitly
  caller-declared; M3-01 is not complete for future data/tool service use.
- [x] The two existing POST routes require their minimum code-owned scope;
  raw tokens are not passed to workflows or logged.
- [x] Cross-tenant and insufficient-scope denials are covered for current
  routes. Request body values cannot replace the verified tenant selector.
- [x] CLI behavior remains offline and unchanged. API routes fail closed when
  no complete OIDC configuration exists; test keys are generated fixtures.
- [x] The behavior change and local-only migration are documented before the
  route change.
- [x] A generated RSA key-set response exercises PyJWT's real JWK parsing and
  signature-verification path while proving token-provided `jku` is ignored.
- [x] `GET /v1/capabilities` reports OIDC only as experimental.

## 3. Impact map — confirmed surfaces and proposed changes

| Layer | Relevant file/symbol | Change after approval | Evidence / tests |
| --- | --- | --- | --- |
| Entrypoint and verifier | `src/mirrormind/api/app.py:create_app`, `src/mirrormind/api/auth.py:OIDCAuthenticator` | Load complete OIDC settings or start with a verifier-unavailable state; verify bounded RFC 9068-style access tokens against one fixed JWKS URI. | `tests/integration/test_api.py::test_oidc_rejects_invalid_access_token_profile`, `::test_oidc_partial_environment_configuration_cannot_fall_back_to_anonymous`. |
| HTTP routes | `api/routes/decisions.py:compare_synthetic_retail_decisions`, `api/routes/scenarios.py:validate_scenario`, `api/routes/system.py` | Require `decisions:execute` or `scenarios:validate` plus an `X-Tenant-ID` selector in the signed `tenant_ids` set; keep health/capabilities public. | `tests/integration/test_api.py::test_oidc_authorizes_signed_tenant_and_required_scope_only`, `::test_oidc_sensitive_routes_fail_closed_when_unconfigured`. |
| Retrieval contract | `modules/retrieval/contracts.py:EvidenceAccessContext`, `modules/retrieval/index.py:InMemoryEvidenceIndex.search` | No current service route consumes this contract; future service callers must derive collection permissions from verified membership before retrieval. | Existing docstring still says “not an authenticated identity”; no data-boundary promotion is claimed here. |
| Tool orchestration | `modules/agents/contracts.py:AgentExecutionContext`, `modules/agents/orchestrator.py` | No public agent route exists. Future route adapters must pass a minimal principal to registered tools and never trust provider text for access. | Existing local execution context remains caller-declared; no orchestration authorization change is claimed. |
| Future job boundary | No job store or job route exists | M3-02 must carry stable principal/tenant IDs without storing bearer tokens. | No job acceptance can be claimed in M3-01; add propagation tests with the job implementation. |
| Public contracts/docs | `CAPABILITY_LEDGER.json`, `api/routes/system.py`, `SYSTEM_MAP.md`, retrieval/orchestration docs | Update only when behavior is implemented and independently tested. | `capabilities.py`, catalog, atlas and evidence guards; capability claim must match live API. |
| External project | WorldKernel | No change. | The auth boundary is owned by MirrorMind and does not alter the versioned gateway. |

Current API boundary after implementation:

```mermaid
flowchart LR
  C[HTTP caller + Bearer token + X-Tenant-ID] --> V[Configured OIDC verifier]
  V --> P[Immutable request principal]
  P --> Z[Scope + tenant membership check]
  Z --> R[Scenario or decision route]
  R --> W[Synthetic workflow]
  T[Caller-declared retrieval scope] --> I[In-memory evidence index]
```

Verified access-token path:

```mermaid
flowchart LR
  C[Bearer access token] --> V[RS256 signature + iss/aud/time checks]
  K[Operator-pinned HTTPS JWKS] --> V
  V --> P[Issuer + subject + signed tenant_ids + scope]
  H[X-Tenant-ID selector] --> Z[Selected tenant must be in signed set]
  P --> Z
  Z --> R[Protected route + required scope]
  R --> W[Existing synthetic handler]
  V -. no raw token .-> O[No token in workflow, trace or logs]
```

The authenticated principal is request-scoped. Tenant membership is asserted
by the configured issuer's signed claim and checked by MirrorMind; this version
has no local tenant database or resource-specific ACL. The principal is not
proof of source rights, forecast quality, business approval or WorldKernel
trust. It is not persisted and does not grant access to current in-process
retrieval or tool APIs.

## 4. Constraints, risks and compatibility

- **Compatibility:** both sensitive POST routes are now authenticated-only.
  Existing unauthenticated API callers must provide an access token and
  `X-Tenant-ID`; health and capability metadata stay public. There is no
  anonymous service fallback. Local CLI paths do not use this API dependency.
- **Key source:** issuer, audience and JWKS URI are operator configuration;
  no discovery or token-controlled key URL is used. Only HTTPS endpoints are
  accepted. The network timeout is three seconds, the JWKS cache lifetime is
  five minutes and clock leeway is 30 seconds. Tests use generated local keys
  and in-memory response/key-source seams; one regression exercises PyJWT's
  real JWK parsing and signature path. No external request is made.
- **Claims:** issuer and subject form the identity. By default, `tenant_ids`
  is a unique bounded array of opaque tenant identifiers and `scope` is a
  unique bounded space-delimited string. Operators may configure claim names,
  not parsers or route-required scope values. Empty, malformed or duplicate
  membership/scope values fail closed. Membership revocation is effective no
  later than token expiry, subject to the issuer's token lifetime.
- **Privacy:** never log tokens or full claims. If audit attribution is later
  required, use a separately reviewed minimized identifier; do not add
  identity fields to DecisionTrace by inference.
- **Operational limits:** token verification does not provide rate limiting,
  durable job isolation, key custody, monitoring, backups, or deployment
  acceptance. Those belong to M3-02–05 and B-06.
- **Dependency:** `PyJWT[crypto]` is a declared runtime dependency with a
  hash-locked public environment. MirrorMind delegates cryptographic JWT/JWK
  validation to that library and allowlists RS256; it does not implement JWS.
- **Source boundary:** authentication is not a grant of Census/UCI rights or
  permission to read either real-data snapshot.

## 5. Implementation and verification record

1. Owner selected OIDC validation inside MirrorMind and authenticated-only
   sensitive POST routes on 2026-11-29; recorded as MM-026.
2. Implemented immutable request principal, environment-backed issuer/audience/
   JWKS configuration, strict JWT profile validation, scope/tenant checks and
   route dependencies. Claim shapes are bounded and values are never logged.
3. Added generated-key API regressions for valid access, wrong issuer or
   audience, expiry, wrong signature, unknown key, wrong token type/algorithm,
   malformed claims, cross-tenant selection, insufficient scope, missing
  credentials, incomplete config, unavailable JWKS transport and declared or
  streamed JWKS bodies above 256 KiB, redirected JWKS requests, deeply nested
  JWKS JSON, the real PyJWT JWK parser against an in-memory HTTP response, and
  token-supplied key URL rejection/ignore behavior.
4. The principal is only a request guard on current routes. Deriving
   `EvidenceAccessContext`, authorizing M2 tools or persisting job identity is
   deferred until those service boundaries exist; do not retrofit caller-
   declared local contracts as if they were authenticated.
5. Updated this change request, API/security walkthroughs, system map,
   debugging/learning, capability/evidence maps, atlas, symbol catalog and
   active status records. Run all structural guards and the exact-head local
   gate before reporting this increment verified.

### Reproducible local example

The integration fixture signs a five-minute token locally and supplies the
matching public key through an in-memory JWKS seam. For an operator-configured
deployment, a caller sends `Authorization: Bearer <access-token>` and
`X-Tenant-ID: tenant-a` to the route. The token must contain `typ: at+jwt`,
`iss`, `aud`, `sub`, `client_id`, `jti`, `iat`, `exp`, `tenant_ids` and
`scope`. A valid scenario token with `scenarios:validate` succeeds; selecting
`tenant-b` or omitting that scope returns generic 403. The fixture uses no
provider credentials or network request.

## 6. Evidence and learning record

- **Current implementation evidence:** `create_app` installs the verifier
  when all three base environment values are present. Sensitive route
  dependencies call `require_tenant_scope`, which invokes the bounded verifier
  and returns an immutable `AuthenticatedPrincipal`. Health and capabilities
  have no auth dependency. See `docs/engineering/OIDC_API_AUTHENTICATION.md`.
- **Test evidence:** top-level selectors and explicit limitations are recorded
  under `MM-AUTH-*` in `docs/engineering/EVIDENCE_MAP.json`. These are
  generated-key local tests, not a test against a real authorization server.
- **Security/limitations:** no provider credentials or keys are included.
  Synthetic authorization tests cannot establish real IdP configuration,
  protected key custody, transport/deployment policy, token revocation,
  rate limiting or production identity operations.
- **Learning exercise:** trace `POST /v1/decision-workflows/retail/synthetic`
  from `app.py` to its handler and workflow. Then trace how a caller can
  currently construct `EvidenceAccessContext`. After implementation, repeat
  the trace and identify `OIDCAuthenticator.authenticate` and
  `require_tenant_scope`; explain how `X-Tenant-ID` is only a selector into the
  signed membership claim and why JSON body/provider response cannot create it.
- **Diagnosis and evolution:** distinguish 401 (no valid authenticated
  principal) from 403 (principal lacks tenant/action permission), keep public
  health separate, and test key-rotation failure without revealing whether a
  user or tenant exists. When M3-02 adds jobs, bind the immutable principal's
  issuer/subject and tenant authorization version to the job, never the raw
  bearer token.

**Implementation evidence:** code is present in this PR. Mark M3-01 in
progress until a reviewed service data/tool boundary consumes the principal
and tenant scope. No provider/deployment acceptance is implied.

## 7. OIDC-F01 optional NumericDate follow-up

The local audit reproduced HTTP 200 for signed tokens containing boolean,
string or negative `nbf` before the fix. `_identity_from_claims` now applies
the existing `_numeric_date` predicate after signature verification and
PyJWT's temporal check. That MirrorMind profile accepts finite JSON numbers
from `0` through `253402300799`, inclusive; this application bound is
narrower than the general NumericDate representation in
[RFC 7519](https://www.rfc-editor.org/rfc/rfc7519.html). The
generated-key regression `tests/integration/test_api.py::test_oidc_rejects_invalid_access_token_profile`
proves that booleans, strings, negative values, null, infinity and future
values return generic 401. `test_oidc_authorizes_signed_tenant_and_required_scope_only`
proves that an in-range past value remains accepted; omission remains allowed.
No issuer, algorithm, tenant, scope, dependency or route change was made.
This isolated correction does not establish real-issuer compatibility or
production acceptance.
