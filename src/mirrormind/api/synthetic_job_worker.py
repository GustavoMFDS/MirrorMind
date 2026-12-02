"""Fixed local entrypoint for the versioned synthetic job worker."""
from __future__ import annotations

import ctypes
import os
import signal
import sys
import threading
from typing import Any

from mirrormind.domains.retail.synthetic_decision_workflow import run_synthetic_decision_workflow

from .durable_jobs import _json_bytes
from .job_worker_protocol import (
    MAX_WORKER_REQUEST_BYTES,
    MAX_WORKER_RESPONSE_BYTES,
    SyntheticWorkerRequest,
    SyntheticWorkerResponse,
)


def _install_parent_guard() -> threading.Event | None:
    """Fail closed unless the code-owned supervisor process remains alive."""
    expected = os.environ.get("MIRRORMIND_JOB_PARENT_PID")
    if expected is None or not expected.isascii() or not expected.isdecimal():
        return None
    parent_pid = int(expected)
    if parent_pid <= 0:
        return None
    parent_handle = None
    kernel32: Any = None
    wintypes: Any = None
    if os.name == "nt":
        from ctypes import wintypes as windows_types

        win_dll_name = "WinDLL"
        kernel32 = getattr(ctypes, win_dll_name)("kernel32", use_last_error=True)
        kernel32.OpenProcess.argtypes = [
            windows_types.DWORD, windows_types.BOOL, windows_types.DWORD
        ]
        kernel32.OpenProcess.restype = windows_types.HANDLE
        kernel32.WaitForSingleObject.argtypes = [
            windows_types.HANDLE, windows_types.DWORD
        ]
        kernel32.WaitForSingleObject.restype = windows_types.DWORD
        kernel32.CloseHandle.argtypes = [windows_types.HANDLE]
        kernel32.CloseHandle.restype = windows_types.BOOL
        raw_handle = kernel32.OpenProcess(0x00100000, False, parent_pid)  # SYNCHRONIZE
        parent_handle = (
            raw_handle if isinstance(raw_handle, int) else getattr(raw_handle, "value", None)
        )
        if not parent_handle:
            return None
        wintypes = windows_types
    elif os.getppid() != parent_pid:
        return None
    if sys.platform.startswith("linux"):
        try:
            libc = ctypes.CDLL(None, use_errno=True)
            prctl = libc.prctl
            prctl.argtypes = [
                ctypes.c_int, ctypes.c_ulong, ctypes.c_ulong, ctypes.c_ulong, ctypes.c_ulong
            ]
            prctl.restype = ctypes.c_int
            if prctl(1, signal.SIGKILL, 0, 0, 0) != 0:
                return None
        except (AttributeError, OSError):
            return None
        if os.getppid() != parent_pid:
            return None
    stopped = threading.Event()

    def watch_parent() -> None:
        try:
            if os.name == "nt":
                while not stopped.wait(0.05):
                    status = kernel32.WaitForSingleObject(
                        wintypes.HANDLE(parent_handle), 0
                    )
                    if status != 0x00000102:  # WAIT_TIMEOUT means the supervisor is alive
                        os._exit(70)
            else:
                while not stopped.wait(0.05):
                    if os.getppid() != parent_pid:
                        os._exit(70)
        finally:
            if os.name == "nt":
                kernel32.CloseHandle(wintypes.HANDLE(parent_handle))

    try:
        threading.Thread(target=watch_parent, name="job-parent-watch", daemon=True).start()
    except RuntimeError:
        if os.name == "nt":
            kernel32.CloseHandle(wintypes.HANDLE(parent_handle))
        return None
    return stopped


def _run() -> int:
    stopped = _install_parent_guard()
    if stopped is None:
        return 70
    try:
        payload = sys.stdin.buffer.read(MAX_WORKER_REQUEST_BYTES + 1)
        if (len(payload) > MAX_WORKER_REQUEST_BYTES or not payload.endswith(b"\n")
                or payload.count(b"\n") != 1):
            return 2
        body = payload[:-1]
        request = SyntheticWorkerRequest.model_validate_json(body)
        if _json_bytes(request.model_dump(mode="json")) != body:
            return 2
        workflow = run_synthetic_decision_workflow(request.job_input.workflow_request())
        response = SyntheticWorkerResponse(
            job_id=request.job_id,
            generation=request.generation,
            input_sha256=request.input_sha256,
            workflow=workflow,
        )
        result = _json_bytes(response.model_dump(mode="json")) + b"\n"
        if len(result) > MAX_WORKER_RESPONSE_BYTES:
            return 2
        sys.stdout.buffer.write(result)
        sys.stdout.buffer.flush()
        return 0
    except BaseException:  # noqa: BLE001 - never emit request, result or traceback to stderr
        return 2
    finally:
        stopped.set()


if __name__ == "__main__":
    raise SystemExit(_run())