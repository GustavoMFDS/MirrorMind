"""Generation fence regressions: no Docker calls or operational samples."""
from dataclasses import replace

import pytest
from test_b06_direct_image import plan

from scripts import prepare_b06_direct_generation as gen
from scripts import prepare_b06_direct_monitor as monitor

G = monitor.GIB
BASE = gen.Generation(*("1234567"[i] * 64 for i in range(7)), 11127)


def fence(shared=False):
    return gen.GenerationFence(plan(), BASE, 11134, 0, shared_host_volume=shared)


def window(**changes):
    return replace(gen.Window(BASE, 0, 1, 11134, 11134, (), True, 30*G, 31*G, 100*G), **changes)


def test_stable_window_never_confers_authority():
    f = fence()
    result = f.observe(window(), 1)
    assert result["accepted_observation_windows"] == 1
    assert not result["continuous_binding_verified"] and not result["execution_authorized"]
    assert not result["operational_monitoring_verified"]
    assert f.observe(window(started_ns=1, finished_ns=2, cursor_after=11135,
                           events=(gen.Event(11135, "unrelated"),)), 2)["cursor"] == 11135


def test_observed_remove_replayed_sticky_even_if_same_daemon_returns():
    f = fence()
    with pytest.raises(ValueError, match="reconciliation"):
        f.observe(window(cursor_after=11135, events=(gen.Event(11135, "detach"),)), 1)
    with pytest.raises(ValueError, match="reconciliation"):
        f.observe(window(), 2)
    assert f.status()["accepted_observation_windows"] == 0


@pytest.mark.parametrize("field", ["vm", "controller", "guest_device", "guest_process_epoch",
                                  "backing_object", "export_object", "attachment_record"])
def test_same_daemon_cannot_rebind(field):
    f = fence()
    value = 11136 if field == "attachment_record" else "8"*64
    with pytest.raises(ValueError, match="generation"):
        f.observe(window(generation=replace(BASE, **{field: value})), 1)


@pytest.mark.parametrize("changes", [
    {"generation": None},
    {"complete": False},
    {"cursor_before": 11133},
    {"cursor_after": 11136, "events": (gen.Event(11136, "unrelated"),)},
    {"cursor_after": 11135, "events": (gen.Event(11134, "unrelated"),)},
    {"cursor_after": 11135, "events": (gen.Event(11135, "unknown"),)},
    {"cursor_after": 11135, "events": (gen.Event(11135, "attach"),)},
    {"guest_free": 25*G},
    {"host_backing_free": 25*G},
    {"host_export_free": True},
])
def test_bad_windows_refused(changes):
    with pytest.raises(ValueError):
        fence().observe(window(**changes), 1)


def test_stale_and_shared_reserve_refused():
    with pytest.raises(ValueError, match="stale"):
        fence().observe(window(), monitor.MAX_SAMPLE_NS+1)
    with pytest.raises(ValueError, match="shared"):
        fence(True).observe(window(), 1)
    with pytest.raises(ValueError, match="capacity"):
        fence(True).observe(window(host_backing_free=27*G, host_export_free=27*G), 1)
