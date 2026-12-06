"""Persistent worker transport fixtures (no Docker or WSL)."""
import sys
import time

import pytest

from scripts import prepare_b06_direct_hcs_worker as w

ECHO = (
    "import sys,json; "
    "exec('for line in sys.stdin:\\n s,c=map(int,line.split(\":\"));"
    "\\n print(json.dumps(dict(sequence=s,cursor=c,window=dict(value=c))),flush=True)')"
)


def deadline(seconds=3):
    return time.monotonic_ns() + int(seconds*1e9)


def transport(source):
    return w._Transport((sys.executable, "-I", "-u", "-c", source), deadline())


def test_reuse_same_child():
    t = transport(ECHO)
    try:
        pid = t.child.pid
        assert t.request(12, deadline()) == {"value": 12}
        assert t.request(13, deadline()) == {"value": 13}
        assert t.child.pid == pid and t.sequence == 2
    finally:
        t.close()
    assert t.child.poll() is not None
    with pytest.raises(ValueError):
        t.request(14, deadline())


@pytest.mark.parametrize("source", [
    "import sys;sys.stdin.readline();print('bad',flush=True);sys.stdin.read()",
    "import sys;sys.stdin.readline();print('{\"sequence\":2,\"cursor\":12,\"window\":{}}',flush=True);sys.stdin.read()",
    "import sys;sys.stdin.readline();print('{\"sequence\":1,\"cursor\":13,\"window\":{}}',flush=True);sys.stdin.read()",
    "import sys;sys.stdin.readline();print('x'*1048577,flush=True);sys.stdin.read()",
    "import sys;sys.stdin.readline();sys.stderr.write('bad');sys.stderr.flush();sys.stdin.read()",
    "import sys;sys.stdin.readline()",
])
def test_bad_response_terminal(source):
    t = transport(source)
    try:
        with pytest.raises(ValueError):
            t.request(12, deadline())
        assert t.closed and t.child.poll() is not None
    finally:
        t.close()


def test_timeout_reaps_child():
    t = transport("import sys,time;sys.stdin.readline();time.sleep(30)")
    try:
        with pytest.raises(ValueError, match="deadline"):
            t.request(12, deadline(0.2))
        assert t.closed and t.child.poll() is not None
    finally:
        t.close()


def test_expired_request_refused():
    t = transport(ECHO)
    try:
        with pytest.raises(ValueError, match="deadline"):
            t.request(12, time.monotonic_ns())
        assert t.sequence == 0 and t.closed
    finally:
        t.close()
