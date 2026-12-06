"""Fixed passive HCS worker transport; no Docker or WSL dispatch."""
from __future__ import annotations

import os
import queue
import stat
import subprocess
import threading
import time
from pathlib import Path

from scripts import prepare_b06_direct_hcs as hcs
from scripts import prepare_b06_direct_image as direct
from scripts import prepare_b06_direct_job as job
from scripts import prepare_b06_direct_supervisor as sup
from scripts.prepare_b06_direct_client import _file_digest
from scripts.validate_b06_build_context import _checked_stat

WORKER = sup.ROOT / "scripts" / "observe_b06_hcs_worker.ps1"
MAX_REQUESTS = 600


class _Transport:
    """Single outstanding request; bounded framing and terminal failure.

    Windows uses a gated Job Object; other platforms reap the immediate child only.
    """

    def __init__(self, argv, deadline):
        sup._remaining(deadline, time.monotonic_ns)
        self.job = None
        self.job_empty_verified = False
        if os.name == "nt":
            self.child, self.job = job.launch(argv, deadline)
        else:
            self.child = subprocess.Popen(argv, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                          stderr=subprocess.PIPE, shell=False, close_fds=True)
        self.responses = queue.Queue(maxsize=1)
        self.failure = threading.Event()
        self.closed = False
        self.sequence = 0
        self.lock = threading.Lock()
        self.writer = None
        self.readers = [threading.Thread(target=self._stdout, daemon=True),
                        threading.Thread(target=self._stderr, daemon=True)]
        try:
            for reader in self.readers:
                reader.start()
            sup._remaining(deadline, time.monotonic_ns)
        except BaseException:
            self.close()
            raise

    def _stdout(self):
        try:
            while True:
                line = self.child.stdout.readline(sup.MAX_LOG_OUTPUT + 1)
                if not line:
                    self.failure.set()
                    return
                if len(line) > sup.MAX_LOG_OUTPUT or not line.endswith(b"\n"):
                    self.failure.set()
                    return
                self.responses.put_nowait(line)
        except (OSError, ValueError, queue.Full):
            self.failure.set()

    def _stderr(self):
        try:
            if self.child.stderr.read(1):
                self.failure.set()
        except (OSError, ValueError):
            self.failure.set()

    def request(self, cursor, deadline):
        if not self.lock.acquire(blocking=False):
            raise ValueError("worker request already outstanding")
        try:
            if (self.closed or self.failure.is_set() or self.child.poll() is not None
                    or self.sequence >= MAX_REQUESTS or not self.responses.empty()):
                raise ValueError("worker unavailable or unsolicited response")
            if type(cursor) is not int or not 0 < cursor < 2**63:
                raise ValueError("invalid worker cursor")
            sup._remaining(deadline, time.monotonic_ns)
            self.sequence += 1
            frame = f"{self.sequence}:{cursor}\n".encode()

            def write():
                try:
                    self.child.stdin.write(frame)
                    self.child.stdin.flush()
                except (OSError, ValueError):
                    self.failure.set()

            self.writer = threading.Thread(target=write, daemon=True)
            self.writer.start()
            while True:
                if self.failure.is_set():
                    raise ValueError("worker transport refused")
                remaining = sup._remaining(deadline, time.monotonic_ns)
                try:
                    line = self.responses.get(timeout=min(remaining, 0.01))
                    break
                except queue.Empty:
                    continue
            self.writer.join(timeout=sup._remaining(deadline, time.monotonic_ns))
            if self.writer.is_alive() or self.failure.is_set():
                raise ValueError("worker transfer incomplete")
            raw = sup._decode(line)
            if (set(raw) != {"sequence", "cursor", "window"}
                    or type(raw["sequence"]) is not int or raw["sequence"] != self.sequence
                    or type(raw["cursor"]) is not int or raw["cursor"] != cursor
                    or type(raw["window"]) is not dict):
                raise ValueError("worker response binding mismatch")
            sup._remaining(deadline, time.monotonic_ns)
            return raw["window"]
        except BaseException:
            self.close()
            raise
        finally:
            self.lock.release()

    def close(self):
        if self.closed:
            return
        self.closed = True
        try:
            if self.job is not None:
                try:
                    self.job.terminate()
                finally:
                    self.job.close()
                self.job_empty_verified = True
            elif self.child.poll() is None:
                self.child.kill()
        finally:
            # Even if termination/accounting failed, closing the owning job
            # can release the child. Attempt bounded reaping; never claim
            # success or close pipes still owned by a running thread.
            self.child.wait(timeout=2)
            threads = self.readers + ([self.writer] if self.writer is not None else [])
            for thread in threads:
                if thread.ident is not None:
                    thread.join(timeout=0.5)
            if any(thread.is_alive() for thread in threads):
                raise RuntimeError("worker pipe cleanup uncertain; no retry")
            for pipe in (self.child.stdin, self.child.stdout, self.child.stderr):
                pipe.close()


class HcsWorker:
    """Context-managed passive collector usable as supervisor.collect callback."""

    def __init__(self, vm, worker_sha256, collector_sha256, deadline):
        if type(vm) is not str or not hcs.UUID.fullmatch(vm):
            raise ValueError("invalid worker VM")
        self.vm = vm
        self.pins = ((WORKER, worker_sha256), (sup.HCS_SCRIPT, collector_sha256))
        self._verify()
        powershell = Path(r"C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe")
        for parent in powershell.parents:
            _checked_stat(parent, directory=True)
        st = powershell.lstat()
        if not stat.S_ISREG(st.st_mode) or getattr(st, "st_file_attributes", 0) & 1024:
            raise ValueError("invalid system PowerShell executable")
        self.transport = _Transport((str(powershell), "-NoProfile", "-NonInteractive",
                                     "-File", str(WORKER), "-VmId", vm), deadline)

    def _verify(self):
        for path, pin in self.pins:
            direct._hex(pin, 64)
            if _file_digest(path) != pin:
                raise ValueError("worker source drift")

    def collect(self, cursor, vm, deadline):
        try:
            if type(cursor) is not hcs.Cursor or vm != self.vm:
                raise ValueError("worker request identity mismatch")
            cursor.validate()
            self._verify()
            raw = self.transport.request(cursor.record, deadline)
            self._verify()
            hcs.normalize(raw, cursor, vm)
            sup._remaining(deadline, time.monotonic_ns)
            return raw
        except BaseException:
            self.transport.close()
            raise

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.transport.close()
