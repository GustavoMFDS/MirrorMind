"""Fixed child-process fixtures and fictional inspection JSON only."""
import hashlib
import json
import sys
import time

import pytest

from scripts import prepare_b06_direct_executor as executor
from scripts import prepare_b06_direct_image as direct

CID = "c" * 64
IID = "sha256:" + "d" * 64
BASE_ENV = ("PATH=/usr/local/bin:/usr/bin:/bin", "LANG=C.UTF-8", "GPG_KEY=fixture",
            "PYTHON_VERSION=3.11.18", "PYTHON_SHA256=fixture")
LAYERS = tuple("sha256:" + x * 64 for x in "1234")


BASE_CONFIG = json.dumps({"os": "linux", "architecture": "amd64", "config": {"Cmd": ["python3"],
                          "Env": list(BASE_ENV)}, "rootfs": {"type": "layers", "diff_ids": list(LAYERS)}}).encode()


@pytest.fixture(autouse=True)
def bind_fictional_base(monkeypatch):
    monkeypatch.setattr(executor, "BASE_CONFIG", hashlib.sha256(BASE_CONFIG).hexdigest())


def test_base_config_exact_bytes():
    assert executor.verify_base_config(BASE_CONFIG) == (BASE_ENV, LAYERS)
    with pytest.raises(ValueError, match="digest mismatch"):
        executor.verify_base_config(BASE_CONFIG + b" ")


def plan():
    return direct.make_plan("a" * 40, "b" * 32)


def encoded(record):
    return json.dumps([record]).encode()


def container():
    return {"Id": CID, "Image": direct.BASE, "Name": "/" + plan().name, "Mounts": [],
            "State": {"Status": "created", "Running": False, "Paused": False, "Restarting": False,
                      "OOMKilled": False, "Dead": False},
            "HostConfig": {"NetworkMode": "none", "Privileged": False, "IpcMode": "private",
                           "CgroupnsMode": "private", "PidMode": "", "CapDrop": ["ALL"],
                           "SecurityOpt": ["no-new-privileges"], "Memory": direct.PREP_MEMORY,
                           "MemorySwap": direct.PREP_MEMORY, "NanoCpus": 2000000000,
                           "PidsLimit": 64, "PublishAllPorts": False, "ReadonlyRootfs": False,
                           "Runtime": "runc", "AutoRemove": False,
                           **dict.fromkeys(("Binds", "Mounts", "VolumesFrom", "Devices", "DeviceRequests",
                                            "DeviceCgroupRules", "PortBindings", "CapAdd", "ExtraHosts",
                                            "Links", "Dns", "DnsSearch", "DnsOptions", "Tmpfs")),
                           "RestartPolicy": {"Name": "no", "MaximumRetryCount": 0},
                           "LogConfig": {"Type": "local", "Config": {"max-size": "1m", "max-file": "2"}}},
            "Config": {"User": "0:0", "WorkingDir": "/app", "Entrypoint": ["/usr/local/bin/python"],
                       "Cmd": ["-I", "-B", "-c", direct.INSTALLER], "Tty": False, "OpenStdin": False,
                       "Volumes": None, "ExposedPorts": None, "Healthcheck": None,
                       "Env": list(BASE_ENV + direct.ENV)},
            "NetworkSettings": {"Networks": {"none": dict.fromkeys(("IPAddress", "GlobalIPv6Address",
                                                                    "Gateway", "IPv6Gateway"), "")}}}


def image():
    return {"Id": IID, "Os": "linux", "Architecture": "amd64", "RepoTags": [plan().tag], "Size": 1000,
            "Config": {"User": "10001:10001", "WorkingDir": "/app", "Entrypoint": ["python", "-m",
                       "scripts.prepare_b06_qualification"], "Cmd": [], "Volumes": None,
                       "ExposedPorts": None, "Healthcheck": None, "Env": list(BASE_ENV + direct.ENV)},
            "RootFS": {"Type": "layers", "Layers": [*LAYERS, "sha256:" + "5" * 64]}}


def test_fixed_fixture_binary_echo():
    data = b"\x00\xff\r\n" * 32
    result = executor.run_fixture("echo", data)
    assert result.stdout == data and not result.stderr and result.exit_code == 0


def test_bounded_process_uses_absolute_deadline_and_reports_cleanup():
    payload = b"bounded helper request"
    response = executor._bounded_process(
        (sys.executable, "-I", "-B", "-c",
         "import sys;sys.stdout.buffer.write(sys.stdin.buffer.read())"),
        payload,
        seconds=3,
        absolute_deadline_ns=time.monotonic_ns() + 3_000_000_000,
        stdout_limit=4096,
    )
    assert response.stdout == payload
    assert response.process_id > 0
    assert response.cleanup_verified is True

    deadline_ns = time.monotonic_ns() + 1_000_000_000
    with pytest.raises(executor.TransportRefusal) as caught:
        executor._bounded_process(
            (sys.executable, "-I", "-B", "-c", "import time;time.sleep(30)"),
            b"",
            seconds=3,
            absolute_deadline_ns=deadline_ns,
            stdout_limit=4096,
            cleanup_timeout_seconds=1,
            pipe_join_seconds=0.1,
        )
    assert caught.value.failure_code == "helper_wait_deadline_expired"
    assert caught.value.process_id is not None
    assert caught.value.cleanup_verified is True


@pytest.mark.parametrize("mode", ["timeout", "stdout", "stderr", "failure"])
def test_fixture_faults_refused(mode):
    with pytest.raises(RuntimeError):
        executor.run_fixture(mode)


def test_no_live_dispatch_or_arbitrary_fixture(monkeypatch):
    def forbidden(*args, **kwargs):
        pytest.fail("process launch forbidden")
    monkeypatch.setattr(executor.subprocess, "Popen", forbidden)
    with pytest.raises(RuntimeError, match="disabled"):
        executor.dispatch_locked(plan(), "create")
    with pytest.raises(ValueError):
        executor.run_fixture("docker")
    with pytest.raises(ValueError):
        executor.run_fixture("echo", b"a" * 4097)


def test_inspection_success_is_not_admission():
    result = executor.inspect_preparation(encoded(container()), plan(), CID, BASE_CONFIG)
    assert result["inspection_shape_matches"] and not result["actual_enforcement_verified"]
    result = executor.inspect_image(encoded(image()), plan(), IID, BASE_CONFIG)
    assert result["layer_ancestry_matches"] and not result["contents_verified"] and not result["artifact_admission"]


@pytest.mark.parametrize("section,key,value", [
    (None, "Id", "f" * 64), (None, "Image", IID), (None, "Mounts", ["foreign"]),
    ("State", "Running", True), ("HostConfig", "NetworkMode", "bridge"),
    ("HostConfig", "Memory", 0), ("HostConfig", "Privileged", 0),
    ("HostConfig", "Devices", ["foreign"]), ("HostConfig", "SecurityOpt", []),
    ("HostConfig", "PortBindings", {"80/tcp": []}), ("Config", "Entrypoint", ["sh"]),
    ("Config", "Env", [*BASE_ENV, *direct.ENV, "TOKEN=fixture"]),
    ("Config", "Env", [x for x in BASE_ENV + direct.ENV if x != "HTTP_PROXY="] + ["HTTP_PROXY=foreign"]),
    ("NetworkSettings", "Networks", {"bridge": {}}),
])
def test_container_mismatch_rejected(section, key, value):
    record = container()
    (record if section is None else record[section])[key] = value
    with pytest.raises(ValueError):
        executor.inspect_preparation(encoded(record), plan(), CID, BASE_CONFIG)


@pytest.mark.parametrize("section,key,value", [
    (None, "Id", direct.BASE), (None, "RepoTags", ["foreign"]), (None, "Size", direct.OUTPUT_MAX+1),
    ("Config", "User", "0:0"), ("Config", "Cmd", ["unexpected"]),
    ("Config", "Volumes", {"/data": {}}), ("Config", "Env", [*BASE_ENV, *direct.ENV, "SECRET=x"]),
    ("RootFS", "Layers", [*reversed(LAYERS), "sha256:" + "5" * 64]),
    ("RootFS", "Layers", [*LAYERS, LAYERS[0]]),
])
def test_image_mismatch_rejected(section, key, value):
    record = image()
    (record if section is None else record[section])[key] = value
    with pytest.raises(ValueError):
        executor.inspect_image(encoded(record), plan(), IID, BASE_CONFIG)


@pytest.mark.parametrize("raw", [b'[{"Id":1,"Id":2}]', b'[]', b'[{},{}]', b'[{"x":NaN}]', b'\xff',
                                  b'x' * (executor.MAX_INSPECT+1)])
def test_malformed_inspection_rejected(raw):
    with pytest.raises(ValueError):
        executor.inspect_preparation(raw, plan(), CID, BASE_CONFIG)



def test_streamed_export_fixture(tmp_path):
    report = executor.export_fixture("complete", tmp_path)
    data = (tmp_path / "fictional-export.partial").read_bytes()
    assert len(data) == report["bytes"] == 1024 * 1024
    assert hashlib.sha256(data).hexdigest() == report["sha256"]
    assert not report["actual_image_exported"] and not report["execution_authorized"]
    with pytest.raises(FileExistsError):
        executor.export_fixture("complete", tmp_path)
    assert (tmp_path / "fictional-export.partial").read_bytes() == data


@pytest.mark.parametrize("mode", ["overflow", "interrupted", "timeout", "empty"])
def test_streamed_export_partial_is_not_success(tmp_path, mode):
    with pytest.raises((ValueError, RuntimeError)):
        executor.export_fixture(mode, tmp_path)
    partial = tmp_path / "fictional-export.partial"
    assert partial.exists() and partial.stat().st_size <= 1024 * 1024
    with pytest.raises(FileExistsError):
        executor.export_fixture("complete", tmp_path)


def test_streamed_export_rejects_arbitrary_program(tmp_path, monkeypatch):
    def forbidden(*args, **kwargs):
        pytest.fail("unexpected process launch")
    monkeypatch.setattr(executor.subprocess, "Popen", forbidden)
    with pytest.raises(ValueError):
        executor.export_fixture("docker", tmp_path)
    assert not list(tmp_path.iterdir())
