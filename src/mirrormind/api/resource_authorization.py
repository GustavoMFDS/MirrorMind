"""Trusted local synthetic authorization composition; not an HTTP or durable ACL service."""
from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Annotated, Literal

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    StringConstraints,
    ValidationError,
    field_validator,
)

from mirrormind.modules.agents.contracts import AgentProvider, AgentRunReport, AgentRunRequest
from mirrormind.modules.agents.orchestrator import run_bounded_tool_orchestration
from mirrormind.modules.agents.synthetic_tools import (
    EvidenceSearchInput,
    EvidenceSearchOutput,
    _compose_fixed_registry,
    _search_evidence_index,
)
from mirrormind.modules.retrieval.contracts import (
    EvidenceAccessContext,
    EvidenceDocument,
    EvidenceQuery,
    EvidenceRetrievalResult,
)
from mirrormind.modules.retrieval.index import MAX_INDEX_DOCUMENTS, InMemoryEvidenceIndex

from .auth import AuthenticatedPrincipal, _validate_https_url

SEARCH_TOOL = "search_synthetic_evidence"
DECISION_TOOL = "run_synthetic_retail_decision"
READ_SCOPE = "evidence:read"
TOOL_SCOPE = "tools:execute"
DECISION_SCOPE = "decisions:execute"
MAX_GRANTS = 64
MAX_CORPORA = 16
_Id = Annotated[str, StringConstraints(pattern=r"^[A-Za-z0-9][A-Za-z0-9._:-]{0,127}$")]
_Collection = Annotated[str, StringConstraints(pattern=r"^[A-Za-z0-9][A-Za-z0-9._:/-]{0,127}$")]
_IdentityPart = Annotated[str, StringConstraints(min_length=1, max_length=255)]
_Scope = re.compile(r"^[\x21\x23-\x5B\x5D-\x7E]+$")


class ResourceDenied(PermissionError):
    """Uniform denial independent of resource existence or identity details."""

    def __init__(self) -> None:
        super().__init__("forbidden")


class _Partition(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True, revalidate_instances="always")
    issuer: _IdentityPart
    tenant_id: _Id

    @field_validator("issuer")
    @classmethod
    def validate_issuer(cls, value: str) -> str:
        _validate_https_url(value, "issuer")
        return value


class ResourceGrant(_Partition):
    """Exact synthetic grant keyed by issuer, subject and tenant, with opaque local ACL ID."""

    subject: _IdentityPart
    fixture_principal_id: _Id
    collection_ids: tuple[_Collection, ...] = Field(default=(), max_length=16)
    tool_names: tuple[Literal["search_synthetic_evidence", "run_synthetic_retail_decision"], ...] = Field(default=(), max_length=2)

    @field_validator("subject")
    @classmethod
    def validate_subject(cls, value: str) -> str:
        if not all(c.isprintable() for c in value):
            raise ValueError("invalid subject")
        return value

    @field_validator("collection_ids", "tool_names")
    @classmethod
    def unique_grants(cls, value: tuple[str, ...]) -> tuple[str, ...]:
        if len(set(value)) != len(value):
            raise ValueError("duplicate resource grant")
        return value


class TenantCorpus(_Partition):
    """Operator-owned bounded fictional corpus for exactly one issuer/tenant partition."""

    documents: tuple[EvidenceDocument, ...] = Field(max_length=MAX_INDEX_DOCUMENTS)

    @field_validator("documents")
    @classmethod
    def validate_documents(cls, value: tuple[EvidenceDocument, ...]) -> tuple[EvidenceDocument, ...]:
        if any(type(doc) is not EvidenceDocument for doc in value):
            raise ValueError("invalid fictional document")
        documents = tuple(EvidenceDocument.model_validate(doc.model_dump(mode="python")) for doc in value)
        if any(not doc.source_ref.startswith("synthetic://") for doc in documents):
            raise ValueError("only fictional source references are supported")
        return documents


@dataclass(frozen=True, slots=True, init=False)
class ResourceAuthorizer:
    """Immutable local grant snapshot. Principals must come from a trusted verified boundary.

    This is not a substitute for authentication or a hostile-Python sandbox. The
    snapshot and test-double provider are trusted composition inputs, never HTTP input.
    """

    _grants: tuple[ResourceGrant, ...]
    _corpora: tuple[TenantCorpus, ...]

    def __init__(self, grants: tuple[ResourceGrant, ...], corpora: tuple[TenantCorpus, ...]) -> None:
        if (type(grants) is not tuple or len(grants) > MAX_GRANTS
                or any(type(g) is not ResourceGrant for g in grants)
                or type(corpora) is not tuple or len(corpora) > MAX_CORPORA
                or any(type(c) is not TenantCorpus for c in corpora)):
            raise ValueError("invalid grant snapshot")
        grants = tuple(ResourceGrant.model_validate(g.model_dump(mode="python")) for g in grants)
        corpora = tuple(TenantCorpus.model_validate(c.model_dump(mode="python")) for c in corpora)
        identities = {(g.issuer, g.subject, g.tenant_id) for g in grants}
        opaque_ids = {g.fixture_principal_id for g in grants}
        partitions = {(c.issuer, c.tenant_id): c for c in corpora}
        if (len(identities) != len(grants) or len(opaque_ids) != len(grants)
                or len(partitions) != len(corpora)):
            raise ValueError("duplicate snapshot identity or partition")
        seen_documents: set[str] = set()
        seen_sources: set[str] = set()
        for key, corpus in partitions.items():
            local_ids = {g.fixture_principal_id for g in grants if (g.issuer, g.tenant_id) == key}
            collections = {doc.collection_id for doc in corpus.documents}
            doc_ids = {doc.document_id for doc in corpus.documents}
            sources = {doc.source_ref for doc in corpus.documents}
            if (len(doc_ids) != len(corpus.documents) or doc_ids & seen_documents
                    or sources & seen_sources):
                raise ValueError("ambiguous fictional provenance")
            if any(not set(doc.allowed_principals) <= local_ids for doc in corpus.documents):
                raise ValueError("foreign document ACL")
            if any(not set(g.collection_ids) <= collections for g in grants
                   if (g.issuer, g.tenant_id) == key):
                raise ValueError("unknown collection grant")
            seen_documents.update(doc_ids)
            seen_sources.update(sources)
        if any((g.issuer, g.tenant_id) not in partitions for g in grants):
            raise ValueError("unknown grant partition")
        object.__setattr__(self, "_grants", grants)
        object.__setattr__(self, "_corpora", corpora)

    def _grant(self, principal: AuthenticatedPrincipal, scope: str) -> ResourceGrant:
        if type(principal) is not AuthenticatedPrincipal or type(principal.scopes) is not frozenset:
            raise ResourceDenied()
        scopes = principal.scopes
        if (not 1 <= len(scopes) <= 128 or any(type(s) is not str or len(s) > 2048
                or not _Scope.fullmatch(s) for s in scopes)
                or sum(map(len, scopes)) + len(scopes) - 1 > 2048 or scope not in scopes
                or any(type(s) is not str for s in (principal.issuer, principal.subject,
                                                     principal.tenant_id))):
            raise ResourceDenied()
        for grant in self._grants:
            if (grant.issuer, grant.subject, grant.tenant_id) == (
                principal.issuer, principal.subject, principal.tenant_id,
            ):
                return grant
        raise ResourceDenied()

    def authorize_job(self, principal: AuthenticatedPrincipal,
                      operation: Literal["submit", "read", "cancel"]) -> None:
        """Local synthetic job admission; not durable dispatch authority."""
        if type(operation) is not str or operation not in ("submit", "read", "cancel"):
            raise ResourceDenied()
        grant = self._grant(principal, f"jobs:{operation}")
        if DECISION_TOOL not in grant.tool_names:
            raise ResourceDenied()
        if operation == "submit":
            self._grant(principal, DECISION_SCOPE)

    def permits_job_dispatch(self, owner: tuple[str, str, str]) -> bool:
        """Check the current local resource grant; does not confer execution authority."""
        return any((g.issuer, g.subject, g.tenant_id) == owner and DECISION_TOOL in g.tool_names
                   for g in self._grants)

    def _index(self, grant: ResourceGrant) -> InMemoryEvidenceIndex:
        corpus = next(c for c in self._corpora if (c.issuer, c.tenant_id) == (grant.issuer, grant.tenant_id))
        return InMemoryEvidenceIndex.build(corpus.documents, EvidenceAccessContext(
            principal_id=grant.fixture_principal_id, allowed_collection_ids=grant.collection_ids,
        ))

    def search(self, principal: AuthenticatedPrincipal, query: EvidenceQuery) -> EvidenceRetrievalResult:
        """Authorize before indexing; request filters may narrow but never enlarge access."""
        grant = self._grant(principal, READ_SCOPE)
        if not grant.collection_ids or type(query) is not EvidenceQuery:
            raise ResourceDenied()
        try:
            query = EvidenceQuery.model_validate(query.model_dump(mode="python"))
        except (ValidationError, TypeError, ValueError):
            raise ResourceDenied() from None
        if query.collection_ids is not None and not set(query.collection_ids) <= set(grant.collection_ids):
            raise ResourceDenied()
        return self._index(grant).search(query)

    def run(self, principal: AuthenticatedPrincipal, request: AgentRunRequest,
            provider: AgentProvider) -> AgentRunReport:
        """Authorize the entire requested tool set before any provider turn or indexing."""
        grant = self._grant(principal, TOOL_SCOPE)
        if type(request) is not AgentRunRequest:
            raise ResourceDenied()
        try:
            request = AgentRunRequest.model_validate(request.model_dump(mode="python"))
        except (ValidationError, TypeError, ValueError):
            raise ResourceDenied() from None
        names = request.allowed_tool_names
        if not names or not set(names) <= set(grant.tool_names):
            raise ResourceDenied()
        if SEARCH_TOOL in names:
            self._grant(principal, READ_SCOPE)
            if not grant.collection_ids:
                raise ResourceDenied()

        if DECISION_TOOL in names:
            self._grant(principal, DECISION_SCOPE)

        def scoped_search(query: EvidenceSearchInput) -> EvidenceSearchOutput:
            return _search_evidence_index(query, self._index(grant))

        registry = _compose_fixed_registry(names, scoped_search)
        return run_bounded_tool_orchestration(request, provider, registry=registry)
