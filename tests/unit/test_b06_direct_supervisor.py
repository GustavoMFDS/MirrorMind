"""Supervisor deadline and acquisition sequencing tests."""
from dataclasses import replace

import pytest
from test_b06_direct_cursor import GEN, METRICS, cycle, inspect, journal
from test_b06_direct_hcs import CURSOR, VM, event, raw

from scripts import prepare_b06_direct_supervisor as sup


def test_bracketed_acquisition_is_persisted(tmp_path):
    j = journal(tmp_path)
    order = []

    def collect(cursor, vm, deadline):
        assert cursor == CURSOR and vm == VM and deadline == 3_000_000_001
        assert inspect(j)["pending"]
        order.append("events")
        return raw()

    def measure(deadline):
        assert deadline == 3_000_000_001
        order.append("metrics")
        return METRICS

    result = sup.run_cycle(cycle(j), collect, measure, clock=lambda: 1)
    assert order == ["events", "metrics", "events"]
    assert result["persisted_records"] == 2 and inspect(j)["accepted"] == 1
    assert not result["execution_authorized"]


def test_detach_prevents_metrics(tmp_path):
    j = journal(tmp_path)
    data = raw([event(11135, VM, request="Remove",
                      resource="VirtualMachine/Devices/Scsi/0/Attachments/3")])
    with pytest.raises(ValueError):
        sup.run_cycle(cycle(j), lambda *_: data, lambda _: pytest.fail("metrics must not run"),
                      clock=lambda: 1)
    assert inspect(j)["terminal"] and inspect(j)["accepted"] == 0


@pytest.mark.parametrize("kind", ["changed_tail", "changed_generation", "missing", "transport", "deadline"])
def test_failure_persists_without_retry(tmp_path, kind):
    j = journal(tmp_path)
    c = cycle(j)
    calls = []
    now = [1]

    def collect(*_):
        calls.append("events")
        if kind == "transport":
            raise OSError("fixture")
        if kind == "changed_tail" and len(calls) == 3:
            return raw([event(11135)])
        return raw()

    def measure(_):
        calls.append("metrics")
        if kind == "deadline":
            now[0] = 3_000_000_002
        if kind == "missing":
            return None
        if kind == "changed_generation":
            return replace(METRICS, generation=replace(GEN, guest_device="9"*64))
        return METRICS

    with pytest.raises(ValueError):
        sup.run_cycle(c, collect, measure, clock=lambda: now[0])
    assert inspect(j)["terminal"] and not inspect(j)["accepted"]
    with pytest.raises(ValueError, match="terminal"):
        sup.run_cycle(c, collect, measure, clock=lambda: now[0])


@pytest.mark.parametrize("data", [b'{"x":1,"x":2}', b'{"x":NaN}', b"[]", b"", b"x"*(1024*1024+1)])
def test_bad_output_refused(data):
    with pytest.raises(ValueError):
        sup._decode(data)


def test_live_guest_disabled():
    with pytest.raises(RuntimeError, match="not reviewed"):
        sup.live_guest_metrics_disabled(1)
