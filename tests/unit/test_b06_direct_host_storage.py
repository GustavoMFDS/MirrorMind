"""Host observation fixtures do not confer daemon or guest authority."""
from dataclasses import replace

import pytest
from test_b06_direct_image import plan

from scripts import prepare_b06_direct_host_storage as host
from scripts import prepare_b06_direct_monitor as monitor

A = "\\\\?\\Volume{00000000-0000-0000-0000-000000000001}\\"
B = "\\\\?\\Volume{00000000-0000-0000-0000-000000000002}\\"
G = monitor.GIB


def values():
    return (host.VolumeObservation("C:/candidate.vhdx", False, "C:/", A, 1, 10, 30*G, 40*G, 100*G, 4*G),
            host.VolumeObservation("D:/custody", True, "D:/", B, 2, 20, 30*G, 40*G, 100*G, None))


def test_distinct_volume_thresholds_and_no_authority():
    pair = values()
    result = host.evaluate(plan(), pair, pair, 0, 1)
    assert result["backing_required"] == 26*G and result["export_required"] == 27*G
    assert result["host_capacity_screen"] == "NO_LISTED_DEFICIT"
    assert not result["active_backing_verified"] and not result["guest_capacity_verified"]
    assert not result["execution_authorized"]


def test_quota_available_is_not_total_free():
    a, b = values()
    result = host.evaluate(plan(), (a, b), (replace(a, available=25*G), b), 0, 1)
    assert result["host_capacity_screen"] == "REFUSED"


def test_same_volume_charges_both_reserves_and_minimum():
    a, b = values()
    b = replace(b, volume=A, available=27*G)
    result = host.evaluate(plan(), (a, b), (a, b), 0, 1)
    assert result["same_host_volume"] and result["backing_required"] == 28*G
    assert result["backing_available"] == result["export_available"] == 27*G
    assert result["host_capacity_screen"] == "REFUSED"


@pytest.mark.parametrize("change", [{"inode": 11}, {"volume": B}, {"file_bytes": 5*G}, {"total": 101*G}])
def test_identity_drift(change):
    a, b = values()
    with pytest.raises(ValueError, match="drift"):
        host.evaluate(plan(), (a, b), (replace(a, **change), b), 0, 1)


@pytest.mark.parametrize("change", [{"available": True}, {"free": 1}, {"volume": "C:"}, {"inode": 0}])
def test_malformed_observation(change):
    a, b = values()
    with pytest.raises(ValueError):
        host.evaluate(plan(), (replace(a, **change), b), (a, b), 0, 1)


def test_stale_measurement_refused():
    pair = values()
    with pytest.raises(ValueError, match="interval"):
        host.evaluate(plan(), pair, pair, 0, monitor.MAX_SAMPLE_NS + 1)
