"""Matched synthetic hypotheses and independent score reference."""

from fractions import Fraction as F
from hashlib import sha256
from itertools import product
from math import prod

from examples.m1_census_world_hypotheses import (
    MODELS,
    PORTS,
    _scores,
    build_report,
    canonical,
    fixture,
    issue,
    render_html,
    score,
    truth,
    verify_report,
)


def test_hypothesis_joint_score_oracle():
    p = (F(1, 4), F(1, 3), F(1, 2), F(2, 3), F(3, 4), F(4, 5))
    target = (1, -1, 1, -1, 1, -1)
    expected = sum(
        (prod(v if x == 1 else 1 - v for x, v in zip(state, p, strict=True)) - int(state == target))
        ** 2
        for state in product((-1, 1), repeat=6)
    )
    assert _scores(p, target)[0] == expected


def test_hypothesis_matched_issuance_and_scope():
    h = fixture("switch", 340004, 0)[:48]
    issued = issue(h)
    assert tuple(issued) == MODELS[:-1]
    assert issued["local"]["ports"] == ()
    assert all(len(issued[m]["ports"]) == 24 for m in MODELS[1:-1])
    before = canonical(issued)
    a = score(issued, (1,) * 6, truth("switch", 47), (F(1, 2),) * 6)
    b = score(issued, (-1,) * 6, truth("switch", 47), (F(1, 2),) * 6)
    assert canonical(issued) == before
    assert a["local"]["port_brier"] == b["local"]["port_brier"] == 0
    assert a["oracle"]["port_brier"] is None
    assert len(PORTS) == 24


def test_hypothesis_report_replay():
    r = build_report()
    assert not r["model_promoted"] and not r["holdout_executed"]
    assert not r["forecast_eligible"] and not r["action_authorized"]
    assert sum(len(g["rows"]) for g in r["groups"]) == r["origin_count"] == 64
    assert sum(len(row["scores"]) for g in r["groups"] for row in g["rows"]) == 384
    for g in r["groups"]:
        for row in g["rows"]:
            assert set(row["scores"]) == set(MODELS)
            assert row["target"] == row["observed_end"] + 1
            assert row["observed_end"] - row["observed_start"] == 47
            for m in MODELS:
                assert 0 <= F(row["scores"][m]["joint_brier"]) <= 2
    raw = canonical(r)
    assert verify_report(raw) and not verify_report(raw + b" ")
    html = render_html(r)
    assert html.count("<table>") == 6 and "No model promoted" in html
    digest = r.pop("report_sha256")
    assert digest == sha256(canonical(r)).hexdigest()
