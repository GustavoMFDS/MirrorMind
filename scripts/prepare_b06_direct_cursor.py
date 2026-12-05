"""Single-use, append-only cursor evidence and read-only observation cycles.

No operational authority, independent anti-rollback protection, or live transport.
The acquisition callback is responsible for bounding its own I/O.
"""
from __future__ import annotations

import json
import os
from dataclasses import asdict, dataclass
from pathlib import Path

from scripts import prepare_b06_direct_generation as gen
from scripts import prepare_b06_direct_hcs as hcs
from scripts import prepare_b06_direct_image as direct
from scripts import prepare_b06_direct_monitor as monitor
from scripts.validate_b06_build_context import _checked_stat, _read_regular

MAX_CYCLES = 300
MAX_RECORD = 4096


def _canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":")).encode()


def _header(plan, generation, cursor, vm, started_ns, shared, endpoint_digest=None):
    direct.validate_plan(plan)
    if type(generation) is not gen.Generation or type(cursor) is not hcs.Cursor:
        raise ValueError("invalid cursor binding")
    generation.validate()
    cursor.validate()
    if (type(vm) is not str or not hcs.UUID.fullmatch(vm) or direct._hash(vm) != generation.vm
            or cursor.record < generation.attachment_record or type(shared) is not bool):
        raise ValueError("invalid generation binding")
    monitor._uint(started_ns)
    deadline = started_ns + plan.duration_seconds * 10**9
    monitor._uint(deadline)
    header = {"schema": 1, "plan": plan.digest, "session": plan.session, "head": plan.head,
            "generation": asdict(generation), "cursor": asdict(cursor), "vm": vm,
            "start": started_ns, "deadline": deadline, "shared": shared}
    if endpoint_digest is not None:
        direct._hex(endpoint_digest, 64)
        header.update(schema=2, endpoint_digest=endpoint_digest)
    return header


def _directory(path):
    if not path.is_absolute() or ".." in path.parts:
        raise ValueError("absolute normalized cursor path required")
    for parent in (*path.parents, path):
        _checked_stat(parent, directory=True)
    st = _checked_stat(path, directory=True)
    return st.st_dev, st.st_ino


def _write(path, value):
    data = _canonical(value)
    if len(data) > MAX_RECORD:
        raise ValueError("cursor record exceeds bound")
    with path.open("xb") as f:
        if f.write(data) != len(data):
            raise OSError("short cursor record write")
        f.flush()
        os.fsync(f.fileno())


def _read_snapshot(path, header, *, retain_rows=False):
    """Validate the full cursor chain, optionally retaining the validated rows."""
    _directory(path)
    entries = []
    for p in path.iterdir():
        entries.append(p.name)
        if len(entries) > 1 + 2 * MAX_CYCLES:
            raise ValueError("cursor journal exceeds bound")
    if sorted(entries) != [f"{n:04d}.json" for n in range(len(entries))] or not entries:
        raise ValueError("cursor record inventory mismatch")
    if _read_regular(path / "0000.json", MAX_RECORD) != _canonical(header):
        raise ValueError("cursor header mismatch")
    state = {"cursor": header["cursor"], "last_digest": direct._hash(header),
             "at": header["start"], "pending": False, "terminal": False, "accepted": 0}
    rows = [header] if retain_rows else None
    for n in range(1, len(entries)):
        raw = _read_regular(path / f"{n:04d}.json", MAX_RECORD)
        row = json.loads(raw)
        if _canonical(row) != raw:
            raise ValueError("noncanonical cursor record")
        _advance(header, state, row)
        if rows is not None:
            rows.append(row)
    return state, len(entries) - 1, rows


def _read(path, header):
    state, count, _ = _read_snapshot(path, header)
    return state, count


def _advance(header, state, row):
    if (type(row) is not dict or set(row) != {"phase", "at", "cursor", "evidence", "previous"}
            or row["previous"] != state["last_digest"] or state["terminal"]):
        raise ValueError("cursor journal chain or terminal mismatch")
    at, phase, value = row["at"], row["phase"], row["cursor"]
    monitor._uint(at)
    if not state["at"] <= at < header["deadline"]:
        raise ValueError("cursor record clock or deadline")
    if type(value) is not dict or set(value) != {"record", "sha256"}:
        raise ValueError("invalid cursor record")
    hcs.Cursor(**value).validate()
    if phase == "intent":
        if state["pending"] or value != state["cursor"] or row["evidence"] is not None:
            raise ValueError("unexpected cursor intent")
        state["pending"] = True
    elif phase in ("accept", "refuse"):
        if not state["pending"]:
            raise ValueError("missing cursor intent")
        direct._hex(row["evidence"], 64)
        if phase == "refuse":
            if value != state["cursor"]:
                raise ValueError("refusal cannot advance cursor")
            state["terminal"] = True
        else:
            delta = value["record"] - state["cursor"]["record"]
            if not 0 <= delta <= gen.MAX_EVENTS or (delta == 0 and value != state["cursor"]):
                raise ValueError("invalid cursor transition")
            state["cursor"] = value
            state["accepted"] += 1
        state["pending"] = False
    else:
        raise ValueError("invalid cursor phase")
    state["at"] = at
    state["last_digest"] = direct._hash(row)


class CursorJournal:
    """Exclusive writer, no reopen path. A failed append poisons the writer."""

    def __init__(self, path: Path, plan, generation, cursor, vm, started_ns, *, shared_host_volume, endpoint_digest=None):
        self.header = _header(plan, generation, cursor, vm, started_ns, shared_host_volume, endpoint_digest)
        if path.name != f"b06-cursor-{plan.session}":
            raise ValueError("cursor session path mismatch")
        _directory(path.parent)
        path.mkdir()
        self.path = path
        self.identity = _directory(path)
        _write(path / "0000.json", self.header)
        self.state, self.count = _read(path, self.header)
        self.poisoned = False

    def append(self, phase, at, cursor, evidence=None):
        if self.poisoned:
            raise ValueError("cursor writer poisoned")
        try:
            if _directory(self.path) != self.identity:
                raise ValueError("cursor directory replaced")
            state, count = _read(self.path, self.header)
            if state != self.state or count != self.count or count >= 2 * MAX_CYCLES:
                raise ValueError("cursor journal changed or full")
            row = {"phase": phase, "at": at, "cursor": asdict(cursor),
                   "evidence": evidence, "previous": state["last_digest"]}
            _advance(self.header, state, row)
            _write(self.path / f"{count+1:04d}.json", row)
            if _directory(self.path) != self.identity:
                raise ValueError("cursor directory replaced")
            checked, new_count = _read(self.path, self.header)
            if checked != state or new_count != count + 1:
                raise ValueError("cursor readback mismatch")
            self.state, self.count = checked, new_count
        except BaseException:
            self.poisoned = True
            raise


def inspect(path: Path, header, expected_header_sha256):
    """Read-only inspection; never resume an interrupted or accepted journal."""
    if direct._hash(header) != expected_header_sha256:
        raise ValueError("cursor header pin mismatch")
    state, count = _read(path, header)
    return {**state, "records": count, "operator_reconciliation_required": True,
            "resume_authorized": False, "execution_authorized": False}


@dataclass(frozen=True)
class Metrics:
    generation: gen.Generation | None
    backing_free: int
    export_free: int
    guest_free: int
    endpoint_digest: str | None = None


class ObservationCycle:
    """One acquisition per persisted intent; no automatic rebind or retry."""

    def __init__(self, journal: CursorJournal, plan, generation, cursor, vm, started_ns, *, shared_host_volume, endpoint_digest=None):
        expected = _header(plan, generation, cursor, vm, started_ns, shared_host_volume, endpoint_digest)
        if (type(journal) is not CursorJournal or journal.header != expected or journal.count
                or journal.poisoned):
            raise ValueError("fresh cursor journal required")
        # Exclusive in-process binding, even before the first acquisition.
        if getattr(journal, "_bound", False):
            raise ValueError("cursor journal already bound")
        journal._bound = True
        self.journal, self.cursor, self.vm = journal, cursor, vm
        self.fence = gen.GenerationFence(plan, generation, cursor.record, started_ns,
                                         shared_host_volume=shared_host_volume)

    def run(self, acquire, clock):
        if self.fence.failure is not None or self.journal.poisoned:
            raise ValueError("observation cycle terminal")
        started = clock()
        try:
            self.journal.append("intent", started, self.cursor)
        except Exception:
            self.fence.failure = "cursor intent persistence failed"
            raise
        evidence = direct._hash({"refused": "acquisition or validation failed"})
        try:
            raw, metrics = acquire(self.cursor)
            finished = clock()
            if type(metrics) is not Metrics:
                raise ValueError("missing acquisition metrics")
            if metrics.endpoint_digest != self.journal.header.get("endpoint_digest"):
                raise ValueError("endpoint evidence does not match persisted pin")
            if metrics.endpoint_digest is not None:
                direct._hex(metrics.endpoint_digest, 64)
            tail, events = hcs.normalize(raw, self.cursor, self.vm)
            window = gen.Window(metrics.generation, started, finished, self.cursor.record,
                                tail.record, events, True, metrics.backing_free,
                                metrics.export_free, metrics.guest_free)
            evidence_input = {"events": raw, "window": asdict(window)}
            if metrics.endpoint_digest is not None:
                evidence_input["endpoint_digest"] = metrics.endpoint_digest
            evidence = direct._hash(evidence_input)
            hcs.apply(self.fence, raw, self.cursor, self.vm, window, finished)
        except Exception:  # noqa: BLE001 - untrusted acquisition callback must fail closed
            self.fence.failure = self.fence.failure or "acquisition or validation failed"
            # A bounded, known intent timestamp is safe even when the clock failed.
            self.journal.append("refuse", started, self.cursor, evidence)
            raise ValueError(self.fence.failure) from None
        try:
            self.journal.append("accept", finished, tail, evidence)
        except Exception:
            self.fence.failure = "cursor acceptance persistence failed"
            raise
        self.cursor = tail
        return {**self.fence.status(), "cursor_sha256": tail.sha256,
                "persisted_records": self.journal.count, "operational_sample": False}
