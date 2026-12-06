"""Validate bounded normalized HCS log windows; no live execution authority."""
from __future__ import annotations

import re
from dataclasses import dataclass

from scripts import prepare_b06_direct_generation as gen
from scripts import prepare_b06_direct_image as direct
from scripts import prepare_b06_direct_monitor as monitor

CHANNEL = "Microsoft-Windows-Hyper-V-Compute-Operational"
PROVIDER = "Microsoft-Windows-Hyper-V-Compute"
UUID = re.compile(r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}")
FIELDS = {"record", "id", "provider", "channel", "vm", "result", "request", "resource", "sha256"}
ROOT_FIELDS = {"schema", "channel", "provider", "vm", "oldest_before", "oldest_after",
               "anchor", "latest", "records", "elapsed_ns", "enabled"}


@dataclass(frozen=True)
class Cursor:
    record: int
    sha256: str

    def validate(self):
        monitor._uint(self.record)
        if not self.record:
            raise ValueError("invalid cursor")
        direct._hex(self.sha256, 64)


def _record(row):
    if type(row) is not dict or set(row) != FIELDS:
        raise ValueError("invalid event schema")
    for key in ("record", "id"):
        monitor._uint(row[key])
    if (not row["record"] or row["provider"] != PROVIDER or row["channel"] != CHANNEL):
        raise ValueError("event source mismatch")
    for key, limit in (("vm", 64), ("result", 64), ("request", 32), ("resource", 256)):
        if type(row[key]) is not str or len(row[key]) > limit:
            raise ValueError("event field bound")
    direct._hex(row["sha256"], 64)


def classify(row, vm):
    _record(row)
    if not UUID.fullmatch(row["vm"]):
        return "unknown"
    if row["vm"] != vm:
        return "unrelated"
    if row["id"] == 2007 and row["resource"] == "VirtualMachine/Devices/Scsi/0/Attachments/3":
        if row["request"] == "Remove":
            return "detach"
        if row["request"] == "Add":
            return "attach"
    # Even successful lifecycle events may invalidate continuity.
    return "target_vm_event"


def normalize(raw, cursor: Cursor, vm: str):
    if type(cursor) is not Cursor:
        raise ValueError("invalid cursor type")
    cursor.validate()
    if type(vm) is not str or not UUID.fullmatch(vm):
        raise ValueError("invalid target VM")
    if type(raw) is not dict or set(raw) != ROOT_FIELDS:
        raise ValueError("invalid acquisition schema")
    if (type(raw["schema"]) is not int or raw["schema"] != 1 or raw["channel"] != CHANNEL
            or raw["provider"] != PROVIDER or raw["vm"] != vm or raw["enabled"] is not True):
        raise ValueError("invalid acquisition identity")
    for key in ("oldest_before", "oldest_after", "elapsed_ns"):
        monitor._uint(raw[key])
    if (not 0 < raw["oldest_before"] <= raw["oldest_after"] <= cursor.record
            or raw["elapsed_ns"] > monitor.MAX_SAMPLE_NS):
        raise ValueError("log boundary or deadline refused")
    anchor, latest, rows = raw["anchor"], raw["latest"], raw["records"]
    _record(anchor)
    _record(latest)
    if anchor["record"] != cursor.record or anchor["sha256"] != cursor.sha256:
        raise ValueError("anchor mismatch")
    if (type(rows) is not list or len(rows) > gen.MAX_EVENTS
            or latest["record"] - cursor.record != len(rows)):
        raise ValueError("incomplete event window")
    events = []
    for number, row in enumerate(rows, cursor.record + 1):
        _record(row)
        if row["record"] != number:
            raise ValueError("event sequence gap")
        events.append(gen.Event(number, classify(row, vm)))
    if latest != (rows[-1] if rows else anchor):
        raise ValueError("tail mismatch")
    return Cursor(latest["record"], latest["sha256"]), tuple(events)


def apply(fence: gen.GenerationFence, raw, cursor: Cursor, vm: str, window: gen.Window, now_ns: int):
    """Refuse permanently if acquisition is malformed or disagrees with the fence."""
    if type(fence) is not gen.GenerationFence:
        raise ValueError("invalid fence")
    try:
        if (type(window) is not gen.Window or type(cursor) is not Cursor or cursor.record != fence.cursor
                or direct._hash(vm) != fence.generation.vm or window.cursor_before != cursor.record):
            raise ValueError("collector binding mismatch")
        tail, events = normalize(raw, cursor, vm)
        if window.cursor_after != tail.record or window.events != events or window.complete is not True:
            raise ValueError("collector window mismatch")
    except (ValueError, TypeError, AttributeError, KeyError) as exc:
        fence._refuse(str(exc))
    return fence.observe(window, now_ns)
