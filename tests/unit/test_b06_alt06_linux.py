"""Linux parser and controlled-helper regressions; no host probes run."""
from __future__ import annotations

import errno
import io
import json
import os
import stat
import struct
import sys
import time
from pathlib import Path
from types import SimpleNamespace

import pytest

from scripts import prepare_b06_alt06_linux as linux
from scripts import run_b06_alt06_linux_smoke as linux_smoke


def _proc_stat(pid: int, command: str, start_ticks: int) -> str:
    fields = ["S"] + ["0"] * 18 + [str(start_ticks)]
    return f"{pid} ({command}) " + " ".join(fields)


def _acl(*entries: tuple[int, int, int]) -> bytes:
    return struct.pack("<I", 2) + b"".join(
        struct.pack("<HHI", tag, permissions, qualifier)
        for tag, permissions, qualifier in entries
    )


@pytest.mark.parametrize("reader", ["path", "descriptor"])
def test_linux_reader_rejects_bytes_returned_after_deadline(monkeypatch, reader):
    clock = [10]
    monkeypatch.setattr(linux, "time", SimpleNamespace(monotonic_ns=lambda: clock[0]))
    reads = []

    def delayed_read(fd, size):
        reads.append((fd, size))
        clock[0] = 101
        return b"late payload"

    fake_os = SimpleNamespace(
        O_RDONLY=1,
        O_CLOEXEC=2,
        O_NOFOLLOW=4,
        O_NONBLOCK=8,
        read=delayed_read,
        close=lambda _fd: None,
    )
    if reader == "path":
        fake_os.open = lambda *_args, **_kwargs: 17
        fake_os.fstat = lambda _fd: SimpleNamespace(st_mode=stat.S_IFREG)
        monkeypatch.setattr(linux, "os", fake_os)
        with pytest.raises(TimeoutError, match="deadline expired"):
            linux._read_text(Path("/synthetic/proc"), deadline_ns=100)
    else:
        monkeypatch.setattr(linux, "os", fake_os)
        with pytest.raises(TimeoutError, match="deadline expired"):
            linux._read_fd(17, deadline_ns=100)
    assert len(reads) == 1


@pytest.mark.parametrize("reader", ["procfs", "cgroup"])
def test_linux_virtual_file_reads_use_nonblocking_descriptors(monkeypatch, reader):
    fake_nonblocking = 0x8000
    opened = []
    reads = []
    fake_os = SimpleNamespace(
        O_RDONLY=1,
        O_CLOEXEC=2,
        O_NOFOLLOW=4,
        O_NONBLOCK=fake_nonblocking,
        open=lambda *args, **kwargs: (opened.append((args, kwargs)) or 17),
        fstat=lambda _fd: SimpleNamespace(st_mode=stat.S_IFREG),
        read=lambda _fd, _size: (reads.append(1) or b""),
        close=lambda _fd: None,
    )
    monkeypatch.setattr(linux, "os", fake_os)

    if reader == "procfs":
        assert linux._read_text(Path("/synthetic/proc/stat")) == ""
    else:
        assert linux._read_at(9, "cgroup.controllers") == ""

    assert len(opened) == 1
    assert opened[0][0][1] & fake_nonblocking
    assert reads == [1]


@pytest.mark.parametrize("mode", [stat.S_IFIFO, stat.S_IFCHR, stat.S_IFBLK])
def test_linux_text_reader_rejects_nonregular_path_before_read(monkeypatch, mode):
    opened = []
    reads = []
    fake_os = SimpleNamespace(
        O_RDONLY=1,
        O_CLOEXEC=2,
        O_NOFOLLOW=4,
        O_NONBLOCK=0x8000,
        open=lambda *args, **kwargs: (opened.append((args, kwargs)) or 17),
        fstat=lambda _fd: SimpleNamespace(st_mode=mode),
        read=lambda *_args: reads.append(1),
        close=lambda _fd: None,
    )
    monkeypatch.setattr(linux, "os", fake_os)

    with pytest.raises(ValueError, match="regular file"):
        linux._read_text(Path("/synthetic/proc/stat"))
    assert reads == []
    assert opened

def test_proc_stat_starttime_uses_final_parenthesis_and_field_22():
    raw = _proc_stat(321, "worker ) pool (blue)", 987654)
    assert linux.parse_proc_stat_starttime(raw, 321) == 987654


@pytest.mark.parametrize("raw,pid", [
    (_proc_stat(321, "worker", 55), 322),
    ("321 worker S " + " ".join(["0"] * 19), 321),
    (_proc_stat(321, "worker", 0), 321),
    (_proc_stat(321, "worker", 10**20), 321),
])
def test_proc_stat_starttime_rejects_pid_or_start_boundary(raw: str, pid: int):
    with pytest.raises(ValueError):
        linux.parse_proc_stat_starttime(raw, pid)


def test_mountinfo_decodes_paths_and_selects_most_specific_mount():
    raw = (
        "1 0 8:1 / / rw - ext4 /dev/root rw\n"
        "8 1 8:2 / /srv/alt\\040work rw - ext4 /dev/data rw\n"
        "9 8 8:3 / /srv/alt\\040work/run rw - ext4 /dev/run rw\n"
    )
    mounts = linux.parse_mountinfo(raw)
    selected = linux.mount_for_path(mounts, "/srv/alt work/run/output")
    assert (selected.mount_id, selected.device_major, selected.device_minor) == (9, 8, 3)


@pytest.mark.parametrize("raw", [
    ("1 0 8:1 / / rw - ext4 /dev/root rw\n"
     "1 0 8:2 / /data rw - ext4 /dev/data rw\n"),
    "not mountinfo",
    "1 0 8:1 / /bad\\077path rw - ext4 /dev/root rw\n",
    "1 0 12345678901:1 / /bad rw - ext4 /dev/root rw\n",
])
def test_mountinfo_rejects_duplicate_ids_and_malformed_escapes(raw: str):
    with pytest.raises(ValueError):
        linux.parse_mountinfo(raw)


def test_unified_cgroup_requires_one_safe_v2_membership():
    assert linux.parse_unified_cgroup("7:cpu:/legacy\n0::/user.slice/job-1\n") == (
        "/user.slice/job-1"
    )


@pytest.mark.parametrize("raw", [
    "2:cpu:/legacy\n",
    "0::/one\n0::/two\n",
    "0::/a/../b\n",
    "0::relative\n",
])
def test_unified_cgroup_rejects_v1_ambiguous_or_traversal(raw: str):
    with pytest.raises(ValueError):
        linux.parse_unified_cgroup(raw)


@pytest.mark.parametrize("raw", ["0::/a//b\n", "0::/a/\n"])
def test_unified_cgroup_rejects_noncanonical_paths(raw: str):
    with pytest.raises(ValueError, match="unsafe"):
        linux.parse_unified_cgroup(raw)


def test_cgroup_controller_list_is_sorted_and_bounded():
    assert linux.parse_cgroup_controllers("pids cpu memory\n") == (
        "cpu", "memory", "pids"
    )
    assert linux.parse_cgroup_controllers("\n") == ()


@pytest.mark.parametrize("raw", [
    "cpu cpu",
    "cpu+memory",
    "CPU",
    "controller_name_that_is_far_too_long_to_accept",
    "cpu\x00memory",
    "\N{SNOWMAN}",
])
def test_cgroup_controller_list_rejects_invalid_values(raw: str):
    with pytest.raises(ValueError):
        linux.parse_cgroup_controllers(raw)


def test_linux_smoke_blocks_other_platforms_before_host_probes(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
):
    monkeypatch.setattr(linux_smoke.sys, "platform", "win32")
    monkeypatch.setattr(
        linux_smoke.os,
        "geteuid",
        lambda: pytest.fail("non-Linux guard must run before identity probe"),
        raising=False,
    )

    assert linux_smoke.main() == 2
    report = json.loads(capsys.readouterr().out)
    assert report["result"] == "BLOCKED"
    assert report["reason_code"] == "linux_runtime_required"
    assert report["host_reads_performed"] is False


def test_linux_smoke_root_guard_records_identity_probe_only(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
):
    monkeypatch.setattr(linux_smoke.sys, "platform", "linux")
    monkeypatch.setattr(linux_smoke.os, "geteuid", lambda: 0, raising=False)

    assert linux_smoke.main() == 2
    report = json.loads(capsys.readouterr().out)
    assert report["result"] == "BLOCKED"
    assert report["reason_code"] == "unprivileged_invocation_required"
    assert report["host_reads_performed"] is True
    assert report["checks"] == {}


def test_cgroup_read_error_uses_redacted_attribute_and_errno_code(
    monkeypatch: pytest.MonkeyPatch,
):
    def deny_open(*args, **kwargs):
        raise PermissionError(errno.EACCES, "private path /home/runner/private")

    monkeypatch.setattr(linux.os, "open", deny_open)

    with pytest.raises(linux.LinuxCgroupObservationError) as caught:
        linux._read_at(7, "memory.current")

    assert caught.value.reason_code == "cgroup_attribute_memory.current_EACCES"
    assert str(caught.value) == "Linux cgroup observation failed closed"
    assert "private" not in str(caught.value)


def test_cgroup_observer_classifies_parser_rejection_without_raw_details(
    monkeypatch: pytest.MonkeyPatch,
):
    monkeypatch.setattr(linux, "require_linux", lambda _platform: None)
    monkeypatch.setattr(linux, "_namespace_ref", lambda *_args, **_kwargs: "same-namespace")
    monkeypatch.setattr(linux, "_proc_starttime", lambda *_args, **_kwargs: 123)
    monkeypatch.setattr(linux, "_read_text", lambda *_args, **_kwargs: "private malformed data")
    monkeypatch.setattr(linux.time, "monotonic_ns", lambda: 1)

    observer = linux.LinuxCgroupV2Observer(target_pid=123)
    with pytest.raises(linux.LinuxCgroupObservationError) as caught:
        observer.observe(deadline_ns=10)

    assert caught.value.reason_code == "cgroup_membership_before_invalid"
    assert str(caught.value) == "Linux cgroup observation failed closed"
    assert "private" not in str(caught.value)


def test_linux_smoke_reports_safe_cgroup_failure_stage(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
):
    monkeypatch.setattr(linux_smoke.sys, "platform", "linux")
    monkeypatch.setattr(linux_smoke.os, "geteuid", lambda: 1001, raising=False)
    monkeypatch.setattr(linux_smoke.Path, "is_file", lambda _path: True)
    class IdentityProvider:
        def __init__(self, **_kwargs):
            pass

        def identify(self, _deadline):
            return True

    monkeypatch.setattr(
        linux_smoke, "LinuxProcfsIdentityProvider", IdentityProvider
    )

    def fail_cgroup(_self, _deadline):
        raise linux.LinuxCgroupObservationError(
            "cgroup_attribute_memory.current_EACCES"
        )

    monkeypatch.setattr(linux_smoke.LinuxCgroupV2Observer, "observe", fail_cgroup)

    report, exit_code = linux_smoke._collect_observations(
        time.monotonic_ns() + 1_000_000_000
    )
    output = json.dumps(report)
    assert report["reason_code"] == "read_only_observer_unavailable"
    assert exit_code == 2
    assert report["failure_stage"] == "cgroup_v2_observation"
    assert report["failure_code"] == "cgroup_attribute_memory.current_EACCES"
    assert "private" not in output
    assert "/home/runner" not in output


def test_cgroup_counters_parse_limits_without_claiming_enforcement():
    assert linux._parse_cpu_max("200000 100000\n") == (200000, 100000)
    assert linux._parse_cpu_max("max 100000\n") == (None, 100000)
    assert linux._parse_key_values("usage_usec 123\nuser_usec 90\n") == {
        "usage_usec": 123,
        "user_usec": 90,
    }


def test_cgroup_stats_accept_namespaced_kernel_keys_and_reject_bad_names():
    assert linux._parse_key_values(
        "usage_usec 123\ncore_sched.force_idle_usec 7\n"
    ) == {
        "usage_usec": 123,
        "core_sched.force_idle_usec": 7,
    }

    for raw in (
        ".usage_usec 1",
        "usage_usec. 1",
        "core_sched..force_idle_usec 1",
        "core_sched.force_idle_usec.extra 1",
    ):
        with pytest.raises(ValueError):
            linux._parse_key_values(raw)


@pytest.mark.parametrize("raw", [
    "0 100000",
    "0 0",
    "max 0",
    "1 100000 trailing",
])
def test_cgroup_cpu_limit_rejects_invalid_or_zero_period(raw: str):
    with pytest.raises(ValueError):
        linux._parse_cpu_max(raw)


@pytest.mark.parametrize("raw", [
    "usage_usec 1\nusage_usec 2\n",
    "usage_usec -1\n",
    "usage_usec 999999999999999999999\n",
])
def test_cgroup_key_values_reject_duplicates_and_overflow(raw: str):
    with pytest.raises(ValueError):
        linux._parse_key_values(raw)


def test_posix_acl_xattr_decodes_base_acl_and_named_entry_mask():
    raw = _acl(
        (0x01, 6, 0xFFFFFFFF),
        (0x02, 4, 1001),
        (0x04, 4, 0xFFFFFFFF),
        (0x10, 4, 0xFFFFFFFF),
        (0x20, 0, 0xFFFFFFFF),
    )
    decoded = linux.decode_posix_acl_xattr(raw)
    assert [(entry.tag, entry.qualifier, entry.permissions) for entry in decoded] == [
        ("user_obj", None, "rw-"),
        ("user", "1001", "r--"),
        ("group_obj", None, "r--"),
        ("mask", None, "r--"),
        ("other", None, "---"),
    ]
    linux._validate_acl_mode(decoded, 0o640)
    with pytest.raises(ValueError, match="disagree"):
        linux._validate_acl_mode(decoded, 0o660)


@pytest.mark.parametrize("raw", [
    b"",
    struct.pack("<I", 9) + struct.pack("<HHI", 1, 6, 0xFFFFFFFF),
    _acl((0x01, 6, 0xFFFFFFFF), (0x02, 6, 1001),
         (0x04, 4, 0xFFFFFFFF), (0x20, 0, 0xFFFFFFFF)),
    _acl((0x04, 4, 0xFFFFFFFF), (0x01, 6, 0xFFFFFFFF),
         (0x20, 0, 0xFFFFFFFF)),
])
def test_posix_acl_xattr_rejects_invalid_version_mask_and_order(raw: bytes):
    with pytest.raises(ValueError):
        linux.decode_posix_acl_xattr(raw)


def test_live_adapter_platform_guard_fails_closed_off_linux():
    linux.require_linux("linux")
    with pytest.raises(RuntimeError, match="requires Linux"):
        linux.require_linux("win32")


def test_live_adapter_paths_reject_traversal_before_open():
    with pytest.raises(ValueError, match="traversal"):
        linux._absolute_components("/srv/work/../escape")
    with pytest.raises(ValueError, match="canonical"):
        linux._absolute_components("/srv//work")


def test_linux_file_observer_uses_nonblocking_open_before_type_check(monkeypatch):
    opened = []
    closed = []
    fake_os = SimpleNamespace(
        O_RDONLY=1, O_CLOEXEC=2, O_NOFOLLOW=4, O_NONBLOCK=8, close=closed.append,
    )
    mount = SimpleNamespace(mount_id=1, device_major=0, device_minor=1)
    monkeypatch.setattr(linux, "os", fake_os)
    monkeypatch.setattr(linux, "require_linux", lambda _platform: None)
    monkeypatch.setattr(linux, "_absolute_components", lambda _path: ("tmp", "candidate"))
    monkeypatch.setattr(linux, "_read_text", lambda *_args, **_kwargs: "synthetic mounts")
    monkeypatch.setattr(linux, "parse_mountinfo", lambda _raw: (mount,))
    monkeypatch.setattr(linux, "mount_for_path", lambda *_args: mount)
    monkeypatch.setattr(linux, "_open_directory", lambda *_args, **_kwargs: 20)

    def open_at(_directory_fd, _name, flags, **_kwargs):
        opened.append(flags)
        return 21

    monkeypatch.setattr(linux, "_open_at", open_at)
    monkeypatch.setattr(
        linux, "_fstat",
        lambda *_args, **_kwargs: SimpleNamespace(st_mode=stat.S_IFIFO, st_size=0),
    )

    with pytest.raises(RuntimeError, match="file observation failed closed"):
        linux.observe_regular_file("/tmp/candidate", deadline_ns=2**63 - 1)

    assert opened == [1 | 2 | 4 | 8]
    assert closed == [21, 20]


_SUPERVISOR_FIXTURE = r"""
import json, os, sys, time
request = json.loads(sys.stdin.buffer.read(4097))
mode = sys.argv[1]
if mode == "late":
    time.sleep(0.35)
elif mode == "silent":
    time.sleep(60)
elif mode == "exit":
    raise SystemExit(9)
report = {
    "schema_version": 1,
    "scope": "read_only_linux_adapter_smoke",
    "result": "PASS_READ_ONLY_PREFLIGHT",
    "checks": {
        "procfs_available": True,
        "identity_observation": True,
        "cgroup_v2_membership_stable": True,
        "cgroup_hierarchy_depth": 0,
        "available_controllers": ["cpu", "memory", "pids"],
        "required_controllers_available": {"cpu": True, "memory": True, "pids": True},
        "filesystem_capacity_bytes": {"total": 1, "used": 0, "available": 1},
        "smoke_script_metadata": {"readable_regular_file": True, "size_bytes": 1},
        "path_permissions": {
            "components_observed": 1,
            "access_acl_components": 0,
            "default_acl_components": 0,
            "group_or_other_writable_components": 0,
            "trust_decision": "not_made",
        },
    },
    "operational_controls": {
        "event_collection": "not_implemented",
        "resource_enforcement": "not_verified",
        "process_containment": "not_verified",
        "independent_anchor": "not_configured",
        "operational_acceptance": "not_run",
    },
    "host_reads_performed": True,
    "scope_note": (
        "This result validates read-only adapter compatibility only; it does not "
        "verify parent limits, enforcement, events, containment, custody, or operations."
    ),
}
if mode == "partial":
    sys.stdout.buffer.write(b'{"protocol_version":1')
elif mode == "invalid":
    sys.stdout.buffer.write(b'[]\n')
elif mode == "oversized":
    sys.stdout.buffer.write(b'x' * 70000)
else:
    response = {
        "protocol_version": 1,
        "session_token": request["session_token"],
        "helper_pid": os.getpid(),
        "deadline_monotonic_ns": request["deadline_monotonic_ns"],
        "helper_exit_code": 0,
        "report": report,
    }
    if mode == "wrong_token":
        response["session_token"] = "0" * 32
    if mode == "float_deadline":
        response["deadline_monotonic_ns"] = float(request["deadline_monotonic_ns"])
    if mode == "incomplete_pass":
        response["report"]["checks"].pop("procfs_available")
    sys.stdout.write(json.dumps(response, separators=(",", ":")) + "\n")
"""


def _smoke_session(tmp_path, mode: str, *, timeout_ns: int = 2_000_000_000):
    command = (
        sys.executable,
        "-I",
        "-B",
        "-c",
        _SUPERVISOR_FIXTURE,
        mode,
    )
    return linux_smoke._LinuxSmokeSession(
        tmp_path,
        timeout_ns=timeout_ns,
        command=command,
    )


def test_linux_smoke_supervisor_rejects_response_validated_at_deadline(
    tmp_path, monkeypatch
):
    from scripts.prepare_b06_direct_executor import ProcessResult

    clock = {"now": 1_000}
    monkeypatch.setattr(linux_smoke.time, "monotonic_ns", lambda: clock["now"])
    deadline_ns = clock["now"] + 100
    report_value = {
        "schema_version": 1,
        "scope": "read_only_linux_adapter_smoke",
        "result": "PASS_READ_ONLY_PREFLIGHT",
        "checks": {},
        "operational_controls": {
            "event_collection": "not_implemented",
            "resource_enforcement": "not_verified",
            "process_containment": "not_verified",
            "independent_anchor": "not_configured",
            "operational_acceptance": "not_run",
        },
        "host_reads_performed": True,
    }

    def runner(_command, request_bytes, **_kwargs):
        request = json.loads(request_bytes)
        envelope = {
            "protocol_version": 1,
            "session_token": request["session_token"],
            "helper_pid": 4321,
            "deadline_monotonic_ns": request["deadline_monotonic_ns"],
            "helper_exit_code": 0,
            "report": report_value,
        }
        return ProcessResult(
            json.dumps(envelope, separators=(",", ":")).encode() + b"\n",
            b"",
            0,
            process_id=4321,
            cleanup_verified=True,
        )

    def finish_at_deadline(_report):
        clock["now"] = deadline_ns
        return True

    monkeypatch.setattr(linux_smoke, "_validate_report", finish_at_deadline)
    session = linux_smoke._LinuxSmokeSession(
        tmp_path,
        timeout_ns=100,
        command=(sys.executable, "-I", "-B", "-c", "pass"),
        process_runner=runner,
    )

    result, exit_code = session.run()

    assert exit_code == 1
    assert result["reason_code"] == "helper_wait_deadline_expired"
    assert result["host_reads_performed"] is None
    assert result["supervision"]["cleanup_confirmation"] == "verified"
    assert session.state == "invalidated"


def test_linux_smoke_supervisor_accepts_bound_helper_result_and_is_one_shot(tmp_path):
    session = _smoke_session(tmp_path, "valid")

    report, exit_code = session.run()

    assert exit_code == 0
    assert report["result"] == "PASS_READ_ONLY_PREFLIGHT"
    assert report["supervision"]["helper_identity_verified"] is True
    assert report["supervision"]["cleanup_confirmation"] == "verified"
    assert session.state == "completed"
    with pytest.raises(RuntimeError, match="terminal"):
        session.run()


def test_linux_smoke_worker_binds_response_to_request_and_helper_process(monkeypatch):
    token = "a" * 32
    deadline_ns = time.monotonic_ns() + 2_000_000_000
    request = json.dumps(
        {
            "protocol_version": 1,
            "session_token": token,
            "deadline_monotonic_ns": deadline_ns,
        },
        separators=(",", ":"),
    ).encode()
    output = io.BytesIO()
    report = {
        "schema_version": 1,
        "scope": "read_only_linux_adapter_smoke",
        "result": "FAIL",
        "checks": {},
        "operational_controls": {
            "event_collection": "not_implemented",
            "resource_enforcement": "not_verified",
            "process_containment": "not_verified",
            "independent_anchor": "not_configured",
            "operational_acceptance": "not_run",
        },
        "host_reads_performed": False,
    }
    monkeypatch.setattr(
        linux_smoke.sys, "stdin", SimpleNamespace(buffer=io.BytesIO(request))
    )
    monkeypatch.setattr(
        linux_smoke.sys, "stdout", SimpleNamespace(buffer=output)
    )
    monkeypatch.setattr(
        linux_smoke, "_collect_observations", lambda _deadline: (report, 1)
    )

    assert linux_smoke._worker_main() == 0
    envelope = json.loads(output.getvalue())
    assert envelope["session_token"] == token
    assert envelope["deadline_monotonic_ns"] == deadline_ns
    assert envelope["helper_pid"] == os.getpid()
    assert envelope["helper_exit_code"] == 1
    assert envelope["report"] == report


@pytest.mark.parametrize(
    "malformed", ["duplicate", "boolean_version", "oversized_whitespace"]
)
def test_linux_smoke_worker_rejects_malformed_or_oversized_request_before_observation(
    monkeypatch, malformed
):
    valid = json.dumps(
        {
            "protocol_version": 1,
            "session_token": "a" * 32,
            "deadline_monotonic_ns": 9999999999999999,
        },
        separators=(",", ":"),
    ).encode()
    if malformed == "duplicate":
        request = (
            b'{"protocol_version":1,"protocol_version":1,'
            b'"session_token":"' + b"a" * 32 + b'","deadline_monotonic_ns":9999999999999999}'
        )
    elif malformed == "boolean_version":
        request = valid.replace(b'"protocol_version":1', b'"protocol_version":true')
    else:
        request = valid + b" " * (linux_smoke._MAX_REQUEST_BYTES + 1 - len(valid))
        assert len(request) == linux_smoke._MAX_REQUEST_BYTES + 1
    output = io.BytesIO()
    monkeypatch.setattr(
        linux_smoke.sys, "stdin", SimpleNamespace(buffer=io.BytesIO(request))
    )
    monkeypatch.setattr(
        linux_smoke.sys, "stdout", SimpleNamespace(buffer=output)
    )
    monkeypatch.setattr(
        linux_smoke,
        "_collect_observations",
        lambda *_args: pytest.fail("invalid request must not run observations"),
    )

    assert linux_smoke._worker_main() == 2
    assert output.getvalue() == b""


@pytest.mark.parametrize(
    ("mode", "reason"),
    [
        ("late", "helper_wait_deadline_expired"),
        ("silent", "helper_wait_deadline_expired"),
    ],
)
def test_linux_smoke_supervisor_rejects_late_or_missing_result_and_reaps_child(
    tmp_path, mode, reason
):
    session = _smoke_session(tmp_path, mode, timeout_ns=150_000_000)

    report, exit_code = session.run()

    assert exit_code != 0
    assert report["reason_code"] == reason
    assert report["host_reads_performed"] is None
    assert report["supervision"]["cleanup_confirmation"] == "verified"
    assert report["supervision"]["recovery_required"] is False
    assert session.state == "invalidated"
    with pytest.raises(RuntimeError, match="terminal"):
        session.run()


@pytest.mark.parametrize(
    ("mode", "reason"),
    [
        ("exit", "helper_exited_unexpectedly"),
        ("partial", "helper_response_incomplete"),
        ("invalid", "helper_response_invalid"),
        ("wrong_token", "helper_identity_mismatch"),
        ("float_deadline", "helper_response_invalid"),
        ("incomplete_pass", "helper_response_invalid"),
        ("oversized", "helper_response_oversized"),
    ],
)
def test_linux_smoke_supervisor_rejects_untrusted_helper_responses(
    tmp_path, mode, reason
):
    prior_receipt = tmp_path / "prior-evidence.json"
    prior_bytes = b'{"result":"preserved"}\n'
    prior_receipt.write_bytes(prior_bytes)
    session = _smoke_session(tmp_path, mode)

    report, exit_code = session.run()

    assert exit_code != 0
    assert report["reason_code"] == reason
    assert report["supervision"]["cleanup_confirmation"] == "verified"
    assert report["supervision"]["automatic_retries"] is False
    assert session.state == "invalidated"
    assert prior_receipt.read_bytes() == prior_bytes


@pytest.mark.parametrize(
    "failure_code", ["helper_termination_failed", "helper_cleanup_unverified"]
)
def test_linux_smoke_supervisor_blocks_uncertain_cleanup_without_retry(
    tmp_path, failure_code
):
    from scripts.prepare_b06_direct_executor import TransportRefusal

    def uncertain_cleanup(*_args, **_kwargs):
        raise TransportRefusal(
            "controlled cleanup uncertainty",
            process_id=987,
            cleanup_verified=False,
            failure_code=failure_code,
            termination_attempted=failure_code == "helper_termination_failed",
        )

    session = linux_smoke._LinuxSmokeSession(
        tmp_path,
        timeout_ns=1_000_000_000,
        process_runner=uncertain_cleanup,
        command=(sys.executable, "-I", "-B", "-c", "pass"),
    )

    report, exit_code = session.run()

    assert exit_code == 2
    assert report["result"] == "BLOCKED"
    assert report["reason_code"] == "helper_cleanup_unverified"
    assert report["supervision"]["cleanup_confirmation"] == "unverified"
    assert report["supervision"]["recovery_required"] is True
    assert report["supervision"]["automatic_retries"] is False
    assert report["supervision"]["process_termination"] == (
        "attempted" if failure_code == "helper_termination_failed" else "not_required"
    )
    assert report["host_reads_performed"] is None
    assert session.state == "invalidated"
    with pytest.raises(RuntimeError, match="terminal"):
        session.run()
