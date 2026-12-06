"""Fixed passive host capacity worker; no daemon or guest commands."""
from __future__ import annotations

import json
import re
import sys
import time
from pathlib import Path

from scripts import prepare_b06_direct_host_storage as host
from scripts import prepare_b06_direct_image as direct
from scripts import prepare_b06_direct_supervisor as sup
from scripts.prepare_b06_direct_client import _file_digest
from scripts.prepare_b06_direct_hcs_worker import _Transport

SOURCES = (Path(__file__).resolve(), Path(host.__file__).resolve(),
           Path(sup.__file__).resolve())
_TOKEN = 1
_ENTRY = (
    "import sys;sys.path.insert(0,sys.argv[1]);"
    "from scripts.prepare_b06_direct_host_worker import serve;"
    "serve(*sys.argv[2:])"
)


def serve(head, session, backing, export):
    plan = direct.make_plan(head, session)
    paths = Path(backing), Path(export)
    for seq in range(1, 601):
        line = sys.stdin.buffer.readline(65)
        if not line:
            return
        if not re.fullmatch(rb"[1-9][0-9]{0,2}:1\r?\n", line) or int(line.split(b":")[0]) != seq:
            raise ValueError("host worker request mismatch")
        raw = host.observe(plan, *paths)
        data = json.dumps({"sequence": seq, "cursor": _TOKEN, "window": raw},
                          sort_keys=True, separators=(",", ":")).encode()
        if len(data) >= 65536:
            raise ValueError("host worker response bound")
        sys.stdout.buffer.write(data + b"\n")
        sys.stdout.buffer.flush()


class HostWorker:
    """Single-use context bound to exact plan and paths; no automatic restart."""

    def __init__(self, plan, backing, export, pins, deadline):
        direct.validate_plan(plan)
        sup._host_paths(backing, export)
        if type(pins) is not tuple or len(pins) != len(SOURCES):
            raise ValueError("host source pins required")
        self.plan, self.backing, self.export, self.pins = plan, backing, export, pins
        self._verify()
        self.transport = _Transport((sys.executable, "-I", "-B", "-c", _ENTRY,
                                     str(sup.ROOT), plan.head, plan.session,
                                     str(backing), str(export)), deadline)

    def _verify(self):
        for path, pin in zip(SOURCES, self.pins):
            direct._hex(pin, 64)
            if _file_digest(path) != pin:
                raise ValueError("host worker source drift")

    def read(self, plan, backing, export, deadline):
        try:
            if (plan, backing, export) != (self.plan, self.backing, self.export):
                raise ValueError("host worker binding mismatch")
            sup._host_paths(backing, export)
            self._verify()
            raw = self.transport.request(_TOKEN, deadline)
            if len(json.dumps(raw, sort_keys=True).encode()) > 65536:
                raise ValueError("host worker response bound")
            self._verify()
            result = sup._reconcile_host(plan, backing, export, raw)
            sup._remaining(deadline, time.monotonic_ns)
            return result
        except BaseException:
            self.transport.close()
            raise

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.transport.close()
