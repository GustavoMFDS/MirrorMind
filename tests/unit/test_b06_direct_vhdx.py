"""Metadata validation without creating or attaching a virtual disk."""
import pytest

from scripts import prepare_b06_direct_vhdx as vhdx


def test_metadata_never_substitutes_guest_free():
    result = vhdx.validate_geometry(1024**4, 4653580288, 1024**2, 512, 4653580288)
    assert result["virtual_bytes"] == 1024**4
    assert result["guest_free_bytes"] is None
    assert not result["active_backing_verified"] and not result["execution_authorized"]


@pytest.mark.parametrize("values", [
    (0, 1, 1024**2, 512, 1),
    (513, 1, 1024**2, 512, 1),
    (1024**4, 2, 1024**2, 512, 1),
    (1024**4, 0, 1024**2, 512, 0),
    (1024**4, 1, 3*1024**2, 512, 1),
    (1024**4, 1, 1024**2, 1000, 1),
    (True, 1, 1024**2, 512, 1),
])
def test_invalid_geometry_refused(values):
    with pytest.raises(ValueError):
        vhdx.validate_geometry(*values)


def test_native_path_fixture_and_drift(tmp_path, monkeypatch):
    path = tmp_path / "candidate.vhdx"
    path.write_bytes(b"fixture")
    monkeypatch.setattr(vhdx, "_native_size", lambda _: (1024**4, 7, 1024**2, 512))
    assert not vhdx.observe(path)["attachment_performed"]

    def drift(p):
        p.write_bytes(b"changed bytes")
        return 1024**4, 7, 1024**2, 512

    monkeypatch.setattr(vhdx, "_native_size", drift)
    with pytest.raises(ValueError, match="drift"):
        vhdx.observe(path)

def test_native_boundary_refuses_non_windows(monkeypatch):
    from types import SimpleNamespace

    monkeypatch.setattr(vhdx, "os", SimpleNamespace(name="posix"))
    with pytest.raises(OSError, match="Windows observation only"):
        vhdx._native_size(None)
