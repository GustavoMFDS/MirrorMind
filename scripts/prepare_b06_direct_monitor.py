"""Preparation-only monitored storage and recovery decisions; no live dispatch."""
from __future__ import annotations

from dataclasses import dataclass

from scripts import prepare_b06_direct_image as direct
from scripts.prepare_b06_direct_executor import _fields, _strict_json

GIB = 1024**3
WRITABLE_BUDGET = GIB
MIN_RESERVE = 25 * GIB
SAMPLE_TARGET_NS = 10**9
MAX_SAMPLE_NS = 3 * 10**9
RECOVERY_NS = 30 * 10**9


def _uint(value):
    if type(value) is not int or not 0 <= value < 2**63:
        raise ValueError("invalid nonnegative measurement")


@dataclass(frozen=True)
class StorageIdentity:
    daemon: str
    backing_store: str
    export_store: str

    def validate(self):
        for value in (self.daemon, self.backing_store, self.export_store):
            direct._hex(value, 64)


@dataclass(frozen=True)
class Sample:
    identity: StorageIdentity
    container_id: str
    sampled_ns: int
    writable_bytes: int
    backing_free_bytes: int
    export_free_bytes: int
    exported_bytes: int


class PreparationMonitor:
    """Pure consumer of externally measured observations, not a hard quota."""

    def __init__(self, plan: direct.Plan, identity: StorageIdentity, container_id: str, started_ns: int):
        direct.validate_plan(plan)
        if type(identity) is not StorageIdentity:
            raise ValueError("invalid storage identity")
        identity.validate()
        direct._hex(container_id, 64)
        _uint(started_ns)
        self.plan = plan
        self.identity = identity
        self.container_id = container_id
        self.started_ns = started_ns
        self.last_ns = started_ns
        self.last_sample = None
        self.failure = None
        self.samples = 0
        self.peak_writable = 0

    def _stop(self, reason):
        if self.failure is None:
            self.failure = reason
        raise ValueError(self.failure)

    def _time(self, now_ns):
        if self.failure is not None:
            self._stop(self.failure)
        try:
            _uint(now_ns)
        except ValueError:
            self._stop("invalid clock")
        if now_ns < self.last_ns or now_ns - self.started_ns >= self.plan.duration_seconds * 10**9:
            self._stop("clock regression or preparation deadline")

    def observe(self, sample: Sample, now_ns: int):
        self._time(now_ns)
        if type(sample) is not Sample or type(sample.identity) is not StorageIdentity or sample.identity != self.identity or sample.container_id != self.container_id:
            self._stop("storage or container identity changed")
        try:
            for value in (sample.sampled_ns, sample.writable_bytes, sample.backing_free_bytes,
                          sample.export_free_bytes, sample.exported_bytes):
                _uint(value)
        except ValueError:
            self._stop("invalid measurement")
        previous_tick = self.started_ns if self.last_sample is None else self.last_sample.sampled_ns
        if (sample.sampled_ns < previous_tick or (self.last_sample is not None and sample.sampled_ns == previous_tick)
                or sample.sampled_ns > now_ns or now_ns - sample.sampled_ns > MAX_SAMPLE_NS
                or sample.sampled_ns - previous_tick > MAX_SAMPLE_NS or now_ns - previous_tick > MAX_SAMPLE_NS):
            self._stop("stale, missing or regressed sample")
        if sample.writable_bytes >= WRITABLE_BUDGET or sample.exported_bytes > self.plan.output_max_bytes:
            self._stop("storage budget exceeded")
        if self.last_sample is not None and sample.exported_bytes < self.last_sample.exported_bytes:
            self._stop("export byte count regressed")
        # Reserve the unused export allowance and the unused writable allowance;
        # charge both against each observed volume if they are the same volume.
        remaining_write = WRITABLE_BUDGET - sample.writable_bytes
        remaining_export = self.plan.output_max_bytes - sample.exported_bytes
        same = self.identity.backing_store == self.identity.export_store
        if (same and sample.backing_free_bytes != sample.export_free_bytes):
            self._stop("inconsistent shared-volume measurement")
        backing_required = MIN_RESERVE + remaining_write + (remaining_export if same else 0)
        export_required = MIN_RESERVE + remaining_export + (remaining_write if same else 0)
        if sample.backing_free_bytes < backing_required or sample.export_free_bytes < export_required:
            self._stop("free space reserve breached")
        if self.samples == 0 and (sample.exported_bytes != 0 or sample.writable_bytes != 0):
            self._stop("preparation baseline not empty")
        self.last_sample = sample
        self.last_ns = now_ns
        self.samples += 1
        self.peak_writable = max(self.peak_writable, sample.writable_bytes)
        return self.status()

    def tick(self, now_ns: int):
        self._time(now_ns)
        if self.last_sample is None or now_ns - self.last_sample.sampled_ns > MAX_SAMPLE_NS:
            self._stop("missing fresh measurement")
        self.last_ns = now_ns
        return self.status()

    def status(self):
        return {"fictional_samples": self.samples, "peak_writable_bytes": self.peak_writable,
                "terminal_failure": self.failure, "hard_quota_enforced": False,
                "actual_monitoring_verified": False, "execution_authorized": False}


@dataclass(frozen=True)
class InterruptedOperation:
    plan_digest: str
    daemon: str
    container_id: str | None
    step: str
    failed_ns: int


@dataclass(frozen=True)
class Observation:
    daemon: str
    container_id: str
    name: str
    base: str
    state: str
    restart_policy: str
    no_inflight_operations: bool


def recovery_decision(plan: direct.Plan, intent: InterruptedOperation, observed: Observation | None, now_ns: int):
    """Return a nonauthorizing local-operator proposal; never stop by name."""
    direct.validate_plan(plan)
    if type(intent) is not InterruptedOperation or intent.plan_digest != plan.digest or intent.step not in direct.STEPS:
        raise ValueError("invalid recovery intent")
    direct._hex(intent.daemon, 64)
    _uint(intent.failed_ns)
    _uint(now_ns)
    if intent.container_id is not None:
        direct._hex(intent.container_id, 64)
    decision = "UNCERTAIN_OPERATOR_REQUIRED"
    argv = None
    if (intent.container_id is not None and intent.failed_ns <= now_ns < intent.failed_ns + RECOVERY_NS
            and type(observed) is Observation and observed.daemon == intent.daemon
            and observed.container_id == intent.container_id and observed.name == "/" + plan.name
            and observed.base == direct.BASE and observed.restart_policy == "no"
            and type(observed.no_inflight_operations) is bool):
        if observed.state == "running" and intent.step not in {"create", "commit", "export"}:
            decision = "PROPOSE_EXACT_ID_STOP"
            argv = (*direct.CONTEXT, "stop", "--timeout=5", intent.container_id)
        elif observed.state in {"created", "exited"} and observed.no_inflight_operations and intent.step not in {"create", "commit", "export"}:
            decision = "STOPPED_REVIEW_ONLY"
    return {"decision": decision, "proposed_stop_argv": argv, "retry_allowed": False,
            "commit_allowed": False, "cleanup_allowed": False, "actual_recovery_verified": False,
            "execution_authorized": False}


def inspect_writable_size(raw: bytes, plan: direct.Plan, cid: str) -> int:
    """Extract the reported writable-layer size; not physical backing usage."""
    direct.validate_plan(plan)
    direct._hex(cid, 64)
    obj = _strict_json(raw)
    _fields(obj, {"Id": cid, "Name": "/" + plan.name, "Image": direct.BASE})
    size = obj.get("SizeRw")
    _uint(size)
    return size


def monitoring_command(plan: direct.Plan, cid: str):
    """Inert exact-ID observation command; no transport."""
    direct.validate_plan(plan)
    direct._hex(cid, 64)
    return (*direct.CONTEXT, "inspect", "--size", cid)


def recovery_commands(plan: direct.Plan, intent: InterruptedOperation, observed: Observation | None, now_ns: int):
    decision = recovery_decision(plan, intent, observed, now_ns)
    if decision["decision"] != "PROPOSE_EXACT_ID_STOP":
        raise ValueError("recovery command proposal refused")
    cid = intent.container_id
    # A future operator must revalidate the same daemon and ownership before each
    # operation, including a separately bounded wait and fresh terminal inspect.
    return (decision["proposed_stop_argv"], (*direct.CONTEXT, "wait", cid),
            (*direct.CONTEXT, "inspect", cid))


def dispatch_recovery_locked():
    raise RuntimeError("B-06 live recovery is disabled")
