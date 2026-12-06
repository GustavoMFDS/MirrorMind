"""Offline Linux contract fixtures; no host reads, writes, sockets or process launch."""
from __future__ import annotations

import re
import uuid
from dataclasses import dataclass

from scripts import prepare_b06_alt02_contracts as contracts
from scripts.b06_linux_cgroup import linux_cgroup_observation
from scripts.prepare_b06_direct_image import _hash, _hex


def _uint(value: object, *, positive: bool = False) -> None:
    if type(value) is not int or not (1 if positive else 0) <= value < 2**63:
        raise ValueError("invalid bounded Linux fixture value")


@dataclass(frozen=True)
class NamespaceRef:
    device: int
    inode: int

    def validate(self) -> None:
        _uint(self.device)
        _uint(self.inode, positive=True)


@dataclass(frozen=True)
class LinuxIdentityFixture:
    """Sanitized values a future collector would need to bind before/after."""

    boot_id: str
    sampled_ns: int
    daemon_pid: int
    daemon_start_ticks: int
    supervisor_pid: int
    supervisor_start_ticks: int
    pid_namespace: NamespaceRef
    mount_namespace: NamespaceRef
    cgroup_namespace: NamespaceRef
    network_namespace: NamespaceRef
    user_namespace: NamespaceRef
    storage_device_major: int
    storage_device_minor: int
    storage_mount_id: int
    storage_root_inode: int

    def validate(self) -> None:
        try:
            normalized_boot_id = str(uuid.UUID(self.boot_id))
        except (ValueError, AttributeError, TypeError):
            raise ValueError("invalid Linux boot identity") from None
        if type(self.boot_id) is not str or normalized_boot_id != self.boot_id:
            raise ValueError("Linux boot identity must be canonical lowercase UUID")
        for value in (self.sampled_ns, self.daemon_pid, self.daemon_start_ticks,
                      self.supervisor_pid, self.supervisor_start_ticks,
                      self.storage_device_major, self.storage_device_minor):
            _uint(value)
        for value in (self.daemon_pid, self.daemon_start_ticks,
                      self.supervisor_pid, self.supervisor_start_ticks,
                      self.storage_mount_id, self.storage_root_inode):
            _uint(value, positive=True)
        for namespace in (self.pid_namespace, self.mount_namespace,
                          self.cgroup_namespace, self.network_namespace,
                          self.user_namespace):
            if type(namespace) is not NamespaceRef:
                raise ValueError("invalid Linux namespace reference")
            namespace.validate()


class FixtureLinuxIdentityProvider:
    """Map a supplied fixture to ALT-02 digests; it never reads procfs or statx."""

    def __init__(self, fixture: LinuxIdentityFixture):
        if type(fixture) is not LinuxIdentityFixture:
            raise ValueError("invalid Linux identity fixture")
        fixture.validate()
        self._fixture = fixture

    def identify(self, deadline_ns: int) -> contracts.Identity:
        _uint(deadline_ns)
        item = self._fixture
        if item.sampled_ns > deadline_ns:
            raise ValueError("Linux identity fixture is late")
        generation = _hash({"boot_id": item.boot_id})
        runtime = _hash({
            "daemon_pid": item.daemon_pid,
            "daemon_start_ticks": item.daemon_start_ticks,
            "supervisor_pid": item.supervisor_pid,
            "supervisor_start_ticks": item.supervisor_start_ticks,
            "pid_namespace": [item.pid_namespace.device, item.pid_namespace.inode],
            "mount_namespace": [item.mount_namespace.device, item.mount_namespace.inode],
            "cgroup_namespace": [item.cgroup_namespace.device, item.cgroup_namespace.inode],
            "network_namespace": [item.network_namespace.device, item.network_namespace.inode],
            "user_namespace": [item.user_namespace.device, item.user_namespace.inode],
        })
        storage = _hash({
            "device_major": item.storage_device_major,
            "device_minor": item.storage_device_minor,
            "mount_id": item.storage_mount_id,
            "root_inode": item.storage_root_inode,
        })
        return contracts.Identity("linux", generation, runtime, storage)


class FixtureLinuxEventCollector:
    """Replay one supplied window through ALT-02 validation; no kernel event source."""

    def __init__(self, window: contracts.Window):
        if type(window) is not contracts.Window:
            raise ValueError("invalid Linux event fixture")
        self._window = window

    def collect(self, cursor: int, deadline_ns: int) -> contracts.Window:
        window = self._window
        contracts.validate_window(
            window, window.identity, window.source, cursor,
            window.started_ns, deadline_ns, window.finished_ns,
        )
        return window


@dataclass(frozen=True)
class LinuxCgroupV2FixtureObservation:
    """Selected aggregate cgroup measurements, not a complete resource contract."""

    identity_digest: str
    sampled_ns: int
    source_digest: str
    memory_peak_bytes: int
    memory_max_bytes: int | None
    cpu_quota_us: int | None
    cpu_period_us: int
    pids_max: int | None
    oom_events: int
    oom_kill_events: int
    evidence_digest: str
    source: str = "operator_supplied_fixture"
    membership_verified: bool = False
    enforcement_verified: bool = False


class FixtureLinuxCgroupV2Observer:
    """Decode the existing exact cgroup fixture contract without reading cgroupfs."""

    def __init__(self, identity: contracts.Identity, source_digest: str,
                 files: dict[str, str], sampled_ns: int):
        identity.validate()
        _hex(source_digest, 64)
        _uint(sampled_ns)
        if type(files) is not dict or any(type(k) is not str or type(v) is not str
                                          for k, v in files.items()):
            raise ValueError("invalid cgroup fixture mapping")
        self._identity = identity
        self._source = source_digest
        self._files = dict(files)
        self._sampled_ns = sampled_ns

    def inspect_fixture(self, deadline_ns: int) -> LinuxCgroupV2FixtureObservation:
        _uint(deadline_ns)
        if self._sampled_ns > deadline_ns:
            raise ValueError("cgroup fixture is late")
        report = linux_cgroup_observation(self._files)
        digest = _hash({
            "identity": {
                "platform": self._identity.platform,
                "generation": self._identity.generation,
                "runtime": self._identity.runtime,
                "storage": self._identity.storage,
            },
            "source_digest": self._source,
            "sampled_ns": self._sampled_ns,
            "report": report,
        })
        return LinuxCgroupV2FixtureObservation(
            identity_digest=_hash({
                "platform": self._identity.platform,
                "generation": self._identity.generation,
                "runtime": self._identity.runtime,
                "storage": self._identity.storage,
            }),
            sampled_ns=self._sampled_ns,
            source_digest=self._source,
            memory_peak_bytes=report["memory_peak_bytes"],
            memory_max_bytes=report["memory_max_bytes"],
            cpu_quota_us=report["cpu_quota_us"],
            cpu_period_us=report["cpu_period_us"],
            pids_max=report["pids_max"],
            oom_events=report["oom_events"],
            oom_kill_events=report["oom_kill_events"],
            evidence_digest=digest,
        )


@dataclass(frozen=True)
class PosixAclEntry:
    tag: str
    qualifier: str | None
    permissions: str


def _permission_bits(value: str) -> int:
    if type(value) is not str or re.fullmatch(r"[r-][w-][x-]", value) is None:
        raise ValueError("invalid normalized POSIX ACL permission")
    return ((4 if value[0] == "r" else 0)
            | (2 if value[1] == "w" else 0)
            | (1 if value[2] == "x" else 0))


def evaluate_posix_acl_fixture(*, access_acl: tuple[PosixAclEntry, ...],
                               default_acl: tuple[PosixAclEntry, ...],
                               owner_uid: int, expected_owner_uid: int,
                               mode_bits: int, link_count: int,
                               device_major: int, device_minor: int,
                               mount_id: int, inode: int,
                               regular_file: bool) -> dict[str, object]:
    """Evaluate a bounded ACL fixture, including the POSIX ACL mask semantics.

    The result is educational fixture analysis only; it is not a live custody
    verifier and cannot establish ancestor permissions or filesystem trust.
    """
    for value in (owner_uid, expected_owner_uid, mode_bits, link_count,
                  device_major, device_minor, mount_id, inode):
        _uint(value)
    if (owner_uid == 0 or expected_owner_uid == 0 or mode_bits > 0o777
            or link_count != 1 or mount_id == 0 or inode == 0
            or type(regular_file) is not bool or type(access_acl) is not tuple
            or type(default_acl) is not tuple or default_acl):
        raise ValueError("custody fixture outside supported boundary")
    if len(access_acl) > 64:
        raise ValueError("ACL fixture exceeds entry limit")
    entries: dict[tuple[str, str | None], int] = {}
    named = False
    for entry in access_acl:
        if type(entry) is not PosixAclEntry or type(entry.tag) is not str:
            raise ValueError("invalid normalized POSIX ACL entry")
        if entry.tag not in {"user_obj", "user", "group_obj", "group", "mask", "other"}:
            raise ValueError("unsupported POSIX ACL tag")
        if entry.tag in {"user", "group"}:
            named = True
            if type(entry.qualifier) is not str or re.fullmatch(r"[1-9][0-9]{0,9}", entry.qualifier) is None:
                raise ValueError("invalid ACL qualifier")
        elif entry.qualifier is not None:
            raise ValueError("unexpected ACL qualifier")
        key = (entry.tag, entry.qualifier)
        if key in entries:
            raise ValueError("duplicate ACL entry")
        entries[key] = _permission_bits(entry.permissions)
    for tag in ("user_obj", "group_obj", "other"):
        if (tag, None) not in entries:
            raise ValueError("missing required ACL entry")
    mask = entries.get(("mask", None))
    if named and mask is None:
        raise ValueError("named ACL entries require a mask")
    if len(entries) != len(access_acl):
        raise ValueError("duplicate ACL key")
    owner_bits = entries[("user_obj", None)]
    group_mode_bits = entries[("mask", None)] if mask is not None else entries[("group_obj", None)]
    other_bits = entries[("other", None)]
    if (mode_bits >> 6 & 7, mode_bits >> 3 & 7, mode_bits & 7) != (
            owner_bits, group_mode_bits, other_bits):
        raise ValueError("ACL and mode bits disagree")
    untrusted_write = bool(other_bits & 2)
    untrusted_write |= bool(entries[("group_obj", None)] & (mask if mask is not None else 7) & 2)
    for (tag, _), bits in entries.items():
        if tag in {"user", "group"}:
            untrusted_write |= bool(bits & (mask if mask is not None else 7) & 2)
    owner_matches = owner_uid == expected_owner_uid
    allowed = regular_file and owner_matches and not untrusted_write
    payload = {
        "entries": [
            {"tag": item.tag, "qualifier": item.qualifier,
             "permissions": item.permissions}
            for item in access_acl
        ],
        "owner_uid": owner_uid, "mode_bits": mode_bits,
        "link_count": link_count, "device_major": device_major,
        "device_minor": device_minor, "mount_id": mount_id, "inode": inode,
        "regular_file": regular_file,
    }
    return {
        "fixture_assessment": "no_untrusted_write_in_supplied_acl" if allowed else "refused",
        "evidence_digest": _hash(payload),
        "operational_custody_verified": False,
        "eligible_for_acceptance": False,
    }


class LinuxAdapterBlocked(RuntimeError):
    """Fixed fail-closed result when a real Linux control would be required."""


class BlockedLinuxResourceEnforcer:
    status = "BLOCKED"

    def inspect_enforcement(self, deadline_ns: int):
        _uint(deadline_ns)
        raise LinuxAdapterBlocked("live cgroup enforcement is not implemented")


class BlockedLinuxProcessSupervisor:
    status = "BLOCKED"

    def inspect_cleanup(self, deadline_ns: int):
        _uint(deadline_ns)
        raise LinuxAdapterBlocked("live cgroup process supervision is not implemented")


class BlockedLinuxCustodyVerifier:
    status = "BLOCKED"

    def inspect_custody(self, deadline_ns: int):
        _uint(deadline_ns)
        raise LinuxAdapterBlocked("live POSIX custody verification is not implemented")
