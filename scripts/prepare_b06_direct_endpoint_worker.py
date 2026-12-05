"""Persistent endpoint observation; no native query before a bound request."""
from __future__ import annotations

import json
import re
import sys
import time
from dataclasses import asdict
from pathlib import Path

from scripts import prepare_b06_direct_client as client
from scripts import prepare_b06_direct_endpoint as endpoint
from scripts import prepare_b06_direct_hcs_worker as transport
from scripts import prepare_b06_direct_image as direct
from scripts import prepare_b06_direct_job as job
from scripts import prepare_b06_direct_supervisor as sup

SOURCES = tuple(Path(p).resolve() for p in (
    __file__, endpoint.__file__, client.__file__, transport.__file__,
    job.__file__, sup.__file__))
_TOKEN = 1
_ENTRY = (
    "import sys;sys.path.insert(0,sys.argv[1]);"
    "from scripts.prepare_b06_direct_endpoint_worker import serve;"
    "serve(sys.argv[2])"
)


def serve(expected_sha256):
    direct._hex(expected_sha256, 64)
    for seq in range(1, 601):
        line = sys.stdin.buffer.readline(65)
        if not line:
            return
        if not re.fullmatch(rb"[1-9][0-9]{0,2}:1\r?\n", line) or int(line.split(b":")[0]) != seq:
            raise ValueError("endpoint worker request mismatch")
        # Native observation includes a fresh full backend digest and closes
        # both pipe and process handles on every request.
        raw = asdict(endpoint._native(expected_sha256))
        data = json.dumps({"sequence": seq, "cursor": _TOKEN, "window": raw},
                          sort_keys=True, separators=(",", ":")).encode()
        if len(data) >= 8192:
            raise ValueError("endpoint worker response bound")
        sys.stdout.buffer.write(data + b"\n")
        sys.stdout.buffer.flush()


class EndpointWorker:
    """Single expected process epoch, fixed requests, no fallback or restart."""

    def __init__(self, expected, pins, deadline):
        if type(expected) is not endpoint.Endpoint:
            raise ValueError("expected endpoint required")
        expected.validate()
        if type(pins) is not tuple or len(pins) != len(SOURCES):
            raise ValueError("endpoint source pins required")
        self.expected, self.pins = expected, pins
        self._verify()
        self.transport = transport._Transport((sys.executable, "-I", "-B", "-c",
                                               _ENTRY, str(sup.ROOT), expected.sha256), deadline)

    def _verify(self):
        for path, pin in zip(SOURCES, self.pins):
            direct._hex(pin, 64)
            if client._file_digest(path) != pin:
                raise ValueError("endpoint worker source drift")

    def read(self, expected, deadline, *, wake_race_accepted=False):
        """Caller must also check WSL state; approval is not an atomic guard."""
        try:
            if wake_race_accepted is not True:
                raise ValueError("separate wake-race approval required")
            endpoint.compare(self.expected, expected)
            self._verify()
            raw = self.transport.request(_TOKEN, deadline)
            if len(json.dumps(raw, sort_keys=True).encode()) > 8192:
                raise ValueError("endpoint worker response bound")
            self._verify()
            actual = endpoint._reconcile_endpoint(raw, expected.sha256)
            endpoint.compare(expected, actual)
            sup._remaining(deadline, time.monotonic_ns)
            return actual
        except BaseException:
            self.transport.close()
            raise

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.transport.close()
