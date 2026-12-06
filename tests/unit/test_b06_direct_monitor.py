"""Preparation-only budget and exact-ID recovery fixtures."""
import json
from dataclasses import replace

import pytest

from scripts import prepare_b06_direct_image as direct
from scripts import prepare_b06_direct_monitor as monitor

CID = "c" * 64
IDENTITY = monitor.StorageIdentity("d" * 64, "e" * 64, "f" * 64)
TICK = 10**9
FREE = 30 * monitor.GIB


def plan():
    return direct.make_plan("a" * 40, "b" * 32)


def sample(identity=IDENTITY, **changes):
    return replace(monitor.Sample(identity, CID, TICK, 0, FREE, FREE, 0), **changes)


def armed(identity=IDENTITY):
    m = monitor.PreparationMonitor(plan(), identity, CID, TICK)
    m.observe(sample(identity), TICK)
    return m


def test_monitor_observations_are_not_quota_enforcement():
    m = armed()
    r = m.observe(sample(sampled_ns=2*TICK, writable_bytes=1024), 2*TICK)
    assert r["fictional_samples"] == 2 and r["peak_writable_bytes"] == 1024
    assert not r["hard_quota_enforced"] and not r["execution_authorized"]
    assert not r["actual_monitoring_verified"]
    m.tick(5*TICK)
    with pytest.raises(ValueError):
        m.tick(5*TICK+1)


@pytest.mark.parametrize("changes,now", [
    ({"writable_bytes": monitor.GIB}, 2*TICK),
    ({"exported_bytes": direct.OUTPUT_MAX+1}, 2*TICK),
    ({"writable_bytes": True}, 2*TICK),
    ({"backing_free_bytes": monitor.MIN_RESERVE}, 2*TICK),
    ({"export_free_bytes": monitor.MIN_RESERVE}, 2*TICK),
    ({"container_id": "a"*64}, 2*TICK),
    ({"identity": monitor.StorageIdentity("a"*64, "e"*64, "f"*64)}, 2*TICK),
    ({"sampled_ns": TICK}, 2*TICK),
    ({"sampled_ns": 3*TICK}, 2*TICK),
    ({"sampled_ns": 5*TICK}, 5*TICK),
    ({}, TICK-1),
    ({}, 301*TICK),
])
def test_terminal_budget_refusal(changes, now):
    m = armed()
    values = {"sampled_ns": 2*TICK, **changes}
    s = replace(sample(), **values)
    with pytest.raises(ValueError):
        m.observe(s, now)
    assert m.failure
    with pytest.raises(ValueError):
        m.observe(sample(sampled_ns=2*TICK), 2*TICK)


def test_missing_initial_measurement():
    m = monitor.PreparationMonitor(plan(), IDENTITY, CID, TICK)
    with pytest.raises(ValueError):
        m.tick(TICK)


def test_shared_volume_charges_combined_reservation():
    identity = monitor.StorageIdentity("d"*64, "e"*64, "e"*64)
    m = monitor.PreparationMonitor(plan(), identity, CID, TICK)
    limit = monitor.MIN_RESERVE + monitor.WRITABLE_BUDGET + direct.OUTPUT_MAX
    with pytest.raises(ValueError):
        m.observe(sample(identity, backing_free_bytes=limit-1, export_free_bytes=limit-1), TICK)
    m = monitor.PreparationMonitor(plan(), identity, CID, TICK)
    assert m.observe(sample(identity, backing_free_bytes=limit, export_free_bytes=limit), TICK)["fictional_samples"] == 1
    with pytest.raises(ValueError):
        m.observe(sample(identity, sampled_ns=2*TICK, backing_free_bytes=limit, export_free_bytes=limit+1), 2*TICK)


def test_export_count_cannot_regress():
    m = armed()
    m.observe(sample(sampled_ns=2*TICK, exported_bytes=100), 2*TICK)
    with pytest.raises(ValueError):
        m.observe(sample(sampled_ns=3*TICK, exported_bytes=99), 3*TICK)


def test_nonempty_initial_baseline_rejected():
    m = monitor.PreparationMonitor(plan(), IDENTITY, CID, TICK)
    with pytest.raises(ValueError):
        m.observe(sample(writable_bytes=1), TICK)


def intent(**changes):
    return replace(monitor.InterruptedOperation(plan().digest, IDENTITY.daemon, CID, "install", TICK), **changes)


def observation(**changes):
    return replace(monitor.Observation(IDENTITY.daemon, CID, "/"+plan().name, direct.BASE, "running", "no", False), **changes)


def test_recovery_exact_id_only():
    r = monitor.recovery_decision(plan(), intent(), observation(), 2*TICK)
    assert r["decision"] == "PROPOSE_EXACT_ID_STOP"
    assert r["proposed_stop_argv"][-1] == CID
    assert not any(r[k] for k in ("retry_allowed", "commit_allowed", "cleanup_allowed", "actual_recovery_verified", "execution_authorized"))


@pytest.mark.parametrize("op,obs,now", [
    (intent(container_id=None), observation(), 2*TICK),
    (intent(), None, 2*TICK),
    (intent(), observation(container_id="f"*64), 2*TICK),
    (intent(), observation(daemon="a"*64), 2*TICK),
    (intent(), observation(name="/foreign"), 2*TICK),
    (intent(), observation(base="foreign"), 2*TICK),
    (intent(), observation(restart_policy="always"), 2*TICK),
    (intent(), observation(state="exited"), 2*TICK),
    (intent(step="commit"), observation(), 2*TICK),
    (intent(step="create"), observation(), 2*TICK),
    (intent(), observation(), 31*TICK),
    (intent(), observation(), TICK-1),
])
def test_ambiguous_recovery_refused(op, obs, now):
    result = monitor.recovery_decision(plan(), op, obs, now)
    assert result["decision"] == "UNCERTAIN_OPERATOR_REQUIRED"
    assert result["proposed_stop_argv"] is None


def test_stopped_is_review_only_and_live_dispatch_locked():
    r = monitor.recovery_decision(plan(), intent(), observation(state="exited", no_inflight_operations=True), 2*TICK)
    assert r["decision"] == "STOPPED_REVIEW_ONLY" and not r["actual_recovery_verified"]
    with pytest.raises(RuntimeError, match="disabled"):
        monitor.dispatch_recovery_locked()



def test_exact_size_report_and_recovery_commands():
    record = {"Id": CID, "Name": "/"+plan().name, "Image": direct.BASE, "SizeRw": 123}
    assert monitor.inspect_writable_size(json.dumps([record]).encode(), plan(), CID) == 123
    assert monitor.monitoring_command(plan(), CID)[-2:] == ("--size", CID)
    commands = monitor.recovery_commands(plan(), intent(), observation(), 2*TICK)
    assert [c[3] for c in commands] == ["container"]*3
    assert [c[4] for c in commands] == ["stop", "wait", "inspect"]
    assert all(c[-1] == CID for c in commands)
    with pytest.raises(ValueError):
        monitor.recovery_commands(plan(), intent(step="commit"), observation(), 2*TICK)


@pytest.mark.parametrize("change", [{"SizeRw": -1}, {"SizeRw": True}, {"SizeRw": None}, {"Id": "f"*64}])
def test_invalid_writable_size_report(change):
    record = {"Id": CID, "Name": "/"+plan().name, "Image": direct.BASE, "SizeRw": 123, **change}
    with pytest.raises(ValueError):
        monitor.inspect_writable_size(json.dumps([record]).encode(), plan(), CID)
