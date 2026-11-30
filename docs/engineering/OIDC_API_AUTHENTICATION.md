# OIDC API authentication and tenant authorization

This walkthrough explains the experimental M3-01 API boundary implemented in
[`api/auth.py`](../../src/mirrormind/api/auth.py), composed by
[`api/app.py`](../../src/mirrormind/api/app.py) and used by the scenario and
synthetic-decision routes. It authenticates a configured access-token profile;
it does not configure an identity provider or make MirrorMind production
ready.

## 1. Goal and current boundary

Before M3-01, the two POST routes accepted unauthenticated requests. Existing
local retrieval and agent contexts explicitly contain caller-declared scope;
they are not identity proofs. The owner selected OIDC bearer-token validation
inside MirrorMind and approved authenticated-only behavior for these current
POST routes on 2026-11-29. See [MM-026](../DECISIONS.md) and the
[scoped change request](changes/M3_01_IDENTITY_TENANT_AUTHORIZATION.md).

The API now validates a signed access token, creates an immutable request
principal, verifies the requested tenant against the signed membership claim
and checks a code-owned route scope. `GET /health`, `GET /v1/capabilities`,
`GET /openapi.json`, `/docs` and `/redoc` remain public static metadata and
return no caller data. The local CLI does not use this HTTP auth layer.

```mermaid
sequenceDiagram
  participant C as HTTP caller
  participant A as FastAPI create_app
  participant V as OIDCAuthenticator
  participant K as Configured JWKS endpoint
  participant Z as require_tenant_scope
  participant R as Protected route
  participant W as Synthetic workflow
  C->>A: Bearer JWT + X-Tenant-ID + JSON
  A->>V: Verify fixed RS256 access-token profile
  V->>K: Fetch/cache keys from configured HTTPS URI
  K-->>V: JWK set
  V-->>Z: Verified issuer, subject, tenants and scopes
  Z->>Z: Match tenant selector and required route scope
  Z-->>R: Immutable AuthenticatedPrincipal
  R->>W: Existing bounded synthetic request only
```

## 2. Components and contracts

| Component | Responsibility and contract |
| --- | --- |
| `OIDCSettings` | Frozen configuration: one HTTPS issuer, audience, fixed HTTPS JWKS URI and configurable tenant/scope claim names. `from_environment()` returns no verifier only when all identity settings are absent; partial settings raise `OIDCConfigurationError`. |
| `OIDCAuthenticator` | Rejects tokens over 8 KiB; requires `typ=at+jwt` or `application/at+jwt`, `alg=RS256` and a bounded `kid`; resolves keys only through `_BoundedPyJWKClient`; delegates JWT/JWK parsing, signature, issuer, audience and time validation to PyJWT. |
| `_identity_from_claims` | Requires bounded printable `sub`, `client_id`, `jti`, finite `iat`/`exp`, a unique array of 1–64 tenant IDs and a unique space-delimited scope string. It returns no token or full raw claims. |
| `require_tenant_scope(scope)` | FastAPI dependency. Reads `Authorization: Bearer ...` and the `X-Tenant-ID` selector, obtains the app-scoped verifier, checks signed membership and code-owned scope, then returns a frozen `AuthenticatedPrincipal`. |
| `_BoundedPyJWKClient` | Uses PyJWT's key-set parser with a three-second timeout, no redirects, 256 KiB response cap and 32-key cap. |
| `create_app` | Loads complete operator settings, installs one verifier on app state and composes system, scenario and decision routers. An absent verifier leaves sensitive endpoints unavailable (503), never anonymously enabled. |
| Scenario route | Requires `scenarios:validate`. It still validates a typed contract only; it does not execute simulation. |
| Synthetic decision route | Requires `decisions:execute`. It still uses the existing fictional, in-process workflow and returns no tenant identifier in its result. |

`X-Tenant-ID` is an untrusted selector, not a grant. Its value must exactly
match one of the identifiers in the issuer-signed tenant claim. Body fields,
query parameters, `X-User` or other arbitrary headers do not set identity or
membership. The returned `AuthenticatedPrincipal` contains only issuer,
subject, the selected tenant and authorized scopes; no bearer token reaches
the workflow, DecisionTrace, persistent storage or logs.

## 3. Token profile and configuration

The verifier accepts one configured issuer and audience. It does not perform
OIDC discovery. The JWKS URI comes from operator configuration, never from
token headers such as `jku` or `x5u`. The accepted profile follows the JWT
access-token typing and required claims in
[RFC 9068](https://www.rfc-editor.org/rfc/rfc9068.html), using only RS256.
This explicit type check helps prevent an OIDC ID token from being accepted as
an API access token. Providers that do not issue this profile need a reviewed
compatibility decision; do not loosen token validation to make a sample token
pass.

| Environment variable | Required | Default / meaning |
| --- | --- | --- |
| `MIRRORMIND_OIDC_ISSUER` | Yes, with the other two base values | Exact HTTPS `iss` string; comparison is case-sensitive and preserves the configured path/trailing slash. |
| `MIRRORMIND_OIDC_AUDIENCE` | Yes | Expected API audience passed to PyJWT; one exact configured resource identifier. |
| `MIRRORMIND_OIDC_JWKS_URI` | Yes | Fixed HTTPS key-set URI. No token-controlled key location or startup discovery is used. |
| `MIRRORMIND_OIDC_TENANT_CLAIM` | No | `tenant_ids`; signed JSON array of unique opaque IDs. |
| `MIRRORMIND_OIDC_SCOPE_CLAIM` | No | `scope`; signed string of unique OAuth scope tokens separated by one ASCII space. |

The access token must include `iss`, `aud`, `sub`, `client_id`, `jti`, `iat`,
`exp`, the configured tenant array and the configured scope string. `nbf`,
when present, is checked for time by PyJWT and then validated against the
same MirrorMind profile as `iat` and `exp`: a finite JSON number in the
inclusive range `0` through `253402300799` (the Unix timestamp for the end of
year 9999). [RFC 7519](https://www.rfc-editor.org/rfc/rfc7519.html) defines
NumericDate as seconds from the Unix epoch; MirrorMind deliberately narrows
that representation to a bounded, nonnegative profile. Booleans, strings,
null, negative values, values above the bound and non-finite values are
rejected even with a valid signature.
Omission remains permitted. `tests/integration/test_api.py::test_oidc_rejects_invalid_access_token_profile`
exercises malformed and future optional `nbf` values; the valid past value is
covered by `test_oidc_authorizes_signed_tenant_and_required_scope_only`.
Route scope mapping is not operator configurable: scenario validation needs
`scenarios:validate`; synthetic decision execution needs `decisions:execute`.

Example operator configuration (placeholders only; no issuer is selected by
this repository):

```powershell
$env:MIRRORMIND_OIDC_ISSUER = "https://issuer.example.test/"
$env:MIRRORMIND_OIDC_AUDIENCE = "mirrormind-api"
$env:MIRRORMIND_OIDC_JWKS_URI = "https://issuer.example.test/.well-known/jwks.json"
# Optional when the issuer uses different custom claim names:
$env:MIRRORMIND_OIDC_TENANT_CLAIM = "tenant_ids"
$env:MIRRORMIND_OIDC_SCOPE_CLAIM = "scope"
```

Do not start a service with example values. They identify no real issuer and
the example JWKS endpoint is not contacted by tests. An operator must provide
a real compatible issuer and secure its deployment separately.

## 4. Data flow and failure semantics

1. `create_app()` calls `OIDCSettings.from_environment()` unless explicit
   settings are supplied by a test/composition root. If all OIDC variables are
   absent, health and capability routes still work but both sensitive POST
   routes return 503. A partial configuration raises at app creation, so it
   cannot silently fall back to anonymous mode.
2. The route dependency receives credentials through FastAPI's HTTP Bearer
   security parser. A missing token returns 401 with `WWW-Authenticate:
   Bearer` before route logic runs.
3. `OIDCAuthenticator.authenticate()` bounds token size, checks the untrusted
   header against fixed `at+jwt`/RS256 requirements, rejects unsupported JOSE
   critical/unencoded-payload extensions, and asks the configured
   JWKS client for the matching key. An unknown `kid`, bad signature, wrong
   issuer/audience, expired token, malformed profile or malformed claims
   returns one generic 401.
4. A JWKS transport failure or malformed/over-limit key set returns a generic
   503. The
   configured key client uses a three-second network timeout, rejects
   redirects, accepts at most 256 KiB/32 keys and caches a key set for five
   minutes. No key or payload detail is returned to the caller.
5. `_identity_from_claims()` checks bounded claim shapes. `require_tenant_scope`
   compares `X-Tenant-ID` and the required scope. Missing/invalid tenant,
   unlisted tenant and insufficient scope all return the same generic 403.
6. Only after the dependency succeeds does the current route invoke scenario
   validation or the fictional decision workflow. The principal is not
   serialized into the response or the workflow trace.

| Status | Meaning | Safe first check |
| --- | --- | --- |
| 401 `authentication required` | No bearer credential | Send an access token from the configured resource issuer. |
| 401 `invalid bearer token` | Token/profile/key/claim validation failed | Compare exact issuer and audience, token expiry, `typ`, RS256 key id and required claim shapes; never paste token contents into logs. |
| 403 `forbidden` | Signed identity lacks requested tenant or route scope | Compare the exact `X-Tenant-ID` selector with signed `tenant_ids` and verify the endpoint scope. Body data cannot repair this. |
| 503 `identity verification is not configured` | No verifier was installed | Configure issuer, audience and JWKS URI together; do not expose sensitive routes while absent. |
| 503 `identity verification is temporarily unavailable` | Configured JWKS transport failed | Check endpoint reachability and clock/TLS configuration without logging tokens. Retry only after the source is healthy. |
| 422 | Authenticated request failed Pydantic/domain validation | Inspect the request schema separately from identity policy. |

## 5. Reproducible examples

The real provider is intentionally not configured in this repository. The
automated fixture generates a local RSA key, signs a short-lived access token,
and provides its public key through an in-memory JWKS adapter; no external
request or credential is made. Run the exact API regressions after installing
the public lock:

```powershell
$env:PYTHONPATH = "src"
python -m pytest -q tests/integration/test_api.py -k oidc
```

The success case uses a fixture token with:

```json
{
  "iss": "https://issuer.example.test/",
  "aud": "mirrormind-api",
  "sub": "user-123",
  "client_id": "mirror-test-client",
  "jti": "fixture-token-1",
  "tenant_ids": ["tenant-a"],
  "scope": "scenarios:validate decisions:execute"
}
```

Its JOSE header is `{"typ":"at+jwt","alg":"RS256","kid":"fixture-key"}`
and the fixture supplies valid `iat`/`exp`. The matching request sends
`X-Tenant-ID: tenant-a`; changing that header to `tenant-b` returns 403. A
token without `decisions:execute` cannot invoke the decision endpoint. Other
regressions cover wrong issuer/audience, expiry, future `iat`, wrong `typ` or
algorithm, unsupported critical JOSE headers, ignored token-provided `jku`, bad
signature, unknown key id, malformed/duplicate claims,
oversized/malformed tokens, absent bearer credentials, missing config, partial
config, invalid HTTPS endpoints, unavailable JWKS transport and token
redaction.

To call a configured external service, the caller would send
`Authorization: Bearer $MIRRORMIND_ACCESS_TOKEN` and
`X-Tenant-ID: $MIRRORMIND_TENANT_ID` with a valid typed request. This is a
contract example only: no actual issuer, token, service deployment or provider
acceptance exists here, and no token value belongs in shell history or logs.

## 6. Security, privacy and limits

- Only RS256 is allowed. Signature verification uses PyJWT and the
  cryptography extra; JWT/JWK parsing is not hand-written.
- The key URL, issuer and audience are trusted process configuration. JWKS
  responses are capped at 256 KiB and 32 keys, and redirects are rejected. No
  incoming token can choose an algorithm, issuer, audience or key URL.
- Token and configured identity endpoints must use HTTPS. Settings reject
  query strings, fragments and URL user information.
- Tokens are bounded at 8 KiB. `sub`, `client_id`, `jti`, tenant count, tenant
  IDs, scopes and claim string sizes have explicit bounds; tenant/scope
  duplicates and non-finite dates fail closed.
- The verifier uses a 30-second clock leeway and a 5-minute JWKS cache. It
  has no revocation/introspection endpoint: a removed membership may remain
  usable until the access token expires. Configure a suitably short token
  lifetime at the issuer and review key-rotation operations before service
  use.
- This implementation does not add request-size, rate, concurrency or CPU
  limits; token signature verification is not a denial-of-service defense.
- There is no tenant database or resource-level ACL. Signed issuer membership
  plus a selected tenant currently protects only the two existing routes;
  no tenant-specific records are read or written.
- Local retrieval and tool orchestration remain in-process experiments with
  caller-declared contexts. They are not made safe for service use by this
  API change. Future routes must derive collection/resource scopes from this
  verified boundary before data or tools are exposed.
- No raw token or claim set is logged or persisted. There is no job system to
  persist identity. Future M3-02 jobs may store a reviewed minimized
  issuer/subject and tenant binding, never a bearer token.
- Generated-key tests prove local verification logic only. They do not prove
  real issuer compatibility, key custody, protected network ingress, tenant
  provisioning, monitoring, backup/recovery, provider isolation or production
  readiness.

## 7. Tests and evidence

The top-level tests live in
[`tests/integration/test_api.py`](../../tests/integration/test_api.py):

| Test | What it proves locally | What it does not prove |
| --- | --- | --- |
| `test_oidc_sensitive_routes_fail_closed_when_unconfigured` | Both sensitive routes refuse an unconfigured verifier with generic 503. | No service deployment or production start-up policy. |
| `test_oidc_partial_environment_configuration_cannot_fall_back_to_anonymous` | Incomplete environment config raises instead of silently disabling auth. | Secret management or real environment configuration. |
| `test_oidc_rejects_insecure_endpoints_and_ambiguous_claim_mapping` | Invalid endpoint scheme and conflicting tenant/scope claim names are rejected. | Safe egress routing or host allowlisting. |
| `test_oidc_rejects_invalid_access_token_profile` | Wrong issuer/audience, expired/future dates, malformed tenant/scope claims, blank client/token id and wrong type deny. | Issuer's issuance policy or all provider-specific claim conventions. |
| `test_oidc_rejects_wrong_signature_and_unknown_key` | Signature, key id, algorithm, malformed/oversized token errors return generic 401 without token reflection/logging. | Key custody, JWKS rotation service or network security. |
| `test_oidc_authorizes_signed_tenant_and_required_scope_only` | Correct membership/scope permits the route; wrong tenant, scope or missing tenant is denied. | Per-record authorization; there are no tenant-owned records on these routes. |
| `test_oidc_missing_bearer_token_is_unauthorized` | Missing credentials returns stable 401 Bearer challenge. | Browser login, OAuth authorization-code flow or token issuance. |
| `test_oidc_jwks_transport_failure_is_unavailable` | JWKS transport failure fails closed with generic 503. | Real endpoint TLS, retries, proxy behavior or service availability. |
| `test_oidc_jwks_response_size_is_bounded` | A declared or streamed oversized JWKS body is rejected before JSON/JWK parsing. | Fake response only; no real HTTP proxy, TLS, redirect or provider behavior. |
| `test_oidc_jwks_redirects_are_rejected` | The configured opener installs a redirect handler that refuses a second destination. | Captured opener only; no real proxy or TLS route. |
| `test_oidc_jwks_deeply_nested_json_is_rejected` | Parser recursion errors from an under-limit body become a generic JWKS error, not an uncaught server error. | Fake response only; no global CPU or memory quota claim. |
| `test_oidc_unsafe_jwks_response_is_unavailable` | An over-limit configured key-set response returns generic 503 before reading its body, distinguishing provider failure from a bad bearer token. | One fake declared-length response; no actual provider or transport is exercised. |
| `test_oidc_configured_jwks_verifies_signed_token_with_pinned_uri` | A generated RSA access token is verified from a parsed JWK response; the request uses only configured key URI and does not forward bearer authorization. | Fake bounded response only; no live issuer, TLS, proxy or key rotation. |
| `test_openapi_version_matches_project_version` | Static OpenAPI, Swagger and ReDoc metadata remain available when the app has no OIDC configuration. | Does not prove the endpoints expose no future dynamic metadata or are protected by deployment ingress. |

Evidence-map claim IDs `MM-OIDC-001`, `MM-OIDC-002`, `MM-OIDC-003`,
`MM-OIDC-004`, `MM-OIDC-005`, `MM-OIDC-006`, `MM-OIDC-007`, `MM-OIDC-008`,
`MM-OIDC-009`, `MM-OIDC-010` and `MM-OIDC-011`
map these tests to this guide with limitations. `GET /v1/capabilities` reports
`api_oidc_authentication` as **experimental** only. Local validation of the
exact PR head is recorded separately in the PR and local-quality receipt; this
guide itself is not a test result.

## 8. Learning, maintenance and evolution

1. Trace `create_app()` into `OIDCSettings.from_environment()` and explain
   why a partial issuer/audience/JWKS tuple cannot turn auth off silently.
2. Trace a request through `OIDCAuthenticator.authenticate()` and
   `_identity_from_claims()`. Identify which checks happen before and after
   signature verification; explain why the initial JOSE header is untrusted.
3. Change the generated fixture's `X-Tenant-ID` from `tenant-a` to
   `tenant-b`. Predict 403, then run
   `test_oidc_authorizes_signed_tenant_and_required_scope_only` to verify.
4. Remove `decisions:execute` from the signed scope. Explain why an otherwise
   valid identity returns the same 403 as an unlisted tenant.
5. Break issuer/audience or token expiry and compare 401 with JWKS transport
   failure 503. Explain why provider availability and caller authentication
   are separate failures.

When changing this boundary, preserve fixed key-source configuration,
algorithm allowlisting, typed access-token separation, bounded claims,
generic errors and no-token propagation. Add any future collection or job
authorization only at a real service boundary with its own change request,
principal-propagation tests, data contracts, capability/evidence updates and
owner review. Do not promote this capability based on the existence of the
OIDC schema or a passing generated-key test alone.
