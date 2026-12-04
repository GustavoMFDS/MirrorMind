"""Endpoint worker protocol fixtures: never connect to the real Docker pipe."""
import hashlib
import io
import json
import sys
import time
from dataclasses import asdict, replace

import pytest
from test_b06_direct_endpoint import BASE

from scripts import prepare_b06_direct_endpoint_worker as w


def deadline():
    return time.monotonic_ns() + 3_000_000_000


def pins():
    return tuple(hashlib.sha256(p.read_bytes()).hexdigest() for p in w.SOURCES)


class Stream:
    def __init__(self, data=b""):
        self.buffer = io.BytesIO(data)


def test_each_request_reobserves(monkeypatch):
    calls = []
    output = Stream()
    monkeypatch.setattr(sys, "stdin", Stream(b"1:1\n2:1\n"))
    monkeypatch.setattr(sys, "stdout", output)
    def native(sha):
        calls.append(sha)
        return BASE
    monkeypatch.setattr(w.endpoint, "_native", native)
    w.serve(BASE.sha256)
    rows = [json.loads(line) for line in output.buffer.getvalue().splitlines()]
    assert calls == [BASE.sha256, BASE.sha256]
    assert rows == [{"sequence": n, "cursor": 1, "window": asdict(BASE)} for n in (1, 2)]


@pytest.mark.parametrize("frame", [b"2:1\n", b"1:2\n", b"x"*66, b"1:1"])
def test_bad_frame_no_native_dispatch(monkeypatch, frame):
    monkeypatch.setattr(sys, "stdin", Stream(frame))
    monkeypatch.setattr(w.endpoint, "_native", lambda *a: pytest.fail("native dispatch"))
    with pytest.raises(ValueError, match="request mismatch"):
        w.serve(BASE.sha256)


def test_no_request_no_native_dispatch(monkeypatch):
    monkeypatch.setattr(sys, "stdin", Stream())
    monkeypatch.setattr(w.endpoint, "_native", lambda *a: pytest.fail("native dispatch"))
    w.serve(BASE.sha256)


def test_bad_pin_no_launch(monkeypatch):
    monkeypatch.setattr(w.transport, "_Transport", lambda *a: pytest.fail("launch"))
    with pytest.raises(ValueError, match="source drift"):
        w.EndpointWorker(BASE, ("0"*64,)*len(w.SOURCES), deadline())


@pytest.mark.parametrize("failure", ["approval", "binding", "pin", "drift", "schema", "expiry", "none"])
def test_parent_validation(monkeypatch, failure):
    class Fake:
        closed = False
        calls = 0
        def __init__(self, *_):
            pass
        def request(self, token, limit):
            assert token == 1 and limit > time.monotonic_ns()
            self.calls += 1
            if failure == "expiry":
                raise ValueError("deadline")
            if failure == "schema":
                return {}
            return asdict(replace(BASE, pid=999) if failure == "drift" else BASE)
        def close(self):
            self.closed = True
    monkeypatch.setattr(w.transport, "_Transport", Fake)
    worker = w.EndpointWorker(BASE, pins(), deadline())
    assert worker.transport.calls == 0
    if failure == "pin":
        worker.pins = ("0"*64,)*len(w.SOURCES)
    expected = replace(BASE, pid=999) if failure == "binding" else BASE
    if failure == "none":
        assert worker.read(expected, deadline(), wake_race_accepted=True) == BASE
        assert worker.read(expected, deadline(), wake_race_accepted=True) == BASE
        assert worker.transport.calls == 2
        worker.transport.close()
    else:
        with pytest.raises(ValueError):
            worker.read(expected, deadline(), wake_race_accepted=failure != "approval")
        assert worker.transport.calls == (0 if failure in ("approval", "binding", "pin") else 1)
        assert worker.transport.closed
