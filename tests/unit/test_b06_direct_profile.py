"""Exclusive client profile fixture regressions, no Docker process."""
import hashlib
from dataclasses import replace
from pathlib import Path

import pytest
from test_b06_direct_controller import IDENTITY, TICK, preflight, sample
from test_b06_direct_controller import bundle as controller_bundle
from test_b06_direct_image import plan

from scripts import prepare_b06_direct_intent as intent
from scripts import prepare_b06_direct_profile as profile

bundle = controller_bundle


@pytest.fixture
def isolated(tmp_path):
    exe = tmp_path / "docker.exe"
    exe.write_bytes(b"fictional executable")
    system = tmp_path / "Windows"
    system.mkdir()
    return profile.prepare_profile(tmp_path, plan(), exe, hashlib.sha256(exe.read_bytes()).hexdigest(), system)


def test_minimal_profile_and_exact_inert_command(isolated, monkeypatch):
    for key in ("DOCKER_HOST", "DOCKER_CONTEXT", "DOCKER_CONFIG", "HTTP_PROXY", "OTEL_EXPORTER_OTLP_ENDPOINT",
                "DOCKER_AUTH_CONFIG", "GODEBUG", "PATH"):
        monkeypatch.setenv(key, "fictional-secret")
    result = isolated.propose(isolated.plan, "create")
    assert result["argv"][:5] == (str(isolated.executable), "--config", str(isolated.root / "config"),
                                  "--context", "desktop-linux")
    assert result["argv"][5:] == isolated.plan.create_argv[3:]
    assert result["environment"] == isolated.environment()
    assert result["environment"]["PATH"] == ""
    assert "fictional-secret" not in str(result)
    assert not result["execution_authorized"]
    assert isolated.verify_fixture_binding()["profile_inventory_verified"]
    assert (isolated.root / "config/config.json").read_bytes() == profile.CONFIG


@pytest.mark.parametrize("rel", ["config/credentials.json", "home/.docker", "temp/x", "work/plugin.exe",
                                  "config/contexts/tls"])
def test_unexpected_entry_refuses_profile(isolated, rel):
    path = isolated.root / rel
    path.write_bytes(b"fixture")
    with pytest.raises(ValueError, match="unexpected profile entry"):
        isolated.verify_fixture_binding()


@pytest.mark.parametrize("rel", list(profile.FILES))
def test_changed_profile_bytes_refused(isolated, rel):
    path = isolated.root / rel
    path.write_bytes(path.read_bytes() + b" ")
    with pytest.raises(ValueError, match="profile bytes mismatch"):
        isolated.verify_fixture_binding()


def test_exclusive_creation_preserves_existing_profile(isolated):
    before = (isolated.root / "config/config.json").read_bytes()
    with pytest.raises(FileExistsError):
        profile.prepare_profile(isolated.root.parent, isolated.plan, isolated.executable,
                                isolated.executable_sha256, isolated.system_root)
    assert (isolated.root / "config/config.json").read_bytes() == before


def test_profile_rejects_plan_path_and_command_drift(isolated):
    with pytest.raises(ValueError, match="profile plan mismatch"):
        isolated.propose(replace(isolated.plan, duration_seconds=999), "create")
    with pytest.raises(ValueError):
        isolated.propose(isolated.plan, "arbitrary", "c"*64)
    with pytest.raises(ValueError):
        replace(isolated, system_root=Path("Windows")).verify_fixture_binding()
    with pytest.raises(ValueError, match="session"):
        replace(isolated, root=isolated.root.parent / "other").verify_fixture_binding()


@pytest.mark.parametrize("bundle", ["profile"], indirect=True)
def test_profile_controller_drift_preserves_uncertain_create(bundle, tmp_path):
    c, e, _ = bundle
    c.begin("review", TICK, preflight=preflight(TICK))
    c.finish("review", e["review"], 2*TICK)
    c.begin("create", 3*TICK, preflight=preflight(3*TICK))
    (c.client.root / "config/config.json").write_bytes(b"changed")
    with pytest.raises(ValueError, match="terminal refusal"):
        c.finish("create", e["create"], 4*TICK, sample=sample(4*TICK, "create", 0))
    state = intent.inspect_journal(tmp_path / "integrated.db", c.plan, IDENTITY, 0, c.client.digest, "2"*64)
    assert state["uncertain_operation"] == "create" and state["container"] is None
    assert c.interrupted.container_id is None
