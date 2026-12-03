"""Real child-process exits with two fictional SQLite stores only."""
import json
import subprocess
import sys
from dataclasses import replace
from pathlib import Path

import pytest

from scripts import prepare_b06_builder_isolation as iso
from scripts.prepare_b06_isolation_adapter import PersistentFakeBackend
from scripts.prepare_b06_isolation_journal import Journal

EPOCH = "e" * 64
ROOT = Path(__file__).resolve().parents[2]


def candidate(session="a" * 32):
    return iso.plan(iso.Inventory(iso._BACKEND, "b" * 64, iso._WSL, ("docker-desktop",), 0,
                                  (), (), "c" * 64, True, True, False, True, True), session)


CHILD = """import json, os, sys
from pathlib import Path
from scripts import prepare_b06_builder_isolation as iso
from scripts.prepare_b06_isolation_adapter import Coordinator, PersistentFakeBackend, UncertainOperation
from scripts.prepare_b06_isolation_journal import Journal
p = iso.plan(iso.Inventory(iso._BACKEND, 'b'*64, iso._WSL, ('docker-desktop',), 0,
                           (), (), 'c'*64, True, True, False, True, True), 'a'*32)
epoch = 'e'*64
j = Journal(Path(sys.argv[1]), p, epoch, 1000)
b = PersistentFakeBackend(Path(sys.argv[2]), p)
c = Coordinator(j, b)
mode = sys.argv[3]
if mode == 'recover':
    report = c.recover(epoch=epoch, now_ms=601000, local_recovery_ready=True)
    print(json.dumps(report), flush=True)
    j.close(); b.close(); sys.exit(0)
if mode == 'confirmed_first':
    rule = p.rules[0]
    j.append(rule.name, 'intent', None, 1001)
    identity = b.create(rule)
    assert b.observe().get(rule.name) == identity
    j.append(rule.name, 'confirmed', identity, 1001)
elif mode == 'confirmed_all':
    c.apply(epoch=epoch, now_ms=1001, local_recovery_ready=True)
elif mode.startswith('create_'):
    b.fault = mode
    try:
        c.apply(epoch=epoch, now_ms=1001, local_recovery_ready=True)
    except UncertainOperation:
        pass
    else:
        raise AssertionError('missing fictional fault')
elif mode.startswith('remove_'):
    c.apply(epoch=epoch, now_ms=1001, local_recovery_ready=True)
    b.fault = mode
    try:
        c.recover(epoch=epoch, now_ms=1002, local_recovery_ready=True)
    except UncertainOperation:
        pass
    else:
        raise AssertionError('missing fictional fault')
else:
    raise AssertionError('unknown fixture mode')
os._exit(73)
"""


def run_child(journal, backend, mode):
    return subprocess.run([sys.executable, "-c", CHILD, str(journal), str(backend), mode],
                          cwd=ROOT, capture_output=True, text=True, timeout=20, check=False)


@pytest.mark.parametrize("mode,initial_writes,final_writes,complete,remaining", [
    ("confirmed_first", 1, 2, True, 0),
    ("confirmed_all", 2, 4, True, 0),
    ("create_before", 0, 0, False, 0),
    ("create_after", 1, 1, False, 1),
    ("remove_before", 2, 2, False, 2),
    ("remove_after", 3, 3, False, 1),
])
def test_recovery_after_real_controller_exit(tmp_path, mode, initial_writes, final_writes, complete, remaining):
    p = candidate(); jp = tmp_path / "journal.db"; bp = tmp_path / "fake.db"
    j = Journal(jp, p, EPOCH, 1000, create=True); j.close()
    b = PersistentFakeBackend(bp, p, create=True)
    b.db.execute("INSERT INTO rules VALUES(?,?)", ("foreign", "d"*64)); b.close()
    controller = run_child(jp, bp, mode)
    assert controller.returncode == 73, controller.stderr
    b = PersistentFakeBackend(bp, p)
    assert b.db.execute("SELECT COUNT(*) FROM writes").fetchone() == (initial_writes,)
    b.close()
    recovery = run_child(jp, bp, "recover")
    assert recovery.returncode == 0, recovery.stderr
    report = json.loads(recovery.stdout)
    assert report["fictional_recovery_complete"] is complete
    assert report["local_operator_required"] is not complete
    assert not report["restoration_verified"] and not report["execution_authorized"]
    b = PersistentFakeBackend(bp, p)
    try:
        assert len(b.observe()) == remaining
        assert b.db.execute("SELECT COUNT(*) FROM writes").fetchone() == (final_writes,)
        assert b.db.execute("SELECT identity FROM rules WHERE name='foreign'").fetchone() == ("d"*64,)
        if complete:
            actions = b.db.execute("SELECT action,name FROM writes ORDER BY seq").fetchall()
            names = [r.name for r in p.rules[:initial_writes]]
            assert actions == [("create", n) for n in names] + [("remove", n) for n in reversed(names)]
    finally:
        b.close()
    again = run_child(jp, bp, "recover")
    assert again.returncode == 0, again.stderr
    assert json.loads(again.stdout)["fictional_recovery_complete"] is complete
    b = PersistentFakeBackend(bp, p)
    try:
        assert b.db.execute("SELECT COUNT(*) FROM writes").fetchone() == (final_writes,)
    finally:
        b.close()


def test_persistent_fake_binding_and_compare_delete(tmp_path):
    p = candidate(); path = tmp_path / "fake.db"; b = PersistentFakeBackend(path, p, create=True)
    try:
        with pytest.raises(ValueError, match="scope"):
            b.create(replace(p.rules[0], target="*"))
        identity = b.create(p.rules[0])
        with pytest.raises(ValueError, match="compare-and-delete"):
            b.remove(p.rules[0], "d"*64)
        with pytest.raises(ValueError, match="collision"):
            b.create(p.rules[0])
        assert b.observe() == {p.rules[0].name: identity}
        assert b.db.execute("SELECT COUNT(*) FROM writes").fetchone() == (1,)
    finally:
        b.close()
    with pytest.raises(ValueError, match="binding mismatch"):
        PersistentFakeBackend(path, candidate("b"*32))
    with pytest.raises(FileExistsError):
        PersistentFakeBackend(path, p, create=True)
