"""Bounded preparation acquisition, with real read-only HCS and host probes.

Guest/daemon transport remains disabled: checking WSL running is not an atomic
guarantee against waking a stopped instance. Fixtures may supply metrics.
"""
from __future__ import annotations

import json
import stat
import sys
import time
from pathlib import Path
from time import monotonic_ns as _profile_clock

from scripts import prepare_b06_direct_cursor as cur
from scripts import prepare_b06_direct_executor as exe
from scripts import prepare_b06_direct_hcs as hcs
from scripts import prepare_b06_direct_host_storage as host
from scripts import prepare_b06_direct_image as direct
from scripts import prepare_b06_direct_monitor as monitor
from scripts import prepare_b06_direct_profile_audit as audit
from scripts.prepare_b06_direct_client import _file_digest
from scripts.validate_b06_build_context import _checked_stat

MAX_LOG_OUTPUT = 1024 * 1024
ROOT = Path(__file__).resolve().parents[1]
HCS_SCRIPT = ROOT / "scripts" / "observe_b06_hcs_events.ps1"


def _remaining(deadline, clock):
    now = clock()
    monitor._uint(now)
    monitor._uint(deadline)
    if now >= deadline:
        raise ValueError("acquisition deadline exceeded")
    return (deadline - now) / 1e9


def _decode(data):
    if type(data) is not bytes or not 0 < len(data) <= MAX_LOG_OUTPUT:
        raise ValueError("collector output bound")

    def unique(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError("duplicate collector key")
            result[key] = value
        return result

    value = json.loads(data.decode("utf-8"), object_pairs_hook=unique,
                       parse_constant=lambda _: (_ for _ in ()).throw(ValueError("invalid constant")))
    if type(value) is not dict:
        raise ValueError("collector object required")
    return value


def read_hcs(cursor: hcs.Cursor, vm: str, deadline: int, script_sha256: str,
             *, clock=time.monotonic_ns):
    """Fixed Windows Event Log query, no Docker or WSL command."""
    cursor.validate()
    if type(vm) is not str or not hcs.UUID.fullmatch(vm):
        raise ValueError("invalid VM identity")
    direct._hex(script_sha256, 64)
    for path in (*HCS_SCRIPT.parents, HCS_SCRIPT):
        _checked_stat(path, directory=path != HCS_SCRIPT)
    if _file_digest(HCS_SCRIPT) != script_sha256:
        raise ValueError("collector script hash mismatch")
    powershell = Path(r"C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe")
    for parent in powershell.parents:
        _checked_stat(parent, directory=True)
    # Windows servicing may hard-link its own executable into WinSxS.
    # This exception applies only to this fixed system binary, not evidence.
    st = powershell.lstat()
    if not stat.S_ISREG(st.st_mode) or getattr(st, "st_file_attributes", 0) & 1024:
        raise ValueError("invalid system PowerShell executable")
    argv = (str(powershell), "-NoProfile", "-NonInteractive", "-File", str(HCS_SCRIPT),
            "-Cursor", str(cursor.record), "-VmId", vm)
    result = exe._bounded_process(argv, b"", seconds=_remaining(deadline, clock),
                                  stdout_limit=MAX_LOG_OUTPUT)
    _remaining(deadline, clock)
    if result.stderr or _file_digest(HCS_SCRIPT) != script_sha256:
        raise ValueError("collector error output or script drift")
    _remaining(deadline, clock)
    raw = _decode(result.stdout)
    hcs.normalize(raw, cursor, vm)
    return raw


_HOST_WORKER = (
    "import json,sys; from pathlib import Path; sys.path.insert(0,sys.argv[1]); "
    "from scripts.prepare_b06_direct_image import make_plan; "
    "from scripts.prepare_b06_direct_host_storage import observe; "
    "print(json.dumps(observe(make_plan(sys.argv[2],sys.argv[3]),"
    "Path(sys.argv[4]),Path(sys.argv[5])),sort_keys=True))"
)


def _host_paths(backing, export):
    for path, directory in ((backing, False), (export, True)):
        if not isinstance(path, Path) or not path.is_absolute() or ".." in path.parts:
            raise ValueError("invalid host path")
        for parent in path.parents:
            _checked_stat(parent, directory=True)
        _checked_stat(path, directory=directory)


def read_host(plan, backing: Path, export: Path, deadline: int, *, clock=time.monotonic_ns):
    """Read host capacity in a bounded child; recompute its conservative result."""
    direct.validate_plan(plan)
    _host_paths(backing, export)
    argv = (sys.executable, "-I", "-B", "-c", _HOST_WORKER, str(ROOT), plan.head,
            plan.session, str(backing), str(export))
    result = exe._bounded_process(argv, b"", seconds=_remaining(deadline, clock), stdout_limit=65536)
    _remaining(deadline, clock)
    if result.stderr:
        raise ValueError("host collector error output")
    verified = _reconcile_host(plan, backing, export, _decode(result.stdout))
    _remaining(deadline, clock)
    return verified


def _reconcile_host(plan, backing, export, raw):
    rows = raw.get("observations")
    if type(rows) is not list or len(rows) != 4:
        raise ValueError("host observation inventory")
    observations = tuple(host.VolumeObservation(**row) for row in rows)
    if any(row.path != str(path) for row, path in zip(observations, (backing, export)*2)):
        raise ValueError("host path binding mismatch")
    verified = host.evaluate(plan, observations[:2], observations[2:], 0, raw["elapsed_ns"])
    if raw != verified:
        raise ValueError("host observation reconciliation mismatch")
    return verified

def _safe_window(raw, cursor, vm):
    tail, events = hcs.normalize(raw, cursor, vm)
    if any(event.classification != "unrelated" for event in events):
        raise ValueError("attachment or lifecycle event requires reconciliation")
    return tail, events


def acquire(cursor, vm, collect, measure, deadline, clock):
    """Bracket metric acquisition with two HCS windows from one pinned anchor.

    No metrics on an already-invalid window; no rebind on a changed tail.
    Callbacks must enforce their own I/O bounds; late results never pass.
    """
    _remaining(deadline, clock)
    first = collect(cursor, vm, deadline)
    _remaining(deadline, clock)
    before, _ = _safe_window(first, cursor, vm)
    metrics = measure(deadline)
    _remaining(deadline, clock)
    if type(metrics) is not cur.Metrics or metrics.generation is None:
        raise ValueError("missing generation metrics")
    second = collect(cursor, vm, deadline)
    _remaining(deadline, clock)
    after, _ = _safe_window(second, cursor, vm)
    # Even an unrelated event arriving between the two windows is a refusal
    # in this conservative preparation slice; never splice snapshots.
    if before != after or first["anchor"] != second["anchor"] or first["records"] != second["records"]:
        raise ValueError("event window changed during metric acquisition")
    _remaining(deadline, clock)
    return second, metrics


def run_cycle(cycle: cur.ObservationCycle, collect, measure, *, clock=time.monotonic_ns):
    """Run an intent-bound observation, without constructing an operational Sample."""
    if type(cycle) is not cur.ObservationCycle:
        raise ValueError("invalid observation cycle")
    start = clock()
    monitor._uint(start)
    deadline = min(start + monitor.MAX_SAMPLE_NS,
                   cycle.fence.started_ns + cycle.fence.plan.duration_seconds * 10**9)
    return cycle.run(lambda cursor: acquire(cursor, cycle.vm, collect, measure, deadline, clock), clock)


class ProfileSession:
    """Bounded in-memory diagnostic observer of one fresh observation cycle.

    The original journal remains authoritative. A diagnostic failure after
    acceptance stops this session but does not undo the journal decision.
    Caller must persist diagnostics separately; no live adapter is enabled.
    """

    def __init__(self, cycle):
        if (type(cycle) is not cur.ObservationCycle or cycle.journal.count
                or cycle.journal.poisoned or cycle.fence.failure is not None):
            raise ValueError("fresh observation cycle required")
        self._cycle = cycle
        self._rows = []
        self._previous_finish = None
        self._stopped = False

    @property
    def stopped(self):
        return self._stopped

    @property
    def records(self):
        # Do not expose mutable internal trace rows.
        return json.loads(json.dumps(self._rows))

    def run(self, collect, measure, *, clock=time.monotonic_ns):
        """Measure callback receives (original deadline, fresh timing list)."""
        if self._stopped or len(self._rows) >= audit.MAX_TRACES:
            raise ValueError("profiling session stopped")
        if self._cycle.journal.count != 2*len(self._rows):
            self._stopped = True
            raise ValueError("profiling journal count changed")
        timings = []
        metric_ns = None
        start = _profile_clock()
        accepted = False
        result = None
        self._stopped = True

        def measured(deadline):
            nonlocal metric_ns
            before = _profile_clock()
            try:
                return measure(deadline, timings)
            finally:
                metric_ns = _profile_clock() - before

        try:
            result = run_cycle(self._cycle, collect, measured, clock=clock)
            accepted = True
        finally:
            finish = _profile_clock()
            row = {"timings": timings, "metric_ns": metric_ns, "cycle_ns": finish-start,
                   "finish_gap_ns": None if self._previous_finish is None else finish-self._previous_finish,
                   "accepted": accepted}
            try:
                checked = audit.audit_trace(**row)
            except (ValueError, TypeError, KeyError):
                # Preserve the original supervisor outcome; never retain arbitrary
                # malformed callback payloads in diagnostic records.
                self._rows.append({"reported_accepted": accepted, "audit": "REFUSED",
                                   "journal_records": self._cycle.journal.count})
            else:
                self._rows.append({"reported_accepted": accepted, "audit": "PASS",
                                   "journal_records": self._cycle.journal.count, "trace": checked,
                                   "input": {"timings": [{"stage": stage["stage"],
                                                          "elapsed_ns": stage["elapsed_ns"],
                                                          "returned": stage["returned"]}
                                                         for stage in checked["stages"]],
                                             "metric_ns": metric_ns, "cycle_ns": finish-start,
                                             "finish_gap_ns": row["finish_gap_ns"], "accepted": accepted}})
                self._previous_finish = finish
                self._stopped = not accepted or len(self._rows) >= audit.MAX_TRACES
        return result

    def aggregate(self):
        """Report the audited accepted prefix only, with explicit stop status."""
        rows = [row["input"] for row in self._rows
                if row["audit"] == "PASS" and row["reported_accepted"]]
        return {"attempts": len(self._rows), "stopped": self.stopped,
                "audited_successes": len(rows),
                "summary": audit.aggregate(rows) if rows else None,
                "operational_release": False}

def live_guest_metrics_disabled(_deadline):
    """No automatic Docker/WSL wake or operational metric acquisition."""
    raise RuntimeError("live guest and daemon acquisition not reviewed")
