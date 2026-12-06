"""Preparation-only generation fence for normalized storage observations.

The caller supplies observations and a complete event window. This module does
not authenticate event logs, acquire metrics, or grant operational authority.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass

from scripts import prepare_b06_direct_image as direct
from scripts import prepare_b06_direct_monitor as monitor

MAX_EVENTS = 1000


@dataclass(frozen=True)
class Generation:
    daemon: str
    vm: str
    controller: str
    guest_device: str
    guest_process_epoch: str
    backing_object: str
    export_object: str
    attachment_record: int

    def validate(self):
        for value in (self.daemon, self.vm, self.controller, self.guest_device,
                      self.guest_process_epoch, self.backing_object, self.export_object):
            direct._hex(value, 64)
        monitor._uint(self.attachment_record)
        if self.attachment_record == 0:
            raise ValueError("missing attachment generation")

    @property
    def digest(self):
        self.validate()
        return direct._hash(asdict(self))


@dataclass(frozen=True)
class Event:
    record: int
    # Normalized by a future trusted collector, not by this fence.
    classification: str


@dataclass(frozen=True)
class Window:
    generation: Generation | None
    started_ns: int
    finished_ns: int
    cursor_before: int
    cursor_after: int
    events: tuple[Event, ...]
    complete: bool
    host_backing_free: int
    host_export_free: int
    guest_free: int


class GenerationFence:
    """One generation only; refusal is sticky, even after reconnection."""

    def __init__(self, plan: direct.Plan, generation: Generation, cursor: int, started_ns: int,
                 *, shared_host_volume: bool):
        direct.validate_plan(plan)
        if type(generation) is not Generation or type(shared_host_volume) is not bool:
            raise ValueError("invalid generation binding")
        generation.validate()
        monitor._uint(cursor)
        monitor._uint(started_ns)
        if cursor < generation.attachment_record:
            raise ValueError("cursor precedes attachment")
        self.plan = plan
        self.generation = generation
        self.cursor = cursor
        self.started_ns = self.last_ns = started_ns
        self.shared = shared_host_volume
        self.windows = 0
        self.failure = None

    def _refuse(self, reason):
        if self.failure is None:
            self.failure = reason
        raise ValueError(self.failure)

    def observe(self, window: Window, now_ns: int):
        if self.failure is not None:
            self._refuse(self.failure)
        try:
            self._check(window, now_ns)
        except (ValueError, TypeError, AttributeError) as exc:
            self._refuse(str(exc))
        self.cursor = window.cursor_after
        self.last_ns = window.finished_ns
        self.windows += 1
        return self.status()

    def _check(self, w: Window, now_ns: int):
        if type(w) is not Window or type(w.generation) is not Generation or w.generation != self.generation:
            raise ValueError("storage generation missing or changed")
        w.generation.validate()
        for value in (now_ns, w.started_ns, w.finished_ns, w.cursor_before, w.cursor_after,
                      w.host_backing_free, w.host_export_free, w.guest_free):
            monitor._uint(value)
        if not self.last_ns <= w.started_ns <= w.finished_ns <= now_ns:
            raise ValueError("observation clock regression")
        if (now_ns - self.last_ns > monitor.MAX_SAMPLE_NS
                or now_ns - self.started_ns >= self.plan.duration_seconds * 10**9
                or (self.windows and w.finished_ns == self.last_ns)):
            raise ValueError("observation stale or deadline exceeded")
        if (w.complete is not True or type(w.events) is not tuple or len(w.events) > MAX_EVENTS
                or w.cursor_before != self.cursor or w.cursor_after - self.cursor != len(w.events)):
            raise ValueError("event window incomplete or cursor changed")
        for record, event in enumerate(w.events, self.cursor + 1):
            if type(event) is not Event or type(event.record) is not int or event.record != record:
                raise ValueError("event sequence gap or replay")
            if event.classification != "unrelated":
                raise ValueError("attachment or lifecycle event requires reconciliation")
        write = monitor.WRITABLE_BUDGET
        output = self.plan.output_max_bytes
        reserve = monitor.MIN_RESERVE
        if self.shared and w.host_backing_free != w.host_export_free:
            raise ValueError("shared host capacity mismatch")
        if (w.host_backing_free < reserve + write + (output if self.shared else 0)
                or w.host_export_free < reserve + output + (write if self.shared else 0)
                or w.guest_free < reserve + write):
            raise ValueError("capacity reserve refused")

    def status(self):
        return {"plan": self.plan.digest, "generation": self.generation.digest,
                "cursor": self.cursor, "accepted_observation_windows": self.windows,
                "terminal_failure": self.failure, "continuous_binding_verified": False,
                "operational_monitoring_verified": False, "execution_authorized": False}
