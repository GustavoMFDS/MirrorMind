"""Offline integrated research report contract."""

import json
from fractions import Fraction as F
from hashlib import sha256

from examples.m1_census_world_observatory import (
    MAX_REPORT_BYTES,
    build_report,
    canonical,
    render_html,
    verify_report,
)


def test_world_observatory_integrated_report():
    report = build_report()
    assert report["synthetic_only"] and not report["forecast_eligible"]
    assert not report["action_authorized"] and not report["causal_identification"]
    assert [w["id"] for w in report["worlds"]] == ["stable", "shift"]
    for w in report["worlds"]:
        assert len(w["observed_history"]) == 48
        assert w["history_sha256"] == sha256(canonical(w["observed_history"])).hexdigest()
        for panel in ("exact", "sample"):
            assert sum(F(p) for _, p in w[panel]["pmf"]) == 1
        assert w["exact"]["horizon"] == 2 and w["sample"]["horizon"] == 6
        assert not w["precision"]["action_authorized"]
        assert w["precision"]["status"] == "precision_met"
        assert w["precision"]["attempts"][-1]["samples"] == 2048
        assert F(w["precision"]["attempts"][-1]["estimates"][0]) == sum(
            F(p) for k, p in w["sample"]["pmf"] if min(k) >= 0
        )
        assert not w["paired_intervention"]["action_authorized"]
        assert len(w["fixed_structure"]["port_mass"]) == 6
        assert len(w["adaptive_structure"]["reset_posteriors"]) == 6
        assert all(sum(F(v) for v in r) == 1 for r in w["adaptive_structure"]["reset_posteriors"])
    cf = report["retrospective"]
    assert cf["bounds"]["lower"] == "2/3" and cf["bounds"]["upper"] == "1"
    assert (
        cf["alternatives"][0]["a"]["factual_likelihood"]
        == cf["alternatives"][1]["a"]["factual_likelihood"]
    )
    digest = report.pop("report_sha256")
    assert digest == sha256(canonical(report)).hexdigest()


def test_world_observatory_exact_replay_and_tampering():
    report = build_report()
    raw = canonical(report)
    assert len(raw) <= MAX_REPORT_BYTES and verify_report(raw)
    tampered = json.loads(raw)
    tampered["action_authorized"] = True
    tampered.pop("report_sha256")
    tampered["report_sha256"] = sha256(canonical(tampered)).hexdigest()
    assert not verify_report(canonical(tampered))
    assert not verify_report(b"x" * (MAX_REPORT_BYTES + 1))


def test_world_observatory_html_scope_and_escape():
    report = build_report()
    report["limitations"].append("<script>alert(1)</script>")
    html = render_html(report)
    assert "&lt;script&gt;" in html and "<script>" not in html
    for section in ("stable", "shift", "counterfactual", "limitations"):
        assert f"id='{section}'" in html and f'href="#{section}"' in html
    assert "Exact JSON" in html and "conditional sampling error only" in html
    assert "not a real-world" in html.lower() and "<caption>" in html
    assert "https://" not in html and "http://" not in html


def test_world_observatory_visuals_preserve_report():
    report = build_report()
    before = canonical(report)
    html = render_html(report)
    assert canonical(report) == before
    assert html.count("class='heat-grid'") == 4
    assert html.count("class='history-cell ") == 576
    assert html.count("class='port-row'") == 12
    assert html.count("class='interval-track'") == 3
    assert "Shared absolute intensity scale 0 to 1" in html
    assert "no observed draw, not impossibility" in html
    assert "conditional sampling interval only" in html
    assert "supplied response-type class only" in html
