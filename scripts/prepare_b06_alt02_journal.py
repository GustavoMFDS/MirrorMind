"""Exclusive offline ALT-02 journal with bounded trace and explicit uncertainty.

The journal is structural evidence only. A caller-supplied anchor detects
rollback only when the caller preserves that anchor independently.
"""
from __future__ import annotations

import copy
import json
from dataclasses import asdict, dataclass
from pathlib import Path
from threading import Lock

from scripts import prepare_b06_alt02_contracts as c
from scripts.prepare_b06_direct_cursor import _canonical, _directory, _write
from scripts.prepare_b06_direct_image import _hash, _hex
from scripts.validate_b06_build_context import _read_regular

MAX_RECORD = 4096
MAX_CYCLES = 300
MAX_SESSION_NS = c.MAX_SESSION_NS
MAX_NORMALIZED_EVIDENCE = 131_072
_HEADER_KEYS = {
    "schema", "identity_digest", "generation_digest", "source_digest",
    "policy_digest", "cursor", "session_started_ns", "minimum_free",
    "maximum_used", "directory_device", "directory_inode",
}
_ROW_KEYS = {
    "phase", "cycle", "cursor_before", "cursor_after", "started_ns",
    "deadline_ns", "now_ns", "identity_digest", "generation_digest",
    "source_digest", "policy_digest", "evidence_digest", "evidence_event_count",
    "refusal_code",
    "decision_digest", "previous",
}
_TRACE_FIELDS = (
    "cycle", "started_ns", "deadline_ns", "now_ns", "identity_digest",
    "generation_digest", "source_digest", "policy_digest", "evidence_digest",
    "evidence_event_count",
)


@dataclass(frozen=True)
class CycleTrace:
    """Non-sensitive, deterministic bindings for one offline acquisition."""

    cycle: int
    identity_digest: str
    generation_digest: str
    source_digest: str
    policy_digest: str
    started_ns: int
    deadline_ns: int
    now_ns: int
    evidence_digest: str | None
    evidence_event_count: int | None


@dataclass(frozen=True)
class JournalAnchor:
    """Expected journal identity and tail, for storage outside the journal."""

    device: int
    inode: int
    header_digest: str
    record_count: int
    tail_digest: str

    def validate(self) -> None:
        c._uint(self.device)
        c._uint(self.inode)
        c._uint(self.record_count)
        _hex(self.header_digest, 64)
        _hex(self.tail_digest, 64)


def _identity_payload(identity: c.Identity) -> dict[str, str]:
    if type(identity) is not c.Identity:
        raise ValueError("invalid identity")
    identity.validate()
    if type(identity.platform) is not str:
        raise ValueError("invalid platform")
    return {
        "platform": identity.platform,
        "generation": identity.generation,
        "runtime": identity.runtime,
        "storage": identity.storage,
    }


def _identity_digest(identity: c.Identity) -> str:
    return _hash(_identity_payload(identity))


def _generation_digest(identity: c.Identity) -> str:
    return _hash({"generation": identity.generation})


def _normalized_identity(value: object) -> dict[str, str]:
    if type(value) is not c.Identity:
        raise ValueError("invalid evidence identity")
    return _identity_payload(value)


def _normalized_window(value: object) -> dict[str, object]:
    if type(value) is not c.Window:
        raise ValueError("invalid evidence window")
    identity = _normalized_identity(value.identity)
    _hex(value.source, 64)
    for number in (value.before, value.after, value.started_ns, value.finished_ns):
        c._uint(number)
    if type(value.complete) is not bool or type(value.events) is not tuple:
        raise ValueError("invalid evidence window fields")
    if len(value.events) > c.MAX_EVENTS:
        raise ValueError("evidence event bound")
    events = []
    for event in value.events:
        if (type(event) is not c.Event or type(event.sequence) is not int
                or type(event.classification) is not str
                or event.classification not in ("unrelated", "changed", "unknown")):
            raise ValueError("invalid evidence event")
        c._uint(event.sequence)
        events.append({"sequence": event.sequence, "classification": event.classification})
    return {
        "identity": identity, "source": value.source, "before": value.before,
        "after": value.after, "started_ns": value.started_ns,
        "finished_ns": value.finished_ns, "complete": value.complete, "events": events,
    }


def normalized_evidence(record: c.OfflineAcquisition) -> dict[str, object]:
    """Return only the fixed normalized evidence schema; never retain free text."""
    if type(record) is not c.OfflineAcquisition:
        raise ValueError("invalid acquisition")
    resources = record.resources
    enforcement = record.enforcement
    cleanup = record.cleanup
    custody = record.custody
    if type(resources) is not c.Resources or type(enforcement) is not c.Enforcement:
        raise ValueError("invalid resource or enforcement evidence")
    if type(cleanup) is not c.ProcessReceipt or type(custody) is not c.Custody:
        raise ValueError("invalid cleanup or custody evidence")
    for number in (resources.sampled_ns, resources.free_bytes, resources.used_bytes,
                   enforcement.sampled_ns, cleanup.finished_ns,
                   cleanup.remaining_processes, custody.sampled_ns):
        c._uint(number)
    for digest in (enforcement.policy_digest, enforcement.evidence_digest,
                   custody.evidence_digest):
        _hex(digest, 64)
    if type(cleanup.cleanup_verified) is not bool or type(custody.ambiguous) is not bool:
        raise ValueError("invalid evidence flags")
    before = _normalized_window(record.before)
    after = _normalized_window(record.after)
    if (record.before.after - record.before.before != len(record.before.events)
            or record.after.after - record.after.before != len(record.after.events)):
        raise ValueError("evidence cursor and event count differ")
    payload = {
        "initial_identity": _normalized_identity(record.initial_identity),
        "before": before,
        "resources": {
            "identity": _normalized_identity(resources.identity),
            "sampled_ns": resources.sampled_ns,
            "free_bytes": resources.free_bytes, "used_bytes": resources.used_bytes,
        },
        "enforcement": {
            "identity": _normalized_identity(enforcement.identity),
            "policy_digest": enforcement.policy_digest,
            "evidence_digest": enforcement.evidence_digest,
            "sampled_ns": enforcement.sampled_ns,
        },
        "cleanup": {
            "identity": _normalized_identity(cleanup.identity),
            "finished_ns": cleanup.finished_ns,
            "remaining_processes": cleanup.remaining_processes,
            "cleanup_verified": cleanup.cleanup_verified,
        },
        "custody": {
            "identity": _normalized_identity(custody.identity),
            "evidence_digest": custody.evidence_digest,
            "sampled_ns": custody.sampled_ns, "ambiguous": custody.ambiguous,
        },
        "after": after,
        "final_identity": _normalized_identity(record.final_identity),
    }
    if len(_canonical(payload)) > MAX_NORMALIZED_EVIDENCE:
        raise ValueError("normalized evidence exceeds bound")
    return payload


def normalized_evidence_digest(record: c.OfflineAcquisition) -> str:
    return _hash(normalized_evidence(record))


def _header(identity: c.Identity, source: str, policy: str, cursor: int,
            started_ns: int, minimum_free: int, maximum_used: int,
            directory_identity: tuple[int, int]) -> dict[str, object]:
    _hex(source, 64)
    _hex(policy, 64)
    for number in (cursor, started_ns, minimum_free, maximum_used, *directory_identity):
        c._uint(number)
    return {
        "schema": 2,
        "identity_digest": _identity_digest(identity),
        "generation_digest": _generation_digest(identity),
        "source_digest": source,
        "policy_digest": policy,
        "cursor": cursor,
        "session_started_ns": started_ns,
        "minimum_free": minimum_free,
        "maximum_used": maximum_used,
        "directory_device": directory_identity[0],
        "directory_inode": directory_identity[1],
    }


def _decision_digest(row: dict[str, object]) -> str:
    return _hash({key: value for key, value in row.items()
                  if key not in ("decision_digest", "previous")})


def _validate_header(header: object, header_digest: str,
                     directory_identity: tuple[int, int]) -> None:
    if (type(header) is not dict or set(header) != _HEADER_KEYS
            or type(header.get("schema")) is not int or header["schema"] != 2
            or _hash(header) != header_digest):
        raise ValueError("journal header mismatch")
    for key in ("identity_digest", "generation_digest", "source_digest", "policy_digest"):
        _hex(header[key], 64)
    for key in ("cursor", "session_started_ns", "minimum_free", "maximum_used",
                "directory_device", "directory_inode"):
        c._uint(header[key])
    if (header["directory_device"], header["directory_inode"]) != directory_identity:
        raise ValueError("journal directory identity mismatch")


def _valid_intent_time(
    row: dict[str, object],
    header: dict[str, object],
    last_now: int | None,
    cycle: int,
) -> bool:
    previous = header["session_started_ns"] if last_now is None else last_now
    try:
        c.validate_session_time(
            header["session_started_ns"], previous, int(cycle > 0),
            row["started_ns"], row["deadline_ns"], row["now_ns"],
        )
    except (TypeError, ValueError):
        return False
    return True


def _validate_trace_fields(row: dict[str, object], header: dict[str, object]) -> None:
    for key in ("cycle", "started_ns", "deadline_ns", "now_ns"):
        c._uint(row[key])
    for key in ("identity_digest", "generation_digest", "source_digest", "policy_digest"):
        _hex(row[key], 64)
        if row[key] != header[key]:
            raise ValueError("trace context mismatch")
    evidence = row["evidence_digest"]
    if evidence is not None:
        _hex(evidence, 64)
    event_count = row["evidence_event_count"]
    if event_count is None:
        if evidence is not None:
            raise ValueError("evidence count missing")
    else:
        c._uint(event_count)
        if evidence is None or event_count > c.MAX_EVENTS:
            raise ValueError("invalid evidence event count")
    started = row["started_ns"]
    deadline = row["deadline_ns"]
    now = row["now_ns"]
    if (started < header["session_started_ns"] or not started <= now < deadline
            or deadline - started > c.MAX_WINDOW_NS
            or deadline > header["session_started_ns"] + MAX_SESSION_NS):
        raise ValueError("trace time boundary")


def _scan(path: Path, header_digest: str) -> dict[str, object]:
    _hex(header_digest, 64)
    directory_identity = _directory(path)
    names = []
    for entry in path.iterdir():
        names.append(entry.name)
        if len(names) > 1 + 2 * MAX_CYCLES:
            raise ValueError("journal inventory bound")
    if not names or sorted(names) != [f"{i:04d}.json" for i in range(len(names))]:
        raise ValueError("journal inventory mismatch")
    rows = []
    for index in range(len(names)):
        raw = _read_regular(path / f"{index:04d}.json", MAX_RECORD)
        row = json.loads(raw)
        if type(row) is not dict or _canonical(row) != raw:
            raise ValueError("noncanonical journal record")
        rows.append(row)
    header = rows[0]
    _validate_header(header, header_digest, directory_identity)
    cursor = header["cursor"]
    previous = header_digest
    pending_trace: dict[str, object] | None = None
    pending = refused = False
    accepted = cycle = 0
    last_now: int | None = None
    for row in rows[1:]:
        if (set(row) != _ROW_KEYS or row["previous"] != previous
                or type(row["phase"]) is not str):
            raise ValueError("journal chain mismatch")
        phase = row["phase"]
        if phase not in ("intent", "accept", "refuse") or row["refusal_code"] not in (
                None, "acquisition_refused"):
            raise ValueError("invalid journal decision")
        _validate_trace_fields(row, header)
        c._uint(row["cursor_before"])
        c._uint(row["cursor_after"])
        _hex(row["decision_digest"], 64)
        if row["decision_digest"] != _decision_digest(row):
            raise ValueError("decision digest mismatch")
        if phase == "intent":
            if (pending or refused or row["cycle"] != cycle + 1
                    or row["cursor_before"] != cursor
                    or row["cursor_after"] != cursor
                    or row["refusal_code"] is not None
                    or not _valid_intent_time(row, header, last_now, cycle)):
                raise ValueError("invalid intent transition")
            pending_trace = {key: row[key] for key in _TRACE_FIELDS}
            pending = True
            cycle = row["cycle"]
            last_now = row["now_ns"]
        else:
            if not pending or pending_trace is None:
                raise ValueError("missing journal intent")
            if any(row[key] != pending_trace[key] for key in _TRACE_FIELDS):
                raise ValueError("decision trace differs from intent")
            if row["cursor_before"] != cursor:
                raise ValueError("decision cursor mismatch")
            if phase == "accept":
                if (row["evidence_digest"] is None or row["refusal_code"] is not None
                        or row["evidence_event_count"] is None
                        or row["cursor_after"] - cursor != row["evidence_event_count"]
                        or not 0 <= row["cursor_after"] - cursor <= c.MAX_EVENTS):
                    raise ValueError("invalid acceptance")
                cursor = row["cursor_after"]
                accepted += 1
            else:
                if (row["cursor_after"] != cursor
                        or row["refusal_code"] != "acquisition_refused"):
                    raise ValueError("invalid refusal")
                refused = True
            pending = False
            pending_trace = None
        previous = _hash(row)
    if _directory(path) != directory_identity:
        raise ValueError("journal directory replaced during inspection")
    return {
        "cursor": cursor, "accepted": accepted, "pending": pending,
        "refused": refused, "cycle": cycle, "count": len(rows) - 1,
        "tail": previous, "device": directory_identity[0],
        "inode": directory_identity[1], "header_digest": header_digest,
        "last_now": last_now, "pending_trace": pending_trace,
    }


def _anchor(state: dict[str, object]) -> JournalAnchor:
    return JournalAnchor(
        device=state["device"], inode=state["inode"],
        header_digest=state["header_digest"], record_count=state["count"],
        tail_digest=state["tail"],
    )


def _anchor_matches(state: dict[str, object], expected: JournalAnchor) -> bool:
    expected.validate()
    return (
        state["device"] == expected.device and state["inode"] == expected.inode
        and state["header_digest"] == expected.header_digest
        and state["count"] == expected.record_count
        and state["tail"] == expected.tail_digest
    )


def inspect(path: Path, header_digest: str,
            expected_anchor: JournalAnchor | None = None) -> dict[str, object]:
    """Inspect structure and compare an optional caller-supplied external anchor.

    Successful file fsync and readback are not independent proof of survival
    across power loss or storage firmware behavior. An anchor is trustworthy
    only if preserved outside this journal under separate custody.
    """
    first = _scan(path, header_digest)
    second = _scan(path, header_digest)
    if second != first:
        raise ValueError("journal changed during inspection")
    if expected_anchor is not None and type(expected_anchor) is not JournalAnchor:
        raise ValueError("invalid inspection anchor")
    matched = None if expected_anchor is None else _anchor_matches(first, expected_anchor)
    return {
        **first,
        **c.offline_status(),
        "structural_integrity": True,
        "physical_persistence_confirmed": False,
        "resume_authorized": False,
        "supplied_anchor_match": matched,
        "rollback_detection": (
            "unavailable_no_external_anchor" if matched is None else
            "matched_supplied_anchor" if matched else "mismatch_supplied_anchor"
        ),
    }


class Journal:
    """Single-use writer. Every failed append poisons it; no reopen path exists."""

    def __init__(self, path: Path, identity: c.Identity, source: str, policy: str,
                 cursor: int, started_ns: int, minimum_free: int, maximum_used: int):
        c._uint(cursor)
        parent_identity = _directory(path.parent)
        path.mkdir()
        self._path = path
        self._identity = _directory(path)
        header = _header(identity, source, policy, cursor, started_ns,
                         minimum_free, maximum_used, self._identity)
        self.header_digest = _hash(header)
        self._header = header
        self._poisoned = False
        self._failure_phase: str | None = None
        self._lock = Lock()
        try:
            if _directory(path.parent) != parent_identity:
                raise ValueError("journal parent replaced")
            _write(path / "0000.json", header)
            self._state = _scan(path, self.header_digest)
        except BaseException:
            self._poisoned = True
            self._failure_phase = "header"
            raise

    @property
    def acknowledged_state(self) -> dict[str, object]:
        """Return a detached snapshot so callers cannot mutate writer state."""
        with self._lock:
            return copy.deepcopy(self._state)

    @property
    def last_acknowledged_anchor(self) -> JournalAnchor:
        with self._lock:
            return _anchor(self._state)

    @property
    def poisoned(self) -> bool:
        with self._lock:
            return self._poisoned

    @property
    def failure_phase(self) -> str | None:
        with self._lock:
            return self._failure_phase

    def append(self, phase: str, cursor_before: int, cursor_after: int,
               trace: CycleTrace, refusal_code: str | None = None) -> None:
        with self._lock:
            if self._poisoned:
                raise ValueError("writer poisoned")
            try:
                self._append(phase, cursor_before, cursor_after, trace, refusal_code)
            except BaseException:
                self._poisoned = True
                self._failure_phase = phase
                raise

    def _append(self, phase: str, cursor_before: int, cursor_after: int,
                trace: CycleTrace, refusal_code: str | None) -> None:
        state = self._state
        if (type(trace) is not CycleTrace or type(phase) is not str
                or _directory(self._path) != self._identity
                or _scan(self._path, self.header_digest) != state
                or state["count"] >= 2 * MAX_CYCLES or state["refused"]):
            raise ValueError("journal changed, closed, or bounded")
        c._uint(cursor_before)
        c._uint(cursor_after)
        if (trace.identity_digest != self._header["identity_digest"]
                or trace.generation_digest != self._header["generation_digest"]
                or trace.source_digest != self._header["source_digest"]
                or trace.policy_digest != self._header["policy_digest"]):
            raise ValueError("trace context mismatch")
        trace_payload = asdict(trace)
        candidate = {
            "phase": phase, "cycle": trace.cycle,
            "cursor_before": cursor_before, "cursor_after": cursor_after,
            "started_ns": trace.started_ns, "deadline_ns": trace.deadline_ns,
            "now_ns": trace.now_ns, "identity_digest": trace.identity_digest,
            "generation_digest": trace.generation_digest,
            "source_digest": trace.source_digest, "policy_digest": trace.policy_digest,
            "evidence_digest": trace.evidence_digest,
            "evidence_event_count": trace.evidence_event_count,
            "refusal_code": refusal_code, "previous": state["tail"],
        }
        _validate_trace_fields(candidate, self._header)
        if phase == "intent":
            valid = (
                not state["pending"] and trace.cycle == state["cycle"] + 1
                and cursor_before == state["cursor"] and cursor_after == cursor_before
                and refusal_code is None
                and _valid_intent_time(candidate, self._header,
                                       state["last_now"], state["cycle"])
            )
        elif phase in ("accept", "refuse"):
            pending_trace = state["pending_trace"]
            valid = (
                state["pending"] and type(pending_trace) is dict
                and all(trace_payload[key] == pending_trace[key] for key in _TRACE_FIELDS)
                and cursor_before == state["cursor"]
                and (0 <= cursor_after - cursor_before <= c.MAX_EVENTS
                     if phase == "accept" else cursor_after == cursor_before)
                and (trace.evidence_digest is not None
                     and trace.evidence_event_count == cursor_after - cursor_before
                     if phase == "accept" else
                     refusal_code == "acquisition_refused")
                and (refusal_code is None if phase == "accept" else True)
            )
        else:
            valid = False
        if not valid:
            raise ValueError("invalid journal transition")
        candidate["decision_digest"] = _decision_digest(candidate)
        if len(_canonical(candidate)) > MAX_RECORD:
            raise ValueError("journal record exceeds bound")
        _write(self._path / f'{state["count"] + 1:04d}.json', candidate)
        checked = _scan(self._path, self.header_digest)
        if (_directory(self._path) != self._identity
                or checked["count"] != state["count"] + 1
                or checked["tail"] != _hash(candidate)):
            raise ValueError("journal write reconciliation failed")
        self._state = checked


class DurableSession:
    """Offline reconciler and single-use journal; never authorizes execution or resume."""

    def __init__(self, path: Path, identity: c.Identity, source: str, policy_digest: str,
                 cursor: int, started_ns: int, minimum_free: int, maximum_used: int):
        self._session = c.OfflineSession(identity, source, policy_digest, cursor,
                                         started_ns, minimum_free, maximum_used)
        self._journal = Journal(path, identity, source, policy_digest, cursor,
                                started_ns, minimum_free, maximum_used)
        self._identity = identity
        self._source = source
        self._policy = policy_digest
        self._stopped = False
        self._persistence_uncertain = False
        self._lock = Lock()

    @property
    def last_acknowledged_anchor(self) -> JournalAnchor:
        return self._journal.last_acknowledged_anchor

    @property
    def status(self) -> dict[str, object]:
        with self._lock:
            acknowledged = self._journal.acknowledged_state
            anchor = self._journal.last_acknowledged_anchor
            try:
                structural = inspect(self._journal._path, self._journal.header_digest, anchor)
            except (OSError, ValueError, TypeError):
                structural = None
            anchor_match = (
                structural is not None and structural["supplied_anchor_match"] is True
            )
            uncertain = self._persistence_uncertain or not anchor_match
            return {
                **c.offline_status(),
                "stopped": self._stopped,
                "writer_poisoned": self._journal.poisoned,
                "failure_phase": self._journal.failure_phase,
                "accepted": acknowledged["accepted"],
                "cursor": acknowledged["cursor"],
                "pending": acknowledged["pending"],
                "refused": acknowledged["refused"],
                "structural_integrity": structural is not None,
                "structural_accepted": None if structural is None else structural["accepted"],
                "structural_cursor": None if structural is None else structural["cursor"],
                "structural_pending": None if structural is None else structural["pending"],
                "supplied_anchor_match": (
                    None if structural is None else structural["supplied_anchor_match"]
                ),
                "rollback_detection": (
                    "unavailable_structural_inspection_failed" if structural is None else
                    structural["rollback_detection"]
                ),
                "physical_persistence_confirmed": False,
                "persistence_outcome": (
                    "uncertain" if uncertain else
                    "acknowledged_pending" if acknowledged["pending"] else
                    "acknowledged_refusal" if acknowledged["refused"] else
                    "structurally_reconciled_unconfirmed_physical_persistence"
                ),
                "safe_complete": False,
                "resume_authorized": False,
            }

    def _append(self, phase: str, before: int, after: int, trace: CycleTrace,
                refusal_code: str | None = None) -> None:
        try:
            self._journal.append(phase, before, after, trace, refusal_code)
        except BaseException:
            self._persistence_uncertain = True
            self._stopped = True
            raise

    def reconcile(self, record: c.OfflineAcquisition, started_ns: int,
                  deadline_ns: int, now_ns: int) -> None:
        with self._lock:
            if self._stopped:
                raise ValueError("durable session stopped")
            try:
                self._session.validate_time(started_ns, deadline_ns, now_ns)
            except ValueError:
                self._stopped = True
                raise ValueError("acquisition refused") from None
            try:
                evidence = normalized_evidence(record)
                evidence_digest = _hash(evidence)
                evidence_event_count = len(record.before.events)
            except (ValueError, TypeError, AttributeError, OverflowError):
                evidence_digest = None
                evidence_event_count = None
            acknowledged = self._journal.acknowledged_state
            trace = CycleTrace(
                cycle=acknowledged["cycle"] + 1,
                identity_digest=_identity_digest(self._identity),
                generation_digest=_generation_digest(self._identity),
                source_digest=self._source, policy_digest=self._policy,
                started_ns=started_ns, deadline_ns=deadline_ns, now_ns=now_ns,
                evidence_digest=evidence_digest,
                evidence_event_count=evidence_event_count,
            )
            before = acknowledged["cursor"]
            self._append("intent", before, before, trace)
            try:
                self._session.reconcile(record, started_ns, deadline_ns, now_ns)
            except ValueError:
                self._append("refuse", before, before, trace, "acquisition_refused")
                self._stopped = True
                raise
            except BaseException:
                self._stopped = True
                raise
            after = self._session.status["cursor"]
            self._append("accept", before, after, trace)
            acknowledged = self._journal.acknowledged_state
            if (acknowledged["pending"] or acknowledged["refused"]
                    or acknowledged["cursor"] != after
                    or acknowledged["accepted"] != self._session.status["accepted"]):
                self._persistence_uncertain = True
                self._stopped = True
                raise ValueError("durable session reconciliation mismatch")
