"""Offline ALT-02 evidence contracts; no collector or execution authority."""
from __future__ import annotations

from dataclasses import dataclass
from threading import Lock
from typing import Literal, Protocol

from scripts.prepare_b06_direct_image import _hex

MAX_WINDOW_NS = 3_000_000_000
MAX_SESSION_NS = 300_000_000_000
MAX_EVENTS = 1000


def validate_session_time(
    session_started_ns: int,
    last_ns: int,
    accepted: int,
    started_ns: int,
    deadline_ns: int,
    now_ns: int,
) -> None:
    """Validate the same monotonic-time contract for memory and journal paths.

    Timestamps are caller-supplied measurements, not a trusted clock. The
    shared rule prevents durable intent from accepting a cycle the in-memory
    session would reject.
    """
    for value in (session_started_ns, last_ns, started_ns, deadline_ns, now_ns):
        _uint(value)
    if type(accepted) is not int or accepted < 0:
        raise ValueError("invalid accepted cycle count")
    if (
        not last_ns <= started_ns <= now_ns < deadline_ns
        or now_ns - last_ns > MAX_WINDOW_NS
        or deadline_ns - started_ns > MAX_WINDOW_NS
        or deadline_ns - session_started_ns > MAX_SESSION_NS
        or (accepted > 0 and now_ns == last_ns)
    ):
        raise ValueError("session time boundary")


def _uint(value: int) -> None:
    if type(value) is not int or not 0 <= value < 2**63:
        raise ValueError("invalid unsigned measurement")


@dataclass(frozen=True)
class Identity:
    platform: Literal["windows", "linux"]
    generation: str
    runtime: str
    storage: str

    def validate(self) -> None:
        if self.platform not in ("windows", "linux"):
            raise ValueError("unsupported platform")
        for value in (self.generation, self.runtime, self.storage):
            _hex(value, 64)


@dataclass(frozen=True)
class Event:
    sequence: int
    classification: Literal["unrelated", "changed", "unknown"]


@dataclass(frozen=True)
class Window:
    identity: Identity
    source: str
    before: int
    after: int
    started_ns: int
    finished_ns: int
    complete: bool
    events: tuple[Event, ...]


@dataclass(frozen=True)
class Resources:
    identity: Identity
    sampled_ns: int
    free_bytes: int
    used_bytes: int


@dataclass(frozen=True)
class Enforcement:
    identity: Identity
    policy_digest: str
    evidence_digest: str
    sampled_ns: int


@dataclass(frozen=True)
class ProcessReceipt:
    identity: Identity
    finished_ns: int
    remaining_processes: int
    cleanup_verified: bool


@dataclass(frozen=True)
class Custody:
    identity: Identity
    evidence_digest: str
    sampled_ns: int
    ambiguous: bool


class IdentityProvider(Protocol):
    def identify(self, deadline_ns: int) -> Identity: ...


class EventCollector(Protocol):
    def collect(self, cursor: int, deadline_ns: int) -> Window: ...


class ResourceObserver(Protocol):
    def observe(self, deadline_ns: int) -> Resources: ...


class ResourceEnforcer(Protocol):
    def inspect_enforcement(self, deadline_ns: int) -> Enforcement: ...


class ProcessSupervisor(Protocol):
    def inspect_cleanup(self, deadline_ns: int) -> ProcessReceipt: ...


class CustodyVerifier(Protocol):
    def inspect_custody(self, deadline_ns: int) -> Custody: ...


def validate_window(window: Window, identity: Identity, source: str, cursor: int,
                    started_ns: int, deadline_ns: int, now_ns: int) -> None:
    """Check normalized fixture structure, not authenticity or authority."""
    identity.validate()
    _hex(source, 64)
    for value in (cursor, started_ns, deadline_ns, now_ns):
        _uint(value)
    if (type(window) is not Window or type(window.identity) is not Identity
            or window.identity != identity or window.source != source):
        raise ValueError("identity or source mismatch")
    for value in (window.before, window.after, window.started_ns, window.finished_ns):
        _uint(value)
    if not started_ns <= window.started_ns <= window.finished_ns <= now_ns < deadline_ns:
        raise ValueError("invalid observation deadline")
    if deadline_ns - started_ns > MAX_WINDOW_NS:
        raise ValueError("deadline exceeds bound")
    if (window.complete is not True or type(window.events) is not tuple
            or len(window.events) > MAX_EVENTS or window.before != cursor
            or window.after != cursor + len(window.events)):
        raise ValueError("incomplete event window")
    for sequence, event in enumerate(window.events, cursor + 1):
        if (type(event) is not Event or type(event.sequence) is not int
                or event.sequence != sequence or event.classification != "unrelated"):
            raise ValueError("invalid event continuity")


def offline_status() -> dict[str, bool]:
    return {"execution_authorized": False, "operational_monitoring_verified": False,
            "enforcement_verified": False}

def _fresh(identity: Identity, actual: Identity, sampled_ns: int,
           started_ns: int, deadline_ns: int, now_ns: int) -> None:
    identity.validate()
    if type(actual) is not Identity or actual != identity:
        raise ValueError("evidence identity mismatch")
    for value in (sampled_ns, started_ns, deadline_ns, now_ns):
        _uint(value)
    if not started_ns <= sampled_ns <= now_ns < deadline_ns:
        raise ValueError("stale or late evidence")
    if deadline_ns - started_ns > MAX_WINDOW_NS:
        raise ValueError("deadline exceeds bound")


def validate_resources(record: Resources, identity: Identity, started_ns: int,
                       deadline_ns: int, now_ns: int, minimum_free: int,
                       maximum_used: int) -> None:
    if type(record) is not Resources:
        raise ValueError("invalid resource record")
    _fresh(identity, record.identity, record.sampled_ns, started_ns, deadline_ns, now_ns)
    for value in (record.free_bytes, record.used_bytes, minimum_free, maximum_used):
        _uint(value)
    if record.free_bytes < minimum_free or record.used_bytes > maximum_used:
        raise ValueError("resource boundary refused")


def validate_enforcement(record: Enforcement, identity: Identity, policy_digest: str,
                         started_ns: int, deadline_ns: int, now_ns: int) -> None:
    """Validate claimed evidence binding only, never certify physical enforcement."""
    if type(record) is not Enforcement:
        raise ValueError("invalid enforcement record")
    _fresh(identity, record.identity, record.sampled_ns, started_ns, deadline_ns, now_ns)
    for digest in (policy_digest, record.policy_digest, record.evidence_digest):
        _hex(digest, 64)
    if record.policy_digest != policy_digest:
        raise ValueError("policy mismatch")


def validate_cleanup(record: ProcessReceipt, identity: Identity, started_ns: int,
                     deadline_ns: int, now_ns: int) -> None:
    if type(record) is not ProcessReceipt:
        raise ValueError("invalid process receipt")
    _fresh(identity, record.identity, record.finished_ns, started_ns, deadline_ns, now_ns)
    _uint(record.remaining_processes)
    if record.remaining_processes != 0 or record.cleanup_verified is not True:
        raise ValueError("cleanup unverified")


def validate_custody(record: Custody, identity: Identity, started_ns: int,
                     deadline_ns: int, now_ns: int) -> None:
    if type(record) is not Custody:
        raise ValueError("invalid custody record")
    _fresh(identity, record.identity, record.sampled_ns, started_ns, deadline_ns, now_ns)
    _hex(record.evidence_digest, 64)
    if record.ambiguous is not False:
        raise ValueError("ambiguous custody")


@dataclass(frozen=True)
class OfflineAcquisition:
    """Supplied fixture records only; this type cannot dispatch collectors."""
    initial_identity: Identity
    before: Window
    resources: Resources
    enforcement: Enforcement
    cleanup: ProcessReceipt
    custody: Custody
    after: Window
    final_identity: Identity


class OfflineSession:
    """Single-generation structural reconciliation; no I/O or resume authority."""

    def __init__(self, identity: Identity, source: str, policy_digest: str,
                 cursor: int, started_ns: int, minimum_free: int, maximum_used: int):
        if type(identity) is not Identity:
            raise ValueError("invalid identity")
        identity.validate()
        _hex(source, 64)
        _hex(policy_digest, 64)
        for value in (cursor, started_ns, minimum_free, maximum_used):
            _uint(value)
        self._identity = identity
        self._source = source
        self._policy = policy_digest
        self._cursor = cursor
        self._started = self._last = started_ns
        self._minimum_free = minimum_free
        self._maximum_used = maximum_used
        self._refused = False
        self._accepted = 0
        self._lock = Lock()

    @property
    def status(self) -> dict[str, bool | int]:
        with self._lock:
            return {**offline_status(), "refused": self._refused,
                    "accepted": self._accepted, "cursor": self._cursor}

    def validate_time(self, started_ns: int, deadline_ns: int, now_ns: int) -> None:
        """Validate the next cycle clock without advancing evidence or cursor state."""
        with self._lock:
            if self._refused:
                raise ValueError("session permanently refused")
            validate_session_time(
                self._started, self._last, self._accepted,
                started_ns, deadline_ns, now_ns,
            )

    def reconcile(self, record: OfflineAcquisition, started_ns: int,
                  deadline_ns: int, now_ns: int) -> None:
        with self._lock:
            self._reconcile_locked(record, started_ns, deadline_ns, now_ns)

    def _reconcile_locked(self, record: OfflineAcquisition, started_ns: int,
                          deadline_ns: int, now_ns: int) -> None:
        if self._refused:
            raise ValueError("session permanently refused")
        try:
            self._check(record, started_ns, deadline_ns, now_ns)
        except (ValueError, TypeError, AttributeError):
            self._refused = True
            raise ValueError("acquisition refused") from None
        self._cursor = record.after.after
        self._last = now_ns
        self._accepted += 1

    def _check(self, record: OfflineAcquisition, started_ns: int,
               deadline_ns: int, now_ns: int) -> None:
        validate_session_time(
            self._started, self._last, self._accepted,
            started_ns, deadline_ns, now_ns,
        )
        if type(record) is not OfflineAcquisition:
            raise ValueError("invalid acquisition")
        for identity in (record.initial_identity, record.final_identity):
            if type(identity) is not Identity or identity != self._identity:
                raise ValueError("generation drift")
        for window in (record.before, record.after):
            validate_window(window, self._identity, self._source, self._cursor,
                            started_ns, deadline_ns, now_ns)
        before, after = record.before, record.after
        if (before.after != after.after or before.events != after.events
                or before.finished_ns > after.started_ns):
            raise ValueError("event window drift")
        args = (self._identity, before.finished_ns, deadline_ns, after.started_ns)
        validate_resources(record.resources, *args, self._minimum_free, self._maximum_used)
        validate_enforcement(record.enforcement, self._identity, self._policy,
                             before.finished_ns, deadline_ns, after.started_ns)
        validate_cleanup(record.cleanup, *args)
        validate_custody(record.custody, *args)
