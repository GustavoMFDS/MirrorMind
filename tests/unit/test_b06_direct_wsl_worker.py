"""Fixed passive list protocol fixtures, no WSL dispatch in tests."""
import hashlib
import io
import json
import sys
import time
from pathlib import Path

import pytest

from scripts import prepare_b06_direct_guest as guest
from scripts import prepare_b06_direct_hcs_worker as transport
from scripts import prepare_b06_direct_job as job
from scripts import prepare_b06_direct_wsl_worker as w


def deadline():
    return time.monotonic_ns() + 3_000_000_000


class Stream:
    def __init__(self, data=b""):
        self.buffer = io.BytesIO(data)


def test_fresh_listing_each_request(monkeypatch):
    values = iter([b"", "docker-desktop\r\n".encode("utf-16-le")])
    output = Stream()
    monkeypatch.setattr(sys, "stdin", Stream(b"1:1\n2:1\n"))
    monkeypatch.setattr(sys, "stdout", output)
    monkeypatch.setattr(w, "_listing", lambda: next(values))
    w.serve()
    rows = [json.loads(line) for line in output.buffer.getvalue().splitlines()]
    assert rows[0]["window"]["listing"] == ""
    assert guest.running(bytes.fromhex(rows[1]["window"]["listing"]))
    assert [row["sequence"] for row in rows] == [1, 2]


@pytest.mark.parametrize("frame", [b"2:1\n", b"1:2\n", b"x"*66, b"1:1"])
def test_invalid_frame_no_listing(monkeypatch, frame):
    monkeypatch.setattr(sys, "stdin", Stream(frame))
    monkeypatch.setattr(w, "_listing", lambda: pytest.fail("unexpected list"))
    with pytest.raises(ValueError, match="request mismatch"):
        w.serve()


@pytest.mark.parametrize("failure", ["binding", "hash", "members", "schema", "expiry", "none"])
def test_parent_refusal(monkeypatch, failure):
    class Fake:
        closed = False
        calls = 0
        def __init__(self, *_):
            self.job = self
        def active(self):
            return 3 if failure == "members" else 2
        def request(self, *_):
            self.calls += 1
            if failure == "expiry":
                raise ValueError("deadline")
            return {"listing": "zz" if failure == "schema" else ""}
        def close(self):
            self.closed = True
    pins = tuple(hashlib.sha256(Path(p).read_bytes()).hexdigest()
                 for p in (w.__file__, guest.__file__, transport.__file__, job.__file__))
    monkeypatch.setattr(transport, "_Transport", Fake)
    monkeypatch.setattr(guest, "_system_digest", lambda *_: "a"*64)
    worker = w.WslWorker("a"*64, pins, deadline())
    assert worker.transport.calls == 0
    if failure == "hash":
        monkeypatch.setattr(guest, "_system_digest", lambda *_: "b"*64)
    expected = "b"*64 if failure == "binding" else "a"*64
    if failure == "none":
        assert worker.read(expected, deadline()) is False
        assert worker.transport.calls == 1
    else:
        with pytest.raises(ValueError):
            worker.read(expected, deadline())
        assert worker.transport.closed
        assert worker.transport.calls == (0 if failure in ("binding", "hash") else 1)
