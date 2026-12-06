"""Locked transport source and offline Docker inspect-shape validation."""
from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
import sys
import threading
import time
from dataclasses import dataclass
from pathlib import Path

from scripts import prepare_b06_direct_image as direct
from scripts import prepare_b06_direct_job as job
from scripts.prepare_b06_direct_transfer import MAX_ARCHIVE, verify_archive

MAX_INSPECT = 256 * 1024
MAX_STDERR = 64 * 1024
BASE_CONFIG = "85ce4c600e8721508cc659765cd58560e8174678ea504d6f7120a4b04b031578"


@dataclass(frozen=True)
class ProcessResult:
    stdout: bytes
    stderr: bytes
    exit_code: int
    job_drain_initial_active: int = 0
    job_drain_ns: int = 0
    process_id: int = 0
    cleanup_verified: bool = False


class TransportRefusal(RuntimeError):
    """Fixed bounded transport diagnostic; never an acceptance result."""

    def __init__(
        self,
        message: str,
        *,
        process_id: int | None = None,
        cleanup_verified: bool = False,
        failure_code: str = "bounded_transport_failed",
        termination_attempted: bool = False,
    ):
        super().__init__(message)
        self.process_id = process_id
        self.cleanup_verified = cleanup_verified
        self.failure_code = failure_code
        self.termination_attempted = termination_attempted


class _ExclusiveExport:
    """Fixed caller-owned stream; keep partial evidence on any failure."""

    def __init__(self, path: Path, limit: int):
        if type(limit) is not int or not 0 < limit <= direct.OUTPUT_MAX:
            raise ValueError("export byte bound")
        self.limit = limit
        self.count = 0
        self.digest = hashlib.sha256()
        self.stream = path.open("xb")

    def append(self, data: bytes):
        if self.count + len(data) > self.limit:
            raise ValueError("export byte cap exceeded")
        if self.stream.write(data) != len(data):
            raise OSError("short export write")
        self.digest.update(data)
        self.count += len(data)

    def finish(self):
        if self.count == 0:
            raise ValueError("empty export")
        self.stream.flush()
        os.fsync(self.stream.fileno())
        return {"bytes": self.count, "sha256": self.digest.hexdigest(),
                "actual_image_exported": False, "execution_authorized": False}


def _bounded_process(
    argv: tuple[str, ...],
    data: bytes,
    *,
    seconds: float,
    stdout_limit: int,
    export: _ExclusiveExport | None = None,
    cwd=None,
    env=None,
    direct_launch=False,
    await_job_exit=False,
    absolute_deadline_ns: int | None = None,
    cleanup_timeout_seconds: float = 5,
    pipe_join_seconds: float = 1,
) -> ProcessResult:
    """Private primitive: fixed callers only; bounded pipes, no shell.

    On Windows, contains released worker descendants in a private job.
    External services and non-Windows descendants are not covered.
    """
    if (
        type(data) is not bytes
        or len(data) > MAX_ARCHIVE
        or type(seconds) not in (int, float)
        or not 0 < seconds <= 300
        or type(stdout_limit) is not int
        or not 0 < stdout_limit <= direct.OUTPUT_MAX
        or type(cleanup_timeout_seconds) not in (int, float)
        or not 0 < cleanup_timeout_seconds <= 5
        or type(pipe_join_seconds) not in (int, float)
        or not 0 < pipe_join_seconds <= 1
    ):
        raise ValueError("transport bounds")
    if type(await_job_exit) is not bool or (await_job_exit and not direct_launch):
        raise ValueError("job drain requires direct launch")
    start_ns = time.monotonic_ns()
    if absolute_deadline_ns is None:
        deadline_ns = start_ns + int(seconds * 1e9)
    elif (
        type(absolute_deadline_ns) is not int
        or absolute_deadline_ns <= start_ns
        or absolute_deadline_ns > start_ns + int(seconds * 1e9)
    ):
        raise ValueError("absolute transport deadline")
    else:
        deadline_ns = absolute_deadline_ns
    deadline = deadline_ns / 1e9
    owned_job = None
    if os.name == "nt":
        launch = job.launch_suspended if direct_launch else job.launch
        child, owned_job = launch(argv, deadline_ns, cwd=cwd, env=env)
    else:
        child = subprocess.Popen(argv, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                 shell=False, close_fds=True, cwd=cwd, env=env)
    assert child.stdin is not None and child.stdout is not None and child.stderr is not None
    output = bytearray(); errors = bytearray()
    failed = threading.Event()
    failures = []

    def drain(stream, buffer, limit):
        try:
            while chunk := stream.read1(65536):
                if export is not None and stream is child.stdout:
                    export.append(chunk)
                    continue
                if len(buffer) + len(chunk) > limit:
                    failures.append("output bound exceeded")
                    failed.set()
                    return
                buffer.extend(chunk)
        except (OSError, ValueError):
            failures.append("pipe read or export write failed")
            failed.set()
        finally:
            stream.close()

    def feed():
        try:
            child.stdin.write(data)
            child.stdin.flush()
        except (OSError, ValueError):
            failures.append("stdin transfer interrupted")
            failed.set()
        finally:
            try:
                child.stdin.close()
            except OSError:
                failed.set()

    threads = [threading.Thread(target=drain, args=(child.stdout, output, stdout_limit), daemon=True),
               threading.Thread(target=drain, args=(child.stderr, errors, MAX_STDERR), daemon=True),
               threading.Thread(target=feed, daemon=True)]
    reason = None
    diagnostic = ""
    drain_started = None
    drain_initial_active = 0
    drain_ns = 0
    drain_members = ""
    termination_attempted = False
    try:
        for thread in threads:
            thread.start()
        while True:
            if failed.is_set():
                reason = "bounded transport failed"
                break
            if time.monotonic() >= deadline:
                reason = "transport deadline exceeded"
                break
            if child.poll() is not None and not any(t.is_alive() for t in threads):
                if failed.is_set():
                    reason = "bounded transport failed"
                    break
                if await_job_exit and child.returncode != 0:
                    reason = "child failed; no retry"
                    break
                if await_job_exit and owned_job is not None:
                    active = owned_job.active()
                    if active == 0:
                        if drain_started is not None:
                            drain_ns = time.monotonic_ns() - drain_started
                        break
                    if drain_started is None:
                        drain_started = time.monotonic_ns()
                        drain_initial_active = active
                        try:
                            drain_members = owned_job.refusal_members(
                                min(deadline_ns, drain_started + 50_000_000))
                        except Exception:  # noqa: BLE001 - diagnostic only
                            drain_members = "unavailable"
                else:
                    break
            failed.wait(max(0, min(0.01, deadline - time.monotonic())))
    finally:
        try:
            if owned_job is not None:
                active = owned_job.active()
                if active:
                    reason = reason or "unexpected surviving job processes"
                    try:
                        members = owned_job.refusal_members(
                            min(deadline_ns, time.monotonic_ns() + 50_000_000)
                        )
                    except Exception:  # noqa: BLE001 - diagnostics cannot bypass termination
                        members = "unavailable"
                    role = "direct_pid" if direct_launch else "bootstrap"
                    diagnostic = f"; active={active}; members={members}; {role}={child.pid}"
                    termination_attempted = True
                    owned_job.terminate()
                if owned_job.active() != 0:
                    raise RuntimeError("job cleanup uncertain; no retry")
                if drain_started is not None and reason is not None:
                    diagnostic += (
                        f"; drain_initial={drain_initial_active}; "
                        f"drain_members={drain_members}"
                    )
                if diagnostic:
                    diagnostic += "; cleanup=empty"
            elif child.poll() is None:
                termination_attempted = True
                child.kill()
        finally:
            try:
                if owned_job is not None:
                    owned_job.close()
                child.wait(timeout=cleanup_timeout_seconds)
                for thread in threads:
                    if thread.ident is not None:
                        thread.join(timeout=pipe_join_seconds)
            finally:
                if direct_launch and os.name == "nt":
                    child.close_handle()
    cleanup_verified = child.poll() is not None
    if any(t.is_alive() for t in threads):
        cleanup_verified = False
        raise RuntimeError("pipe ownership unresolved; no retry")
    if not cleanup_verified:
        raise RuntimeError("process cleanup uncertain; no retry")
    if reason is not None or failures:
        name = Path(argv[0]).name
        if not re.fullmatch(r"[A-Za-z0-9_.-]{1,48}", name):
            name = "unknown"
        if any("output bound exceeded" in failure for failure in failures):
            failure_code = "helper_response_oversized"
        elif reason == "transport deadline exceeded":
            failure_code = "helper_wait_deadline_expired"
        elif child.returncode not in (None, 0):
            failure_code = "helper_exited_unexpectedly"
        else:
            failure_code = "helper_transport_failed"
        raise TransportRefusal(
            f"{reason or 'transport failed; no retry'}; exe={name}{diagnostic}",
            process_id=child.pid,
            cleanup_verified=cleanup_verified,
            failure_code=failure_code,
            termination_attempted=termination_attempted,
        )
    if time.monotonic() >= deadline:
        raise TransportRefusal(
            "transport deadline exceeded; late response refused",
            process_id=child.pid,
            cleanup_verified=cleanup_verified,
            failure_code="helper_wait_deadline_expired",
            termination_attempted=termination_attempted,
        )
    if child.returncode != 0:
        raise TransportRefusal(
            "child failed; no retry",
            process_id=child.pid,
            cleanup_verified=cleanup_verified,
            failure_code="helper_exited_unexpectedly",
            termination_attempted=termination_attempted,
        )
    return ProcessResult(bytes(output), bytes(errors), child.returncode,
                         drain_initial_active, drain_ns, child.pid, cleanup_verified)


_FIXTURES = {
    "echo": "import sys;sys.stdout.buffer.write(sys.stdin.buffer.read())",
    "timeout": "import time;time.sleep(30)",
    "stdout": "import sys;sys.stdout.buffer.write(b'x'*131072)",
    "stderr": "import sys;sys.stderr.buffer.write(b'x'*131072)",
    "failure": "raise SystemExit(7)",
}


def run_fixture(mode: str, data: bytes = b"") -> ProcessResult:
    """Only fixed local Python fixture programs, never Docker."""
    if type(mode) is not str or mode not in _FIXTURES or type(data) is not bytes or len(data) > 4096:
        raise ValueError("invalid fixture")
    return _bounded_process((sys.executable, "-I", "-B", "-c", _FIXTURES[mode]), data,
                            seconds=0.25 if mode == "timeout" else 5, stdout_limit=65536)


_EXPORT_FIXTURES = {
    "complete": "import sys;[sys.stdout.buffer.write(b'x'*65536) for _ in range(16)]",
    "overflow": "import sys;[sys.stdout.buffer.write(b'x'*65536) for _ in range(32)]",
    "interrupted": "import sys;sys.stdout.buffer.write(b'x'*65536);sys.stdout.flush();raise SystemExit(7)",
    "timeout": "import sys,time;sys.stdout.buffer.write(b'x'*65536);sys.stdout.flush();time.sleep(30)",
    "empty": "pass",
}


def export_fixture(mode: str, directory: Path):
    """Only fixed invented bytes; no Docker command or image export."""
    if type(mode) is not str or mode not in _EXPORT_FIXTURES:
        raise ValueError("unknown export fixture")
    if not isinstance(directory, Path) or not directory.is_dir():
        raise ValueError("fixture directory required")
    target = directory / "fictional-export.partial"
    sink = _ExclusiveExport(target, 1024 * 1024)
    try:
        result = _bounded_process((sys.executable, "-I", "-B", "-c", _EXPORT_FIXTURES[mode]), b"",
                                  seconds=0.5 if mode == "timeout" else 5,
                                  stdout_limit=sink.limit, export=sink)
        if result.stdout or result.stderr:
            raise ValueError("unexpected export process output")
        return sink.finish()
    finally:
        sink.stream.close()


def _assert_live_disabled():
    raise RuntimeError("B-06 live Docker transport disabled")


def dispatch_locked(plan: direct.Plan, step: str, container_id: str | None = None, *, data: bytes = b""):
    """Source-only fixed command dispatcher. No authorization switch exists."""
    _assert_live_disabled()
    argv = direct.command_for(plan, step, container_id)
    if step != "transfer" and data:
        raise ValueError("unexpected input bytes")
    # Reviewed absolute executable, protected Docker client context, deadline
    # continuity, container reconciliation and disk quota are not integrated.
    raise RuntimeError("live transport prerequisites not integrated")
    return _bounded_process(argv, data, seconds=plan.duration_seconds,
                            stdout_limit=MAX_ARCHIVE if step.startswith("readback_") else MAX_INSPECT)


def _strict_json(raw: bytes):
    if type(raw) is not bytes or not 0 < len(raw) <= MAX_INSPECT:
        raise ValueError("inspection size bound")

    def unique(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError("duplicate inspection key")
            result[key] = value
        return result

    try:
        value = json.loads(raw.decode("utf-8"), object_pairs_hook=unique,
                           parse_constant=lambda _: (_ for _ in ()).throw(ValueError("invalid JSON constant")))
    except (UnicodeError, RecursionError) as exc:
        raise ValueError("invalid inspection JSON") from exc
    if type(value) is not list or len(value) != 1 or type(value[0]) is not dict:
        raise ValueError("exact single inspection required")
    return value[0]


def verify_base_config(raw: bytes) -> tuple[tuple[str, ...], tuple[str, ...]]:
    """Bind comparison inputs to the acquired exact OCI configuration bytes."""
    if type(raw) is not bytes or not 0 < len(raw) <= MAX_INSPECT or hashlib.sha256(raw).hexdigest() != BASE_CONFIG:
        raise ValueError("base configuration digest mismatch")
    obj = _strict_json(b"[" + raw + b"]")
    _fields(obj, {"os": "linux", "architecture": "amd64"})
    config = obj.get("config")
    _fields(config, {"Cmd": ["python3"]})
    if set(config) != {"Cmd", "Env"} or type(config["Env"]) is not list:
        raise ValueError("unexpected base configuration")
    env = tuple(config["Env"])
    _environment({"Env": list(env + direct.ENV)}, env)
    root = obj.get("rootfs")
    if type(root) is not dict or root.get("type") != "layers" or type(root.get("diff_ids")) is not list or len(root["diff_ids"]) != 4:
        raise ValueError("invalid base rootfs")
    layers = tuple(root["diff_ids"])
    for layer in layers:
        if type(layer) is not str or not layer.startswith("sha256:"):
            raise ValueError("invalid base layer identity")
        direct._hex(layer[7:], 64)
    return env, layers


def _equal(actual, expected, label):
    if type(actual) is not type(expected) or actual != expected:
        raise ValueError("inspection mismatch: " + label)


def _fields(record, fields):
    if type(record) is not dict:
        raise ValueError("invalid inspection object")
    for key, expected in fields.items():
        if key not in record:
            raise ValueError("missing inspection field: " + key)
        _equal(record[key], expected, key)


def _empty_fields(record, names):
    for name in names:
        if name not in record or record[name] not in (None, [], {}):
            raise ValueError("nonempty or missing field: " + name)


def _environment(config, approved_base_env: tuple[str, ...]):
    # The caller must separately authenticate this base environment from the
    # exact admitted OCI config. This validator cannot establish its custody.
    if type(approved_base_env) is not tuple or len(approved_base_env) > 32:
        raise ValueError("invalid base environment")
    allowed_base = {"PATH", "LANG", "GPG_KEY", "PYTHON_VERSION", "PYTHON_SHA256"}
    expected = {}
    for item in approved_base_env:
        if type(item) is not str or len(item) > 2048 or "=" not in item:
            raise ValueError("invalid base environment value")
        key, value = item.split("=", 1)
        if key not in allowed_base or key in expected:
            raise ValueError("unexpected base environment key")
        expected[key] = value
    if set(expected) != allowed_base or expected["PYTHON_VERSION"] != "3.11.18":
        raise ValueError("incomplete base environment")
    for item in direct.ENV:
        key, value = item.split("=", 1)
        expected[key] = value
    observed = config.get("Env")
    if type(observed) is not list or len(observed) != len(expected) or any(type(x) is not str for x in observed):
        raise ValueError("environment inventory mismatch")
    if set(observed) != {key + "=" + value for key, value in expected.items()}:
        raise ValueError("environment values mismatch")


def inspect_preparation(raw: bytes, plan: direct.Plan, cid: str, base_config: bytes):
    approved_base_env, _ = verify_base_config(base_config)
    direct.validate_plan(plan)
    direct._hex(cid, 64)
    obj = _strict_json(raw)
    _fields(obj, {"Id": cid, "Image": direct.BASE, "Name": "/" + plan.name, "Mounts": []})
    _fields(obj.get("State"), {"Status": "created", "Running": False, "Paused": False,
                              "Restarting": False, "OOMKilled": False, "Dead": False})
    host = obj.get("HostConfig")
    _fields(host, {"NetworkMode": "none", "Privileged": False, "IpcMode": "private",
                   "CgroupnsMode": "private", "PidMode": "", "CapDrop": ["ALL"],
                   "SecurityOpt": ["no-new-privileges"], "Memory": direct.PREP_MEMORY,
                   "MemorySwap": direct.PREP_MEMORY, "NanoCpus": 2000000000,
                   "PidsLimit": 64, "PublishAllPorts": False, "ReadonlyRootfs": False,
                   "Runtime": "runc", "AutoRemove": False})
    _empty_fields(host, ("Binds", "Mounts", "VolumesFrom", "Devices", "DeviceRequests", "DeviceCgroupRules",
                         "PortBindings", "CapAdd", "ExtraHosts", "Links", "Dns", "DnsSearch", "DnsOptions", "Tmpfs"))
    _fields(host.get("RestartPolicy"), {"Name": "no", "MaximumRetryCount": 0})
    _fields(host.get("LogConfig"), {"Type": "local", "Config": {"max-size": "1m", "max-file": "2"}})
    config = obj.get("Config")
    _fields(config, {"User": "0:0", "WorkingDir": "/app", "Entrypoint": ["/usr/local/bin/python"],
                     "Cmd": ["-I", "-B", "-c", direct.INSTALLER], "Tty": False, "OpenStdin": False})
    _empty_fields(config, ("Volumes", "ExposedPorts", "Healthcheck"))
    _environment(config, approved_base_env)
    network_settings = obj.get("NetworkSettings")
    if type(network_settings) is not dict:
        raise ValueError("invalid network settings")
    networks = network_settings.get("Networks")
    if type(networks) is not dict or set(networks) != {"none"}:
        raise ValueError("network membership mismatch")
    _fields(networks["none"], {"IPAddress": "", "GlobalIPv6Address": "", "Gateway": "", "IPv6Gateway": ""})
    return {"inspection_shape_matches": True, "container_id": cid, "actual_enforcement_verified": False,
            "execution_authorized": False}


def inspect_image(raw: bytes, plan: direct.Plan, iid: str, base_config: bytes):
    approved_base_env, base_layers = verify_base_config(base_config)
    direct.validate_plan(plan)
    if type(iid) is not str or not iid.startswith("sha256:") or iid == direct.BASE:
        raise ValueError("invalid derived image identity")
    direct._hex(iid[7:], 64)
    if type(base_layers) is not tuple or len(base_layers) != 4:
        raise ValueError("base layer inventory required")
    for layer in base_layers:
        if type(layer) is not str or not layer.startswith("sha256:"):
            raise ValueError("invalid layer digest")
        direct._hex(layer[7:], 64)
    obj = _strict_json(raw)
    _fields(obj, {"Id": iid, "Os": "linux", "Architecture": "amd64", "RepoTags": [plan.tag]})
    if type(obj.get("Size")) is not int or not 0 < obj["Size"] <= plan.output_max_bytes:
        raise ValueError("image size bound")
    config = obj.get("Config")
    _fields(config, {"User": "10001:10001", "WorkingDir": "/app",
                     "Entrypoint": ["python", "-m", "scripts.prepare_b06_qualification"]})
    _empty_fields(config, ("Cmd", "Volumes", "ExposedPorts", "Healthcheck"))
    _environment(config, approved_base_env)
    root = obj.get("RootFS")
    if type(root) is not dict or root.get("Type") != "layers":
        raise ValueError("invalid rootfs")
    layers = root.get("Layers")
    if type(layers) is not list or len(layers) != 5 or tuple(layers[:4]) != base_layers:
        raise ValueError("derived layer ancestry mismatch")
    if type(layers[-1]) is not str or not layers[-1].startswith("sha256:") or layers[-1] in base_layers:
        raise ValueError("invalid new layer")
    direct._hex(layers[-1][7:], 64)
    return {"inspection_shape_matches": True, "image_id": iid, "layer_ancestry_matches": True,
            "contents_verified": False, "artifact_admission": False, "execution_authorized": False}


def verify_final_source(data: bytes, expected: dict[str, dict[str, object]]):
    return verify_archive(data, {name: row for name, row in expected.items() if name.startswith("app/")})
