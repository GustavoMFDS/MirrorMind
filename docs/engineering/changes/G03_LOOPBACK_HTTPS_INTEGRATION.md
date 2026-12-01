# Change request — G-03 isolated HTTPS client/server integration

> **Status:** test-only integration was merged normally through
> [PR #129](https://github.com/GustavoMFDS/MirrorMind/pull/129) at merge commit
> `86c1d88e17dc0f269f89ee8d2c74e7db5359b643`. Exact PR head
> `ba264e53064e0de8e63e0e12199579f0b76b435a` passed the complete local gate
> with 1,812 tests, zero skips and all ten checks; five PR workflows and all
> nine post-merge check runs succeeded. The owner authorized a scoped exact-head
> exception to independent review; no independent approval is claimed. The
> integrated tree matches the validated candidate. Evidence and limits are in
> [the local gate history](../LOCAL_QUALITY_GATE.md). G-04 operational
> acceptance remains separate.

## 1. Goal in plain language

**Current behavior.** `fetch_and_compare_remote_head` performs a bounded HTTPS
GET using the system trust store, a fixed DNS endpoint, a fresh random nonce
and disabled proxy/redirect behavior. The `RemoteFenceHeadResponder` signs a
typed read from a store but remains an in-process handler. Existing tests
compose the handler response directly with the offline verifier or replace the
network call with a fake response; no test crosses an HTTP/TLS listener.

**Desired behavior.** Prove that the unchanged production reader can complete
the signed challenge against the existing responder through a real local TLS
socket, while the DNS name, test CA and port mapping remain confined to a
fixture. Exercise current-head equality, a correctly signed mismatch, expiry,
store outage and stopped-server failure. Every result remains non-authorizing.

**Why.** G-03 explicitly requires a client/server integration using fictional
data and isolated test trust. A function-level response round trip does not
exercise HTTP framing, TLS hostname verification, the nonce-bearing URL or
transport failure behavior together.

**Out of scope.** No production route, server package, listener, service
configuration, real DNS, external endpoint, persistent remote store, client
trust override, identity provider, source permission or deployment. No changes
to the separate WorldKernel project. The test harness must not expose private
keys or source payloads or alter the production endpoint allowlist.

### Capability status

- Previous and proposed `CAPABILITY_LEDGER.json` status: unchanged; the
  challenged-head reader and responder remain experimental/internal.
- No new `/v1/capabilities` entry: the test-only HTTP server is not a runtime
  capability and no production service is created.
- Narrow evidence: generated fictional signing keys, a generated local CA,
  a local HTTPS socket, a synthetic store and exact selectors recorded in
  `EVIDENCE_MAP.json`.
- Limitation: this does not validate a remote operator, DNS ownership,
  independent key custody, external TLS deployment, remote persistence or
  production availability.

## 2. Acceptance criteria

- [x] The test calls `fetch_and_compare_remote_head` without replacing
  `_https_read`, `_valid_endpoint` or the HTTP implementation.
- [x] A test-only HTTPS listener uses an ephemeral loopback port, a generated
  certificate trusted only by the test client and a resolver shim limited to
  the fictional configured DNS name. Fixture teardown restores all process
  globals and closes the listener.
- [x] A matching signed response verifies the fresh nonce, exact packet and
  snapshot, service signer, local sequence and digest. Its receipt explicitly
  sets publication, ingestion and forecast permissions to false, and local
  registry state is unchanged.
- [x] Negative regressions cover signed sequence/digest mismatch, expired
  response, typed store outage and a stopped listener. Failures do not mutate
  the local registry or grant permissions. Requests use distinct random
  challenges.
- [x] Existing supplied-fork, rollback and recovery regressions continue to
  cover their existing claims; the new test does not reinterpret them as
  remote-authority evidence.
- [x] Update the service/client walkthroughs, system map, debugging and
  learning guides, evidence map, atlas and backlog. Do not promote a runtime
  capability or change the generated symbol catalog unless source symbols
  change.
- [x] Run the focused integration selectors and the documented complete
  local quality gate on the synchronized, documentation-inclusive PR head.
  Record the exact SHA and distinguish local validation from official CI.

## 3. Impact map

| Layer | Relevant file/symbol | Change? | Evidence / tests |
| --- | --- | --- | --- |
| Client | `remote_fence_head_client.py:fetch_and_compare_remote_head`, `_https_read` | No production change; invoke the existing strict path unchanged. | New loopback HTTPS round-trip and failure selectors. |
| Responder | `remote_fence_head_service.py:RemoteFenceHeadResponder.respond` | No production change; adapt its typed request/response only inside tests. | Existing responder contract regressions plus socket integration. |
| Protocol | `remote_fence_head_protocol.py:SignedRemoteFenceHead` | No change; preserve canonical JSON and signing domain. | Client verifies the actual responder's wire bytes. |
| Local state | `LocalIntegratedFenceRegistry.compare_local` | Read-only; assert the same signed sequence/digest before and after. | Matching result and signed remote mismatch are both covered. |
| Test harness | `tests/unit/test_atomic_governed_publisher.py` | Add a named network integration harness to the existing related test module. | Exact top-level test selectors are added to the evidence map. |
| Documentation | `REMOTE_FENCE_HEAD_CLIENT.md`, `REMOTE_FENCE_HEAD_SERVICE.md`, `SYSTEM_MAP.md`, `DEBUGGING.md`, `LEARNING.md`, `REPOSITORY_ATLAS.md`, `TASK_BACKLOG.md` | Explain real socket boundary, trust, limits and reproduction. | Catalog/atlas/evidence/capability guards and complete local gate. |
| External project/contracts | None | No change. | No cross-project dependency or modification. |

## 4. Data flow and algorithm

```mermaid
sequenceDiagram
  participant C as Existing HTTPS client
  participant D as Test-only DNS mapping
  participant S as Ephemeral local TLS listener
  participant R as RemoteFenceHeadResponder
  participant L as LocalIntegratedFenceRegistry
  C->>C: Generate 32-byte nonce
  C->>D: Resolve fixed fictional DNS to loopback:ephemeral-port
  C->>S: TLS-verified GET with nonce and packet digest
  S->>R: Convert HTTP method/path/query/Accept to typed request
  R->>R: Read exact synthetic head and sign canonical response
  R-->>S: Bounded JSON response
  S-->>C: HTTP 200, application/json, no-store
  C->>C: Verify TLS, response scope, time, signer and nonce
  C->>L: Compare returned sequence/digest with replayed local state
  L-->>C: Exact local match or fail closed
```

The fixture builds a private test CA and a leaf certificate whose SAN is the
fictional configured DNS name. The TLS server binds only to loopback on an
ephemeral port. A narrowly scoped `socket.getaddrinfo` shim maps only that DNS
name on port 443 to the chosen local port; every other lookup delegates to the
original resolver. A test-only client context trusts only the generated CA.
The test still executes urllib's production opener, TLS hostname validation,
fixed URL validation, request construction, byte limits and response parser.
No production test hook or alternate endpoint is introduced.

The server adapter parses the incoming request and passes a
`RemoteFenceHeadRequest` to `RemoteFenceHeadResponder.respond`. The responder
uses a fictional `RemoteFenceHeadStore` record, the distinct service Ed25519
key and a frozen UTC clock. The client then verifies the service key, service
identity, exact endpoint, fresh nonce, packet/snapshot digests and validity
interval before comparing the signed fence sequence/digest to the local
registry. A cryptographically valid but mismatched remote claim is still
rejected.

## 5. Contracts, security and limitations

- The production endpoint remains canonical public-DNS HTTPS with no custom
  port, IP literal, proxy, redirect or token-controlled host.
- Test trust is generated per test and is never installed in the operating
  system trust store. DNS redirection affects only the fictional hostname and
  is restored at fixture teardown.
- Bind only `127.0.0.1` on an OS-assigned port. Do not use public interfaces,
  real credentials, customer records or the real network.
- The existing 3-second client timeout, 4 KiB response limit, exact MIME,
  bounded request format, Ed25519 domain-separated signature and no-store
  response remain unchanged.
- Do not assert remote administrative independence, honest freshness, durable
  remote state, anti-rollback when both authorities collude, data rights or
  service availability. A freshly signed false head is still possible if the
  remote service is malicious or misconfigured.
- Outage, expiry or head mismatch is a refusal, never a reason to bypass the
  local gate or grant publication/ingestion/forecast eligibility.

## 6. Reproduction, tests and learning

Follow the environment and exact-pin requirements in
[`LOCAL_QUALITY_GATE.md`](../LOCAL_QUALITY_GATE.md). Install MirrorMind in
editable mode for subprocess workers and use the reviewed optional WorldKernel
pin when reproducing the complete gate. Then run the focused selectors:

```powershell
$env:PYTHONPATH = "src"
python -m pytest -q tests/unit/test_atomic_governed_publisher.py -k "loopback_https"
```

The positive test proves one exact signed round trip over local TLS. The
adverse test proves that a signed mismatch, expiry, typed store outage and
connection refusal fail closed. Existing rollback/recovery coverage remains
separately represented by
`test_remote_signed_head_detects_two_file_restore_with_newer_remote_reply`,
`test_restored_valid_old_integrated_db_needs_independent_head_for_rollback`
and the authority-transcript recovery tests.

**Learning exercise:** temporarily change the leaf SAN to an unrelated DNS
name and predict which layer rejects the request. Restore it, then reuse one
captured signed response with a new request; explain why the random nonce
rejects replay even when the Ed25519 signature is valid. Do not weaken the
TLS context or modify the generated fixture to trust all certificates.

**Diagnosis:** if the test times out, inspect listener teardown, the scoped DNS
mapping and the fixture clock before changing the production 3-second timeout.
If signature verification passes but the result refuses, compare the synthetic
sequence and digest with `registry.compare_local`; do not infer an attack from
a mismatch alone. To evolve the transport contract, first add a versioned
contract and negative tests rather than adding a production test-only bypass.

## 7. Implementation evidence after completion

- Code-bearing commit: `2a88d09fc16d07924576345b84d74026075e6789`.
  The branch was synchronized with main #128 by merge
  `89b51d8cf75b6775bde1b846cfa4fa9bc134f07f`, then merged as PR #129 at
  `86c1d88e17dc0f269f89ee8d2c74e7db5359b643`. Main's tree matches validated
  candidate head `ba264e53064e0de8e63e0e12199579f0b76b435a`; its exact-head
  gate receipt is recorded in [LOCAL_QUALITY_GATE](../LOCAL_QUALITY_GATE.md).
- Production symbols changed: none. The change adds test-only transport
  integration and documentation; `/v1/capabilities` and runtime behavior are
  unchanged.
- Focused selector: `tests/unit/test_atomic_governed_publisher.py::test_remote_head_client_completes_loopback_https_round_trip_without_grants`
  and `::test_remote_head_client_rejects_loopback_https_mismatch_expiry_and_outages`
  passed (2 passed, 51 deselected).
- Complete schema-2 gate on code commit `2a88d09fc16d07924576345b84d74026075e6789`:
  1,812 tests passed, zero skips, all ten checks passed and checkout integrity
  preserved. Receipt:
  `results/local-quality-gate-2a88d09fc16d07924576345b84d74026075e6789-g03-final2.json`,
  SHA-256 `7519F68DB79A8E22CE345E1E3CA53ED3154702057B225A7CF63945CB8B1C0E41`.
  One existing Starlette/httpx deprecation warning appeared. The receipt records
  Actions as `not_checked_by_this_script` and package installation provenance
  as `not_verified`; a separate PEP 610 read confirmed WorldKernel `0.0.1` at
  `9b133ef873f2b6a7206c9c5742d40df4fccdb04a`.
- Evidence selectors are recorded in `EVIDENCE_MAP.json`; local client/service
  walkthroughs, system map, debugging guide, learning guide, atlas and backlog
  were updated and passed the gate's reference guards.
- The scoped owner exception allowed integration without independent review;
  it does not represent independent approval. Operational acceptance remains
  separate under G-04. This test harness is not a deployed service or
  independent authority. It grants no publication, ingestion, forecast or
  business-action permission.
