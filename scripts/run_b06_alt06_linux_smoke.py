"""Read-only Linux smoke for B-06 ALT-06 adapters; emits no raw identities."""
from __future__ import annotations

import json
import os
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

_REQUIRED_CONTROLLERS = ("cpu", "memory", "pids")
_DEADLINE_NS = 10_000_000_000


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


def main() -> int:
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
        return _emit(report, 2)
    if not hasattr(os, "geteuid"):
        report["reason_code"] = "effective_identity_unavailable"
        report["host_reads_performed"] = False
        return _emit(report, 2)
    effective_uid = os.geteuid()
    report["host_reads_performed"] = True
    if effective_uid == 0:
        report["reason_code"] = "unprivileged_invocation_required"
        return _emit(report, 2)

    checks: dict[str, Any] = report["checks"]
    proc_root = Path("/proc")
    if not (proc_root / "self/stat").is_file() or not (proc_root / "self/mountinfo").is_file():
        report["result"] = "BLOCKED"
        report["reason_code"] = "procfs_unavailable"
        return _emit(report, 2)
    checks["procfs_available"] = True

    root = Path(__file__).absolute().parent.parent
    deadline_ns = time.monotonic_ns() + _DEADLINE_NS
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
        return _emit(report, 1)
    except (OSError, RuntimeError) as exc:
        report["reason_code"] = "read_only_observer_unavailable"
        report["failure_class"] = type(exc).__name__
        report["failure_stage"] = failure_stage
        report["failure_code"] = _safe_failure_code(exc)
        return _emit(report, 2)

    missing = [name for name in _REQUIRED_CONTROLLERS if name not in available]
    if missing:
        report["reason_code"] = "required_controllers_unavailable"
        report["failure_stage"] = "cgroup_controller_check"
        report["failure_code"] = "required_controller_unavailable"
        report["result"] = "BLOCKED"
        return _emit(report, 2)
    report["result"] = "PASS_READ_ONLY_PREFLIGHT"
    report["scope_note"] = (
        "This result validates read-only adapter compatibility only; it does not "
        "verify parent limits, enforcement, events, containment, custody, or operations."
    )
    return _emit(report, 0)


if __name__ == "__main__":
    raise SystemExit(main())
