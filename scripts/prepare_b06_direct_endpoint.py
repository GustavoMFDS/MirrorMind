"""Preparation-only binding of the fixed Windows Docker endpoint process."""
from __future__ import annotations

import ctypes as c
import os
import sys
import time
from ctypes import wintypes as w
from dataclasses import asdict, dataclass
from pathlib import Path

from scripts import prepare_b06_direct_client as client
from scripts import prepare_b06_direct_executor as exe
from scripts import prepare_b06_direct_image as direct
from scripts import prepare_b06_direct_monitor as monitor
from scripts import prepare_b06_direct_supervisor as sup

BACKEND = Path(r"C:\Program Files\Docker\Docker\resources\com.docker.backend.exe")
PIPE = r"\\.\pipe\dockerDesktopLinuxEngine"
MAX_BACKEND = 192 * 1024 * 1024


@dataclass(frozen=True)
class Endpoint:
    pid: int
    creation_ticks: int
    path: str
    device: int
    inode: int
    sha256: str

    def validate(self):
        for n in (self.pid, self.creation_ticks, self.device, self.inode):
            monitor._uint(n)
        if not 0 < self.pid <= 0xffffffff or not self.creation_ticks or not self.inode:
            raise ValueError("invalid endpoint epoch")
        if type(self.path) is not str or self.path.casefold() != str(BACKEND).casefold():
            raise ValueError("unexpected backend executable")
        direct._hex(self.sha256, 64)

    @property
    def digest(self):
        self.validate()
        return direct._hash(asdict(self))


def compare(expected, actual):
    if type(expected) is not Endpoint or type(actual) is not Endpoint:
        raise ValueError("endpoint observation missing")
    expected.validate()
    actual.validate()
    if expected != actual:
        raise ValueError("endpoint process epoch changed")


def _backend_digest():
    return client._bounded_file_digest(BACKEND, MAX_BACKEND)


def _native(expected_sha256):
    """Retain the observed pipe/process handles only during this query."""
    if os.name != "nt":
        raise OSError("Windows endpoint query only")
    direct._hex(expected_sha256, 64)
    k = c.WinDLL("kernel32", use_last_error=True)
    signatures = {
        "CreateFileW": ([w.LPCWSTR, w.DWORD, w.DWORD, c.c_void_p, w.DWORD, w.DWORD, w.HANDLE], w.HANDLE),
        "GetNamedPipeServerProcessId": ([w.HANDLE, c.POINTER(w.ULONG)], w.BOOL),
        "OpenProcess": ([w.DWORD, w.BOOL, w.DWORD], w.HANDLE),
        "QueryFullProcessImageNameW": ([w.HANDLE, w.DWORD, w.LPWSTR, c.POINTER(w.DWORD)], w.BOOL),
        "GetProcessTimes": ([w.HANDLE, *([c.POINTER(w.FILETIME)] * 4)], w.BOOL),
        "WaitForSingleObject": ([w.HANDLE, w.DWORD], w.DWORD),
        "CloseHandle": ([w.HANDLE], w.BOOL),
    }
    for name, (args, result) in signatures.items():
        fn = getattr(k, name)
        fn.argtypes, fn.restype = args, result

    def ok(result):
        if not result:
            raise c.WinError(c.get_last_error())

    def server(handle):
        pid = w.ULONG()
        ok(k.GetNamedPipeServerProcessId(handle, c.byref(pid)))
        return pid.value

    handle = k.CreateFileW(PIPE, 0, 0, None, 3, 0, None)
    if handle == c.c_void_p(-1).value:
        raise c.WinError(c.get_last_error())
    try:
        pid = server(handle)
        process = k.OpenProcess(0x101000, False, pid)  # SYNCHRONIZE | QUERY_LIMITED_INFORMATION
        ok(process)
        try:
            def epoch():
                if k.WaitForSingleObject(process, 0) != 258:
                    raise ValueError("endpoint process not running")
                times = [w.FILETIME() for _ in range(4)]
                ok(k.GetProcessTimes(process, *(c.byref(t) for t in times)))
                buf = c.create_unicode_buffer(32768)
                n = w.DWORD(len(buf))
                ok(k.QueryFullProcessImageNameW(process, 0, buf, c.byref(n)))
                return buf.value, (times[0].dwHighDateTime << 32) | times[0].dwLowDateTime

            path, creation = epoch()
            if path.casefold() != str(BACKEND).casefold():
                raise ValueError("unexpected backend executable")
            before = BACKEND.lstat()
            digest = _backend_digest()
            after = BACKEND.lstat()
            if ((before.st_dev, before.st_ino, before.st_size, before.st_mtime_ns) !=
                    (after.st_dev, after.st_ino, after.st_size, after.st_mtime_ns)):
                raise ValueError("backend file changed")
            if digest != expected_sha256 or server(handle) != pid or epoch() != (path, creation):
                raise ValueError("endpoint identity drift")
            result = Endpoint(pid, creation, str(BACKEND), after.st_dev, after.st_ino, digest)
            result.validate()
            return result
        finally:
            k.CloseHandle(process)
    finally:
        k.CloseHandle(handle)


_WORKER = (
    "import json,sys; sys.path.insert(0,sys.argv[1]); "
    "from dataclasses import asdict; "
    "from scripts.prepare_b06_direct_endpoint import _native; "
    "print(json.dumps(asdict(_native(sys.argv[2])),sort_keys=True))"
)


def read(expected_sha256, deadline, *, clock=time.monotonic_ns):
    """Bounded observation only; caller must handle WSL state and authorization."""
    direct._hex(expected_sha256, 64)
    argv = (sys.executable, "-I", "-B", "-c", _WORKER, str(sup.ROOT), expected_sha256)
    result = exe._bounded_process(argv, b"", seconds=sup._remaining(deadline, clock), stdout_limit=8192)
    sup._remaining(deadline, clock)
    if result.stderr:
        raise ValueError("endpoint query error output")
    observation = _reconcile_endpoint(sup._decode(result.stdout), expected_sha256)
    sup._remaining(deadline, clock)
    return observation


def _reconcile_endpoint(raw, expected_sha256):
    if set(raw) != {"pid", "creation_ticks", "path", "device", "inode", "sha256"}:
        raise ValueError("invalid endpoint schema")
    observation = Endpoint(**raw)
    observation.validate()
    if observation.sha256 != expected_sha256:
        raise ValueError("backend hash mismatch")
    return observation
