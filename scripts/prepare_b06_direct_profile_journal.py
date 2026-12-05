"""Exclusive diagnostic evidence writer; cursor journal remains authoritative."""
from __future__ import annotations

import json
import os

from scripts import prepare_b06_direct_cursor as cur
from scripts import prepare_b06_direct_image as direct
from scripts import prepare_b06_direct_profile_audit as audit
from scripts import prepare_b06_direct_supervisor as sup
from scripts.validate_b06_build_context import _read_regular

MAX_RECORD = 8192


def _header(cursor_header):
    return {"schema": 1, "head": cursor_header["head"], "session": cursor_header["session"],
            "cursor_header_sha256": direct._hash(cursor_header)}


def _paths(path, cursor_header):
    session = cursor_header["session"]
    direct._hex(session, 32)
    if path.name != f"b06-profile-{session}":
        raise ValueError("diagnostic session path mismatch")
    return path.with_name(f"b06-cursor-{session}")


def _write(path, row):
    data = cur._canonical(row)
    if len(data) > MAX_RECORD:
        raise ValueError("diagnostic record exceeds bound")
    with path.open("xb") as stream:
        if stream.write(data) != len(data):
            raise OSError("short diagnostic write")
        stream.flush()
        os.fsync(stream.fileno())


def _load(path, limit):
    data = _read_regular(path, limit)
    row = json.loads(data)
    if type(row) is not dict or cur._canonical(row) != data:
        raise ValueError("noncanonical diagnostic or cursor record")
    return row


def _cursor_rows(path, header):
    state, count = cur._read(path, header)
    if count > 2*audit.MAX_TRACES:
        raise ValueError("cursor count exceeds diagnostic bound")
    rows = [header] + [_load(path / f"{n:04d}.json", cur.MAX_RECORD)
                       for n in range(1, count+1)]
    # Check that the second read still represents the validated cursor chain.
    if direct._hash(rows[-1]) != state["last_digest"] or cur._read(path, header) != (state, count):
        raise ValueError("cursor changed during diagnostic inspection")
    for n in range(1, len(rows)):
        if rows[n]["previous"] != direct._hash(rows[n-1]):
            raise ValueError("cursor prefix changed during inspection")
    return rows, state


def _check_payload(payload, attempt, cursor_rows, before, after):
    if type(payload) is not dict or set(payload) != {"reported_accepted", "audit", "input"}:
        raise ValueError("invalid diagnostic payload")
    accepted, status, inputs = payload["reported_accepted"], payload["audit"], payload["input"]
    if type(accepted) is not bool or type(status) is not str or status not in ("PASS", "REFUSED"):
        raise ValueError("invalid diagnostic outcome")
    if not before <= after <= before+2:
        raise ValueError("unexpected cursor advancement")
    phase = cursor_rows[after]["phase"] if after > before else None
    if accepted != (after == before+2 and phase == "accept"):
        raise ValueError("diagnostic outcome disagrees with cursor decision")
    if status == "REFUSED":
        if inputs is not None:
            raise ValueError("invalid diagnostic payload retained")
    else:
        if (type(inputs) is not dict or set(inputs) !=
                {"timings", "metric_ns", "cycle_ns", "finish_gap_ns", "accepted"}
                or inputs["accepted"] is not accepted
                or (inputs["finish_gap_ns"] is None) != (attempt == 1)):
            raise ValueError("invalid diagnostic input binding")
        audit.audit_trace(**inputs)
    return accepted and status == "PASS"


def _read(path, cursor_header, header):
    cursor_path = _paths(path, cursor_header)
    cur._directory(path)
    names = []
    for p in path.iterdir():
        names.append(p.name)
        if len(names) > 1+2*audit.MAX_TRACES:
            raise ValueError("diagnostic journal exceeds bound")
    if not names or sorted(names) != [f"{n:04d}.json" for n in range(len(names))]:
        raise ValueError("diagnostic record inventory mismatch")
    if _read_regular(path / "0000.json", MAX_RECORD) != cur._canonical(header):
        raise ValueError("diagnostic header mismatch")
    cursors, cursor_state = _cursor_rows(cursor_path, cursor_header)
    previous = direct._hash(header)
    before = 0
    pending = terminal = False
    completed = []
    for n in range(1, len(names)):
        row = _load(path / f"{n:04d}.json", MAX_RECORD)
        if (set(row) != {"phase", "attempt", "previous", "cursor_count", "cursor_digest", "payload"}
                or row["previous"] != previous or terminal
                or type(row["attempt"]) is not int or row["attempt"] != (n+1)//2):
            raise ValueError("diagnostic chain or terminal mismatch")
        index = row["cursor_count"]
        if (type(index) is not int or not 0 <= index < len(cursors)
                or row["cursor_digest"] != direct._hash(cursors[index])):
            raise ValueError("diagnostic cursor prefix mismatch")
        if n % 2:
            if row["phase"] != "intent" or index != before or row["payload"] is not None:
                raise ValueError("invalid diagnostic intent")
            pending = True
        else:
            if row["phase"] != "complete" or not pending:
                raise ValueError("invalid diagnostic completion")
            keep_going = _check_payload(row["payload"], row["attempt"], cursors, before, index)
            completed.append(row["payload"])
            before, pending = index, False
            terminal = not keep_going or len(completed) == audit.MAX_TRACES
        previous = direct._hash(row)
    count = len(cursors)-1
    if not before <= count <= before+(2 if pending else 0):
        raise ValueError("cursor advanced outside diagnostic intent")
    return {"records": len(names)-1, "last_digest": previous, "pending": pending,
            "terminal": terminal, "completed": completed, "bound_cursor_count": before,
            "cursor_count": count, "cursor_digest": cursor_state["last_digest"],
            "cursor_pending": cursor_state["pending"], "cursor_terminal": cursor_state["terminal"],
            "cursor_accepted": cursor_state["accepted"]}


def inspect(path, cursor_header, expected_header_sha256):
    """Read only; the caller must supply an independently retained header pin."""
    header = _header(cursor_header)
    if direct._hash(header) != expected_header_sha256:
        raise ValueError("diagnostic header pin mismatch")
    state = _read(path, cursor_header, header)
    inputs = [row["input"] for row in state["completed"]
              if row["reported_accepted"] and row["audit"] == "PASS"]
    return {**state, "summary": audit.aggregate(inputs) if inputs else None,
            "operator_reconciliation_required": True, "resume_authorized": False,
            "execution_authorized": False, "operational_release": False}


class DurableProfileSession:
    """Serialized, single-use writer. No recovery writer or live adapter."""

    def __init__(self, cycle):
        self.profile = sup.ProfileSession(cycle)
        self.cursor = cycle.journal
        self.cursor_header = json.loads(cur._canonical(self.cursor.header))
        self.header = _header(self.cursor_header)
        self.path = self.cursor.path.with_name(f"b06-profile-{self.header['session']}")
        cur._directory(self.path.parent)
        self.path.mkdir()
        self.identity = cur._directory(self.path)
        self.cursor_identity = cur._directory(self.cursor.path)
        _write(self.path / "0000.json", self.header)
        self.state = _read(self.path, self.cursor_header, self.header)
        self.stopped = False

    def _verify_identity(self):
        if (cur._directory(self.path) != self.identity
                or cur._directory(self.cursor.path) != self.cursor_identity):
            raise ValueError("diagnostic or cursor directory replaced")

    def _append(self, phase, payload=None):
        self._verify_identity()
        current = _read(self.path, self.cursor_header, self.header)
        if phase == "intent":
            if current != self.state or current["pending"] or current["terminal"]:
                raise ValueError("diagnostic journal changed or stopped")
        else:
            # Only the cursor fields may advance between diagnostic writes.
            for key in ("records", "last_digest", "pending", "terminal", "completed", "bound_cursor_count"):
                if current[key] != self.state[key]:
                    raise ValueError("diagnostic journal changed")
            if not current["pending"]:
                raise ValueError("missing diagnostic intent")
        if (self.cursor.poisoned or current["cursor_count"] != self.cursor.count
                or current["cursor_digest"] != self.cursor.state["last_digest"]):
            raise ValueError("cursor writer uncertain")
        row = {"phase": phase, "attempt": current["records"]//2+1,
               "previous": current["last_digest"], "cursor_count": current["cursor_count"],
               "cursor_digest": current["cursor_digest"], "payload": payload}
        if phase == "complete":
            cursors, _ = _cursor_rows(self.cursor.path, self.cursor_header)
            _check_payload(payload, row["attempt"], cursors, current["bound_cursor_count"],
                           current["cursor_count"])
        _write(self.path / f"{current['records']+1:04d}.json", row)
        self._verify_identity()
        checked = _read(self.path, self.cursor_header, self.header)
        if checked["records"] != current["records"]+1 or checked["last_digest"] != direct._hash(row):
            raise ValueError("diagnostic readback mismatch")
        self.state = checked

    def run(self, collect, measure, **kwargs):
        if self.stopped:
            raise ValueError("durable diagnostic session stopped")
        self.stopped = True
        self._append("intent")
        try:
            result = self.profile.run(collect, measure, **kwargs)
        except Exception:
            self._complete()
            raise
        self._complete()
        self.stopped = self.profile.stopped
        return result

    def _complete(self):
        records = self.profile.records
        if len(records) != self.state["records"]//2+1:
            raise ValueError("missing diagnostic result")
        last = records[-1]
        payload = {key: last[key] for key in ("reported_accepted", "audit")}
        payload["input"] = last.get("input")
        self._append("complete", payload)
