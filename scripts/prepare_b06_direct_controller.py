"""Unified fictional controller. No live measurement, Docker dispatch or authorization."""
from __future__ import annotations

import hashlib
import sqlite3
from collections.abc import Callable
from dataclasses import dataclass
from functools import wraps
from pathlib import Path
from threading import RLock
from typing import TypeVar

from scripts import prepare_b06_direct_executor as executor
from scripts import prepare_b06_direct_image as direct
from scripts import prepare_b06_direct_monitor as monitor
from scripts import prepare_b06_direct_transfer as transfer
from scripts.prepare_b06_direct_client import ClientBinding
from scripts.prepare_b06_direct_intent import IntentJournal
from scripts.prepare_b06_direct_profile import IsolatedClient
from scripts.validate_b06_build_context import _checked_stat


@dataclass(frozen=True)
class Preflight:
    identity: monitor.StorageIdentity
    sampled_ns: int
    backing_free_bytes: int
    export_free_bytes: int


def _preflight(value: Preflight, identity: monitor.StorageIdentity, now: int):
    if type(value) is not Preflight or value.identity != identity:
        raise ValueError("preflight identity mismatch")
    for n in (value.sampled_ns, value.backing_free_bytes, value.export_free_bytes):
        monitor._uint(n)
    if not 0 <= now - value.sampled_ns <= monitor.MAX_SAMPLE_NS:
        raise ValueError("preflight stale")
    same = identity.backing_store == identity.export_store
    if same and value.backing_free_bytes != value.export_free_bytes:
        raise ValueError("shared volume mismatch")
    if (value.backing_free_bytes < monitor.MIN_RESERVE + monitor.WRITABLE_BUDGET + (direct.OUTPUT_MAX if same else 0)
            or value.export_free_bytes < monitor.MIN_RESERVE + direct.OUTPUT_MAX + (monitor.WRITABLE_BUDGET if same else 0)):
        raise ValueError("preflight reserve insufficient")


def verify_export_file(path: Path, limit: int):
    """Bounded byte/hash readback only; does not validate OCI archive contents."""
    if type(limit) is not int or not 0 < limit <= direct.OUTPUT_MAX:
        raise ValueError("invalid export limit")
    before = _checked_stat(path, directory=False)
    if not 0 < before.st_size <= limit:
        raise ValueError("invalid export size")
    digest = hashlib.sha256()
    count = 0
    with path.open("rb") as stream:
        while chunk := stream.read(65536):
            count += len(chunk)
            if count > limit:
                raise ValueError("export grew beyond cap")
            digest.update(chunk)
    after = _checked_stat(path, directory=False)
    identity = lambda s: (s.st_dev, s.st_ino, s.st_size, s.st_mtime_ns, s.st_ctime_ns)
    if count != before.st_size or identity(before) != identity(after):
        raise ValueError("export changed during readback")
    return count, digest.hexdigest()


_Result = TypeVar("_Result")


def _serialized(method: Callable[..., _Result]) -> Callable[..., _Result]:
    @wraps(method)
    def invoke(self: Controller, *args: object, **kwargs: object) -> _Result:
        with self._lock:
            return method(self, *args, **kwargs)

    return invoke


class Controller:
    """One in-memory fictional operation, serialized per controller instance.

    The reentrant lock protects state transitions within this process only.
    Caller evidence is not operational enforcement; optional intent persistence
    is not durable custody. Live execution remains disabled.
    """

    def __init__(self, plan: direct.Plan, identity: monitor.StorageIdentity, started_ns: int,
                 manifest: dict, base_config: bytes, *, journal: IntentJournal | None = None,
                 client: ClientBinding | IsolatedClient | None = None):
        direct.validate_plan(plan)
        if type(identity) is not monitor.StorageIdentity:
            raise ValueError("invalid storage identity")
        identity.validate()
        monitor._uint(started_ns)
        self._lock = RLock()
        self.plan = plan
        self.identity = identity
        self.started_ns = self.last_ns = started_ns
        self.expected = direct.transfer_manifest(manifest)
        executor.verify_base_config(base_config)
        self.base_config = base_config
        self.coordinator = transfer.FictionalCoordinator(plan, started_ns)
        self.monitor = None
        self.pending = None
        self.pending_ns = None
        self.failure = None
        self.interrupted = None
        self.transfer_digest = None
        if client is not None:
            if type(client) not in (ClientBinding, IsolatedClient) or type(journal) is not IntentJournal:
                raise ValueError("client requires matching journal")
            if type(client) is IsolatedClient and client.plan != plan:
                raise ValueError("client profile plan mismatch")
            if client.digest != journal.header["client_sha256"]:
                raise ValueError("client journal binding mismatch")
            client.verify_fixture_binding()
        self.client = client
        if journal is not None:
            if type(journal) is not IntentJournal:
                raise ValueError("invalid intent journal")
            journal.bind(plan, identity, started_ns)
        self.journal = journal

    def _fail(self, step: str, now: int):
        if self.failure is None:
            self.failure = step
            tick = now if type(now) is int and self.last_ns <= now < 2**63 else self.last_ns
            # On uncertain create, never derive ownership from a failed receipt.
            self.interrupted = monitor.InterruptedOperation(self.plan.digest, self.identity.daemon,
                self.coordinator.state.container_id, step if step in direct.STEPS else "review", tick)
            self.coordinator.state = direct.stop_review(self.plan, self.coordinator.state)
        raise ValueError("controller terminal refusal: " + self.failure)

    def _clock(self, now: int):
        if self.failure is not None:
            self._fail(self.failure, now)
        monitor._uint(now)
        if now < self.last_ns or now - self.started_ns >= self.plan.duration_seconds * 10**9:
            raise ValueError("global deadline or clock regression")
        self.last_ns = now

    @_serialized
    def begin(self, step: str, now: int, *, preflight: Preflight | None = None):
        try:
            self._clock(now)
            completed = self.coordinator.state.completed
            if self.pending is not None or len(completed) >= len(direct.STEPS) or step != direct.STEPS[len(completed)]:
                raise ValueError("unexpected or concurrent step")
            if step in {"review", "create"}:
                _preflight(preflight, self.identity, now)
            else:
                if preflight is not None or self.monitor is None:
                    raise ValueError("monitor unavailable")
                self.monitor.tick(now)
            if self.client is not None:
                self.client.verify_fixture_binding()
            if self.journal is not None:
                state = self.coordinator.state
                self.journal.append(step, 'intent', now, state.container_id, state.image_id)
            self.pending = step
            self.pending_ns = now
        except (ValueError, TypeError, KeyError, OSError, sqlite3.Error):
            self._fail(self.pending or (step if step in direct.STEPS else "review"), now)
        return self.status()

    @_serialized
    def observe(self, sample: monitor.Sample, now: int):
        try:
            self._clock(now)
            if self.monitor is None or self.pending is None:
                raise ValueError("no active monitored operation")
            self.monitor.observe(sample, now)
        except (ValueError, TypeError, KeyError, OSError, sqlite3.Error):
            self._fail(self.pending or "review", now)
        return self.status()

    @_serialized
    def tick(self, now: int):
        try:
            self._clock(now)
            if self.monitor is not None:
                self.monitor.tick(now)
        except (ValueError, TypeError):
            self._fail(self.pending or "review", now)
        return self.status()

    @_serialized
    def finish(self, step: str, evidence: dict, now: int, *, sample: monitor.Sample | None = None,
               artifacts: dict | None = None):
        try:
            self._clock(now)
            if self.pending != step or self.pending_ns is None:
                raise ValueError("no matching operation intent")
            if type(evidence) is not dict:
                raise ValueError("invalid receipt")
            artifacts = {} if artifacts is None else artifacts
            required = {"inspect": {"container"}, "transfer": {"archive"}, "readback": {"app", "offline"},
                        "verify": {"app"}, "commit": {"image"}, "export": {"file"}}.get(step, set())
            if type(artifacts) is not dict or set(artifacts) != required:
                raise ValueError("artifact inventory mismatch")
            cid = self.coordinator.state.container_id
            if step == "create":
                if type(sample) is not monitor.Sample or sample.sampled_ns < self.pending_ns:
                    raise ValueError("missing initial size observation")
                new_id = evidence.get("container_id")
                self.monitor = monitor.PreparationMonitor(self.plan, self.identity, new_id, sample.sampled_ns)
                self.monitor.observe(sample, now)
            elif step != "review":
                if self.monitor is None or type(sample) is not monitor.Sample or sample.sampled_ns < self.pending_ns:
                    raise ValueError("missing completion observation")
                self.monitor.observe(sample, now)
            elif sample is not None:
                raise ValueError("unexpected review sample")
            if step == "inspect":
                executor.inspect_preparation(artifacts["container"], self.plan, cid, self.base_config)
            elif step == "transfer":
                r = transfer.verify_archive(artifacts["archive"], self.expected)
                self.transfer_digest = r["archive_sha256"]
            elif step == "readback":
                if self.transfer_digest is None:
                    raise ValueError("missing transfer evidence")
                transfer.verify_readback(artifacts["app"], artifacts["offline"], self.expected)
            elif step == "verify":
                executor.verify_final_source(artifacts["app"], self.expected)
            elif step == "commit":
                executor.inspect_image(artifacts["image"], self.plan, evidence.get("image_id"), self.base_config)
            elif step == "export":
                size, digest = verify_export_file(artifacts["file"], self.plan.output_max_bytes)
                if (size != evidence.get("bytes") or digest != evidence.get("sha256")
                        or sample.exported_bytes != size):
                    raise ValueError("export receipt mismatch")
            previous = self.coordinator.state
            if self.client is not None:
                self.client.verify_fixture_binding()
            self.coordinator.accept(step, evidence, now)
            if self.journal is not None:
                state = self.coordinator.state
                try:
                    self.journal.append(step, 'complete', now, state.container_id, state.image_id, direct._hash(evidence))
                except (ValueError, TypeError, OSError, sqlite3.Error):
                    self.coordinator.state = previous
                    raise
            self.pending = self.pending_ns = None
        except (ValueError, TypeError, KeyError, OSError, AttributeError, OverflowError, sqlite3.Error):
            self._fail(self.pending or (step if step in direct.STEPS else "review"), now)
        return self.status()

    @_serialized
    def abort(self, now: int):
        self._fail(self.pending or "review", now)

    @_serialized
    def recovery(self, observed: monitor.Observation | None, now: int):
        if self.interrupted is None:
            raise ValueError("no interrupted operation")
        return monitor.recovery_decision(self.plan, self.interrupted, observed, now)

    @_serialized
    def status(self):
        return {"completed": list(self.coordinator.state.completed), "pending": self.pending,
                "terminal_failure": self.failure, "transfer_sha256": self.transfer_digest,
                "monitor": None if self.monitor is None else self.monitor.status(),
                "fictional_complete": self.coordinator.state.completed == direct.STEPS and self.failure is None,
                "durable_intent_verified": False, "live_executor_implemented": False,
                "actual_enforcement_verified": False, "artifact_admission": False,
                "execution_authorized": False, "campaign_authorized": False, "operational_release": False}

    @_serialized
    def live_execute(self):
        raise RuntimeError("B-06 live controller disabled")
