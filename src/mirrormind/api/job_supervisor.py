"""Bounded, local-only process supervision for fictional decision jobs."""
from __future__ import annotations

import ctypes
import errno
import logging
import os
import signal
import subprocess
import sys
import threading
import time
from collections.abc import Callable, Iterator
from contextlib import contextmanager, suppress
from importlib import import_module
from pathlib import Path
from queue import Empty, Queue
from typing import IO, Any, Literal, Protocol, cast

from mirrormind.api import durable_jobs
from mirrormind.api.durable_jobs import DispatchSnapshot, JobStore, _Claim, _digest
from mirrormind.api.job_worker_protocol import (
    MAX_WORKER_RESPONSE_BYTES,
    MAX_WORKER_STDERR_BYTES,
    SyntheticWorkerRequest,
    decode_worker_response,
    encode_worker_request,
)

_SOURCE_ROOT = Path(__file__).resolve().parents[2]
_LOGGER = logging.getLogger(__name__)
_POLL_SECONDS = 0.25
_AUTHORITY_CALLBACK_SECONDS = 2.0
_TERMINATE_GRACE_SECONDS = 0.15
_READER_CHUNK_BYTES = 8192
_LOCAL_LOCKS_GUARD = threading.Lock()
_LOCAL_LOCKS: dict[str, threading.Lock] = {}


def _worker_argv() -> list[str]:
    """Launch the fixed module in the current runtime without a Windows venv shim."""
    if os.name == "nt":
        base_executable = getattr(sys, "_base_executable", None)
        site_packages = Path(sys.prefix) / "Lib" / "site-packages"
        if (not isinstance(base_executable, str) or not Path(base_executable).is_file()
                or not site_packages.is_dir()):
            raise RuntimeError("fixed worker interpreter unavailable")
        bootstrap = (
            "import runpy, site; "
            f"site.addsitedir({str(site_packages)!r}); "
            "runpy.run_module('mirrormind.api.synthetic_job_worker', run_name='__main__')"
        )
        return [str(Path(base_executable).resolve()), "-c", bootstrap]
    return [sys.executable, "-m", "mirrormind.api.synthetic_job_worker"]


def _worker_environment() -> dict[str, str]:
    """Construct a minimal environment with no inherited credentials or overrides."""
    allowed = ("SYSTEMROOT", "WINDIR", "TEMP", "TMP") if os.name == "nt" else ()
    environment = {
        key: value for key in allowed
        if isinstance((value := os.environ.get(key)), str) and value
    }
    environment.update({
        "PYTHONPATH": str(_SOURCE_ROOT),
        "PYTHONNOUSERSITE": "1",
        "PYTHONDONTWRITEBYTECODE": "1",
        "PYTHONUNBUFFERED": "1",
        "PYTHONUTF8": "1",
        "MIRRORMIND_JOB_PARENT_PID": str(os.getpid()),
    })
    return environment


class _BoundedDispatchSource:
    """Bound a trusted local authority callback and poison it after a timeout."""

    def __init__(self, source: Callable[[], DispatchSnapshot | None]) -> None:
        self._source = source
        self._lock = threading.Lock()
        self._active = False
        self._poisoned = False

    def __call__(self) -> DispatchSnapshot | None:
        with self._lock:
            if self._poisoned or self._active:
                return None
            self._active = True
        result: Queue[DispatchSnapshot | None] = Queue(maxsize=1)

        def invoke() -> None:
            value = None
            try:
                value = self._source()
            except BaseException:  # noqa: BLE001 - authority failure is closed
                value = None
            finally:
                with self._lock:
                    self._active = False
            result.put(value)

        try:
            threading.Thread(target=invoke, name="job-authority-check", daemon=True).start()
        except RuntimeError:
            with self._lock:
                self._active = False
            return None
        try:
            return result.get(timeout=_AUTHORITY_CALLBACK_SECONDS)
        except Empty:
            with self._lock:
                self._poisoned = True
            return None


class _BoundedReader:
    """Drain a child pipe while retaining at most its declared byte budget."""

    def __init__(self, pipe: IO[bytes], limit: int) -> None:
        self._pipe = pipe
        self._limit = limit
        self._data = bytearray()
        self.done = threading.Event()
        self.overflow = threading.Event()
        self._thread = threading.Thread(target=self._drain, daemon=True)

    def start(self) -> None:
        self._thread.start()

    def _drain(self) -> None:
        try:
            while True:
                chunk = self._pipe.read(_READER_CHUNK_BYTES)
                if not chunk:
                    break
                room = max(0, self._limit - len(self._data))
                if room:
                    self._data.extend(chunk[:room])
                if len(chunk) > room:
                    self.overflow.set()
        except (OSError, ValueError):
            self.overflow.set()
        finally:
            self.done.set()

    def join(self, timeout: float) -> bool:
        self._thread.join(timeout)
        return not self._thread.is_alive()

    @property
    def data(self) -> bytes:
        return bytes(self._data)


class _WindowsCtypesApi(Protocol):
    """Narrow typed view of Windows-only ctypes exports used by supervision."""

    WinDLL: Callable[..., Any]
    get_last_error: Callable[[], int]


class _WindowsMsvcrtApi(Protocol):
    """Narrow typed view of the CRT byte-range lock used on Windows."""

    LK_NBLCK: int
    LK_UNLCK: int
    locking: Callable[[int, int, int], None]


def _windows_ctypes_api() -> _WindowsCtypesApi:
    if os.name != "nt":
        raise RuntimeError("Windows-only ctypes API requested on a non-Windows host")
    return cast(_WindowsCtypesApi, ctypes)


def _windows_msvcrt_api() -> _WindowsMsvcrtApi:
    if os.name != "nt":
        raise RuntimeError("Windows-only msvcrt API requested on a non-Windows host")
    return cast(_WindowsMsvcrtApi, import_module("msvcrt"))


def _windows_kernel32():
    from ctypes import wintypes

    win_dll = _windows_ctypes_api().WinDLL
    kernel32 = win_dll("kernel32", use_last_error=True)
    kernel32.CreateJobObjectW.argtypes = [ctypes.c_void_p, wintypes.LPCWSTR]
    kernel32.CreateJobObjectW.restype = wintypes.HANDLE
    kernel32.SetInformationJobObject.argtypes = [
        wintypes.HANDLE, ctypes.c_int, ctypes.c_void_p, wintypes.DWORD
    ]
    kernel32.SetInformationJobObject.restype = wintypes.BOOL
    kernel32.AssignProcessToJobObject.argtypes = [wintypes.HANDLE, wintypes.HANDLE]
    kernel32.AssignProcessToJobObject.restype = wintypes.BOOL
    kernel32.TerminateJobObject.argtypes = [wintypes.HANDLE, wintypes.UINT]
    kernel32.TerminateJobObject.restype = wintypes.BOOL
    kernel32.CloseHandle.argtypes = [wintypes.HANDLE]
    kernel32.CloseHandle.restype = wintypes.BOOL
    return kernel32


def _create_windows_job(process: subprocess.Popen[bytes]) -> int | None:
    if os.name != "nt":
        return None
    from ctypes import wintypes

    class IoCounters(ctypes.Structure):
        _fields_ = [(name, ctypes.c_ulonglong) for name in (
            "ReadOperationCount", "WriteOperationCount", "OtherOperationCount",
            "ReadTransferCount", "WriteTransferCount", "OtherTransferCount",
        )]

    class BasicLimitInformation(ctypes.Structure):
        _fields_ = [
            ("PerProcessUserTimeLimit", ctypes.c_longlong),
            ("PerJobUserTimeLimit", ctypes.c_longlong),
            ("LimitFlags", wintypes.DWORD),
            ("MinimumWorkingSetSize", ctypes.c_size_t),
            ("MaximumWorkingSetSize", ctypes.c_size_t),
            ("ActiveProcessLimit", wintypes.DWORD),
            ("Affinity", ctypes.c_size_t),
            ("PriorityClass", wintypes.DWORD),
            ("SchedulingClass", wintypes.DWORD),
        ]

    class ExtendedLimitInformation(ctypes.Structure):
        _fields_ = [
            ("BasicLimitInformation", BasicLimitInformation),
            ("IoInfo", IoCounters),
            ("ProcessMemoryLimit", ctypes.c_size_t),
            ("JobMemoryLimit", ctypes.c_size_t),
            ("PeakProcessMemoryUsed", ctypes.c_size_t),
            ("PeakJobMemoryUsed", ctypes.c_size_t),
        ]

    kernel32 = _windows_kernel32()
    raw_job = kernel32.CreateJobObjectW(None, None)
    job = raw_job if isinstance(raw_job, int) else getattr(raw_job, "value", None)
    if not job:
        raise OSError(_windows_ctypes_api().get_last_error(), "could not create worker job object")
    limits = ExtendedLimitInformation()
    limits.BasicLimitInformation.LimitFlags = 0x2000  # JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE
    if not kernel32.SetInformationJobObject(
        wintypes.HANDLE(job), 9, ctypes.byref(limits), ctypes.sizeof(limits)
    ):
        error = _windows_ctypes_api().get_last_error()
        kernel32.CloseHandle(wintypes.HANDLE(job))
        raise OSError(error, "could not configure worker job object")
    handle = getattr(process, "_handle", None)
    if handle is None or not kernel32.AssignProcessToJobObject(
        wintypes.HANDLE(job), wintypes.HANDLE(int(handle))
    ):
        error = _windows_ctypes_api().get_last_error()
        kernel32.CloseHandle(wintypes.HANDLE(job))
        process.kill()
        process.wait()
        raise OSError(error, "could not assign worker process to job object")
    return int(job)


def _signal_process_group(pid: int, signal_name: str) -> None:
    killpg_name = "killpg"
    killpg = getattr(os, killpg_name)
    signal_number = getattr(signal, signal_name)
    killpg(pid, signal_number)


def _child_resource_baseline() -> tuple[float, float] | None:
    if os.name == "nt":
        return None
    try:
        resource_api = cast(Any, import_module("resource"))
        usage = resource_api.getrusage(resource_api.RUSAGE_CHILDREN)
        return usage.ru_utime, usage.ru_stime
    except (ImportError, OSError, AttributeError):
        return None


def _child_resource_usage(
    process: subprocess.Popen[bytes], baseline: tuple[float, float] | None,
) -> dict[str, int | None] | None:
    """Collect process CPU and peak working set where the host exposes them."""
    if os.name == "nt":
        try:
            from ctypes import wintypes

            class FileTime(ctypes.Structure):
                _fields_ = [("low", wintypes.DWORD), ("high", wintypes.DWORD)]

            class ProcessMemoryCounters(ctypes.Structure):
                _fields_ = [
                    ("cb", wintypes.DWORD), ("PageFaultCount", wintypes.DWORD),
                    ("PeakWorkingSetSize", ctypes.c_size_t),
                    ("WorkingSetSize", ctypes.c_size_t),
                    ("QuotaPeakPagedPoolUsage", ctypes.c_size_t),
                    ("QuotaPagedPoolUsage", ctypes.c_size_t),
                    ("QuotaPeakNonPagedPoolUsage", ctypes.c_size_t),
                    ("QuotaNonPagedPoolUsage", ctypes.c_size_t),
                    ("PagefileUsage", ctypes.c_size_t),
                    ("PeakPagefileUsage", ctypes.c_size_t),
                ]

            handle_value = getattr(process, "_handle", None)
            if handle_value is None:
                return None
            handle = wintypes.HANDLE(int(handle_value))
            win_dll = _windows_ctypes_api().WinDLL
            kernel32 = win_dll("kernel32", use_last_error=True)
            kernel32.GetProcessTimes.argtypes = [
                wintypes.HANDLE, ctypes.POINTER(FileTime), ctypes.POINTER(FileTime),
                ctypes.POINTER(FileTime), ctypes.POINTER(FileTime),
            ]
            kernel32.GetProcessTimes.restype = wintypes.BOOL
            creation, exited, kernel, user = FileTime(), FileTime(), FileTime(), FileTime()
            cpu_ms: int | None = None
            if kernel32.GetProcessTimes(
                handle, ctypes.byref(creation), ctypes.byref(exited),
                ctypes.byref(kernel), ctypes.byref(user),
            ):
                kernel_ticks = (kernel.high << 32) | kernel.low
                user_ticks = (user.high << 32) | user.low
                cpu_ms = (kernel_ticks + user_ticks) // 10_000

            memory = ProcessMemoryCounters()
            memory.cb = ctypes.sizeof(memory)
            psapi = win_dll("psapi", use_last_error=True)
            psapi.GetProcessMemoryInfo.argtypes = [
                wintypes.HANDLE, ctypes.POINTER(ProcessMemoryCounters), wintypes.DWORD,
            ]
            psapi.GetProcessMemoryInfo.restype = wintypes.BOOL
            peak_memory = None
            if psapi.GetProcessMemoryInfo(
                handle, ctypes.byref(memory), memory.cb,
            ):
                peak_memory = int(memory.PeakWorkingSetSize)
            if cpu_ms is None and peak_memory is None:
                return None
            return {
                "worker_cpu_ms": cpu_ms,
                "worker_peak_memory_bytes": peak_memory,
            }
        except (AttributeError, OSError, TypeError, ValueError):
            return None

    if baseline is None:
        return None
    try:
        resource_api = cast(Any, import_module("resource"))
        usage = resource_api.getrusage(resource_api.RUSAGE_CHILDREN)
        return {
            "worker_cpu_ms": max(0, int((usage.ru_utime + usage.ru_stime
                                          - baseline[0] - baseline[1]) * 1000)),
            "worker_peak_memory_bytes": None,
        }
    except (ImportError, OSError, AttributeError, ValueError):
        return None


class _ProcessTree:
    """Own a new process group and, on Windows, a kill-on-close job object."""

    def __init__(self, process: subprocess.Popen[bytes]) -> None:
        self.process = process
        self.job_handle = _create_windows_job(process)
        self._lock = threading.Lock()
        self._closed = False

    def terminate(self) -> None:
        with self._lock:
            if self._closed:
                return
            if os.name == "nt":
                if self.job_handle is not None:
                    from ctypes import wintypes
                    _windows_kernel32().TerminateJobObject(
                        wintypes.HANDLE(self.job_handle), 1
                    )
                elif self.process.poll() is None:
                    self.process.kill()
            else:
                try:
                    _signal_process_group(self.process.pid, "SIGTERM")
                except ProcessLookupError:
                    pass
                except OSError:
                    if self.process.poll() is None:
                        self.process.kill()
                try:
                    self.process.wait(timeout=_TERMINATE_GRACE_SECONDS)
                except subprocess.TimeoutExpired:
                    pass
                try:
                    _signal_process_group(self.process.pid, "SIGKILL")
                except ProcessLookupError:
                    pass
                except OSError:
                    if self.process.poll() is None:
                        self.process.kill()
            try:
                self.process.wait(timeout=2.0)
            except subprocess.TimeoutExpired:
                self.process.kill()
                self.process.wait()

    def close(self) -> None:
        with self._lock:
            if self._closed:
                return
            self._closed = True
            if self.job_handle is not None:
                from ctypes import wintypes
                _windows_kernel32().CloseHandle(wintypes.HANDLE(self.job_handle))


class _WorkerLock:
    """Nonblocking per-store process and OS lock, retained through child reaping."""

    def __init__(self, store_path: Path) -> None:
        self.path = store_path.with_name(store_path.name + ".worker.lock")
        self._local: threading.Lock | None = None
        self._fd: int | None = None
        self._windows = os.name == "nt"

    def acquire(self) -> bool:
        if self.path.is_symlink():
            raise ValueError("worker lock unavailable")
        key = os.path.normcase(str(self.path.resolve()))
        with _LOCAL_LOCKS_GUARD:
            self._local = _LOCAL_LOCKS.setdefault(key, threading.Lock())
        if not self._local.acquire(blocking=False):
            return False
        try:
            flags = os.O_CREAT | os.O_RDWR
            if hasattr(os, "O_NOFOLLOW"):
                flags |= os.O_NOFOLLOW
            if self._windows:
                flags |= getattr(os, "O_BINARY", 0)
            self._fd = os.open(self.path, flags, 0o600)
            if self._windows:
                msvcrt = _windows_msvcrt_api()

                if os.fstat(self._fd).st_size == 0:
                    os.write(self._fd, b"\0")
                os.lseek(self._fd, 0, os.SEEK_SET)
                msvcrt.locking(self._fd, msvcrt.LK_NBLCK, 1)
            else:
                import importlib

                fcntl = importlib.import_module("fcntl")
                flock_name = "flock"
                lock_ex_name = "LOCK_EX"
                lock_nb_name = "LOCK_NB"
                getattr(fcntl, flock_name)(
                    self._fd, getattr(fcntl, lock_ex_name) | getattr(fcntl, lock_nb_name)
                )
            return True
        except OSError as error:
            if self._fd is not None:
                os.close(self._fd)
                self._fd = None
            self._local.release()
            self._local = None
            if isinstance(error, BlockingIOError) or (
                self._windows and error.errno in (errno.EACCES, errno.EDEADLK)
            ):
                return False
            raise

    def release(self) -> None:
        if self._fd is not None:
            if self._windows:
                msvcrt = _windows_msvcrt_api()

                os.lseek(self._fd, 0, os.SEEK_SET)
                msvcrt.locking(self._fd, msvcrt.LK_UNLCK, 1)
            else:
                import importlib

                fcntl = importlib.import_module("fcntl")
                flock_name = "flock"
                lock_un_name = "LOCK_UN"
                getattr(fcntl, flock_name)(self._fd, getattr(fcntl, lock_un_name))
            os.close(self._fd)
            self._fd = None
        if self._local is not None:
            self._local.release()
            self._local = None


@contextmanager
def _exclusive_worker_lock(store_path: Path) -> Iterator[bool]:
    lock = _WorkerLock(store_path)
    acquired = lock.acquire()
    try:
        yield acquired
    finally:
        if acquired:
            lock.release()


class _Termination:
    def __init__(self) -> None:
        self._reason: str | None = None
        self._lock = threading.Lock()

    @property
    def reason(self) -> str | None:
        with self._lock:
            return self._reason

    def set_once(self, reason: str) -> None:
        with self._lock:
            if self._reason is None:
                self._reason = reason


class LocalJobSupervisor:
    """Run one owner-authorized synthetic job; no API route or configurable command."""

    def __init__(self, store: JobStore,
                 dispatch_source: Callable[[], DispatchSnapshot | None]) -> None:
        if not callable(dispatch_source):
            raise TypeError("dispatch source must be callable")
        self._store = store
        self._source = _BoundedDispatchSource(dispatch_source)
        self._last_worker_metrics: dict[str, int | None] | None = None

    @property
    def last_worker_metrics(self) -> dict[str, int | None] | None:
        """Return CPU/peak-memory observations for the most recent child, if available."""
        return None if self._last_worker_metrics is None else dict(self._last_worker_metrics)

    def run_once(self) -> bool:
        """Claim and handle at most one job; False means busy or no executable claim."""
        self._last_worker_metrics = None
        with _exclusive_worker_lock(self._store.path) as acquired:
            if not acquired:
                return False
            claim = self._store._claim(self._source)
            if claim is None:
                return False
            if not self._store._check_claim(claim, self._source):
                return True
            return self._execute(claim)

    def _execute(self, claim: _Claim) -> bool:
        process: subprocess.Popen[bytes] | None = None
        tree: _ProcessTree | None = None
        stdout: _BoundedReader | None = None
        stderr: _BoundedReader | None = None
        timer: threading.Timer | None = None
        termination = _Termination()
        child_usage_baseline = _child_resource_baseline()
        outcome: Literal["succeeded", "completion_rejected", "worker_failed",
                         "invalid_output", "timed_out", "fenced"] = "worker_failed"

        def terminate(reason: str) -> None:
            termination.set_once(reason)
            try:
                if tree is not None:
                    tree.terminate()
                elif process is not None and process.poll() is None:
                    process.kill()
                    process.wait()
            except Exception:  # noqa: BLE001 - cleanup must not expose payloads
                if process is not None and process.poll() is None:
                    process.kill()
                    process.wait()

        started = time.monotonic()
        try:
            request = SyntheticWorkerRequest(
                job_id=claim.job_id,
                generation=claim.generation,
                input_sha256=claim.input_sha256,
                job_input=claim.request,
            )
            payload = encode_worker_request(request)
            if not self._store._check_claim(claim, self._source):
                outcome = "fenced"
                return True
            flags = 0
            if os.name == "nt":
                flags = (getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0x200)
                         | getattr(subprocess, "CREATE_NO_WINDOW", 0x08000000))
            process = subprocess.Popen(
                _worker_argv(),
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                cwd=_SOURCE_ROOT,
                env=_worker_environment(),
                shell=False,
                close_fds=True,
                start_new_session=os.name != "nt",
                creationflags=flags,
                bufsize=0,
            )
            tree = _ProcessTree(process)
            assert process.stdin is not None and process.stdout is not None and process.stderr is not None
            stdout = _BoundedReader(process.stdout, MAX_WORKER_RESPONSE_BYTES)
            stderr = _BoundedReader(process.stderr, MAX_WORKER_STDERR_BYTES)
            stdout.start()
            stderr.start()

            timeout = max(
                0.0, durable_jobs.EXECUTION_MS / 1000 - (time.monotonic() - started)
            )

            def expire() -> None:
                if process is not None and process.poll() is None:
                    terminate("timeout")

            timer = threading.Timer(timeout, expire)
            timer.daemon = True
            timer.start()
            try:
                process.stdin.write(payload)
                process.stdin.flush()
            except (BrokenPipeError, OSError):
                terminate("worker_failed")
            finally:
                process.stdin.close()

            while process.poll() is None and termination.reason is None:
                if stdout.overflow.is_set():
                    terminate("invalid_output")
                    break
                if stderr.overflow.is_set():
                    terminate("worker_failed")
                    break
                if not self._store._check_claim(claim, self._source):
                    terminate("fenced")
                    break
                remaining = (durable_jobs.EXECUTION_MS / 1000
                             - (time.monotonic() - started))
                if remaining <= 0:
                    terminate("timeout")
                    break
                try:
                    process.wait(timeout=min(_POLL_SECONDS, remaining))
                except subprocess.TimeoutExpired:
                    pass
            if timer is not None:
                timer.cancel()
            process.wait()
            if not stdout.join(0.5) or not stderr.join(0.5):
                terminate("worker_failed")
                process.wait()
            if tree is not None:
                tree.close()
            readers_done = stdout.join(1.0) and stderr.join(1.0)

            reason = termination.reason
            if reason == "timeout":
                outcome = "timed_out"
                self._store._timeout_claim(claim)
                return True
            if reason == "fenced":
                outcome = "fenced"
                return True
            if reason == "worker_failed":
                outcome = "worker_failed"
                self._store._fail_claim(claim, "worker_failed")
                return True
            if reason == "invalid_output" or stdout.overflow.is_set():
                outcome = "invalid_output"
                self._store._fail_claim(claim, "invalid_output")
                return True
            if not readers_done or process.returncode != 0 or stderr.data:
                outcome = "worker_failed"
                self._store._fail_claim(claim, "worker_failed")
                return True
            try:
                response = decode_worker_response(stdout.data)
            except (ValueError, TypeError, RecursionError, OverflowError):
                outcome = "invalid_output"
                self._store._fail_claim(claim, "invalid_output")
                return True
            if (response.job_id != claim.job_id or response.generation != claim.generation
                    or response.input_sha256 != claim.input_sha256
                    or _digest(durable_jobs._canonical(claim.request)) != claim.input_sha256):
                outcome = "invalid_output"
                self._store._fail_claim(claim, "invalid_output")
                return True
            completed = self._store._complete_claim(
                claim, response.workflow, self._source, monotonic_started=started
            )
            outcome = "succeeded" if completed else "completion_rejected"
            return True
        except Exception:  # noqa: BLE001 - failures are sanitized into the job receipt
            outcome = "worker_failed"
            if timer is not None:
                timer.cancel()
            if process is not None and process.poll() is None:
                terminate("worker_failed")
                try:
                    process.wait()
                except OSError:
                    pass
            if tree is not None:
                tree.close()
            if stdout is not None:
                stdout.join(1.0)
            if stderr is not None:
                stderr.join(1.0)
            self._store._fail_claim(claim, "worker_failed")
            return True
        finally:
            if timer is not None:
                timer.cancel()
            if process is not None and process.poll() is None:
                terminate("worker_failed")
                try:
                    process.wait()
                except OSError:
                    pass
            if tree is not None:
                tree.close()
            if process is not None:
                for stream in (process.stdin, process.stdout, process.stderr):
                    if stream is not None and not stream.closed:
                        stream.close()
                # Metrics are observational: failure to collect them must never
                # change the already-decided job outcome.
                with suppress(Exception):
                    self._last_worker_metrics = _child_resource_usage(
                        process, child_usage_baseline
                    )
            with suppress(Exception):
                elapsed_ms = max(0, min(
                    durable_jobs.EXECUTION_MS,
                    int((time.monotonic() - started) * 1000),
                ))
                _LOGGER.info(
                    "synthetic job execution",
                    extra={
                        "mirrormind_event_code": "job.execution",
                        "mirrormind_outcome": outcome,
                        "mirrormind_attempt": claim.attempt,
                        "mirrormind_duration_ms": elapsed_ms,
                    },
                )
