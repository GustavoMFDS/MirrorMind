"""Configured OIDC access-token verification and tenant-scoped API policy.

This module authenticates RFC 9068-style JWT access tokens. It does not make
an identity provider, tenant database, or service deployment available.
"""

from __future__ import annotations

import http.client
import json
import math
import os
import re
import time
from collections.abc import Callable
from dataclasses import dataclass
from typing import Annotated, Any, TypeGuard
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, HTTPSHandler, build_opener
from urllib.request import Request as URLRequest

import jwt
from fastapi import Depends, Header, HTTPException, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jwt.exceptions import PyJWKClientConnectionError, PyJWKClientError, PyJWKSetError, PyJWTError

_TOKEN_MAX_LENGTH = 8192
_JWKS_RESPONSE_MAX_BYTES = 262_144
_JWKS_MAX_KEYS = 32
_JWKS_TIMEOUT_SECONDS = 3
_JWKS_CACHE_SECONDS = 300
_CLOCK_LEEWAY_SECONDS = 30
_TENANT_ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:-]{0,127}$")
_SCOPE_TOKEN = re.compile(r"^[\x21\x23-\x5B\x5D-\x7E]+$")
_JWT_ALGORITHM = "RS256"
_ACCESS_TOKEN_TYPES = {"at+jwt", "application/at+jwt"}
_bearer_scheme = HTTPBearer(auto_error=False, scheme_name="OIDCBearer")


class _RejectRedirectHandler(HTTPRedirectHandler):
    """Keep a fixed configured JWKS URI from silently redirecting elsewhere."""

    def redirect_request(self, request, response, code, message, headers, new_url):
        return None


class OIDCConfigurationError(ValueError):
    """Raised when the service has incomplete or unsafe OIDC configuration."""


class InvalidAccessToken(ValueError):
    """Raised for an invalid token without retaining its contents."""


class IdentityProviderUnavailable(RuntimeError):
    """Raised when the configured JWKS source cannot be reached safely."""


class _InvalidJWKSResponse(PyJWKClientError):
    """Raised when the configured JWKS source returns an unsafe response."""


@dataclass(frozen=True, slots=True)
class OIDCSettings:
    """Operator-owned issuer, audience, JWKS endpoint and claim-name mapping."""

    issuer: str
    audience: str
    jwks_uri: str
    tenant_claim: str = "tenant_ids"
    scope_claim: str = "scope"

    def __post_init__(self) -> None:
        _validate_https_url(self.issuer, "issuer")
        _validate_https_url(self.jwks_uri, "JWKS URI")
        if (
            not isinstance(self.audience, str)
            or not self.audience
            or self.audience != self.audience.strip()
        ):
            raise OIDCConfigurationError("OIDC audience must be a non-empty exact value")
        if len(self.audience) > 512 or any(not char.isprintable() for char in self.audience):
            raise OIDCConfigurationError("OIDC audience must be bounded printable text")
        for name, value in (
            ("tenant claim", self.tenant_claim),
            ("scope claim", self.scope_claim),
        ):
            if (
                not isinstance(value, str)
                or not value
                or len(value) > 128
                or not value.isascii()
                or any(not char.isprintable() or char.isspace() for char in value)
            ):
                raise OIDCConfigurationError(f"OIDC {name} must be a bounded claim name")
        reserved = {"iss", "aud", "sub", "exp", "iat", "nbf", "jti", "client_id"}
        if self.tenant_claim in reserved or self.scope_claim in reserved:
            raise OIDCConfigurationError("OIDC tenant and scope claims must be custom claims")
        if self.tenant_claim == self.scope_claim:
            raise OIDCConfigurationError("OIDC tenant and scope claims must be distinct")

    @classmethod
    def from_environment(cls) -> OIDCSettings | None:
        """Load trusted deployment settings; incomplete configuration fails closed."""
        names = {
            "issuer": "MIRRORMIND_OIDC_ISSUER",
            "audience": "MIRRORMIND_OIDC_AUDIENCE",
            "jwks_uri": "MIRRORMIND_OIDC_JWKS_URI",
        }
        values = {field: os.environ.get(name, "") for field, name in names.items()}
        configured = any(values.values()) or any(
            os.environ.get(name)
            for name in (
                "MIRRORMIND_OIDC_TENANT_CLAIM",
                "MIRRORMIND_OIDC_SCOPE_CLAIM",
            )
        )
        if not configured:
            return None
        missing = [field for field, value in values.items() if not value]
        if missing:
            raise OIDCConfigurationError(
                "incomplete OIDC configuration; missing " + ", ".join(missing)
            )
        return cls(
            **values,
            tenant_claim=os.environ.get("MIRRORMIND_OIDC_TENANT_CLAIM", "tenant_ids"),
            scope_claim=os.environ.get("MIRRORMIND_OIDC_SCOPE_CLAIM", "scope"),
        )


@dataclass(frozen=True, slots=True)
class _VerifiedIdentity:
    """Validated issuer claims kept in memory only for the current request."""

    issuer: str
    subject: str
    tenant_ids: tuple[str, ...]
    scopes: frozenset[str]


@dataclass(frozen=True, slots=True)
class AuthenticatedPrincipal:
    """Minimal immutable request principal created only after JWT verification."""

    issuer: str
    subject: str
    tenant_id: str
    scopes: frozenset[str]


def _validate_https_url(value: str, label: str) -> None:
    """Reject insecure or ambiguous operator-supplied identity endpoints."""
    if not isinstance(value, str) or not value:
        raise OIDCConfigurationError(f"OIDC {label} must be a fixed HTTPS URL")
    try:
        parsed = urlsplit(value)
        _ = parsed.port
    except (TypeError, ValueError) as exc:
        raise OIDCConfigurationError(f"OIDC {label} is invalid") from exc
    if (
        parsed.scheme != "https"
        or not parsed.hostname
        or parsed.username is not None
        or parsed.password is not None
        or parsed.query
        or parsed.fragment
        or any(not char.isprintable() for char in value)
    ):
        raise OIDCConfigurationError(f"OIDC {label} must be a fixed HTTPS URL")


class OIDCAuthenticator:
    """Verify bounded access tokens against one configured issuer and JWKS URI."""

    def __init__(self, settings: OIDCSettings, *, jwks_client: Any | None = None) -> None:
        self._settings = settings
        self._jwks_client = jwks_client or _BoundedPyJWKClient(
            settings.jwks_uri,
            cache_jwk_set=True,
            lifespan=_JWKS_CACHE_SECONDS,
            timeout=_JWKS_TIMEOUT_SECONDS,
        )

    def authenticate(self, token: str) -> _VerifiedIdentity:
        """Validate token profile, key, signature and required identity claims."""
        if not token or len(token) > _TOKEN_MAX_LENGTH:
            raise InvalidAccessToken from None
        try:
            header = jwt.get_unverified_header(token)
            token_type = header.get("typ")
            key_id = header.get("kid")
            if (
                header.get("alg") != _JWT_ALGORITHM
                or not isinstance(token_type, str)
                or token_type.lower() not in _ACCESS_TOKEN_TYPES
                or "crit" in header
                or "b64" in header
                or not isinstance(key_id, str)
                or not key_id
                or len(key_id) > 128
                or any(not char.isprintable() for char in key_id)
            ):
                raise InvalidAccessToken

            signing_key = self._jwks_client.get_signing_key_from_jwt(token).key
            claims = jwt.decode(
                token,
                signing_key,
                algorithms=[_JWT_ALGORITHM],
                audience=self._settings.audience,
                issuer=self._settings.issuer,
                leeway=_CLOCK_LEEWAY_SECONDS,
                options={
                    "require": ["iss", "aud", "sub", "client_id", "jti", "iat", "exp"],
                },
            )
            return _identity_from_claims(claims, self._settings)
        except (_InvalidJWKSResponse, PyJWKClientConnectionError, PyJWKSetError):
            raise IdentityProviderUnavailable from None
        except (URLError, TimeoutError, OSError):
            raise IdentityProviderUnavailable from None
        except (PyJWKClientError, PyJWTError, TypeError, ValueError, KeyError):
            raise InvalidAccessToken from None


class _BoundedPyJWKClient(jwt.PyJWKClient):
    """Use PyJWT key parsing while bounding and pinning JWKS HTTP responses."""

    def fetch_data(self) -> dict[str, Any]:
        """Fetch at most 256 KiB and 32 keys without following redirects."""
        try:
            request = URLRequest(self.uri, headers=self.headers)
            handlers: list[Any] = [_RejectRedirectHandler()]
            if self.ssl_context is not None:
                handlers.append(HTTPSHandler(context=self.ssl_context))
            opener = build_opener(*handlers)
            with opener.open(request, timeout=self.timeout) as response:
                content_length = response.headers.get("Content-Length")
                if content_length is not None:
                    try:
                        declared_size = int(content_length)
                    except ValueError:
                        raise _InvalidJWKSResponse("JWKS response has invalid content length") from None
                    if declared_size < 0 or declared_size > _JWKS_RESPONSE_MAX_BYTES:
                        raise _InvalidJWKSResponse("JWKS response exceeds configured size limit")
                payload = response.read(_JWKS_RESPONSE_MAX_BYTES + 1)
                if len(payload) > _JWKS_RESPONSE_MAX_BYTES:
                    raise _InvalidJWKSResponse("JWKS response exceeds configured size limit")
            jwk_set = json.loads(payload)
        except (URLError, TimeoutError, http.client.HTTPException) as exc:
            if isinstance(exc, HTTPError):
                exc.close()
            raise PyJWKClientConnectionError("failed to fetch configured JWKS") from None
        except (json.JSONDecodeError, UnicodeDecodeError, RecursionError):
            raise _InvalidJWKSResponse("JWKS endpoint did not return valid JSON") from None

        try:
            jwk_set = self._as_jwk_set_payload(jwk_set)
        except PyJWKClientError:
            raise _InvalidJWKSResponse("JWKS endpoint did not return an object") from None
        keys = jwk_set.get("keys")
        if not isinstance(keys, list) or not 1 <= len(keys) <= _JWKS_MAX_KEYS:
            raise _InvalidJWKSResponse("JWKS key count is outside configured bounds")
        if self.jwk_set_cache is not None:
            self.jwk_set_cache.put(jwk_set)
        self._last_successful_fetch = time.monotonic()
        return jwk_set


def _identity_from_claims(claims: dict[str, Any], settings: OIDCSettings) -> _VerifiedIdentity:
    """Apply strict claim shape and resource-bound checks after signature validation."""
    subject = claims.get("sub")
    client_id = claims.get("client_id")
    token_id = claims.get("jti")
    issued_at = claims.get("iat")
    expires_at = claims.get("exp")
    if (
        not _bounded_identifier(subject, 255)
        or not _bounded_identifier(client_id, 255)
        or not _bounded_identifier(token_id, 255)
        or not _numeric_date(issued_at)
        or not _numeric_date(expires_at)
        or expires_at <= issued_at
        or ("nbf" in claims and not _numeric_date(claims["nbf"]))
    ):
        raise InvalidAccessToken

    raw_tenants = claims.get(settings.tenant_claim)
    if not isinstance(raw_tenants, list) or not 1 <= len(raw_tenants) <= 64:
        raise InvalidAccessToken
    tenants = tuple(raw_tenants)
    if any(not _TENANT_ID.fullmatch(value) for value in tenants if isinstance(value, str)):
        raise InvalidAccessToken
    if any(not isinstance(value, str) for value in tenants) or len(set(tenants)) != len(tenants):
        raise InvalidAccessToken

    raw_scope = claims.get(settings.scope_claim)
    if not isinstance(raw_scope, str) or not raw_scope or len(raw_scope) > 2048:
        raise InvalidAccessToken
    scopes = raw_scope.split(" ")
    if (
        len(scopes) > 128
        or any(not _SCOPE_TOKEN.fullmatch(scope) for scope in scopes)
        or len(set(scopes)) != len(scopes)
    ):
        raise InvalidAccessToken
    return _VerifiedIdentity(
        issuer=settings.issuer,
        subject=subject,
        tenant_ids=tenants,
        scopes=frozenset(scopes),
    )


def _bounded_identifier(value: Any, maximum_length: int) -> TypeGuard[str]:
    """Accept non-empty printable claim identifiers without changing their case."""
    return (
        isinstance(value, str)
        and 0 < len(value) <= maximum_length
        and all(char.isprintable() for char in value)
    )


def _numeric_date(value: Any) -> TypeGuard[int | float]:
    """Accept finite numeric dates in the inclusive Unix range 0..253402300799."""
    if not isinstance(value, (int, float)) or isinstance(value, bool):
        return False
    try:
        as_float = float(value)
    except (OverflowError, ValueError):
        return False
    return math.isfinite(as_float) and 0 <= as_float <= 253_402_300_799


def require_tenant_scope(required_scope: str) -> Callable[..., AuthenticatedPrincipal]:
    """Create a route dependency that binds a tenant selector to signed claims."""
    if not _SCOPE_TOKEN.fullmatch(required_scope):
        raise ValueError("route authorization scope must be one OAuth scope token")

    def dependency(
        request: Request,
        credentials: Annotated[
            HTTPAuthorizationCredentials | None,
            Depends(_bearer_scheme),
        ],
        tenant_id: Annotated[str | None, Header(alias="X-Tenant-ID")] = None,
    ) -> AuthenticatedPrincipal:
        authenticator: OIDCAuthenticator | None = getattr(
            request.app.state, "oidc_authenticator", None
        )
        if authenticator is None:
            raise HTTPException(
                status_code=503,
                detail="identity verification is not configured",
            )
        if credentials is None:
            raise HTTPException(
                status_code=401,
                detail="authentication required",
                headers={"WWW-Authenticate": "Bearer"},
            )
        try:
            identity = authenticator.authenticate(credentials.credentials)
        except IdentityProviderUnavailable:
            raise HTTPException(
                status_code=503,
                detail="identity verification is temporarily unavailable",
            ) from None
        except InvalidAccessToken:
            raise HTTPException(
                status_code=401,
                detail="invalid bearer token",
                headers={"WWW-Authenticate": "Bearer"},
            ) from None

        if (
            tenant_id is None
            or not _TENANT_ID.fullmatch(tenant_id)
            or tenant_id not in identity.tenant_ids
            or required_scope not in identity.scopes
        ):
            raise HTTPException(status_code=403, detail="forbidden")
        return AuthenticatedPrincipal(
            issuer=identity.issuer,
            subject=identity.subject,
            tenant_id=tenant_id,
            scopes=identity.scopes,
        )

    return dependency
