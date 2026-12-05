"""Real Windows job containment; disposable Python processes only."""
import ctypes
import io
import os
import sys
import time
from types import SimpleNamespace

import pytest

from scripts import prepare_b06_direct_executor as exe
from scripts import prepare_b06_direct_hcs_worker as worker
from scripts import prepare_b06_direct_job as job

pytestmark = pytest.mark.skipif(os.name != "nt", reason="Windows Job Objects")


def deadline():
    return time.monotonic_ns() + 3_000_000_000


def test_assignment_failure_never_dispatches(tmp_path, monkeypatch):
    target = tmp_path / "unexpected"
    def fail(*_):
        raise ValueError("fixture assignment refusal")
    monkeypatch.setattr(job.Job, "assign", fail)
    with pytest.raises(ValueError, match="assignment refusal"):
        job.launch((sys._base_executable, "-I", "-c",
                    "import pathlib,sys;pathlib.Path(sys.argv[1]).touch()", str(target)), deadline())
    assert not target.exists()


def test_timeout_terminates_descendants():
    code = (
        "import sys,subprocess,json,time; "
        "sys.stdin.readline(); "
        "p=subprocess.Popen([sys.executable,'-I','-c','import time;time.sleep(60)']); "
        "print(json.dumps(dict(sequence=1,cursor=12,window=dict(pid=p.pid))),flush=True); "
        "sys.stdin.readline(); time.sleep(60)"
    )
    t = worker._Transport((sys._base_executable, "-I", "-u", "-c", code), deadline())
    try:
        result = t.request(12, deadline())
        assert result["pid"] > 0
        assert t.job.active() == 3
        with pytest.raises(ValueError, match="deadline"):
            t.request(13, time.monotonic_ns()+200_000_000)
        assert t.closed and t.child.poll() is not None
        assert t.job_empty_verified
    finally:
        t.close()


def test_normal_close_terminates_descendants():
    code = (
        "import sys,subprocess,json,time;sys.stdin.readline(); "
        "p=subprocess.Popen([sys.executable,'-I','-c','import time;time.sleep(60)']); "
        "print(json.dumps(dict(sequence=1,cursor=12,window=dict(pid=p.pid))),flush=True);time.sleep(60)"
    )
    t = worker._Transport((sys._base_executable, "-I", "-u", "-c", code), deadline())
    try:
        assert t.request(12, deadline())["pid"] > 0
        assert t.job.active() == 3
    finally:
        t.close()
    assert t.job_empty_verified


@pytest.mark.parametrize("linger", [True, False])
def test_one_shot_descendant_cleanup(monkeypatch, linger):
    from scripts import prepare_b06_direct_executor as exe

    observed = []
    original = job.Job.terminate

    def terminate(self):
        before = self.active()
        original(self)
        observed.append((before, self.active()))

    monkeypatch.setattr(job.Job, "terminate", terminate)
    code = (
        "import sys,subprocess,time; "
        "subprocess.Popen([sys.executable,'-I','-c','import time;time.sleep(60)'],"
        "stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); "
        + ("time.sleep(60)" if linger else "pass")
    )
    with pytest.raises(exe.TransportRefusal, match="deadline|surviving") as refusal:
        exe._bounded_process((sys._base_executable, "-I", "-c", code), b"",
                             seconds=1 if linger else 3, stdout_limit=8192)
    assert len(observed) == 1 and observed[0][0] >= 1 and observed[0][1] == 0
    assert "exe=python.exe" in str(refusal.value)
    assert "bootstrap=" in str(refusal.value) and "cleanup=empty" in str(refusal.value)
    if not linger:
        assert "active=1" in str(refusal.value)
        assert ":python.exe:running" in str(refusal.value)


def test_one_shot_preserves_binary_stdin_and_isolated_environment(tmp_path):
    from scripts import prepare_b06_direct_executor as exe

    data = bytes(range(256))*8
    env = {"SystemRoot": os.environ["SystemRoot"], "PATH": "",
           "B06_TEST_SENTINEL": "isolated"}
    code = (
        "import sys,os; "
        "assert os.environ['B06_TEST_SENTINEL']=='isolated'; "
        "assert os.environ['PATH']==''; "
        "assert os.getcwd()==sys.argv[1]; "
        "sys.stdout.buffer.write(sys.stdin.buffer.read())"
    )
    result = exe._bounded_process((sys._base_executable, "-I", "-c", code, str(tmp_path)),
                                  data, seconds=3, stdout_limit=8192, cwd=tmp_path, env=env)
    assert result.stdout == data and not result.stderr and result.exit_code == 0


def test_one_shot_assignment_refusal(tmp_path, monkeypatch):
    from scripts import prepare_b06_direct_executor as exe

    def fail(*_):
        raise ValueError("fixture assignment refusal")

    monkeypatch.setattr(job.Job, "assign", fail)
    target = tmp_path / "unexpected"
    with pytest.raises(ValueError, match="assignment refusal"):
        exe._bounded_process((sys._base_executable, "-I", "-c",
                              "import pathlib,sys;pathlib.Path(sys.argv[1]).touch()", str(target)),
                             b"", seconds=3, stdout_limit=8192)
    assert not target.exists()


def test_one_shot_diagnostic_failure_still_terminates(monkeypatch):
    from scripts import prepare_b06_direct_executor as exe

    observed = []
    original = job.Job.terminate

    def terminate(self):
        original(self)
        observed.append(self.active())

    def fail(*_):
        raise OSError("fixture diagnostic unavailable")

    monkeypatch.setattr(job.Job, "refusal_members", fail)
    monkeypatch.setattr(job.Job, "terminate", terminate)
    code = (
        "import sys,subprocess; "
        "subprocess.Popen([sys.executable,'-I','-c','import time;time.sleep(60)'],"
        "stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)"
    )
    with pytest.raises(exe.TransportRefusal, match="surviving.*members=unavailable"):
        exe._bounded_process((sys._base_executable, "-I", "-c", code), b"",
                             seconds=3, stdout_limit=8192)
    assert observed == [0]


@pytest.mark.parametrize("fallback", [True, False])
def test_refusal_image_lookup_fallback(monkeypatch, fallback):
    import ctypes

    from scripts import prepare_b06_direct_executor as exe

    original = job.Job.refusal_members
    def probe(self, deadline_ns):
        def primary(*_):
            ctypes.set_last_error(5)
            return 0
        def native(_handle, buffer, _size):
            if fallback:
                # Fake native device path: only the basename may escape.
                buffer.value = r"\Device\HarddiskVolume1\fictional-private\python.exe"
                return len(buffer.value)
            ctypes.set_last_error(31)
            return 0
        monkeypatch.setattr(self.k, "QueryFullProcessImageNameW", primary)
        monkeypatch.setattr(self.k, "K32GetProcessImageFileNameW", native)
        return original(self, deadline_ns)

    monkeypatch.setattr(job.Job, "refusal_members", probe)
    code = (
        "import sys,subprocess; "
        "subprocess.Popen([sys.executable,'-I','-c','import time;time.sleep(60)'],"
        "stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)"
    )
    with pytest.raises(exe.TransportRefusal, match="surviving") as refusal:
        exe._bounded_process((sys._base_executable, "-I", "-c", code), b"",
                             seconds=3, stdout_limit=8192)
    msg = str(refusal.value)
    assert "qerr=5" in msg and "cleanup=empty" in msg and "bootstrap=" in msg
    assert "fictional-private" not in msg
    assert (":python.exe:running:qerr=5:native=1" if fallback else
            ":unknown:running:qerr=5:nativeerr=31") in msg


def test_native_fallback_on_real_member(monkeypatch):
    import ctypes

    original = job.Job.refusal_members
    def probe(self, deadline_ns):
        def primary(*_):
            ctypes.set_last_error(5)
            return 0
        monkeypatch.setattr(self.k, "QueryFullProcessImageNameW", primary)
        return original(self, deadline_ns)

    from scripts import prepare_b06_direct_executor as exe
    monkeypatch.setattr(job.Job, "refusal_members", probe)
    code = (
        "import sys,subprocess; "
        "subprocess.Popen([sys.executable,'-I','-c','import time;time.sleep(60)'],"
        "stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)"
    )
    with pytest.raises(exe.TransportRefusal, match=r":python.exe:running:qerr=5:native=1") as refusal:
        exe._bounded_process((sys._base_executable, "-I", "-c", code), b"",
                             seconds=3, stdout_limit=8192)
    assert "cleanup=empty" in str(refusal.value)


def test_suspended_assignment_precedes_execution(tmp_path, monkeypatch):
    from scripts import prepare_b06_direct_executor as exe

    marker = tmp_path / "executed"
    original = job.Job.assign

    def assign(self, child):
        time.sleep(0.05)
        assert not marker.exists()
        original(self, child)
        assert self.active() == 1 and child.poll() is None

    monkeypatch.setattr(job.Job, "assign", assign)
    result = exe._bounded_process(
        (sys._base_executable, "-I", "-c",
         "import pathlib,sys;pathlib.Path(sys.argv[1]).touch()", str(marker)),
        b"", seconds=3, stdout_limit=8192, direct_launch=True)
    assert marker.exists() and result.exit_code == 0


def test_suspended_assignment_refusal_no_execution(tmp_path, monkeypatch):
    from scripts import prepare_b06_direct_executor as exe

    marker = tmp_path / "unexpected"

    def refuse(self, child):
        time.sleep(0.05)
        assert child.poll() is None and not marker.exists()
        raise ValueError("suspended assignment refused")

    monkeypatch.setattr(job.Job, "assign", refuse)
    with pytest.raises(ValueError, match="suspended assignment refused"):
        exe._bounded_process(
            (sys._base_executable, "-I", "-c",
             "import pathlib,sys;pathlib.Path(sys.argv[1]).touch()", str(marker)),
            b"", seconds=3, stdout_limit=8192, direct_launch=True)
    assert not marker.exists()


def test_suspended_stdio_and_explicit_handle_list(tmp_path):
    import msvcrt

    from scripts import prepare_b06_direct_executor as exe

    data = bytes(range(256))*8
    env = {"SystemRoot": os.environ["SystemRoot"], "PATH": "",
           "B06_TEST_SENTINEL": "isolated"}
    with (tmp_path / "not-inherited").open("wb") as extra:
        handle = msvcrt.get_osfhandle(extra.fileno())
        os.set_handle_inheritable(handle, True)
        code = (
            "import sys,os,ctypes;from ctypes import wintypes as w;"
            "k=ctypes.WinDLL('kernel32',use_last_error=True);"
            "k.GetHandleInformation.argtypes=[w.HANDLE,ctypes.POINTER(w.DWORD)];"
            "k.GetHandleInformation.restype=w.BOOL;"
            "assert not k.GetHandleInformation(int(sys.argv[2]),ctypes.byref(w.DWORD()));"
            "assert os.environ['B06_TEST_SENTINEL']=='isolated';"
            "assert os.environ['PATH']=='';assert os.getcwd()==sys.argv[1];"
            "sys.stdout.buffer.write(sys.stdin.buffer.read())"
        )
        result = exe._bounded_process(
            (sys._base_executable, "-I", "-c", code, str(tmp_path), str(handle)),
            data, seconds=3, stdout_limit=8192, cwd=tmp_path, env=env, direct_launch=True)
    assert result.stdout == data and not result.stderr and result.exit_code == 0


@pytest.mark.parametrize("mode", ["exit", "timeout", "descendant"])
def test_suspended_refusals_and_cleanup(monkeypatch, mode):
    from scripts import prepare_b06_direct_executor as exe

    observed = []
    original = job.Job.terminate

    def terminate(self):
        before = self.active()
        original(self)
        observed.append((before, self.active()))

    monkeypatch.setattr(job.Job, "terminate", terminate)
    code = {
        "exit": "raise SystemExit(7)",
        "timeout": "import time;time.sleep(60)",
        "descendant": (
            "import sys,subprocess;"
            "subprocess.Popen([sys.executable,'-I','-c','import time;time.sleep(60)'],"
            "stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)"
        ),
    }[mode]
    with pytest.raises(RuntimeError, match="child failed|deadline|surviving") as refusal:
        exe._bounded_process((sys._base_executable, "-I", "-c", code), b"",
                             seconds=0.5 if mode == "timeout" else 3,
                             stdout_limit=8192, direct_launch=True)
    if mode != "exit":
        assert len(observed) == 1 and observed[0][0] >= 1 and observed[0][1] == 0
        assert "direct_pid=" in str(refusal.value) and "cleanup=empty" in str(refusal.value)


def test_suspended_deadline_after_assignment_never_executes(tmp_path, monkeypatch):
    from scripts import prepare_b06_direct_executor as exe

    marker = tmp_path / "unexpected"
    original = job.Job.assign
    observed = []

    def assign(self, child):
        original(self, child)
        time.sleep(0.6)
        assert child.poll() is None and not marker.exists()

    terminate = job.Job.terminate
    def cleanup(self):
        terminate(self)
        observed.append(self.active())

    monkeypatch.setattr(job.Job, "assign", assign)
    monkeypatch.setattr(job.Job, "terminate", cleanup)
    with pytest.raises(ValueError, match="deadline"):
        exe._bounded_process(
            (sys._base_executable, "-I", "-c",
             "import pathlib,sys;pathlib.Path(sys.argv[1]).touch()", str(marker)),
            b"", seconds=0.5, stdout_limit=8192, direct_launch=True)
    assert not marker.exists() and observed == [0]


def test_natural_drain_requires_real_descendant_exit(tmp_path, monkeypatch):
    from scripts import prepare_b06_direct_executor as exe

    marker = tmp_path / "natural"
    calls = []
    original = job.Job.terminate

    def terminate(self):
        calls.append(self.active())
        original(self)

    monkeypatch.setattr(job.Job, "terminate", terminate)
    code = (
        "import sys,subprocess;"
        "subprocess.Popen([sys.executable,'-I','-c',"
        "'import time,pathlib,sys;time.sleep(0.45);pathlib.Path(sys.argv[1]).touch()',"
        "sys.argv[1]],stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);"
        "print('complete',flush=True)"
    )
    result = exe._bounded_process((sys._base_executable, "-I", "-c", code, str(marker)),
                                  b"", seconds=3, stdout_limit=8192,
                                  direct_launch=True, await_job_exit=True)
    assert result.stdout.strip() == b"complete" and result.exit_code == 0
    assert marker.exists() and calls == []
    assert result.job_drain_initial_active >= 1 and 0 < result.job_drain_ns < 3_000_000_000


@pytest.mark.parametrize("mode", ["timeout", "nonzero"])
def test_natural_drain_refusal_preserves_cleanup(monkeypatch, mode):
    from scripts import prepare_b06_direct_executor as exe

    observed = []
    original = job.Job.terminate

    def terminate(self):
        before = self.active()
        original(self)
        observed.append((before, self.active()))

    monkeypatch.setattr(job.Job, "terminate", terminate)
    code = (
        "import sys,subprocess;"
        "subprocess.Popen([sys.executable,'-I','-c','import time;time.sleep(60)'],"
        "stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);"
        + ("raise SystemExit(7)" if mode == "nonzero" else "print('complete',flush=True)")
    )
    with pytest.raises(exe.TransportRefusal, match="deadline|child failed") as refusal:
        exe._bounded_process((sys._base_executable, "-I", "-c", code),
                             b"", seconds=1, stdout_limit=8192,
                             direct_launch=True, await_job_exit=True)
    assert len(observed) == 1 and observed[0][0] >= 1 and observed[0][1] == 0
    msg = str(refusal.value)
    assert "cleanup=empty" in msg
    if mode == "timeout":
        assert "drain_initial=1" in msg and "drain_members=" in msg
    else:
        assert "drain_initial=" not in msg


def test_natural_drain_rejects_bootstrap_opt_in(monkeypatch):
    from scripts import prepare_b06_direct_executor as exe

    monkeypatch.setattr(job, "launch", lambda *a, **kw: pytest.fail("unexpected launch"))
    with pytest.raises(ValueError, match="job drain requires direct launch"):
        exe._bounded_process((sys._base_executable, "-I", "-c", "pass"),
                             b"", seconds=3, stdout_limit=8192, await_job_exit=True)


class _FixtureChild:
    def __init__(self):
        self.pid = 42
        self.stdin, self.stdout, self.stderr = io.BytesIO(), io.BytesIO(b"data"), io.BytesIO()
        self.returncode = 7
        self.waits = 0
        self.handle_closed = False

    def poll(self):
        return self.returncode

    def wait(self, timeout):
        self.waits += 1
        return self.returncode

    def close_handle(self):
        self.handle_closed = True


def _failing_job(mode):
    """Exercise actual Job.active/terminate/close via injected API results."""
    owned = object.__new__(job.Job)
    owned.handle = 1  # fake handle never passed to Windows
    calls = []

    def query(_handle, info_class, buffer, _size, _returned):
        assert info_class == 1
        calls.append("query")
        if mode == "query":
            ctypes.set_last_error(5)
            return 0
        ctypes.cast(buffer, ctypes.POINTER(job._Accounting)).contents.active = 1
        return 1

    def terminate(*_):
        calls.append("terminate")
        ctypes.set_last_error(5)
        return 0

    def close(*_):
        calls.append("close")
        return 1

    owned.k = SimpleNamespace(QueryInformationJobObject=query, TerminateJobObject=terminate,
                              CloseHandle=close)
    return owned, calls


@pytest.mark.parametrize("mode", ["terminate", "query"])
def test_direct_cleanup_api_failure_never_returns_result(monkeypatch, mode):
    owned, calls = _failing_job(mode)
    child = _FixtureChild()
    launches = []

    def launch(*_a, **_kw):
        launches.append(1)
        return child, owned

    monkeypatch.setattr(job, "launch_suspended", launch)
    with pytest.raises(OSError) as refusal:
        exe._bounded_process(("fixture.exe",), b"", seconds=3, stdout_limit=8192,
                             direct_launch=True, await_job_exit=True)
    assert refusal.value.winerror == 5
    assert launches == [1]
    assert calls == (["query", "terminate", "close"] if mode == "terminate" else
                     ["query", "close"])
    assert owned.handle is None and child.waits == 1 and child.handle_closed


@pytest.mark.parametrize("mode", ["terminate", "query"])
def test_persistent_cleanup_api_failure_never_verifies_empty(mode):
    owned, calls = _failing_job(mode)
    child = _FixtureChild()
    transport = object.__new__(worker._Transport)
    transport.closed = False
    transport.job_empty_verified = False
    transport.job = owned
    transport.child = child
    transport.readers = []
    transport.writer = None
    if mode == "query":
        # The termination API succeeds, but its accounting verification fails.
        def terminate(*_):
            calls.append("terminate")
            return 1
        owned.k.TerminateJobObject = terminate
    with pytest.raises(OSError) as refusal:
        transport.close()
    assert refusal.value.winerror == 5
    assert transport.closed and not transport.job_empty_verified
    assert owned.handle is None and calls[-1] == "close"
    assert child.waits == 1 and all(p.closed for p in (child.stdin, child.stdout, child.stderr))
    prior = calls.copy()
    transport.close()
    assert calls == prior and not transport.job_empty_verified
