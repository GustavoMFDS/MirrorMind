"""Passive host worker fixtures; native cases use temporary ordinary files."""
import hashlib
import os
import time
from dataclasses import replace

import pytest
from test_b06_direct_image import plan

from scripts import prepare_b06_direct_host_worker as w


def deadline():
    return time.monotonic_ns() + 3_000_000_000


def pins():
    return tuple(hashlib.sha256(p.read_bytes()).hexdigest() for p in w.SOURCES)


@pytest.fixture
def paths(tmp_path):
    backing = tmp_path / "backing.bin"
    backing.write_bytes(b"x")
    export = tmp_path / "export"
    export.mkdir()
    return backing, export


@pytest.mark.skipif(os.name != "nt", reason="native Windows storage")
def test_real_host_worker_reuse(paths):
    p = plan()
    with w.HostWorker(p, *paths, pins(), deadline()) as worker:
        child = worker.transport.child.pid
        first = worker.read(p, *paths, deadline())
        second = worker.read(p, *paths, deadline())
        assert worker.transport.child.pid == child
        assert worker.transport.sequence == 2
        assert first["plan"] == second["plan"] == p.digest
        assert [r["inode"] for r in first["observations"]] == [r["inode"] for r in second["observations"]]
        assert not second["execution_authorized"]
    assert worker.transport.job_empty_verified


def test_wrong_pin_no_launch(paths, monkeypatch):
    monkeypatch.setattr(w, "_Transport", lambda *a: pytest.fail("launch on wrong pin"))
    with pytest.raises(ValueError, match="source drift"):
        w.HostWorker(plan(), *paths, ("0"*64,)*3, deadline())


@pytest.mark.parametrize("failure", ["binding", "expiry", "changed_source", "tampered"])
def test_worker_refusal_terminal(paths, monkeypatch, failure):
    class Fake:
        closed = False
        def __init__(self, *_):
            pass
        def request(self, *_):
            if failure == "expiry":
                raise ValueError("deadline")
            if failure != "tampered":
                pytest.fail("unexpected request")
            return {"observations": []}
        def close(self):
            self.closed = True
    monkeypatch.setattr(w, "_Transport", Fake)
    p = plan()
    worker = w.HostWorker(p, *paths, pins(), deadline())
    if failure == "changed_source":
        worker.pins = ("0"*64,)*3
    wrong = replace(p, session=("c" if p.session[0] != "c" else "d")*32) if failure == "binding" else p
    with pytest.raises(ValueError):
        worker.read(wrong, *paths, deadline())
    assert worker.transport.closed
