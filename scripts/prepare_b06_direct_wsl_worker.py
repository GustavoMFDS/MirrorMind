"""Passive WSL list worker. Worker-side code uses only the standard library."""
from __future__ import annotations

import json
import re
import subprocess
import sys
import threading
import time
from pathlib import Path

WSL = Path(r"C:\Windows\System32\wsl.exe")
TOKEN = 1
MAX_LIST = 16384


def _listing():
    child = subprocess.Popen((str(WSL), "--list", "--running", "--quiet"),
                             stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                             stderr=subprocess.PIPE, shell=False, close_fds=True)
    assert child.stdout is not None and child.stderr is not None
    errors = []
    def drain_error():
        try:
            errors.append(child.stderr.read(1))
        except (OSError, ValueError):
            errors.append(b"error")
    reader = threading.Thread(target=drain_error, daemon=True)
    reader.start()
    # The parent owns the entire job and bounds these blocking operations.
    # On any failure it terminates the worker and descendants.
    data = child.stdout.read(MAX_LIST + 1)
    if len(data) > MAX_LIST:
        raise ValueError("WSL listing bound")
    code = child.wait()
    reader.join()
    child.stdout.close()
    child.stderr.close()
    if code != 0 or errors != [b""]:
        raise ValueError("WSL listing failed")
    return data


def serve():
    for seq in range(1, 601):
        line = sys.stdin.buffer.readline(65)
        if not line:
            return
        if not re.fullmatch(rb"[1-9][0-9]{0,2}:1\r?\n", line) or int(line.split(b":")[0]) != seq:
            raise ValueError("WSL worker request mismatch")
        data = _listing()
        if type(data) is not bytes or len(data) > MAX_LIST:
            raise ValueError("WSL listing bound")
        response = {"sequence": seq, "cursor": TOKEN, "window": {"listing": data.hex()}}
        sys.stdout.buffer.write(json.dumps(response, separators=(",", ":")).encode() + b"\n")
        sys.stdout.buffer.flush()


class WslWorker:
    """Windows-only contained passive list; caller owns context lifetime."""

    def __init__(self, wsl_sha256, pins, deadline):
        from scripts import prepare_b06_direct_guest as guest
        from scripts import prepare_b06_direct_hcs_worker as transport
        from scripts import prepare_b06_direct_image as direct
        from scripts import prepare_b06_direct_job as job
        direct._hex(wsl_sha256, 64)
        self.sources = tuple(Path(p).resolve() for p in (
            __file__, guest.__file__, transport.__file__, job.__file__))
        if type(pins) is not tuple or len(pins) != len(self.sources):
            raise ValueError("WSL worker source pins required")
        self.pins, self.wsl_sha256 = pins, wsl_sha256
        self._verify()
        if guest.WSL != WSL or guest._system_digest(WSL) != wsl_sha256:
            raise ValueError("WSL executable hash mismatch")
        self.transport = transport._Transport((sys._base_executable, "-I", "-S", "-B",
                                               str(self.sources[0])), deadline)
        if self.transport.job is None:
            self.transport.close()
            raise ValueError("Windows job required")

    def _verify(self):
        from scripts.prepare_b06_direct_client import _file_digest
        from scripts.prepare_b06_direct_image import _hex
        for path, pin in zip(self.sources, self.pins, strict=True):
            _hex(pin, 64)
            if _file_digest(path) != pin:
                raise ValueError("WSL worker source drift")

    def read(self, wsl_sha256, deadline):
        from scripts import prepare_b06_direct_guest as guest
        from scripts import prepare_b06_direct_supervisor as sup
        try:
            if wsl_sha256 != self.wsl_sha256 or guest.WSL != WSL:
                raise ValueError("WSL worker binding mismatch")
            sup._remaining(deadline, time.monotonic_ns)
            self._verify()
            if guest._system_digest(WSL) != wsl_sha256:
                raise ValueError("WSL executable hash mismatch")
            raw = self.transport.request(TOKEN, deadline)
            if self.transport.job.active() != 2:
                raise ValueError("unexpected WSL worker job membership")
            if set(raw) != {"listing"} or type(raw["listing"]) is not str:
                raise ValueError("WSL worker response schema")
            value = raw["listing"]
            if len(value) > 2 * MAX_LIST or not re.fullmatch(r"[0-9a-f]*", value) or len(value) % 2:
                raise ValueError("WSL worker response bound or encoding")
            self._verify()
            if guest._system_digest(WSL) != wsl_sha256:
                raise ValueError("WSL executable drift")
            state = guest.running(bytes.fromhex(value))
            sup._remaining(deadline, time.monotonic_ns)
            return state
        except BaseException:
            self.transport.close()
            raise

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.transport.close()


if __name__ == "__main__":
    serve()
