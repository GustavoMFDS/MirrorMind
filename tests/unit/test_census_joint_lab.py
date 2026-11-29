"""Offline opt-in joint laboratory report and unchanged generator prefix."""

from hashlib import sha256
from math import fsum

import pytest

from examples.m1_census_world_lab import (
    DEFAULTS,
    JointLabConfig,
    _synthetic_history,
    canonical,
    fixture,
    parse_config,
    parse_joint_config,
    run_joint_lab,
)
from mirrormind.domains.retail.census_joint_sequence import run_joint_sequence

RAW = b'{"scenario":"shift","dimension":"2","seed":"320101","updates":"2"}'


def test_joint_lab_report_matches_core_and_replays():
    config = parse_joint_config(RAW)
    report = run_joint_lab(config)
    assert report == run_joint_lab(config)
    history = _synthetic_history("shift", 2, 320101, 50)
    sequence = run_joint_sequence(history)
    assert report["history_sha256"] == sha256(canonical(history)).hexdigest()
    assert len(report["steps"]) == 3
    assert report["steps"][-1]["observed"] is None
    assert report["steps"][-1]["observed_joint_brier"] is None
    for row, step in zip(report["steps"][:-1], sequence.steps[:-1], strict=True):
        laws = step.pools[0].laws + tuple(pool.pmf for pool in step.pools)
        for name, law in zip((*report["expert_order"], "equal", "cumulative", "fixed_share"),
                             laws, strict=True):
            expected = fsum((p - (s == step.observed)) ** 2 for s, p in law)
            assert row["observed_joint_brier"][name] == expected
    assert report["final_pmfs"]["fixed_share"] == [
        [list(s), p] for s, p in sequence.steps[-1].pools[2].pmf
    ]
    assert report["synthetic_only"]
    assert not any(report[k] for k in ("forecast_eligible", "causal_identification",
                                      "action_authorized", "multistep"))
    digest = report.pop("report_sha256")
    assert digest == sha256(canonical(report)).hexdigest()


def test_joint_lab_preserves_existing_fixture_and_zero_update():
    c = parse_config(DEFAULTS)
    assert _synthetic_history(c.scenario, c.dimension, c.seed, 56)[:48] == fixture(c)
    report = run_joint_lab(JointLabConfig("stable", 2, 1, 0))
    assert len(report["steps"]) == 1
    assert report["steps"][0]["observed"] is None
    assert all(w == [0.25] * 4 for w in report["steps"][0]["weights"].values())


@pytest.mark.parametrize("raw", [
    b'[]', b'{}', b'{"scenario":"stable","scenario":"shift","dimension":"2","seed":"1","updates":"0"}',
    RAW.replace(b'"2","seed"', b'"7","seed"'),
    RAW.replace(b'"updates":"2"', b'"updates":"9"'),
    RAW.replace(b'"updates":"2"', b'"updates":2'),
    RAW.replace(b'"shift"', b'"external"'),
    RAW[:-1] + b',"extra":"x"}',
    b' ' * 4097,
])
def test_joint_lab_invalid_config(raw):
    with pytest.raises(ValueError):
        parse_joint_config(raw)


def test_joint_lab_direct_config_rejected_before_fitting(monkeypatch):
    def forbidden(_):
        pytest.fail("invalid config must not fit")
    monkeypatch.setattr("examples.m1_census_world_lab.run_joint_sequence", forbidden)
    for config in (JointLabConfig("stable", 2, 1, 9),
                   JointLabConfig("stable", True, 1, 0)):
        with pytest.raises(ValueError):
            run_joint_lab(config)
