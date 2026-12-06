"""Read-only Linux smoke for B-06 ALT-06 adapters; emits no raw identities."""
from __future__ import annotations

import json
import os
import re
import secrets
import sys
import time
from pathlib import Path
from typing import Any

from scripts.prepare_b06_alt06_linux import (
    LinuxCgroupObservationError,
    LinuxCgroupV2Observer,
    LinuxProcfsIdentityProvider,
    inspect_posix_custody,
    observe_filesystem,
    observe_regular_file,
)
from scripts.prepare_b06_direct_executor import (
    ProcessResult,
    TransportRefusal,
    _bounded_process,
)

_REQUIRED_CONTROLLERS = ("cpu", "memory", "pids")
_DEADLINE_NS = 10_000_000_000
_MAX_REQUEST_BYTES = 4096
_MAX_RESPONSE_BYTES = 64 * 1024
_CLEANUP_TIMEOUT_SECONDS = 1.0
_PIPE_JOIN_SECONDS = 0.1
_WORKER_BOOTSTRAP = (
    "import sys;sys.path.insert(0,sys.argv[1]);"
    "from scripts.run_b06_alt06_linux_smoke import _worker_main;"
    "raise SystemExit(_worker_main())"
)


def _safe_failure_code(exc: Exception) -> str:
    """Return fixed diagnostic vocabulary without exception text or host paths."""
    if isinstance(exc, LinuxCgroupObservationError):
        return exc.reason_code
    if isinstance(exc, TimeoutError):
        return "deadline_expired"
    if isinstance(exc, ValueError):
        return "observer_input_rejected"
    if isinstance(exc, OSError):
        return "observer_io_error"
    return "observer_unavailable"


def _emit(report: dict[str, Any], exit_code: int) -> int:
    sys.stdout.write(json.dumps(report, sort_keys=True, separators=(",", ":")) + "\n")
    return exit_code


def _collect_observations(deadline_ns: int) -> tuple[dict[str, Any], int]:
    report: dict[str, Any] = {
        "schema_version": 1,
        "scope": "read_only_linux_adapter_smoke",
        "result": "BLOCKED",
        "checks": {},
        "operational_controls": {
            "event_collection": "not_implemented",
            "resource_enforcement": "not_verified",
            "process_containment": "not_verified",
            "independent_anchor": "not_configured",
            "operational_acceptance": "not_run",
        },
    }
    if sys.platform != "linux":
        report["reason_code"] = "linux_runtime_required"
        report["host_reads_performed"] = False
        return report, 2
    if not hasattr(os, "geteuid"):
        report["reason_code"] = "effective_identity_unavailable"
        report["host_reads_performed"] = False
        return report, 2
    effective_uid = os.geteuid()
    report["host_reads_performed"] = True
    if effective_uid == 0:
        report["reason_code"] = "unprivileged_invocation_required"
        return report, 2

    checks: dict[str, Any] = report["checks"]
    proc_root = Path("/proc")
    if not (proc_root / "self/stat").is_file() or not (proc_root / "self/mountinfo").is_file():
        report["result"] = "BLOCKED"
        report["reason_code"] = "procfs_unavailable"
        return report, 2
    checks["procfs_available"] = True

    root = Path(__file__).absolute().parent.parent
    failure_stage = "identity_observation"
    try:
        identity = LinuxProcfsIdentityProvider(
            daemon_pid=os.getpid(),
            supervisor_pid=os.getppid(),
            storage_root=str(root),
        ).identify(deadline_ns)
        checks["identity_observation"] = bool(identity)
        if not identity:
            raise ValueError("identity observation was empty")

        failure_stage = "cgroup_v2_observation"
        cgroup = LinuxCgroupV2Observer(os.getpid()).observe(deadline_ns)
        available = list(cgroup.available_controllers)
        checks["cgroup_v2_membership_stable"] = cgroup.target_membership_stable_during_read
        checks["cgroup_hierarchy_depth"] = cgroup.cgroup_hierarchy_depth
        checks["available_controllers"] = available
        checks["required_controllers_available"] = {
            name: name in available for name in _REQUIRED_CONTROLLERS
        }

        failure_stage = "filesystem_observation"
        filesystem = observe_filesystem(str(root), deadline_ns)
        checks["filesystem_capacity_bytes"] = {
            "total": filesystem.total_bytes,
            "used": filesystem.used_bytes,
            "available": filesystem.available_bytes,
        }

        failure_stage = "regular_file_metadata"
        file_snapshot = observe_regular_file(
            str(Path(__file__).absolute()), deadline_ns
        )
        checks["smoke_script_metadata"] = {
            "readable_regular_file": True,
            "size_bytes": file_snapshot.file_size_bytes,
        }

        failure_stage = "posix_custody_observation"
        custody = inspect_posix_custody(str(root), deadline_ns)
        checks["path_permissions"] = {
            "components_observed": custody.component_count,
            "access_acl_components": custody.extended_access_acl_count,
            "default_acl_components": custody.default_acl_count,
            "group_or_other_writable_components": (
                custody.group_or_other_writable_mode_count
            ),
            "trust_decision": custody.trust_decision,
        }
    except (TimeoutError, ValueError) as exc:
        report["result"] = "FAIL"
        report["reason_code"] = "observer_rejected_or_timed_out"
        report["failure_class"] = type(exc).__name__
        report["failure_stage"] = failure_stage
        report["failure_code"] = _safe_failure_code(exc)
        return report, 1
    except (OSError, RuntimeError) as exc:
        report["reason_code"] = "read_only_observer_unavailable"
        report["failure_class"] = type(exc).__name__
        report["failure_stage"] = failure_stage
        report["failure_code"] = _safe_failure_code(exc)
        return report, 2

    missing = [name for name in _REQUIRED_CONTROLLERS if name not in available]
    if missing:
        report["reason_code"] = "required_controllers_unavailable"
        report["failure_stage"] = "cgroup_controller_check"
        report["failure_code"] = "required_controller_unavailable"
        report["result"] = "BLOCKED"
        return report, 2
    report["result"] = "PASS_READ_ONLY_PREFLIGHT"
    report["scope_note"] = (
        "This result validates read-only adapter compatibility only; it does not "
        "verify parent limits, enforcement, events, containment, custody, or operations."
    )
    return report, 0


def _unique_object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    value: dict[str, Any] = {}
    for key, item in pairs:
        if key in value:
            raise ValueError("duplicate JSON field")
        value[key] = item
    return value


def _strict_json(data: bytes) -> Any:
    if type(data) is not bytes or not 1 <= len(data) <= _MAX_RESPONSE_BYTES:
        raise ValueError("helper response size")
    return json.loads(data.decode("utf-8", errors="strict"), object_pairs_hook=_unique_object)


def _validate_report(report: Any) -> bool:
    required = {
        "schema_version",
        "scope",
        "result",
        "checks",
        "operational_controls",
        "host_reads_performed",
    }
    allowed = required | {
        "reason_code",
        "failure_class",
        "failure_stage",
        "failure_code",
        "scope_note",
    }
    if type(report) is not dict or not required <= report.keys() or not report.keys() <= allowed:
        return False
    if (
        type(report["schema_version"]) is not int
        or report["schema_version"] != 1
        or report["scope"] != "read_only_linux_adapter_smoke"
        or report["result"] not in {"BLOCKED", "FAIL", "PASS_READ_ONLY_PREFLIGHT"}
        or type(report["checks"]) is not dict
        or type(report["operational_controls"]) is not dict
        or type(report["host_reads_performed"]) is not bool
    ):
        return False
    controls = report["operational_controls"]
    if controls != {
        "event_collection": "not_implemented",
        "resource_enforcement": "not_verified",
        "process_containment": "not_verified",
        "independent_anchor": "not_configured",
        "operational_acceptance": "not_run",
    }:
        return False
    checks = report["checks"]
    allowed_checks = {
        "procfs_available",
        "identity_observation",
        "cgroup_v2_membership_stable",
        "cgroup_hierarchy_depth",
        "available_controllers",
        "required_controllers_available",
        "filesystem_capacity_bytes",
        "smoke_script_metadata",
        "path_permissions",
    }
    if not checks.keys() <= allowed_checks:
        return False
    for key in ("procfs_available", "identity_observation", "cgroup_v2_membership_stable"):
        if key in checks and type(checks[key]) is not bool:
            return False
    for key in ("cgroup_hierarchy_depth",):
        if key in checks and (
            type(checks[key]) is not int or not 0 <= checks[key] < 2**31
        ):
            return False
    if "available_controllers" in checks:
        controllers = checks["available_controllers"]
        if (
            type(controllers) is not list
            or len(controllers) > 64
            or any(
                type(name) is not str
                or not re.fullmatch(r"[a-z][a-z0-9_.-]{0,63}", name)
                for name in controllers
            )
            or controllers != sorted(set(controllers))
        ):
            return False
    if "required_controllers_available" in checks:
        required = checks["required_controllers_available"]
        if (
            type(required) is not dict
            or set(required) != set(_REQUIRED_CONTROLLERS)
            or any(type(value) is not bool for value in required.values())
        ):
            return False
    for key in ("filesystem_capacity_bytes",):
        if key in checks:
            values = checks[key]
            if (
                type(values) is not dict
                or set(values) != {"total", "used", "available"}
                or any(
                    type(value) is not int or not 0 <= value < 2**63
                    for value in values.values()
                )
            ):
                return False
    if "smoke_script_metadata" in checks:
        values = checks["smoke_script_metadata"]
        if (
            type(values) is not dict
            or set(values) != {"readable_regular_file", "size_bytes"}
            or type(values["readable_regular_file"]) is not bool
            or type(values["size_bytes"]) is not int
            or not 0 <= values["size_bytes"] < 2**63
        ):
            return False
    if "path_permissions" in checks:
        values = checks["path_permissions"]
        counters = {
            "components_observed",
            "access_acl_components",
            "default_acl_components",
            "group_or_other_writable_components",
        }
        if (
            type(values) is not dict
            or set(values) != counters | {"trust_decision"}
            or any(
                type(values[name]) is not int or not 0 <= values[name] < 2**31
                for name in counters
            )
            or values["trust_decision"] != "not_made"
        ):
            return False
    safe_code = re.compile(r"[A-Za-z0-9_.-]{1,128}")
    for key in ("reason_code", "failure_code"):
        if key in report and (
            type(report[key]) is not str or safe_code.fullmatch(report[key]) is None
        ):
            return False
    if "failure_stage" in report and report["failure_stage"] not in {
        "identity_observation",
        "cgroup_v2_observation",
        "filesystem_observation",
        "regular_file_metadata",
        "posix_custody_observation",
        "cgroup_controller_check",
    }:
        return False
    if "failure_class" in report and report["failure_class"] not in {
        "TimeoutError",
        "ValueError",
        "OSError",
        "PermissionError",
        "RuntimeError",
        "LinuxCgroupObservationError",
    }:
        return False
    if report["result"] == "PASS_READ_ONLY_PREFLIGHT":
        return (
            report["host_reads_performed"] is True
            and set(checks) == allowed_checks
            and not any(
                key in report
                for key in ("reason_code", "failure_class", "failure_stage", "failure_code")
            )
            and report.get("scope_note") == (
                "This result validates read-only adapter compatibility only; it does not "
                "verify parent limits, enforcement, events, containment, custody, or operations."
            )
        )
    if "scope_note" in report or not report.get("reason_code"):
        return False
    if report["result"] == "FAIL":
        return all(
            key in report for key in ("failure_class", "failure_stage", "failure_code")
        )
    return True


class _HelperIdentityError(ValueError):
    """Refusal for a helper response not bound to the launched process/session."""


def _failure_report(
    reason_code: str,
    *,
    cleanup_verified: bool,
    recovery_required: bool,
    blocked: bool = False,
    process_termination: str = "not_required",
    host_reads_performed: bool | None = False,
) -> dict[str, Any]:
    return {
        "schema_version": 1,
        "scope": "read_only_linux_adapter_smoke",
        "result": "FAIL" if cleanup_verified and not blocked else "BLOCKED",
        "reason_code": reason_code if cleanup_verified else "helper_cleanup_unverified",
        "checks": {},
        "operational_controls": {
            "event_collection": "not_implemented",
            "resource_enforcement": "not_verified",
            "process_containment": "not_verified",
            "independent_anchor": "not_configured",
            "operational_acceptance": "not_run",
        },
        "host_reads_performed": host_reads_performed,
        "supervision": {
            "helper_identity_verified": False,
            "cleanup_confirmation": "verified" if cleanup_verified else "unverified",
            "recovery_required": recovery_required or not cleanup_verified,
            "automatic_retries": False,
            "process_termination": process_termination,
        },
        "deadline_contract": {
            "evidence_acceptance": "parent_rejects_at_or_after_global_deadline",
            "supervisor_wait": "same_absolute_monotonic_deadline",
            "termination_wait_seconds": _CLEANUP_TIMEOUT_SECONDS,
            "pipe_cleanup_wait_seconds_max": 3 * _PIPE_JOIN_SECONDS,
            "hard_kernel_syscall_deadline": False,
        },
    }


def _helper_environment() -> dict[str, str]:
    allowed = ("SystemRoot", "WINDIR", "TEMP", "TMP") if os.name == "nt" else ()
    env = {key: os.environ[key] for key in allowed if key in os.environ}
    env.update({"LANG": "C.UTF-8", "LC_ALL": "C.UTF-8", "PATH": ""})
    return env


class _LinuxSmokeSession:
    """One-shot supervisor; any refusal terminally consumes this session."""

    def __init__(
        self,
        root: Path,
        *,
        timeout_ns: int = _DEADLINE_NS,
        command: tuple[str, ...] | None = None,
        process_runner=None,
    ):
        if (
            type(timeout_ns) is not int
            or not 0 < timeout_ns <= _DEADLINE_NS
        ):
            raise ValueError("invalid smoke deadline")
        self.root = Path(root).absolute()
        self.deadline_ns = time.monotonic_ns() + timeout_ns
        self.command = command or (
            sys.executable,
            "-I",
            "-B",
            "-c",
            _WORKER_BOOTSTRAP,
            str(self.root),
        )
        if (
            type(self.command) is not tuple
            or not self.command
            or any(type(item) is not str or not item for item in self.command)
        ):
            raise ValueError("invalid helper command")
        self.process_runner = process_runner or _bounded_process
        self.state = "ready"

    def _request(self, session_token: str) -> bytes:
        request = {
            "protocol_version": 1,
            "session_token": session_token,
            "deadline_monotonic_ns": self.deadline_ns,
        }
        encoded = json.dumps(request, separators=(",", ":"), sort_keys=True).encode()
        if len(encoded) > _MAX_REQUEST_BYTES:
            raise ValueError("helper request too large")
        return encoded

    def run(self) -> tuple[dict[str, Any], int]:
        if self.state != "ready":
            raise RuntimeError("smoke session is terminal; no retry")
        self.state = "running"
        token = secrets.token_hex(16)
        try:
            result: ProcessResult = self.process_runner(
                self.command,
                self._request(token),
                seconds=_DEADLINE_NS / 1e9,
                absolute_deadline_ns=self.deadline_ns,
                stdout_limit=_MAX_RESPONSE_BYTES,
                cwd=self.root,
                env=_helper_environment(),
                cleanup_timeout_seconds=_CLEANUP_TIMEOUT_SECONDS,
                pipe_join_seconds=_PIPE_JOIN_SECONDS,
            )
        except TransportRefusal as exc:
            self.state = "invalidated"
            failed = _failure_report(
                exc.failure_code,
                cleanup_verified=exc.cleanup_verified,
                recovery_required=not exc.cleanup_verified,
                process_termination=(
                    "attempted"
                    if exc.termination_attempted
                    else "not_required"
                ),
                host_reads_performed=None,
            )
            return failed, 1 if exc.cleanup_verified else 2
        except Exception:  # noqa: BLE001 - unknown process state must fail closed
            self.state = "invalidated"
            return _failure_report(
                "helper_cleanup_unverified",
                cleanup_verified=False,
                recovery_required=True,
                process_termination="unknown",
                host_reads_performed=None,
            ), 2

        try:
            if (
                not result.cleanup_verified
                or type(result.process_id) is not int
                or result.process_id <= 0
                or time.monotonic_ns() >= self.deadline_ns
            ):
                raise TimeoutError("helper result arrived after deadline or cleanup is unverified")
            raw = result.stdout
            if not raw.endswith(b"\n") or raw.count(b"\n") != 1:
                raise EOFError("helper response incomplete")
            envelope = _strict_json(raw[:-1])
            if (
                type(envelope) is not dict
                or set(envelope)
                != {
                    "protocol_version",
                    "session_token",
                    "helper_pid",
                    "deadline_monotonic_ns",
                    "helper_exit_code",
                    "report",
                }
                or type(envelope["protocol_version"]) is not int
                or envelope["protocol_version"] != 1
                or type(envelope["helper_pid"]) is not int
                or envelope["helper_pid"] <= 0
                or type(envelope["session_token"]) is not str
                or type(envelope["deadline_monotonic_ns"]) is not int
                or type(envelope["helper_exit_code"]) is not int
                or envelope["helper_exit_code"] not in (0, 1, 2)
                or not _validate_report(envelope["report"])
            ):
                raise ValueError("helper response schema or identity")
            if (
                envelope["session_token"] != token
                or envelope["deadline_monotonic_ns"] != self.deadline_ns
            ):
                raise _HelperIdentityError("helper session binding mismatch")
            if os.name != "nt" and envelope["helper_pid"] != result.process_id:
                raise _HelperIdentityError("helper process identity mismatch")
            report = envelope["report"]
            expected_exit = {
                "PASS_READ_ONLY_PREFLIGHT": 0,
                "FAIL": 1,
                "BLOCKED": 2,
            }[report["result"]]
            if envelope["helper_exit_code"] != expected_exit:
                raise ValueError("helper report status mismatch")
            report = dict(report)
            report["supervision"] = {
                "helper_identity_verified": True,
                "cleanup_confirmation": "verified",
                "recovery_required": False,
                "automatic_retries": False,
                "process_termination": "not_required",
            }
            report["deadline_contract"] = {
                "evidence_acceptance": "parent_rejects_at_or_after_global_deadline",
                "supervisor_wait": "same_absolute_monotonic_deadline",
                "termination_wait_seconds": _CLEANUP_TIMEOUT_SECONDS,
                "pipe_cleanup_wait_seconds_max": 3 * _PIPE_JOIN_SECONDS,
                "hard_kernel_syscall_deadline": False,
            }
            if time.monotonic_ns() >= self.deadline_ns:
                raise TimeoutError("helper result validation completed after deadline")
            self.state = "completed"
            return report, expected_exit
        except EOFError:
            self.state = "invalidated"
            return _failure_report(
                "helper_response_incomplete",
                cleanup_verified=result.cleanup_verified,
                recovery_required=False,
                blocked=True,
                host_reads_performed=None,
            ), 2
        except TimeoutError:
            self.state = "invalidated"
            return _failure_report(
                "helper_wait_deadline_expired",
                cleanup_verified=result.cleanup_verified,
                recovery_required=not result.cleanup_verified,
                host_reads_performed=None,
            ), 1 if result.cleanup_verified else 2
        except _HelperIdentityError:
            self.state = "invalidated"
            return _failure_report(
                "helper_identity_mismatch",
                cleanup_verified=result.cleanup_verified,
                recovery_required=not result.cleanup_verified,
                blocked=True,
                host_reads_performed=None,
            ), 2
        except Exception:  # noqa: BLE001 - malformed or mismatched output is not evidence
            self.state = "invalidated"
            return _failure_report(
                "helper_response_invalid",
                cleanup_verified=result.cleanup_verified,
                recovery_required=not result.cleanup_verified,
                blocked=True,
                host_reads_performed=None,
            ), 2


def _worker_main() -> int:
    raw = sys.stdin.buffer.read(_MAX_REQUEST_BYTES + 1)
    if len(raw) > _MAX_REQUEST_BYTES:
        return 2
    try:
        request = _strict_json(raw)
        if (
            type(request) is not dict
            or set(request)
            != {"protocol_version", "session_token", "deadline_monotonic_ns"}
            or type(request["protocol_version"]) is not int
            or request["protocol_version"] != 1
            or type(request["session_token"]) is not str
            or len(request["session_token"]) != 32
            or any(char not in "0123456789abcdef" for char in request["session_token"])
            or type(request["deadline_monotonic_ns"]) is not int
            or time.monotonic_ns() >= request["deadline_monotonic_ns"]
        ):
            raise ValueError("helper request rejected")
    except (UnicodeDecodeError, ValueError, json.JSONDecodeError):
        return 2

    report, exit_code = _collect_observations(request["deadline_monotonic_ns"])
    envelope = {
        "protocol_version": 1,
        "session_token": request["session_token"],
        "helper_pid": os.getpid(),
        "deadline_monotonic_ns": request["deadline_monotonic_ns"],
        "helper_exit_code": exit_code,
        "report": report,
    }
    encoded = json.dumps(envelope, sort_keys=True, separators=(",", ":")).encode() + b"\n"
    if len(encoded) > _MAX_RESPONSE_BYTES or time.monotonic_ns() >= request["deadline_monotonic_ns"]:
        return 1
    sys.stdout.buffer.write(encoded)
    sys.stdout.buffer.flush()
    return 0


def main() -> int:
    if sys.platform != "linux":
        report = _failure_report(
            "linux_runtime_required", cleanup_verified=True, recovery_required=False
        )
        report["result"] = "BLOCKED"
        return _emit(report, 2)
    if not hasattr(os, "geteuid"):
        report = _failure_report(
            "effective_identity_unavailable",
            cleanup_verified=True,
            recovery_required=False,
        )
        report["result"] = "BLOCKED"
        return _emit(report, 2)
    if os.geteuid() == 0:
        report = _failure_report(
            "unprivileged_invocation_required",
            cleanup_verified=True,
            recovery_required=False,
        )
        report["result"] = "BLOCKED"
        report["host_reads_performed"] = True
        return _emit(report, 2)
    root = Path(__file__).absolute().parent.parent
    report, exit_code = _LinuxSmokeSession(root).run()
    return _emit(report, exit_code)


if __name__ == "__main__":
    raise SystemExit(main())
