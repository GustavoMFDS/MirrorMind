"""Windows Job Object containment for fixed preparation worker processes.

The isolated bootstrap does not dispatch its target until job assignment.
This is not a security boundary against privileged actors or external services.
"""
from __future__ import annotations

import ctypes as c
import math
import os
import re
import subprocess
import sys
import time
from contextlib import ExitStack
from ctypes import wintypes as w

_BOOTSTRAP = (
    "import os,sys,subprocess,msvcrt; msvcrt.setmode(0,os.O_BINARY); "
    "sys.exit(subprocess.call(sys.argv[1:],shell=False,close_fds=True) "
    "if os.read(0,1)==b'G' else 125)"
)


class _BasicLimit(c.Structure):
    _fields_ = [("process_time", c.c_int64), ("job_time", c.c_int64),
                ("flags", w.DWORD), ("min_working", c.c_size_t),
                ("max_working", c.c_size_t), ("active_limit", w.DWORD),
                ("affinity", c.c_size_t), ("priority", w.DWORD), ("scheduling", w.DWORD)]


class _ExtendedLimit(c.Structure):
    _fields_ = [("basic", _BasicLimit), ("io", c.c_uint64 * 6),
                ("process_memory", c.c_size_t), ("job_memory", c.c_size_t),
                ("peak_process", c.c_size_t), ("peak_job", c.c_size_t)]


class _Accounting(c.Structure):
    _fields_ = [("times", c.c_int64 * 4), ("page_faults", w.DWORD),
                ("total", w.DWORD), ("active", w.DWORD), ("terminated", w.DWORD)]


class _ProcessIds(c.Structure):
    _fields_ = [("assigned", w.DWORD), ("count", w.DWORD),
                ("pids", c.c_size_t * 8)]


class Job:
    def __init__(self):
        if os.name != "nt":
            raise OSError("Windows Job Object only")
        self.k = k = c.WinDLL("kernel32", use_last_error=True)
        signatures = {
            "CreateJobObjectW": ([c.c_void_p, w.LPCWSTR], w.HANDLE),
            "SetInformationJobObject": ([w.HANDLE, c.c_int, c.c_void_p, w.DWORD], w.BOOL),
            "AssignProcessToJobObject": ([w.HANDLE, w.HANDLE], w.BOOL),
            "IsProcessInJob": ([w.HANDLE, w.HANDLE, c.POINTER(w.BOOL)], w.BOOL),
            "QueryInformationJobObject": ([w.HANDLE, c.c_int, c.c_void_p, w.DWORD,
                                            c.POINTER(w.DWORD)], w.BOOL),
            "TerminateJobObject": ([w.HANDLE, w.UINT], w.BOOL),
            "CloseHandle": ([w.HANDLE], w.BOOL),
            "OpenProcess": ([w.DWORD, w.BOOL, w.DWORD], w.HANDLE),
            "QueryFullProcessImageNameW": ([w.HANDLE, w.DWORD, w.LPWSTR,
                                            c.POINTER(w.DWORD)], w.BOOL),
            "K32GetProcessImageFileNameW": ([w.HANDLE, w.LPWSTR, w.DWORD], w.DWORD),
            "ResumeThread": ([w.HANDLE], w.DWORD),
            "WaitForSingleObject": ([w.HANDLE, w.DWORD], w.DWORD),
        }
        for name, (args, result) in signatures.items():
            fn = getattr(k, name)
            fn.argtypes, fn.restype = args, result
        self.handle = k.CreateJobObjectW(None, None)
        self._ok(self.handle)
        try:
            limits = _ExtendedLimit()
            limits.basic.flags = 0x2000  # KILL_ON_JOB_CLOSE; no breakaway
            self._ok(k.SetInformationJobObject(self.handle, 9, c.byref(limits), c.sizeof(limits)))
            observed = _ExtendedLimit()
            self._ok(k.QueryInformationJobObject(self.handle, 9, c.byref(observed), c.sizeof(observed), None))
            if observed.basic.flags != 0x2000:
                raise ValueError("job limit mismatch")
        except BaseException:
            self.close()
            raise

    @staticmethod
    def _ok(result):
        if not result:
            raise c.WinError(c.get_last_error())

    def assign(self, child):
        self._ok(self.k.AssignProcessToJobObject(self.handle, int(child._handle)))
        member = w.BOOL()
        self._ok(self.k.IsProcessInJob(int(child._handle), self.handle, c.byref(member)))
        if not member.value:
            raise ValueError("worker not in job")

    def active(self):
        info = _Accounting()
        self._ok(self.k.QueryInformationJobObject(self.handle, 1, c.byref(info), c.sizeof(info), None))
        return info.active

    def refusal_members(self, deadline_ns):
        """Diagnostic only: bounded current membership, no process control."""
        if time.monotonic_ns() >= deadline_ns:
            return "deadline"
        pids = _ProcessIds()
        self._ok(self.k.QueryInformationJobObject(self.handle, 3, c.byref(pids),
                                                  c.sizeof(pids), None))
        if pids.count > 8 or pids.assigned != pids.count:
            return "incomplete"
        rows = []
        for pid in pids.pids[:pids.count]:
            if time.monotonic_ns() >= deadline_ns:
                return "deadline"
            handle = self.k.OpenProcess(0x101000, False, pid)
            if not handle:
                rows.append(f"{pid}:unknown:openerr={c.get_last_error()}")
                continue
            try:
                member = w.BOOL()
                self._ok(self.k.IsProcessInJob(handle, self.handle, c.byref(member)))
                if not member.value:
                    rows.append(f"{pid}:unbound")
                    continue
                name = c.create_unicode_buffer(32768)
                size = w.DWORD(len(name))
                ok = self.k.QueryFullProcessImageNameW(handle, 0, name, c.byref(size))
                detail = ""
                if not ok:
                    detail = f":qerr={c.get_last_error()}"
                    if time.monotonic_ns() < deadline_ns:
                        name = c.create_unicode_buffer(32768)
                        n = self.k.K32GetProcessImageFileNameW(handle, name, len(name))
                        if n and n < len(name):
                            ok = True
                            detail += ":native=1"
                        else:
                            detail += f":nativeerr={c.get_last_error()}"
                    else:
                        detail += ":native=deadline"
                image = os.path.basename(name.value) if ok else "unknown"
                if not re.fullmatch(r"[A-Za-z0-9_.-]{1,48}", image):
                    image = "unknown"
                wait = self.k.WaitForSingleObject(handle, 0)
                state = {0: "signaled", 258: "running"}.get(wait, "unknown")
                if wait == 0xffffffff:
                    detail += f":waiterr={c.get_last_error()}"
                rows.append(f"{pid}:{image}:{state}{detail}")
            finally:
                self._ok(self.k.CloseHandle(handle))
        return ",".join(rows)[:160] or "empty"

    def terminate(self):
        self._ok(self.k.TerminateJobObject(self.handle, 1))
        deadline = time.monotonic() + 2
        while self.active():
            if time.monotonic() >= deadline:
                raise RuntimeError("job process cleanup uncertain")
            time.sleep(0.01)

    def close(self):
        if self.handle is not None:
            handle = self.handle
            self.handle = None
            self._ok(self.k.CloseHandle(handle))


def launch(argv, deadline, *, cwd=None, env=None):
    """Return gated bootstrap and owning job; no target on assignment failure."""
    if time.monotonic_ns() >= deadline:
        raise ValueError("acquisition deadline exceeded")
    job = Job()
    child = None
    try:
        child = subprocess.Popen((sys._base_executable, "-I", "-S", "-B", "-c", _BOOTSTRAP, *argv),
                                 stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                 stderr=subprocess.PIPE, shell=False, close_fds=True, cwd=cwd, env=env)
        job.assign(child)
        if job.active() != 1 or child.poll() is not None:
            raise ValueError("unexpected bootstrap job inventory")
        if time.monotonic_ns() >= deadline:
            raise ValueError("acquisition deadline exceeded")
        if child.stdin.write(b"G") != 1:
            raise OSError("short bootstrap release")
        child.stdin.flush()
        return child, job
    except BaseException:
        try:
            if child is not None:
                # Even if assignment failed, the unreleased bootstrap must die.
                if child.poll() is None:
                    child.kill()
                child.wait(timeout=2)
                for pipe in (child.stdin, child.stdout, child.stderr):
                    pipe.close()
        finally:
            job.close()
        raise


class _SuspendedChild:
    """Small owned process-handle interface for the bounded one-shot reader."""

    def __init__(self, api, handle, pid, stdin, stdout, stderr):
        self.api, self._handle, self.pid = api, handle, pid
        self.stdin, self.stdout, self.stderr = stdin, stdout, stderr
        self.returncode = None

    def poll(self):
        if self.returncode is None:
            status = self.api.WaitForSingleObject(self._handle, 0)
            if status == self.api.WAIT_OBJECT_0:
                self.returncode = self.api.GetExitCodeProcess(self._handle)
            elif status != self.api.WAIT_TIMEOUT:
                raise OSError("unexpected process wait result")
        return self.returncode

    def wait(self, timeout):
        if self.poll() is None:
            status = self.api.WaitForSingleObject(self._handle, math.ceil(timeout * 1000))
            if status == self.api.WAIT_TIMEOUT:
                raise subprocess.TimeoutExpired("contained process", timeout)
            if status != self.api.WAIT_OBJECT_0:
                raise OSError("unexpected process wait result")
            self.returncode = self.api.GetExitCodeProcess(self._handle)
        return self.returncode

    def kill(self):
        if self.poll() is None:
            try:
                self.api.TerminateProcess(self._handle, 1)
            except OSError:
                if self.poll() is None:
                    raise

    def close_handle(self):
        if self._handle is not None:
            handle, self._handle = self._handle, None
            self.api.CloseHandle(handle)


def launch_suspended(argv, deadline, *, cwd=None, env=None):
    """Direct Windows one-shot launch, explicit stdio and assignment before resume."""
    import _winapi
    import msvcrt

    if not argv or not os.path.isabs(argv[0]) or time.monotonic_ns() >= deadline:
        raise ValueError("absolute executable and unexpired deadline required")
    owned = Job()
    child = None
    with ExitStack() as pipes:
        def pair():
            r, wfd = os.pipe()
            try:
                reader = os.fdopen(r, "rb")
            except BaseException:
                os.close(r)
                os.close(wfd)
                raise
            pipes.enter_context(reader)
            try:
                writer = os.fdopen(wfd, "wb")
            except BaseException:
                os.close(wfd)
                raise
            pipes.enter_context(writer)
            return reader, writer

        try:
            incoming, stdin = pair()
            stdout, outgoing = pair()
            stderr, error = pair()
            ends = (incoming, outgoing, error)
            handles = [msvcrt.get_osfhandle(f.fileno()) for f in ends]
            si = subprocess.STARTUPINFO(dwFlags=subprocess.STARTF_USESTDHANDLES,
                                        hStdInput=handles[0], hStdOutput=handles[1],
                                        hStdError=handles[2],
                                        lpAttributeList={"handle_list": handles})
            with ExitStack() as startup:
                try:
                    for f in ends:
                        os.set_inheritable(f.fileno(), True)
                    if time.monotonic_ns() >= deadline:
                        raise ValueError("acquisition deadline exceeded")
                    # CPython supplies STARTUPINFOEX and Unicode environment handling.
                    hp, ht, pid, _ = _winapi.CreateProcess(
                        argv[0], subprocess.list2cmdline(argv), None, None, True,
                        0x00000004, env, os.fspath(cwd) if cwd is not None else None, si)
                    startup.callback(_winapi.CloseHandle, ht)
                    child = _SuspendedChild(_winapi, hp, pid, stdin, stdout, stderr)
                finally:
                    for f in ends:
                        f.close()
                owned.assign(child)
                if owned.active() != 1 or child.poll() is not None:
                    raise ValueError("unexpected suspended job inventory")
                if time.monotonic_ns() >= deadline:
                    raise ValueError("acquisition deadline exceeded")
                if owned.k.ResumeThread(ht) != 1:
                    raise RuntimeError("unexpected primary thread suspend count")
            pipes.pop_all()
            return child, owned
        except BaseException:
            try:
                try:
                    if child is not None:
                        child.kill()
                        child.wait(timeout=2)
                finally:
                    owned.terminate()
            finally:
                try:
                    if child is not None:
                        child.close_handle()
                finally:
                    owned.close()
            raise
