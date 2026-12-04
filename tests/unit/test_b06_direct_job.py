"""Real Windows job containment; disposable Python processes only."""
import os
import sys
import time

import pytest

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
