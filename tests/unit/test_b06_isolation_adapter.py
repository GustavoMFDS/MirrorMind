"""Only a fixed fake backend; no firewall or network access."""
import pytest

from scripts import prepare_b06_builder_isolation as iso
from scripts.prepare_b06_isolation_adapter import Coordinator, FakeBackend, UncertainOperation
from scripts.prepare_b06_isolation_journal import Journal

EPOCH = "e" * 64


@pytest.fixture
def state(tmp_path):
    p = iso.plan(iso.Inventory(iso._BACKEND, "b"*64, iso._WSL, ("docker-desktop",), 0,
                              (), (), "c"*64, True, True, False, True, True), "a"*32)
    path = tmp_path / "journal.db"
    j = Journal(path, p, EPOCH, 1000, create=True)
    b = FakeBackend(p)
    try:
        yield j, b, path
    finally:
        j.close()


def test_two_rules_reverse_recovery_and_no_replay(state):
    j, b, path = state
    c = Coordinator(j, b)
    assert c.apply(epoch=EPOCH, now_ms=1001, local_recovery_ready=True)["fictional_apply_complete"]
    with pytest.raises(ValueError, match="replay"):
        c.apply(epoch=EPOCH, now_ms=1002, local_recovery_ready=True)
    # A separate journal connection and coordinator, not the original controller.
    recovery = Journal(path, j.plan, EPOCH, 1000)
    try:
        b.rules["foreign"] = "d" * 64
        report = Coordinator(recovery, b).recover(epoch=EPOCH, now_ms=601000, local_recovery_ready=True)
        assert report["fictional_recovery_complete"] and not report["restoration_verified"]
        assert b.rules == {"foreign": "d" * 64}
        assert b.writes == [("create", j.plan.rules[0].name), ("create", j.plan.rules[1].name),
                            ("remove", j.plan.rules[1].name), ("remove", j.plan.rules[0].name)]
        assert Coordinator(recovery, b).recover(epoch=EPOCH, now_ms=601001,
                                                local_recovery_ready=True)["fictional_recovery_complete"]
        assert len(b.writes) == 4
    finally:
        recovery.close()


@pytest.mark.parametrize("fault,count", [("create_before", 0), ("create_after", 1)])
def test_uncertain_create_no_repeat_or_delete(state, fault, count):
    j, b, path = state; b.fault = fault
    with pytest.raises(UncertainOperation):
        Coordinator(j, b).apply(epoch=EPOCH, now_ms=1001, local_recovery_ready=True)
    b.fault = None
    recovery = Journal(path, j.plan, EPOCH, 1000)
    try:
        c = Coordinator(recovery, b)
        with pytest.raises(ValueError):
            c.apply(epoch=EPOCH, now_ms=1002, local_recovery_ready=True)
        assert c.recover(epoch=EPOCH, now_ms=1002, local_recovery_ready=True)["local_operator_required"]
        assert len(b.writes) == count
    finally:
        recovery.close()


@pytest.mark.parametrize("fault,count", [("remove_before", 2), ("remove_after", 3)])
def test_uncertain_removal_not_retried(state, fault, count):
    j, b, path = state; c = Coordinator(j, b)
    c.apply(epoch=EPOCH, now_ms=1001, local_recovery_ready=True)
    b.fault = fault
    with pytest.raises(UncertainOperation):
        c.recover(epoch=EPOCH, now_ms=1002, local_recovery_ready=True)
    b.fault = None
    recovery = Journal(path, j.plan, EPOCH, 1000)
    try:
        assert Coordinator(recovery, b).recover(epoch=EPOCH, now_ms=1003,
                                                local_recovery_ready=True)["local_operator_required"]
        assert len(b.writes) == count
    finally:
        recovery.close()


@pytest.mark.parametrize("change", ["identity", "baseline", "epoch", "clock"])
def test_recovery_refuses_drift(state, change):
    j, b, _ = state; c = Coordinator(j, b)
    c.apply(epoch=EPOCH, now_ms=1001, local_recovery_ready=True)
    if change == "identity":
        b.rules[j.plan.rules[0].name] = "d" * 64
    if change == "baseline":
        b.baseline_matches = False
    report = c.recover(epoch="d"*64 if change == "epoch" else EPOCH,
                       now_ms=999 if change == "clock" else 1002, local_recovery_ready=True)
    assert report["local_operator_required"] and len(b.writes) == 2


def test_observation_loss_and_missing_readiness_no_mutation(state):
    j, b, _ = state; c = Coordinator(j, b)
    with pytest.raises(ValueError):
        c.apply(epoch=EPOCH, now_ms=1001, local_recovery_ready=False)
    b.fault = "observe"
    with pytest.raises(UncertainOperation):
        c.apply(epoch=EPOCH, now_ms=1001, local_recovery_ready=True)
    assert b.writes == []
    assert j.db.execute("SELECT COUNT(*) FROM events").fetchone() == (0,)


def test_exact_fake_only_and_compare_delete(state):
    j, b, _ = state
    class Other(FakeBackend):
        pass
    with pytest.raises(ValueError):
        Coordinator(j, Other(j.plan))
    with pytest.raises(ValueError):
        b.create(iso.Rule("foreign", "WindowsLocal", "*"))
    identity = b.create(j.plan.rules[0])
    with pytest.raises(ValueError):
        b.remove(j.plan.rules[0], "d"*64)
    assert b.rules[j.plan.rules[0].name] == identity
