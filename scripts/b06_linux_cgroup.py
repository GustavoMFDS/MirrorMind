"""Bounded decoder for supplied cgroup v2 snapshots; it performs no host I/O."""
from __future__ import annotations

import re


def _counter(raw: str) -> int:
    if type(raw) is not str or re.fullmatch(r"(?:0|[1-9][0-9]{0,18})", raw) is None:
        raise ValueError("invalid bounded resource counter")
    value = int(raw)
    if value > (1 << 63) - 1:
        raise ValueError("invalid bounded resource counter")
    return value


def linux_cgroup_observation(files: dict[str, str]) -> dict[str, object]:
    """Decode an exact operator-supplied cgroup v2 fixture, not host attestation.

    memory.peak includes cgroup-charged cache/kernel memory; it is neither RSS
    nor Windows Job Object commit. Unlimited limits are reported as None.
    This function reads no host files, changes no limits, and proves no membership.
    """
    required = {"memory.peak", "memory.max", "memory.events", "cpu.max", "pids.max"}
    if (type(files) is not dict or set(files) != required
            or any(type(value) is not str or len(value) > 4096 for value in files.values())):
        raise ValueError("invalid resource snapshot shape")
    peak = _counter(files["memory.peak"].strip())
    memory_limit = files["memory.max"].strip()
    memory_max = None if memory_limit == "max" else _counter(memory_limit)
    pids_limit = files["pids.max"].strip()
    pids_max = None if pids_limit == "max" else _counter(pids_limit)
    cpu = files["cpu.max"].split()
    if len(cpu) != 2:
        raise ValueError("invalid cpu.max")
    quota = None if cpu[0] == "max" else _counter(cpu[0])
    period = _counter(cpu[1])
    if period == 0 or quota == 0 or memory_max == 0 or pids_max == 0:
        raise ValueError("invalid resource limit")
    events: dict[str, int] = {}
    for line in files["memory.events"].splitlines():
        fields = line.split()
        if (len(fields) != 2 or fields[0] in events
                or re.fullmatch(r"[a-z_]{1,32}", fields[0]) is None):
            raise ValueError("invalid memory.events")
        events[fields[0]] = _counter(fields[1])
    if not {"low", "high", "max", "oom", "oom_kill"}.issubset(events):
        raise ValueError("incomplete memory.events")
    return {
        "source": "operator_supplied_linux_cgroup_v2_snapshot",
        "memory_metric": "cgroup_charged_memory_peak_bytes_not_rss",
        "memory_peak_bytes": peak,
        "memory_max_bytes": memory_max,
        "cpu_quota_us": quota,
        "cpu_period_us": period,
        "pids_max": pids_max,
        "oom_events": events["oom"],
        "oom_kill_events": events["oom_kill"],
        "membership_verified": False,
        "enforcement_verified": False,
        "egress_verified": False,
        "acl_verified": False,
        "eligible_for_acceptance": False,
    }
