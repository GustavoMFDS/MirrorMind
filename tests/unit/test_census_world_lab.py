"""Bounded interactive laboratory configuration and report checks."""

from fractions import Fraction as F
from hashlib import sha256
from urllib.parse import urlencode

import pytest

from examples.m1_census_world_lab import DEFAULTS, canonical, page, parse_config, parse_form, run


def test_world_lab_exact_replay():
    c = parse_config(DEFAULTS)
    r = run(c)
    assert r == run(c)
    assert r["synthetic_only"] and not r["forecast_eligible"] and not r["action_authorized"]
    assert sum(F(v) for _, v in r["pmf"]) == 1
    assert F(r["comparison"]["contrast"]) == F(r["comparison"]["p_b"]) - F(r["comparison"]["p_a"])
    digest = r.pop("report_sha256")
    assert digest == sha256(canonical(r)).hexdigest()


def test_world_lab_sampled_scope():
    fields = {
        **DEFAULTS,
        "dimension": "12",
        "module_size": "3",
        "ports": "0:10,3:10,6:10",
        "axes": "10",
        "event": "0",
        "horizon": "12",
        "method": "sampled",
        "samples": "512",
    }
    r = run(parse_config(fields))
    assert r["config"]["horizon"] == 12 and r["closure"] == []
    assert sum(F(v) for _, v in r["pmf"]) == 1
    assert r["comparison"]["samples"] == 512
    assert r["comparison"]["interval"] is not None


@pytest.mark.parametrize(
    "patch",
    [
        {"horizon": "3"},
        {"dimension": "13"},
        {"method": "auto"},
        {"axes": "2,2"},
        {"event": "0"},
        {"schedule_a": "1:0:0"},
        {"schedule_a": "1:0:1,1:0:-1"},
        {"ports": "0:1"},
        {"ports": "0:2,0:2"},
        {"seed": "-1"},
        {"samples": "8192"},
        {"extra": "x"},
    ],
)
def test_world_lab_reject_invalid(patch):
    with pytest.raises(ValueError):
        run(parse_config({**DEFAULTS, **patch}))


def test_world_lab_form_and_escape():
    raw = urlencode({**DEFAULTS, "token": "example"}).encode()
    data = parse_form(raw)
    assert data.pop("token") == "example" and data == DEFAULTS
    with pytest.raises(ValueError):
        parse_form(b"scenario=stable&scenario=shift")
    with pytest.raises(ValueError):
        parse_form(b"x=" + b"a" * 4096)
    html = page({**DEFAULTS, "ports": "<script>"}, "safe", error="<script>").decode()
    assert "<script>" not in html and "&lt;script&gt;" in html
    assert 'method="post"' in html and "Synthetic research only" in html
