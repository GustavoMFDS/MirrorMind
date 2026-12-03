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
