"""Real bounded child wait/termination, fictional databases only."""
import pytest

from scripts.prepare_b06_isolation_supervisor import supervise_fixture


@pytest.mark.parametrize("mode,before,after,remaining,complete", [
    ("normal", 2, 4, 0, True), ("abrupt", 2, 4, 0, True),
    ("timeout", 2, 4, 0, True), ("uncertain_create", 1, 1, 1, False),
    ("uncertain_remove", 3, 3, 1, False),
])
def test_autonomous_fixture_supervisor(mode, before, after, remaining, complete):
    result = supervise_fixture(mode)
    assert result["controller_reaped"] and result["foreign_preserved"]
    assert result["fixture_timeout"] is (mode == "timeout")
    assert result["writes_before_recovery"] == before
    assert result["writes_after_recovery"] == after
    assert result["remaining_scoped_rules"] == remaining
    assert result["fictional_recovery_complete"] is complete
    assert result["local_operator_required"] is not complete
    assert not result["live_watchdog_implemented"] and not result["operational_deadline_verified"]
    assert not result["execution_authorized"] and not result["firewall_modified"]
    if mode == "timeout":
        assert result["fixture_wait_ms"] >= 200


def test_supervisor_refuses_arbitrary_mode():
    with pytest.raises(ValueError):
        supervise_fixture("powershell")
