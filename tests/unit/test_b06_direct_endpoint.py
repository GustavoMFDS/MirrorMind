"""Endpoint binding fixtures; no actual pipe connection."""
from dataclasses import asdict, replace

import pytest

from scripts import prepare_b06_direct_endpoint as endpoint

BASE = endpoint.Endpoint(123, 456, str(endpoint.BACKEND), 1, 2, "a"*64)


def test_exact_epoch():
    endpoint.compare(BASE, BASE)
    assert len(BASE.digest) == 64


@pytest.mark.parametrize("change", [{"pid": 124}, {"creation_ticks": 457}, {"inode": 3},
                                   {"device": 3}, {"sha256": "b"*64}])
def test_epoch_drift(change):
    with pytest.raises(ValueError, match="epoch changed"):
        endpoint.compare(BASE, replace(BASE, **change))


@pytest.mark.parametrize("change", [{"pid": True}, {"creation_ticks": 0}, {"inode": 0},
                                   {"path": "other.exe"}, {"sha256": "x"}])
def test_bad_epoch(change):
    with pytest.raises(ValueError):
        replace(BASE, **change).validate()


def test_missing_endpoint():
    with pytest.raises(ValueError, match="missing"):
        endpoint.compare(BASE, None)


def test_bounded_child(monkeypatch):
    import json

    def run(argv, data, **kw):
        assert argv[1:4] == ("-I", "-B", "-c") and argv[-1] == BASE.sha256
        assert not data and kw["stdout_limit"] == 8192
        return endpoint.exe.ProcessResult(json.dumps(asdict(BASE)).encode(), b"", 0)

    monkeypatch.setattr(endpoint.exe, "_bounded_process", run)
    assert endpoint.read(BASE.sha256, 100, clock=lambda: 1) == BASE


def test_expired_deadline_no_child(monkeypatch):
    monkeypatch.setattr(endpoint.exe, "_bounded_process", lambda *a, **k: pytest.fail("late dispatch"))
    with pytest.raises(ValueError, match="deadline"):
        endpoint.read(BASE.sha256, 1, clock=lambda: 1)
