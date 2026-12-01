"""Local synthetic resource authorization; no external identity or provider."""
import json
from dataclasses import replace
from typing import Literal

import pytest

from mirrormind.api.auth import AuthenticatedPrincipal
from mirrormind.api.resource_authorization import (
    ResourceAuthorizer,
    ResourceDenied,
    ResourceGrant,
    TenantCorpus,
)
from mirrormind.modules.agents.contracts import (
    AgentDraft,
    AgentRunRequest,
    AgentTurn,
    ProviderRequest,
    ToolCall,
)
from mirrormind.modules.retrieval.contracts import EvidenceDocument, EvidenceQuery
from mirrormind.modules.retrieval.index import InMemoryEvidenceIndex

ISSUER = "https://issuer.example.test/"
SEARCH = "search_synthetic_evidence"
DECISION = "run_synthetic_retail_decision"
SCOPES = frozenset({"evidence:read", "tools:execute", "decisions:execute"})
A = AuthenticatedPrincipal(ISSUER, "subject-a", "tenant-a", SCOPES)
B = AuthenticatedPrincipal(ISSUER, "subject-a", "tenant-b", SCOPES)


def _doc(suffix, collection="notes", principal="opaque-a", content="shared alpha sentinel"):
    return EvidenceDocument(document_id=f"doc-{suffix}", collection_id=collection,
                            source_ref=f"synthetic://m3/{suffix}", snapshot_ref="sha256:fixture",
                            content=content, allowed_principals=(principal,))


def _grant(tenant="tenant-a", opaque="opaque-a", subject="subject-a", **kwargs):
    return ResourceGrant(issuer=ISSUER, subject=subject, tenant_id=tenant,
                         fixture_principal_id=opaque, **kwargs)


def _config():
    grants = (_grant(collection_ids=("notes",), tool_names=(SEARCH,)),
              _grant("tenant-b", "opaque-b", collection_ids=("notes",), tool_names=(SEARCH,)),
              _grant(opaque="opaque-reviewer", subject="reviewer",
                     collection_ids=("notes", "restricted"), tool_names=(DECISION,)))
    corpora = (TenantCorpus(issuer=ISSUER, tenant_id="tenant-a", documents=(
        _doc("a"), _doc("review", principal="opaque-reviewer", content="shared hidden sentinel"),
        _doc("secret", "restricted", "opaque-reviewer", "secret vault sentinel"))),
        TenantCorpus(issuer=ISSUER, tenant_id="tenant-b", documents=(
            _doc("b", principal="opaque-b", content="shared beta sentinel"),)))
    return grants, corpora


def _service():
    return ResourceAuthorizer(*_config())


class Provider:
    provider_mode: Literal["test_double"] = "test_double"

    def __init__(self, tool=SEARCH, args=None):
        self.tool = tool
        self.args = {"query": "shared sentinel"} if args is None else args
        self.calls = []

    def next_turn(self, request: ProviderRequest):
        self.calls.append(request)
        if not request.observations:
            return AgentTurn(kind="tool_call", tool_call=ToolCall(
                call_id="call-1", tool_name=self.tool, arguments=self.args))
        output = json.loads(request.observations[0].output_json)
        return AgentTurn(kind="final", final=AgentDraft(
            status="draft_for_human_review" if output.get("hits") else "insufficient_evidence",
            summary="Fictional result for review.",
            citation_refs=tuple(hit["citation_ref"] for hit in output.get("hits", []))))


def _run_request(*tools):
    return AgentRunRequest(question="Fictional evidence?", allowed_tool_names=tools)


def test_partition_precedes_index_and_preserves_document_acl():
    service = _service()
    query = EvidenceQuery(text="shared sentinel")
    a = service.search(A, query)
    b = service.search(B, query)
    assert [h.excerpt for h in a.hits] == ["shared alpha sentinel"]
    assert [h.excerpt for h in b.hits] == ["shared beta sentinel"]
    assert a.hits[0].citation != b.hits[0].citation
    grants, corpora = _config()
    changed = TenantCorpus(issuer=ISSUER, tenant_id="tenant-b", documents=(
        _doc("b2", principal="opaque-b", content="shared " * 100 + "sentinel"),))
    assert ResourceAuthorizer(grants, (corpora[0], changed)).search(A, query) == a
    reviewer = replace(A, subject="reviewer")
    assert len(service.search(reviewer, query).hits) == 2
    assert service.search(A, EvidenceQuery(text="hidden")).status == "no_matches"
    assert "opaque-a" not in a.model_dump_json()
    assert "subject-a" not in a.model_dump_json()


@pytest.mark.parametrize("principal", [
    replace(A, issuer="https://different.example.test/"), replace(A, subject="other"),
    replace(A, tenant_id="unknown"), replace(A, scopes=frozenset({"tools:execute"})),
    replace(A, scopes=frozenset({"evidence:read", "bad scope"})),
    replace(A, scopes={"evidence:read"}),
])
def test_denied_identity_or_scope_never_builds_index(principal, monkeypatch):
    monkeypatch.setattr(InMemoryEvidenceIndex, "build", lambda *a, **k: pytest.fail("indexed"))
    with pytest.raises(ResourceDenied, match="^forbidden$"):
        _service().search(principal, EvidenceQuery(text="shared"))


@pytest.mark.parametrize("collections", [("restricted",), ("notes", "unknown"), ("*",)])
def test_collection_request_cannot_widen_grants(collections, monkeypatch):
    service = _service()
    monkeypatch.setattr(InMemoryEvidenceIndex, "build", lambda *a, **k: pytest.fail("indexed"))
    query = EvidenceQuery.model_construct(text="shared", top_k=5, collection_ids=collections)
    with pytest.raises(ResourceDenied, match="^forbidden$"):
        service.search(A, query)


def test_empty_grants_deny_without_index_or_provider(monkeypatch):
    service = ResourceAuthorizer((), ())
    monkeypatch.setattr(InMemoryEvidenceIndex, "build", lambda *a, **k: pytest.fail("indexed"))
    provider = Provider()
    with pytest.raises(ResourceDenied):
        service.search(A, EvidenceQuery(text="shared"))
    with pytest.raises(ResourceDenied):
        service.run(A, _run_request(SEARCH), provider)
    assert not provider.calls


@pytest.mark.parametrize("tools,principal", [
    ((DECISION,), A), ((SEARCH, DECISION), A), (("unknown",), A), ((), A),
    ((SEARCH,), replace(A, scopes=frozenset({"tools:execute"}))),
    ((SEARCH,), replace(A, scopes=frozenset({"evidence:read"}))),
])
def test_disallowed_tool_request_denied_before_provider_or_index(tools, principal, monkeypatch):
    service = _service()
    provider = Provider()
    monkeypatch.setattr(InMemoryEvidenceIndex, "build", lambda *a, **k: pytest.fail("indexed"))
    with pytest.raises(ResourceDenied, match="^forbidden$"):
        service.run(principal, _run_request(*tools), provider)
    assert not provider.calls


def test_scoped_tool_search_and_provider_cannot_widen():
    service = _service()
    provider = Provider()
    report = service.run(A, _run_request(SEARCH), provider)
    assert report.status == "completed" and not report.action_authorized and not report.writes_performed
    assert len(provider.calls) == 2
    assert [t.name for t in provider.calls[0].available_tools] == [SEARCH]
    output = json.loads(provider.calls[1].observations[0].output_json)
    assert [h["excerpt"] for h in output["hits"]] == ["shared alpha sentinel"]
    assert "opaque-a" not in report.model_dump_json()
    assert "subject-a" not in provider.calls[1].model_dump_json()
    denied = service.run(A, _run_request(SEARCH), Provider(DECISION, {}))
    assert denied.status == "refused" and denied.refusal_code == "tool_not_registered"
    assert not denied.tool_receipts
    invalid = service.run(A, _run_request(SEARCH), Provider(args={"query": "shared", "tenant_id": "tenant-b"}))
    assert invalid.refusal_code == "invalid_tool_input" and not invalid.tool_receipts


def test_authorized_decision_uses_existing_fixed_handler():
    provider = Provider(DECISION, {"as_of": "2011-01-26", "replications": 1, "seed": 317})
    report = _service().run(replace(A, subject="reviewer"), _run_request(DECISION), provider)
    assert report.status == "abstained" and len(report.tool_receipts) == 1
    output = json.loads(provider.calls[1].observations[0].output_json)
    assert output["action_authorized"] is output["writes_performed"] is False
    assert output["simulation"]["engine_execution"] == "worldkernel_not_invoked"


@pytest.mark.parametrize("variant", ["identity", "opaque", "partition", "foreign_acl",
                                     "unknown_collection", "unknown_tool", "duplicate_grant",
                                     "foreign_source", "foreign_document", "invalid_doc"])
def test_malformed_or_duplicate_configuration_fails_closed(variant):
    grants, corpora = _config()
    with pytest.raises(ValueError):
        if variant == "identity":
            grants += (_grant(opaque="other", collection_ids=("notes",)),)
        elif variant == "opaque":
            grants += (_grant(subject="other", collection_ids=("notes",)),)
        elif variant == "partition":
            corpora += (corpora[0],)
        elif variant == "foreign_acl":
            corpora = (TenantCorpus(issuer=ISSUER, tenant_id="tenant-a", documents=(
                _doc("a", principal="opaque-b"),)), corpora[1])
        elif variant == "unknown_collection":
            grants += (_grant(subject="other", opaque="other", collection_ids=("absent",)),)
        elif variant == "unknown_tool":
            grants += (_grant(subject="other", opaque="other", tool_names=("unknown",)),)
        elif variant == "duplicate_grant":
            grants += (_grant(subject="other", opaque="other", collection_ids=("notes", "notes")),)
        elif variant == "foreign_source":
            doc = _doc("b", principal="opaque-b").model_copy(update={"source_ref": "synthetic://m3/a"})
            corpora = (corpora[0], TenantCorpus(issuer=ISSUER, tenant_id="tenant-b", documents=(doc,)))
        elif variant == "foreign_document":
            doc = _doc("b", principal="opaque-b").model_copy(update={"document_id": "doc-a"})
            corpora = (corpora[0], TenantCorpus(issuer=ISSUER, tenant_id="tenant-b", documents=(doc,)))
        elif variant == "invalid_doc":
            doc = _doc("b", principal="opaque-b").model_copy(update={"source_status": "real"})
            corpora = (corpora[0], TenantCorpus(issuer=ISSUER, tenant_id="tenant-b", documents=(doc,)))
        ResourceAuthorizer(grants, corpora)


def test_same_subject_and_tenant_under_two_issuers_remain_separate():
    grants, corpora = _config()
    other = "https://second.example.test/"
    g = ResourceGrant(issuer=other, subject=A.subject, tenant_id=A.tenant_id,
                      fixture_principal_id="opaque-other", collection_ids=("notes",))
    c = TenantCorpus(issuer=other, tenant_id=A.tenant_id, documents=(
        _doc("other", principal="opaque-other", content="shared other issuer sentinel"),))
    service = ResourceAuthorizer(grants + (g,), corpora + (c,))
    query = EvidenceQuery(text="shared")
    assert service.search(A, query) == _service().search(A, query)
    assert [h.excerpt for h in service.search(replace(A, issuer=other), query).hits] == [
        "shared other issuer sentinel"]


def test_malformed_constructed_request_and_grant_refused(monkeypatch):
    service = _service()
    monkeypatch.setattr(InMemoryEvidenceIndex, "build", lambda *a, **k: pytest.fail("indexed"))
    provider = Provider()
    with pytest.raises(ResourceDenied):
        service.search(A, EvidenceQuery.model_construct(text="shared", top_k=1000))
    with pytest.raises(ResourceDenied):
        service.run(A, AgentRunRequest.model_construct(question="x", allowed_tool_names=(SEARCH,),
                                                       max_provider_turns=100), provider)
    assert not provider.calls
    grants, corpora = _config()
    forged = grants[0].model_copy(update={"tool_names": ("unknown",)})
    with pytest.raises(ValueError):
        ResourceAuthorizer((forged, *grants[1:]), corpora)


def test_requested_subset_of_granted_tools_never_reaches_other_handler(monkeypatch):
    from mirrormind.modules.agents import synthetic_tools

    grants, corpora = _config()
    both = grants[0].model_copy(update={"tool_names": (SEARCH, DECISION)})
    service = ResourceAuthorizer((both, *grants[1:]), corpora)
    monkeypatch.setattr(synthetic_tools, "build_fictional_index", lambda: pytest.fail("demo identity"))
    monkeypatch.setattr(synthetic_tools, "_summarize_workflow", lambda *a: pytest.fail("unrequested handler"))
    provider = Provider(DECISION, {})
    result = service.run(A, _run_request(SEARCH), provider)
    assert result.refusal_code == "tool_not_registered" and not result.tool_receipts
    assert [t.name for t in provider.calls[0].available_tools] == [SEARCH]
    assert service.run(A, _run_request(SEARCH), Provider()).status == "completed"


def test_decision_tool_cannot_widen_existing_decision_scope(monkeypatch):
    from mirrormind.modules.agents import synthetic_tools

    monkeypatch.setattr(synthetic_tools, "_summarize_workflow", lambda *a: pytest.fail("decision invoked"))
    provider = Provider(DECISION, {})
    principal = replace(A, subject="reviewer", scopes=frozenset({"tools:execute"}))
    with pytest.raises(ResourceDenied, match="^forbidden$"):
        _service().run(principal, _run_request(DECISION), provider)
    assert not provider.calls


def test_snapshot_refuses_nonfictional_source_reference_and_copies_inputs():
    grants, corpora = _config()
    doc = _doc("b", principal="opaque-b").model_copy(update={"source_ref": "https://example.test/data"})
    with pytest.raises(ValueError):
        ResourceAuthorizer(grants, (corpora[0], corpora[1].model_copy(update={"documents": (doc,)})))
    service = ResourceAuthorizer(grants, corpora)
    expected = service.search(A, EvidenceQuery(text="shared"))
    object.__setattr__(grants[0], "collection_ids", ("restricted",))
    object.__setattr__(corpora[0].documents[0], "content", "mutated original")
    assert service.search(A, EvidenceQuery(text="shared")) == expected
