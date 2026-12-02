import time
from types import SimpleNamespace

import pytest
from fastapi.testclient import TestClient

from mirrormind.api import app

client = TestClient(app)


def _test_client_with_jwks(settings, jwks_client):
    """Install a local key-source seam without exposing it in app composition."""
    from mirrormind.api.app import create_app

    test_app = create_app(settings)
    test_app.state.oidc_authenticator._jwks_client = jwks_client
    return TestClient(test_app)


@pytest.fixture
def oidc_api():
    """Build a real signature-verification client with an in-memory JWKS seam."""
    import jwt
    from cryptography.hazmat.primitives.asymmetric import rsa

    from mirrormind.api.auth import OIDCSettings

    private_key = rsa.generate_private_key(public_exponent=65537, key_size=2048)

    class LocalJwksClient:
        def get_signing_key_from_jwt(self, token):
            header = jwt.get_unverified_header(token)
            if header.get("kid") != "fixture-key":
                raise jwt.PyJWKClientError("fixture key not found")
            return SimpleNamespace(key=private_key.public_key())

    settings = OIDCSettings(
        issuer="https://issuer.example.test/",
        audience="mirrormind-api",
        jwks_uri="https://issuer.example.test/.well-known/jwks.json",
    )
    client = _test_client_with_jwks(settings, LocalJwksClient())

    def issue_token(claims=None, header=None, algorithm="RS256", key=None):
        now = int(time.time())
        payload = {
            "iss": settings.issuer,
            "aud": settings.audience,
            "sub": "user-123",
            "client_id": "mirror-test-client",
            "jti": "fixture-token-1",
            "iat": now - 1,
            "exp": now + 300,
            "tenant_ids": ["tenant-a"],
            "scope": "scenarios:validate decisions:execute",
        }
        payload.update(claims or {})
        token_header = {"typ": "at+jwt", "kid": "fixture-key"}
        token_header.update(header or {})
        signing_key = private_key if key is None else key
        return jwt.encode(
            payload,
            signing_key,
            algorithm=algorithm,
            headers=token_header,
        )

    def auth_headers(tenant_id="tenant-a", token=None):
        result = {"Authorization": f"Bearer {token or issue_token()}"}
        if tenant_id is not None:
            result["X-Tenant-ID"] = tenant_id
        return result

    return SimpleNamespace(
        client=client,
        settings=settings,
        issue_token=issue_token,
        auth_headers=auth_headers,
    )


def test_health():
    assert client.get("/health").json()["status"] == "ok"


def test_capabilities_do_not_overstate_implementation():
    payload = client.get("/v1/capabilities").json()
    assert payload["status"] == "scaffold"
    assert "worldkernel_adapter" in payload["experimental"]
    assert "worldkernel_adapter" not in payload["planned"]
    assert "local_retail_policy_test_double" in payload["experimental"]
    assert "synthetic_retail_decision_workflow" in payload["experimental"]
    assert "local_synthetic_tool_orchestration" in payload["experimental"]
    assert "api_oidc_authentication" in payload["experimental"]


def test_oidc_sensitive_routes_fail_closed_when_unconfigured(monkeypatch):
    from mirrormind.api.app import create_app

    for name in (
        "MIRRORMIND_OIDC_ISSUER",
        "MIRRORMIND_OIDC_AUDIENCE",
        "MIRRORMIND_OIDC_JWKS_URI",
        "MIRRORMIND_OIDC_TENANT_CLAIM",
        "MIRRORMIND_OIDC_SCOPE_CLAIM",
    ):
        monkeypatch.delenv(name, raising=False)
    unconfigured_client = TestClient(create_app())

    for path, body in (
        (
            "/v1/scenarios/validate",
            {
                "world_type": "retail.inventory",
                "world_version": "0.1",
                "horizon_days": 28,
                "runs": 1,
                "budget": {"max_simulation_runs": 1},
            },
        ),
        (
            "/v1/decision-workflows/retail/synthetic",
            {"as_of": "2011-01-26", "replications": 1, "seed": 17},
        ),
    ):
        response = unconfigured_client.post(path, json=body)
        assert response.status_code == 503
        assert response.json() == {"detail": "identity verification is not configured"}


def test_oidc_partial_environment_configuration_cannot_fall_back_to_anonymous(monkeypatch):
    from mirrormind.api.app import create_app
    from mirrormind.api.auth import OIDCConfigurationError

    monkeypatch.setenv("MIRRORMIND_OIDC_ISSUER", "https://issuer.example.test/")
    monkeypatch.delenv("MIRRORMIND_OIDC_AUDIENCE", raising=False)
    monkeypatch.delenv("MIRRORMIND_OIDC_JWKS_URI", raising=False)

    with pytest.raises(OIDCConfigurationError, match="incomplete OIDC configuration"):
        create_app()


def test_oidc_rejects_insecure_endpoints_and_ambiguous_claim_mapping():
    from mirrormind.api.auth import OIDCConfigurationError, OIDCSettings

    with pytest.raises(OIDCConfigurationError, match="fixed HTTPS URL"):
        OIDCSettings(
            issuer="http://issuer.example.test/",
            audience="mirrormind-api",
            jwks_uri="https://issuer.example.test/jwks.json",
        )
    with pytest.raises(OIDCConfigurationError, match="must be distinct"):
        OIDCSettings(
            issuer="https://issuer.example.test/",
            audience="mirrormind-api",
            jwks_uri="https://issuer.example.test/jwks.json",
            tenant_claim="scope",
            scope_claim="scope",
        )


def test_oidc_rejects_invalid_access_token_profile(oidc_api):
    invalid_claims = (
        {"iss": "https://attacker.example/"},
        {"aud": "another-api"},
        {"exp": int(time.time()) - 120, "iat": int(time.time()) - 600},
        {"iat": int(time.time()) + 60},
        {"nbf": True},
        {"nbf": "1"},
        {"nbf": -1},
        {"nbf": None},
        {"nbf": float("inf")},
        {"nbf": int(time.time()) + 60},
        {"sub": None},
        {"client_id": ""},
        {"jti": ""},
        {"tenant_ids": "tenant-a"},
        {"tenant_ids": ["tenant-a", "tenant-a"]},
        {"scope": ["decisions:execute"]},
        {"scope": "decisions:execute  scenarios:validate"},
    )
    invalid_headers = (
        {"typ": "JWT"},
        {"typ": "application/jwt"},
        {"crit": ["b64"], "b64": False},
    )

    for claims in invalid_claims:
        token = oidc_api.issue_token(claims=claims)
        response = oidc_api.client.post(
            "/v1/scenarios/validate",
            json={
                "world_type": "retail.inventory",
                "world_version": "0.1",
                "horizon_days": 28,
                "runs": 1,
                "budget": {"max_simulation_runs": 1},
            },
            headers=oidc_api.auth_headers(token=token),
        )
        assert response.status_code == 401
        assert response.json() == {"detail": "invalid bearer token"}
        assert token not in response.text

    for header in invalid_headers:
        token = oidc_api.issue_token(header=header)
        response = oidc_api.client.post(
            "/v1/scenarios/validate",
            json={
                "world_type": "retail.inventory",
                "world_version": "0.1",
                "horizon_days": 28,
                "runs": 1,
                "budget": {"max_simulation_runs": 1},
            },
            headers=oidc_api.auth_headers(token=token),
        )
        assert response.status_code == 401
        assert token not in response.text


def test_oidc_rejects_wrong_signature_and_unknown_key(oidc_api, caplog):
    from cryptography.hazmat.primitives.asymmetric import rsa

    wrong_key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    wrong_signature = oidc_api.issue_token(key=wrong_key)
    unknown_key_id = oidc_api.issue_token(header={"kid": "untrusted-key"})

    wrong_algorithm = oidc_api.issue_token(
        algorithm="HS256", key="attacker-secret-with-at-least-32-bytes"
    )
    oversized_token = "x" * 8193
    caplog.set_level("DEBUG")
    for token in (wrong_signature, unknown_key_id, wrong_algorithm, "not-a-jwt", oversized_token):
        response = oidc_api.client.post(
            "/v1/scenarios/validate",
            json={},
            headers=oidc_api.auth_headers(token=token),
        )
        assert response.status_code == 401
        assert response.json() == {"detail": "invalid bearer token"}
        assert token not in response.text
        assert token not in caplog.text


def test_oidc_authorizes_signed_tenant_and_required_scope_only(oidc_api):
    scenario = {
        "world_type": "retail.inventory",
        "world_version": "0.1",
        "horizon_days": 28,
        "runs": 1,
        "budget": {"max_simulation_runs": 1},
    }
    valid = oidc_api.client.post(
        "/v1/scenarios/validate",
        json=scenario,
        headers=oidc_api.auth_headers(tenant_id="tenant-a"),
    )
    valid_nbf = oidc_api.client.post(
        "/v1/scenarios/validate",
        json=scenario,
        headers=oidc_api.auth_headers(token=oidc_api.issue_token(
            claims={"nbf": int(time.time()) - 1},
        )),
    )
    assert valid_nbf.status_code == 200
    token_with_untrusted_key_url = oidc_api.issue_token(
        header={"jku": "https://attacker.example/keys.json"}
    )
    ignored_key_url = oidc_api.client.post(
        "/v1/scenarios/validate",
        json=scenario,
        headers=oidc_api.auth_headers(token=token_with_untrusted_key_url),
    )
    wrong_tenant = oidc_api.client.post(
        "/v1/scenarios/validate",
        json=scenario,
        headers=oidc_api.auth_headers(tenant_id="tenant-b"),
    )
    missing_scope_token = oidc_api.issue_token(claims={"scope": "scenarios:validate"})
    missing_scope = oidc_api.client.post(
        "/v1/decision-workflows/retail/synthetic",
        json={"as_of": "2011-01-26", "replications": 1, "seed": 17},
        headers=oidc_api.auth_headers(token=missing_scope_token),
    )
    missing_tenant = oidc_api.client.post(
        "/v1/scenarios/validate",
        json=scenario,
        headers=oidc_api.auth_headers(tenant_id=None),
    )

    assert valid.status_code == 200
    assert ignored_key_url.status_code == 200
    assert wrong_tenant.status_code == missing_scope.status_code == missing_tenant.status_code == 403
    assert wrong_tenant.json() == missing_scope.json() == missing_tenant.json() == {
        "detail": "forbidden"
    }


def test_oidc_missing_bearer_token_is_unauthorized(oidc_api):
    response = oidc_api.client.post(
        "/v1/scenarios/validate",
        json={
            "world_type": "retail.inventory",
            "world_version": "0.1",
            "horizon_days": 28,
            "runs": 1,
            "budget": {"max_simulation_runs": 1},
        },
        headers={"X-Tenant-ID": "tenant-a"},
    )
    assert response.status_code == 401
    assert response.headers["www-authenticate"] == "Bearer"
    assert response.json() == {"detail": "authentication required"}


def test_oidc_jwks_transport_failure_is_unavailable(oidc_api):
    class UnavailableJwksClient:
        def get_signing_key_from_jwt(self, token):
            raise OSError("private network detail")

    client_with_unavailable_jwks = _test_client_with_jwks(
        oidc_api.settings, UnavailableJwksClient()
    )
    token = oidc_api.issue_token()
    response = client_with_unavailable_jwks.post(
        "/v1/scenarios/validate",
        json={
            "world_type": "retail.inventory",
            "world_version": "0.1",
            "horizon_days": 28,
            "runs": 1,
            "budget": {"max_simulation_runs": 1},
        },
        headers=oidc_api.auth_headers(token=token),
    )
    assert response.status_code == 503
    assert response.json() == {"detail": "identity verification is temporarily unavailable"}
    assert "private network detail" not in response.text


def test_oidc_configured_jwks_verifies_signed_token_with_pinned_uri(monkeypatch):
    import json

    import jwt
    from cryptography.hazmat.primitives.asymmetric import rsa

    from mirrormind.api.app import create_app
    from mirrormind.api.auth import OIDCSettings

    settings = OIDCSettings(
        issuer="https://issuer.example.test/",
        audience="mirrormind-api",
        jwks_uri="https://keys.example.test/tenant/jwks.json",
    )
    private_key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    jwk = json.loads(jwt.algorithms.RSAAlgorithm.to_jwk(private_key.public_key()))
    jwk.update({"kid": "runtime-key", "use": "sig", "alg": "RS256"})
    jwks_body = json.dumps({"keys": [jwk]}).encode("utf-8")
    requests = []

    class FakeResponse:
        def __init__(self):
            self.headers = {"Content-Length": str(len(jwks_body))}

        def __enter__(self):
            return self

        def __exit__(self, *_):
            return False

        def read(self, limit):
            assert limit == 262_145
            return jwks_body[:limit]

    class FakeOpener:
        def open(self, request, timeout):
            requests.append((request.full_url, request.headers, timeout))
            return FakeResponse()

    monkeypatch.setattr("mirrormind.api.auth.build_opener", lambda *_: FakeOpener())
    now = int(time.time())
    token = jwt.encode(
        {
            "iss": settings.issuer,
            "aud": settings.audience,
            "sub": "user-123",
            "client_id": "mirror-test-client",
            "jti": "runtime-jwks-token",
            "iat": now - 1,
            "exp": now + 300,
            "tenant_ids": ["tenant-a"],
            "scope": "scenarios:validate",
        },
        private_key,
        algorithm="RS256",
        headers={
            "typ": "at+jwt",
            "kid": "runtime-key",
            "jku": "https://attacker.example/keys.json",
        },
    )
    client = TestClient(create_app(settings))
    response = client.post(
        "/v1/scenarios/validate",
        json={
            "world_type": "retail.inventory",
            "world_version": "0.1",
            "horizon_days": 28,
            "runs": 1,
            "budget": {"max_simulation_runs": 1},
        },
        headers={"Authorization": f"Bearer {token}", "X-Tenant-ID": "tenant-a"},
    )

    assert response.status_code == 200
    assert response.json()["status"] == "validated_not_executed"
    assert len(requests) == 1
    assert requests[0][0] == settings.jwks_uri
    assert "Authorization" not in requests[0][1]
    assert requests[0][2] == 3


@pytest.mark.parametrize(
    ("headers", "payload"),
    (
        ({}, b"x" * (262_144 + 1)),
        ({"Content-Length": str(262_144 + 1)}, b""),
    ),
)
def test_oidc_jwks_response_size_is_bounded(monkeypatch, headers, payload):
    from jwt.exceptions import PyJWKClientError

    from mirrormind.api.auth import _BoundedPyJWKClient

    read_limits = []

    class FakeResponse:
        def __init__(self):
            self.headers = headers

        def __enter__(self):
            return self

        def __exit__(self, *_):
            return False

        def read(self, limit):
            read_limits.append(limit)
            return payload[:limit]

    class FakeOpener:
        def open(self, _request, timeout):
            assert timeout == 3
            return FakeResponse()

    monkeypatch.setattr("mirrormind.api.auth.build_opener", lambda *_: FakeOpener())
    client = _BoundedPyJWKClient(
        "https://issuer.example.test/.well-known/jwks.json", timeout=3
    )

    with pytest.raises(PyJWKClientError, match="size limit"):
        client.fetch_data()

    assert read_limits == ([] if headers else [262_145])


def test_oidc_unsafe_jwks_response_is_unavailable(oidc_api, monkeypatch):
    from mirrormind.api.app import create_app

    class FakeResponse:
        def __init__(self):
            self.headers = {"Content-Length": "262145"}

        def __enter__(self):
            return self

        def __exit__(self, *_):
            return False

        def read(self, _limit):
            raise AssertionError("oversized declared response must be rejected before read")

    class FakeOpener:
        def open(self, _request, timeout):
            assert timeout == 3
            return FakeResponse()

    monkeypatch.setattr("mirrormind.api.auth.build_opener", lambda *_: FakeOpener())
    client = TestClient(create_app(oidc_api.settings))
    response = client.post(
        "/v1/scenarios/validate",
        json={
            "world_type": "retail.inventory",
            "world_version": "0.1",
            "horizon_days": 28,
            "runs": 1,
            "budget": {"max_simulation_runs": 1},
        },
        headers=oidc_api.auth_headers(),
    )

    assert response.status_code == 503
    assert response.json() == {"detail": "identity verification is temporarily unavailable"}
    assert "262145" not in response.text


def test_oidc_jwks_redirects_are_rejected(monkeypatch):
    from jwt.exceptions import PyJWKClientError

    from mirrormind.api.auth import _BoundedPyJWKClient, _RejectRedirectHandler

    handlers = []

    class FakeResponse:
        def __init__(self):
            self.headers = {}

        def __enter__(self):
            return self

        def __exit__(self, *_):
            return False

        def read(self, _limit):
            return b'{"keys":[]}'

    class FakeOpener:
        def open(self, _request, timeout):
            assert timeout == 3
            return FakeResponse()

    def build_fake_opener(*configured_handlers):
        handlers.extend(configured_handlers)
        return FakeOpener()

    monkeypatch.setattr("mirrormind.api.auth.build_opener", build_fake_opener)
    client = _BoundedPyJWKClient(
        "https://issuer.example.test/.well-known/jwks.json", timeout=3
    )

    with pytest.raises(PyJWKClientError, match="key count"):
        client.fetch_data()

    redirect_handler = next(
        handler for handler in handlers if isinstance(handler, _RejectRedirectHandler)
    )
    assert (
        redirect_handler.redirect_request(
            None, None, 302, "Found", {}, "https://elsewhere.test"
        )
        is None
    )


def test_oidc_jwks_deeply_nested_json_is_rejected(monkeypatch):
    from jwt.exceptions import PyJWKClientError

    from mirrormind.api.auth import _BoundedPyJWKClient

    class FakeResponse:
        def __init__(self):
            self.headers = {}

        def __enter__(self):
            return self

        def __exit__(self, *_):
            return False

        def read(self, _limit):
            return b'{"keys":' + b"[" * 10_000 + b"]" * 10_000 + b"}"

    class FakeOpener:
        def open(self, _request, timeout):
            assert timeout == 3
            return FakeResponse()

    monkeypatch.setattr("mirrormind.api.auth.build_opener", lambda *_: FakeOpener())
    client = _BoundedPyJWKClient(
        "https://issuer.example.test/.well-known/jwks.json", timeout=3
    )

    with pytest.raises(PyJWKClientError, match="valid JSON"):
        client.fetch_data()


def test_scenario_validation_only(oidc_api):
    spec = {
        "world_type": "retail.inventory",
        "world_version": "0.1",
        "horizon_days": 28,
        "runs": 10,
        "budget": {"max_simulation_runs": 10}
    }
    response = oidc_api.client.post(
        "/v1/scenarios/validate", json=spec, headers=oidc_api.auth_headers()
    )
    assert response.status_code == 200
    assert response.json()["status"] == "validated_not_executed"


def test_synthetic_retail_decision_route_returns_the_shared_service_result(oidc_api):
    import json
    from datetime import date

    from mirrormind.domains.retail.synthetic_decision_workflow import (
        SyntheticDecisionWorkflowRequest,
        run_synthetic_decision_workflow,
    )

    request = SyntheticDecisionWorkflowRequest(
        as_of=date(2011, 1, 26), replications=1, seed=17
    )
    response = oidc_api.client.post(
        "/v1/decision-workflows/retail/synthetic",
        json={"as_of": "2011-01-26", "replications": 1, "seed": 17},
        headers=oidc_api.auth_headers(),
    )

    assert response.status_code == 200
    expected = run_synthetic_decision_workflow(request)
    assert response.json() == json.loads(json.dumps(expected, allow_nan=False))
    assert response.json()["trace"]["human_review"]["status"] == "not_requested"
    assert response.json()["writes_performed"] is False


def test_synthetic_retail_decision_route_rejects_unbounded_request_fields(oidc_api):
    response = oidc_api.client.post(
        "/v1/decision-workflows/retail/synthetic",
        json={"as_of": "2011-01-26", "replications": 1, "seed": 17,
              "arbitrary_url": "https://invalid.example"},
        headers=oidc_api.auth_headers(),
    )
    assert response.status_code == 422


def test_runs_cannot_exceed_budget(oidc_api):
    spec = {
        "world_type": "retail.inventory",
        "world_version": "0.1",
        "horizon_days": 28,
        "runs": 20,
        "budget": {"max_simulation_runs": 10}
    }
    assert oidc_api.client.post(
        "/v1/scenarios/validate", json=spec, headers=oidc_api.auth_headers()
    ).status_code == 422


def test_forecast_must_cover_scenario_horizon(oidc_api):
    spec = {
        "world_type": "retail.inventory",
        "world_version": "0.1",
        "horizon_days": 28,
        "runs": 1,
        "forecast": {
            "forecast_id": "example",
            "model_version": "v0",
            "horizon_days": 7
        }
    }
    assert oidc_api.client.post(
        "/v1/scenarios/validate", json=spec, headers=oidc_api.auth_headers()
    ).status_code == 422


def test_live_api_claims_equal_reviewed_capability_ledger():
    import json
    from pathlib import Path

    root = Path(__file__).resolve().parents[2]
    ledger = json.loads(
        (root / "docs/engineering/CAPABILITY_LEDGER.json").read_text(encoding="utf-8")
    )
    capabilities = ledger["capabilities"]
    response = client.get("/v1/capabilities")
    assert response.status_code == 200
    public = response.json()
    assert public["status"] == "scaffold"
    assert set(public["implemented"]) == {
        item["id"] for item in capabilities if item["status"] == "implemented"
    }
    assert set(public["planned"]) == {
        item["id"] for item in capabilities if item["status"] == "planned"
    }
    assert set(public["experimental"]) == {
        item["id"] for item in capabilities if item["status"] == "experimental"
    }
    assert not set(public["implemented"]) & set(public["planned"])
    assert all(item["status"] != "implemented" for item in capabilities
               if item["id"] == "simulation_gateway_protocol")


def test_openapi_version_matches_project_version():
    import re
    from pathlib import Path

    from mirrormind import __version__

    project = (Path(__file__).resolve().parents[2] / "pyproject.toml").read_text(
        encoding="utf-8"
    )
    version = re.search(r'^version = "([^"]+)"$', project, re.MULTILINE)
    assert version is not None
    assert version.group(1) == __version__
    assert client.get("/openapi.json").json()["info"]["version"] == __version__
    assert client.get("/docs").status_code == 200
    assert client.get("/redoc").status_code == 200


def test_local_resource_composition_consumes_verified_oidc_principal(oidc_api):
    """Test-only route exercises the real signature/scope dependency; no public route added."""
    from fastapi import Depends, HTTPException

    from mirrormind.api.auth import AuthenticatedPrincipal, require_tenant_scope
    from mirrormind.api.resource_authorization import (
        ResourceAuthorizer,
        ResourceDenied,
        ResourceGrant,
        TenantCorpus,
    )
    from mirrormind.modules.retrieval.contracts import EvidenceDocument, EvidenceQuery

    issuer = oidc_api.settings.issuer
    grant = ResourceGrant(issuer=issuer, subject="user-123", tenant_id="tenant-a",
                          fixture_principal_id="fixture-local-a", collection_ids=("notes",))
    corpus = TenantCorpus(issuer=issuer, tenant_id="tenant-a", documents=(EvidenceDocument(
        document_id="signed-fixture-doc", collection_id="notes", source_ref="synthetic://signed/a",
        snapshot_ref="sha256:fixture", content="signed fictional sentinel",
        allowed_principals=("fixture-local-a",)),))
    service = ResourceAuthorizer((grant,), (corpus,))
    calls = []
    test_app = oidc_api.client.app

    from typing import Annotated

    @test_app.post("/_test/resource-probe")
    def probe(query: EvidenceQuery, principal: Annotated[
        AuthenticatedPrincipal, Depends(require_tenant_scope("evidence:read")),
    ]):
        calls.append(principal.tenant_id)
        try:
            return service.search(principal, query)
        except ResourceDenied:
            raise HTTPException(403, "forbidden") from None

    def invoke(claims, tenant="tenant-a"):
        token = oidc_api.issue_token(claims=claims)
        return oidc_api.client.post("/_test/resource-probe", json={"text": "sentinel"},
                                   headers=oidc_api.auth_headers(tenant_id=tenant, token=token))

    accepted = invoke({"scope": "evidence:read"})
    assert accepted.status_code == 200
    assert accepted.json()["hits"][0]["excerpt"] == "signed fictional sentinel"
    assert "fixture-local-a" not in accepted.text and "user-123" not in accepted.text
    denied = invoke({"scope": "evidence:read", "sub": "ungranted"})
    other_tenant = invoke({"scope": "evidence:read", "tenant_ids": ["tenant-a", "tenant-b"]}, "tenant-b")
    missing_scope = invoke({"scope": "scenarios:validate"})
    unlisted_tenant = invoke({"scope": "evidence:read"}, "tenant-b")
    assert all(r.status_code == 403 and r.json() == {"detail": "forbidden"}
               for r in (denied, other_tenant, missing_scope, unlisted_tenant))
    assert calls == ["tenant-a", "tenant-a", "tenant-b"]
    assert "/_test/resource-probe" not in app.openapi()["paths"]
