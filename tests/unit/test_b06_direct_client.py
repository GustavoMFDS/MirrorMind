"""Client file identity and refusal tests; no Docker process."""
import hashlib
import json
from dataclasses import replace
from pathlib import Path

import pytest
from test_b06_direct_controller import IDENTITY, TICK, preflight, sample
from test_b06_direct_controller import bundle as controller_bundle

from scripts import prepare_b06_direct_client as client
from scripts import prepare_b06_direct_intent as intent

bundle = controller_bundle


def test_client_binding_revalidates_exact_bytes(tmp_path):
    exe = tmp_path / "docker.exe"
    exe.write_bytes(b"client")
    raw = json.dumps({"Name": client.CONTEXT, "Metadata": {"Description": "fixture"},
                      "Endpoints": {"docker": {"Host": client.ENDPOINT, "SkipTLSVerify": False}}}).encode()
    binding = client.ClientBinding(exe, tmp_path / "cfg", hashlib.sha256(exe.read_bytes()).hexdigest(),
                                   hashlib.sha256(raw).hexdigest())
    binding.metadata_path.parent.mkdir(parents=True)
    binding.metadata_path.write_bytes(raw)
    result = binding.verify()
    assert result["local_files_match"] and not result["execution_authorized"]
    assert not result["daemon_identity_verified"] and not result["protected_custody_verified"]
    with pytest.raises(ValueError):
        replace(binding, executable=Path("docker.exe")).verify()
    with pytest.raises(ValueError):
        replace(binding, config_root=Path("cfg")).verify()
    binding.metadata_path.write_bytes(raw + b" ")
    with pytest.raises(ValueError, match="metadata digest"):
        binding.verify()
    binding.metadata_path.write_bytes(raw)
    exe.write_bytes(b"tampered")
    with pytest.raises(ValueError, match="executable digest"):
        binding.verify()


@pytest.mark.parametrize("raw", [
    b'{"Name":"desktop-linux","Name":"desktop-linux","Metadata":{},"Endpoints":{}}',
    b'{"Name":"desktop-linux","Metadata":{"Description":"x"},"Endpoints":{"docker":{"Host":"tcp://remote:2375","SkipTLSVerify":false}}}',
    b'{"Name":"desktop-linux","Metadata":{"Description":"x"},"Endpoints":{"docker":{"Host":"npipe:////./pipe/dockerDesktopLinuxEngine","SkipTLSVerify":0}}}',
    b'{"Name":"desktop-linux","Metadata":{"Description":"x"},"Endpoints":{"docker":{"Host":"npipe:////./pipe/dockerDesktopLinuxEngine","SkipTLSVerify":false}},"extra":true}',
    b'{"Name":"other","Metadata":{"Description":"x"},"Endpoints":{"docker":{"Host":"npipe:////./pipe/dockerDesktopLinuxEngine","SkipTLSVerify":false}}}',
])
def test_context_substitution_refused(raw):
    with pytest.raises(ValueError):
        client._verify_context(raw)


@pytest.mark.parametrize("bundle", ["client"], indirect=True)
def test_client_drift_blocks_begin_without_intent(bundle, tmp_path):
    c, _, _ = bundle
    c.client.executable.write_bytes(b"changed")
    with pytest.raises(ValueError, match="terminal refusal"):
        c.begin("review", TICK, preflight=preflight(TICK))
    state = intent.inspect_journal(tmp_path / "integrated.db", c.plan, IDENTITY, 0, c.client.digest, "2"*64)
    assert state["records"] == 0


@pytest.mark.parametrize("bundle", ["client"], indirect=True)
def test_client_drift_after_create_intent_retains_uncertainty(bundle, tmp_path):
    c, e, _ = bundle
    c.begin("review", TICK, preflight=preflight(TICK))
    c.finish("review", e["review"], 2*TICK)
    c.begin("create", 3*TICK, preflight=preflight(3*TICK))
    c.client.metadata_path.write_bytes(b"changed")
    with pytest.raises(ValueError, match="terminal refusal"):
        c.finish("create", e["create"], 4*TICK, sample=sample(4*TICK, "create", 0))
    state = intent.inspect_journal(tmp_path / "integrated.db", c.plan, IDENTITY, 0, c.client.digest, "2"*64)
    assert state["uncertain_operation"] == "create" and state["container"] is None
    assert c.interrupted.container_id is None


def test_recognized_runtime_metadata_is_observed_but_blocks_binding(tmp_path):
    exe = tmp_path / "docker.exe"
    exe.write_bytes(b"client")
    raw = json.dumps({"Name": client.CONTEXT,
                      "Metadata": {"Description": "fixture", "GODEBUG": "x509negativeserial=1",
                                   "otel": {"OTEL_EXPORTER_OTLP_ENDPOINT": "fictional-endpoint"}},
                      "Endpoints": {"docker": {"Host": client.ENDPOINT, "SkipTLSVerify": False}}}).encode()
    binding = client.ClientBinding(exe, tmp_path / "cfg", hashlib.sha256(exe.read_bytes()).hexdigest(),
                                   hashlib.sha256(raw).hexdigest())
    binding.metadata_path.parent.mkdir(parents=True)
    binding.metadata_path.write_bytes(raw)
    result = binding.verify()
    assert result["runtime_metadata_present"] and not result["execution_authorized"]
    assert "fictional-endpoint" not in str(result)
    with pytest.raises(ValueError, match="isolation review"):
        binding.verify_fixture_binding()
