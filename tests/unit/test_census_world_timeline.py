"""Temporal issuance and retrospective scoring separation."""

from fractions import Fraction as F
from hashlib import sha256

from examples.m1_census_world_timeline import (
    ORIGINS,
    build_report,
    canonical,
    fixture,
    issue,
    render_html,
    score,
    timeline,
    verify_report,
)


def test_timeline_no_future_leakage():
    path = fixture("shift")
    sign = -1 if path[48][2] == path[49][2] == 1 else 1
    changed = path[:48] + ((sign,) * 6,) * 16
    original = timeline(path)[0]
    altered = timeline(changed)[0]
    assert original["issuance"] == altered["issuance"] == issue(path[:48])
    assert original["evaluation"]["target"] != altered["evaluation"]["target"]
    assert original["evaluation"] == score(original["issuance"], path[48:50])


def test_timeline_report_contract():
    report = build_report()
    assert report["synthetic_only"] and not report["forecast_eligible"]
    assert not report["action_authorized"] and not report["holdout_executed"]
    for world in report["worlds"]:
        assert tuple(r["origin"] for r in world["rows"]) == ORIGINS
        for r in world["rows"]:
            assert r["observed_end"] == r["origin"]
            assert r["observed_end"] - r["observed_start"] == 47
            assert r["target_start"] == r["origin"] + 1
            assert r["target_end"] == r["origin"] + 2
            i, e = r["issuance"], r["evaluation"]
            assert sum(F(p) for _, p in i["pmf"]) == 1
            assert F(e["event_brier"]) == (F(i["event_probability"]) - e["event"]) ** 2
            assert F(e["joint_brier"]) == sum(
                (F(p) - int(k == e["target"])) ** 2 for k, p in i["pmf"]
            )
            assert 0 <= F(e["adaptive_one_step_brier"]) <= 1
    digest = report.pop("report_sha256")
    assert digest == sha256(canonical(report)).hexdigest()


def test_timeline_replay_and_render():
    report = build_report()
    raw = canonical(report)
    assert verify_report(raw)
    html = render_html(report)
    assert html.count("<svg ") == 8 and html.count("<details>") == 14
    assert "evaluation annotation only" in html and "not a holdout" in html
    assert canonical(report) == raw
    assert not verify_report(raw + b" ")
