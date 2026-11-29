"""Explicit offline trajectory mode; core parity and bounded config."""

from hashlib import sha256

import pytest

from examples.m1_census_world_lab import (
    _synthetic_history,
    canonical,
    parse_trajectory_config,
    run_trajectory_lab,
)
from mirrormind.domains.retail.census_joint_trajectory import predict_frozen_joint

RAW = (b'{"scenario":"shift","dimension":"2","seed":"320101","updates":"2",'
       b'"axes":"1,0","horizon":"3","strategy":"fixed_share","semantics":"full_persistent"}')


def test_trajectory_lab_matches_core_without_future():
    c = parse_trajectory_config(RAW)
    h = _synthetic_history(c["scenario"], c["dimension"], c["seed"], 50)
    r = predict_frozen_joint(h, (1, 0), 3, strategy="fixed_share", semantics="full_persistent")
    report = run_trajectory_lab(RAW)
    assert report == run_trajectory_lab(RAW)
    assert report["history_sha256"] == sha256(canonical(h)).hexdigest()
    assert report["first_target_index"] == 50
    assert report["path_count"] == 64
    assert report["observed_future"] is report["observed_score"] is None
    assert report["paths"] == [[list(map(list, path)), p] for path, p in r.paths]
    assert report["terminal"] == [[list(s), p] for s, p in r.terminal]
    assert report["cumulative"] == [[list(s), p] for s, p in r.cumulative]
    assert report["weights"] == list(r.weights)
    assert report["synthetic_only"] and report["multistep"]
    assert not any(report[k] for k in ("forecast_eligible", "causal_identification", "action_authorized"))
    digest = report.pop("report_sha256")
    assert digest == sha256(canonical(report)).hexdigest()


@pytest.mark.parametrize("raw", [
    b'[]', b'{}', b' ' * 4097,
    RAW.replace(b'"dimension":"2"', b'"dimension":"4"'),
    RAW.replace(b'"updates":"2"', b'"updates":"9"'),
    RAW.replace(b'"horizon":"3"', b'"horizon":"6"'),
    RAW.replace(b'"horizon":"3"', b'"horizon":3'),
    RAW.replace(b'"axes":"1,0"', b'"axes":"0,0"'),
    RAW.replace(b'"axes":"1,0"', b'"axes":"2"'),
    RAW.replace(b'"axes":"1,0"', b'"axes":"0,1,0"'),
    RAW.replace(b'"strategy":"fixed_share"', b'"strategy":"auto"'),
    RAW.replace(b'"semantics":"full_persistent"', b'"semantics":"auto"'),
    RAW[:-1] + b',"horizon":"1"}',
    RAW[:-1] + b',"external_history":"x"}',
])
def test_trajectory_lab_rejects_before_fit(raw, monkeypatch):
    def forbidden(*args, **kwargs):
        pytest.fail("invalid config must not fit")
    monkeypatch.setattr("examples.m1_census_world_lab.predict_frozen_joint", forbidden)
    with pytest.raises(ValueError):
        run_trajectory_lab(raw)
