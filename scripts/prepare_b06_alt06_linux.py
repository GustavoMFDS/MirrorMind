"""Read-only Linux observations for B-06 ALT-06/07 preparation.

Not imported by the MirrorMind API or worker. Live methods read procfs,
cgroup v2 and filesystem metadata; they never write limits, launch or kill
processes, open event sockets, or authorize a qualification session.
"""
from __future__ import annotations

import errno
import os
import re
import stat
import struct
import sys
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Final, Protocol, cast

from scripts import prepare_b06_alt02_contracts as contracts
from scripts.prepare_b06_alt03_linux import (
    FixtureLinuxIdentityProvider,
    LinuxIdentityFixture,
    NamespaceRef,
    PosixAclEntry,
)
from scripts.prepare_b06_direct_image import _hash

_MAX_TEXT_BYTES: Final = 64 * 1024
_MAX_COUNTER: Final = (1 << 63) - 1
_MAX_ACL_ENTRIES: Final = 64
_POSIX_ACL_XATTR_VERSION: Final = 0x0002
_CGROUP_STAT_KEY_PATTERN: Final = re.compile(
    r"[a-z_][a-z0-9_]{0,31}(?:\.[a-z_][a-z0-9_]{0,31})?"
)
_ACL_TAGS: Final = {
    0x01: ("user_obj", 0),
    0x02: ("user", 1),
    0x04: ("group_obj", 2),
    0x08: ("group", 3),
    0x10: ("mask", 4),
    0x20: ("other", 5),
}
_NAMESPACE_NAMES: Final = ("pid", "mnt", "cgroup", "net", "user")
_CGROUP_FILES: Final = (
    "cgroup.controllers", "cpu.max", "cpu.stat", "memory.current",
    "memory.peak", "memory.max", "memory.events", "pids.current", "pids.max",
)
_SAFE_ERRNO_NAMES: Final = frozenset(errno.errorcode.values()) | {"UNKNOWN"}
_CGROUP_OBSERVATION_STAGES: Final = (
    "target_namespace", "process_identity_before", "membership_before",
    "mount_table_before", "mount_resolution_before", "relative_path",
    "cgroup_directory", "cgroup_files", "membership_after", "mount_table_after",
    "mount_resolution_after", "process_identity_after", "sample_consistency",
    "controller_list", "controller_consistency", "cpu_max", "cpu_stats",
    "memory_events", "required_counters", "memory_current", "memory_peak",
    "memory_limit", "pids_current", "pids_limit", "snapshot_assembly",
)


class LinuxCgroupObservationError(RuntimeError):
    """Fail-closed cgroup error carrying only a stable, non-identifying code."""

    def __init__(self, reason_code: str) -> None:
        allowed = {"cgroup_observation_rejected"}
        allowed.update(f"cgroup_io_{name}" for name in _SAFE_ERRNO_NAMES)
        allowed.update(
            f"cgroup_{stage}_invalid" for stage in _CGROUP_OBSERVATION_STAGES
        )
        for attribute in _CGROUP_FILES:
            allowed.add(f"cgroup_attribute_{attribute}_invalid")
            allowed.update(
                f"cgroup_attribute_{attribute}_{name}" for name in _SAFE_ERRNO_NAMES
            )
        if type(reason_code) is not str or reason_code not in allowed:
            raise ValueError("invalid cgroup diagnostic code")
        self.reason_code = reason_code
        super().__init__("Linux cgroup observation failed closed")


def require_linux(platform: str) -> None:
    """Refuse live Linux syscalls on every other platform."""
    if type(platform) is not str or platform != "linux":
        raise RuntimeError("live B-06 adapter requires Linux")


class _StatVFS(Protocol):
    f_frsize: int
    f_blocks: int
    f_bfree: int
    f_bavail: int


class _LinuxOSAPI(Protocol):
    def major(self, device: int) -> int: ...

    def minor(self, device: int) -> int: ...

    def fstatvfs(self, fd: int) -> _StatVFS: ...

    def getxattr(self, fd: int, name: str) -> bytes: ...


def _linux_os_api() -> _LinuxOSAPI:
    require_linux(sys.platform)
    names = ("major", "minor", "fstatvfs", "getxattr")
    if any(not callable(getattr(os, name, None)) for name in names):
        raise RuntimeError("required Linux inspection API is unavailable")
    return cast(_LinuxOSAPI, os)


def _bounded_uint(value: object, *, positive: bool = False) -> int:
    minimum = 1 if positive else 0
    if type(value) is not int or not minimum <= value <= _MAX_COUNTER:
        raise ValueError("invalid bounded Linux value")
    return value


def _deadline(deadline_ns: int) -> None:
    _bounded_uint(deadline_ns, positive=True)
    if time.monotonic_ns() >= deadline_ns:
        raise TimeoutError("Linux observation deadline expired")


def _check_deadline(deadline_ns: int | None) -> None:
    if deadline_ns is not None:
        _deadline(deadline_ns)


def _read_text(
    path: Path,
    limit: int = _MAX_TEXT_BYTES,
    *,
    deadline_ns: int | None = None,
) -> str:
    """Read one regular pseudo-file without waiting on FIFO/device semantics.

    Deadline checks reject results returned late; Python cannot preempt a
    synchronous kernel syscall that never returns.
    """
    if type(limit) is not int or not 1 <= limit <= 2 * 1024 * 1024:
        raise ValueError("invalid Linux read bound")
    flags = os.O_RDONLY | getattr(os, "O_CLOEXEC", 0)
    flags |= getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0)
    _check_deadline(deadline_ns)
    fd = os.open(path, flags)
    try:
        _check_deadline(deadline_ns)
        if not stat.S_ISREG(_fstat(fd, deadline_ns=deadline_ns).st_mode):
            raise ValueError("Linux observation must be a regular file")
        return _read_fd(fd, limit, deadline_ns=deadline_ns)
    finally:
        os.close(fd)


def _read_fd(
    fd: int,
    limit: int = _MAX_TEXT_BYTES,
    *,
    deadline_ns: int | None = None,
) -> str:
    """Read a bounded descriptor and reject bytes returned after its deadline.

    The caller must open pseudo-files with O_NONBLOCK. Python cannot interrupt a
    synchronous kernel read that does not return.
    """
    chunks: list[bytes] = []
    total = 0
    while total <= limit:
        _check_deadline(deadline_ns)
        chunk = os.read(fd, min(8192, limit + 1 - total))
        _check_deadline(deadline_ns)
        if not chunk:
            break
        chunks.append(chunk)
        total += len(chunk)
    if total > limit:
        raise ValueError("Linux observation exceeds byte bound")
    try:
        return b"".join(chunks).decode("ascii")
    except UnicodeDecodeError:
        raise ValueError("Linux observation is not ASCII") from None


def _absolute_components(path: str | os.PathLike[str]) -> tuple[str, ...]:
    raw = os.fspath(path)
    if type(raw) is not str or not raw.startswith("/") or "\x00" in raw:
        raise ValueError("Linux path must be absolute")
    if len(raw) > 4096:
        raise ValueError("Linux path exceeds byte bound")
    if raw != "/" and ("//" in raw or raw.endswith("/")):
        raise ValueError("Linux path must be canonical")
    parts = raw.split("/")[1:]
    if any(part in {".", ".."} for part in parts):
        raise ValueError("Linux path contains traversal")
    if len(parts) > 128:
        raise ValueError("Linux path exceeds component bound")
    return tuple(part for part in parts if part)


def _open_directory(
    path: str | os.PathLike[str],
    *,
    deadline_ns: int | None = None,
) -> int:
    """Open each path component with O_NOFOLLOW, closing path races at use."""
    flags = os.O_RDONLY | getattr(os, "O_DIRECTORY", 0)
    flags |= getattr(os, "O_CLOEXEC", 0) | getattr(os, "O_NOFOLLOW", 0)
    _check_deadline(deadline_ns)
    current = os.open("/", flags)
    try:
        _check_deadline(deadline_ns)
        for component in _absolute_components(path):
            _check_deadline(deadline_ns)
            next_fd = os.open(component, flags, dir_fd=current)
            try:
                _check_deadline(deadline_ns)
            except BaseException:
                os.close(next_fd)
                raise
            previous = current
            current = next_fd
            os.close(previous)
        return current
    except BaseException:
        os.close(current)
        raise


def _open_at(
    directory_fd: int,
    name: str,
    flags: int,
    *,
    deadline_ns: int | None = None,
) -> int:
    _check_deadline(deadline_ns)
    fd = os.open(name, flags, dir_fd=directory_fd)
    try:
        _check_deadline(deadline_ns)
    except BaseException:
        os.close(fd)
        raise
    return fd


def _open_relative_directory(
    parent_fd: int,
    components: tuple[str, ...],
    *,
    deadline_ns: int | None = None,
) -> int:
    flags = os.O_RDONLY | getattr(os, "O_DIRECTORY", 0)
    flags |= getattr(os, "O_CLOEXEC", 0) | getattr(os, "O_NOFOLLOW", 0)
    _check_deadline(deadline_ns)
    current = os.dup(parent_fd)
    try:
        _check_deadline(deadline_ns)
        for component in components:
            if not component or component in {".", ".."} or "/" in component:
                raise ValueError("invalid Linux path component")
            next_fd = _open_at(current, component, flags, deadline_ns=deadline_ns)
            previous = current
            current = next_fd
            os.close(previous)
        return current
    except BaseException:
        os.close(current)
        raise


def _read_at(
    directory_fd: int,
    name: str,
    *,
    deadline_ns: int | None = None,
) -> str:
    if name not in _CGROUP_FILES:
        raise ValueError("unsupported cgroup file")
    flags = os.O_RDONLY | getattr(os, "O_CLOEXEC", 0) | getattr(os, "O_NOFOLLOW", 0)
    flags |= getattr(os, "O_NONBLOCK", 0)
    try:
        fd = _open_at(directory_fd, name, flags, deadline_ns=deadline_ns)
    except TimeoutError:
        raise
    except OSError as exc:
        error_name = errno.errorcode.get(exc.errno, "UNKNOWN")
        raise LinuxCgroupObservationError(
            f"cgroup_attribute_{name}_{error_name}"
        ) from None
    try:
        try:
            return _read_fd(fd, deadline_ns=deadline_ns)
        except TimeoutError:
            raise
        except OSError as exc:
            error_name = errno.errorcode.get(exc.errno, "UNKNOWN")
            raise LinuxCgroupObservationError(
                f"cgroup_attribute_{name}_{error_name}"
            ) from None
        except ValueError:
            raise LinuxCgroupObservationError(
                f"cgroup_attribute_{name}_invalid"
            ) from None
    finally:
        os.close(fd)


def _fstat(fd: int, *, deadline_ns: int | None = None) -> os.stat_result:
    _check_deadline(deadline_ns)
    result = os.fstat(fd)
    _check_deadline(deadline_ns)
    return result


def _stat(path: Path, *, deadline_ns: int | None = None) -> os.stat_result:
    _check_deadline(deadline_ns)
    result = os.stat(path)
    _check_deadline(deadline_ns)
    return result


def _fstatvfs(api: _LinuxOSAPI, fd: int, *, deadline_ns: int | None = None) -> _StatVFS:
    _check_deadline(deadline_ns)
    result = api.fstatvfs(fd)
    _check_deadline(deadline_ns)
    return result

def parse_proc_stat_starttime(raw: str, expected_pid: int) -> int:
    """Read field 22 after final ')' so spaces/parentheses in comm are safe."""
    _bounded_uint(expected_pid, positive=True)
    if type(raw) is not str or len(raw) > _MAX_TEXT_BYTES:
        raise ValueError("invalid proc stat record")
    prefix = re.match(r"^([1-9][0-9]{0,9}) \(", raw)
    closing = raw.rfind(")")
    if prefix is None or closing <= prefix.end() or int(prefix.group(1)) != expected_pid:
        raise ValueError("proc stat PID or command field is invalid")
    fields = raw[closing + 1:].split()
    if len(fields) < 20 or re.fullmatch(r"[1-9][0-9]{0,18}", fields[19]) is None:
        raise ValueError("proc stat starttime field is missing")
    return _bounded_uint(int(fields[19]), positive=True)


def _unescape_mount_path(value: str) -> str:
    def replace(match: re.Match[str]) -> str:
        return {"040": " ", "011": "\t", "012": "\n", "134": "\\"}[match.group(1)]

    decoded = re.sub(r"\\(040|011|012|134)", replace, value)
    if "\\" in re.sub(r"\\(040|011|012|134)", "", value):
        raise ValueError("unsupported mountinfo escape")
    return decoded


@dataclass(frozen=True)
class MountInfo:
    mount_id: int
    device_major: int
    device_minor: int
    root: str
    mountpoint: str
    filesystem: str


def parse_mountinfo(raw: str) -> tuple[MountInfo, ...]:
    """Parse bounded /proc/PID/mountinfo rows without trusting path escapes."""
    if type(raw) is not str or len(raw) > 2 * 1024 * 1024:
        raise ValueError("invalid mountinfo snapshot")
    lines = raw.splitlines()
    if not lines or len(lines) > 100_000:
        raise ValueError("invalid mountinfo line count")
    result: list[MountInfo] = []
    seen_ids: set[int] = set()
    for line in lines:
        fields = line.split()
        if len(fields) < 10 or "-" not in fields:
            raise ValueError("invalid mountinfo row")
        separator = fields.index("-")
        if separator < 6 or len(fields) < separator + 4:
            raise ValueError("invalid mountinfo separator")
        if re.fullmatch(r"[1-9][0-9]{0,9}", fields[0]) is None:
            raise ValueError("invalid mountinfo id")
        mount_id = _bounded_uint(int(fields[0]), positive=True)
        device = re.fullmatch(r"([0-9]{1,10}):([0-9]{1,10})", fields[2])
        if mount_id in seen_ids or device is None:
            raise ValueError("invalid mountinfo identity")
        root = _unescape_mount_path(fields[3])
        mountpoint = _unescape_mount_path(fields[4])
        if not root.startswith("/") or not mountpoint.startswith("/"):
            raise ValueError("mountinfo paths must be absolute")
        _absolute_components(root)
        _absolute_components(mountpoint)
        device_major = _bounded_uint(int(device.group(1)))
        device_minor = _bounded_uint(int(device.group(2)))
        result.append(MountInfo(
            mount_id, device_major, device_minor,
            root, mountpoint, fields[separator + 1],
        ))
        seen_ids.add(mount_id)
    return tuple(result)


def mount_for_path(mounts: tuple[MountInfo, ...], path: str) -> MountInfo:
    """Return most-specific mountpoint containing an absolute path."""
    normalized = "/" + "/".join(_absolute_components(path))
    if normalized == "":
        normalized = "/"
    matches = [
        mount for mount in mounts
        if (mount.mountpoint == "/" or normalized == mount.mountpoint.rstrip("/")
            or normalized.startswith(mount.mountpoint.rstrip("/") + "/"))
    ]
    if not matches:
        raise ValueError("path is not covered by observed mount table")
    return max(matches, key=lambda item: len(item.mountpoint))


def parse_unified_cgroup(raw: str) -> str:
    """Return one safe cgroup-v2 membership path; reject v1/ambiguous layouts."""
    if type(raw) is not str or len(raw) > _MAX_TEXT_BYTES:
        raise ValueError("invalid cgroup membership")
    matches: list[str] = []
    for line in raw.splitlines():
        fields = line.split(":", 2)
        if len(fields) == 3 and fields[0] == "0" and fields[1] == "":
            matches.append(fields[2])
    if len(matches) != 1 or not matches[0].startswith("/"):
        raise ValueError("unified cgroup-v2 membership is missing or ambiguous")
    path = matches[0]
    components = path.split("/")[1:]
    if ("\x00" in path or "\\" in path
            or any(part in {".", ".."} for part in components)
            or (path != "/" and ("//" in path or path.endswith("/")) )):
        raise ValueError("unsafe cgroup membership path")
    return path


def parse_cgroup_controllers(raw: str) -> tuple[str, ...]:
    """Parse the available controller names from cgroup.controllers."""
    if type(raw) is not str or len(raw) > 4096 or not raw.isascii():
        raise ValueError("invalid cgroup controller list")
    names = raw.split()
    if (len(names) > 64 or len(set(names)) != len(names)
            or any(re.fullmatch(r"[a-z][a-z0-9_]{0,31}", name) is None
                   for name in names)):
        raise ValueError("invalid cgroup controller list")
    return tuple(sorted(names))


def _parse_limit(raw: str) -> int | None:
    value = raw.strip()
    if value == "max":
        return None
    if re.fullmatch(r"(?:0|[1-9][0-9]{0,18})", value) is None:
        raise ValueError("invalid cgroup limit")
    return _bounded_uint(int(value), positive=True)


def _parse_counter(raw: str) -> int:
    if re.fullmatch(r"(?:0|[1-9][0-9]{0,18})", raw.strip()) is None:
        raise ValueError("invalid cgroup counter")
    return _bounded_uint(int(raw.strip()))


def _parse_cpu_max(raw: str) -> tuple[int | None, int]:
    fields = raw.split()
    if len(fields) != 2:
        raise ValueError("invalid cpu.max")
    quota = None if fields[0] == "max" else _parse_limit(fields[0])
    period = _parse_counter(fields[1])
    if period == 0:
        raise ValueError("invalid cpu period")
    return quota, period


def _parse_key_values(raw: str) -> dict[str, int]:
    if type(raw) is not str or len(raw) > _MAX_TEXT_BYTES:
        raise ValueError("invalid cgroup key/value snapshot")
    values: dict[str, int] = {}
    for line in raw.splitlines():
        fields = line.split()
        if (len(fields) != 2
                or _CGROUP_STAT_KEY_PATTERN.fullmatch(fields[0]) is None):
            raise ValueError("invalid cgroup key/value row")
        if fields[0] in values:
            raise ValueError("duplicate cgroup key")
        values[fields[0]] = _parse_counter(fields[1])
    return values


def _mount_for_cgroup(mounts: tuple[MountInfo, ...], cgroup_path: str) -> MountInfo:
    candidates: list[MountInfo] = []
    for mount in mounts:
        if mount.filesystem != "cgroup2":
            continue
        root = mount.root.rstrip("/") or "/"
        if cgroup_path == root or cgroup_path.startswith(root.rstrip("/") + "/") or root == "/":
            candidates.append(mount)
    if not candidates:
        raise ValueError("cgroup2 mount does not cover target membership")
    return max(candidates, key=lambda item: len(item.root))


def _relative_cgroup_path(mount: MountInfo, cgroup_path: str) -> tuple[str, ...]:
    root = mount.root.rstrip("/") or "/"
    if root == "/":
        relative = cgroup_path.lstrip("/")
    elif cgroup_path == root:
        relative = ""
    elif cgroup_path.startswith(root.rstrip("/") + "/"):
        relative = cgroup_path[len(root.rstrip("/")) + 1:]
    else:
        raise ValueError("cgroup membership is outside mounted subtree")
    parts = tuple(relative.split("/")) if relative else ()
    if any(not part or part in {".", ".."} for part in parts):
        raise ValueError("unsafe cgroup relative path")
    return parts


def _proc_starttime(
    proc_root: Path,
    pid: int,
    *,
    deadline_ns: int | None = None,
) -> int:
    raw = _read_text(proc_root / str(pid) / "stat", deadline_ns=deadline_ns)
    return parse_proc_stat_starttime(raw, pid)


def _namespace_ref(
    proc_root: Path,
    pid: int,
    name: str,
    *,
    deadline_ns: int | None = None,
) -> NamespaceRef:
    if name not in _NAMESPACE_NAMES:
        raise ValueError("unsupported Linux namespace")
    info = _stat(proc_root / str(pid) / "ns" / name, deadline_ns=deadline_ns)
    return NamespaceRef(_linux_os_api().major(info.st_dev), info.st_ino)


class LinuxProcfsIdentityProvider:
    """Read Linux boot, process, namespace, and storage identity; never writes."""

    def __init__(
        self,
        daemon_pid: int,
        supervisor_pid: int,
        storage_root: str = "/",
        proc_root: str = "/proc",
    ) -> None:
        _bounded_uint(daemon_pid, positive=True)
        _bounded_uint(supervisor_pid, positive=True)
        if daemon_pid == supervisor_pid:
            raise ValueError("daemon and supervisor identities must be distinct")
        _absolute_components(storage_root)
        _absolute_components(proc_root)
        self._daemon_pid = daemon_pid
        self._supervisor_pid = supervisor_pid
        self._storage_root = storage_root
        self._proc_root = Path(proc_root)

    def identify(self, deadline_ns: int) -> contracts.Identity:
        require_linux(sys.platform)
        _deadline(deadline_ns)
        proc = self._proc_root
        try:
            boot_id = _read_text(proc / "sys/kernel/random/boot_id", 128, deadline_ns=deadline_ns).strip()
            daemon_start = _proc_starttime(proc, self._daemon_pid, deadline_ns=deadline_ns)
            supervisor_start = _proc_starttime(proc, self._supervisor_pid, deadline_ns=deadline_ns)
            daemon_ns = {
                name: _namespace_ref(proc, self._daemon_pid, name, deadline_ns=deadline_ns)
                for name in _NAMESPACE_NAMES
            }
            supervisor_ns = {
                name: _namespace_ref(proc, self._supervisor_pid, name, deadline_ns=deadline_ns)
                for name in _NAMESPACE_NAMES
            }
            if daemon_ns != supervisor_ns:
                raise ValueError("daemon and supervisor namespaces differ")
            if _namespace_ref(proc, os.getpid(), "mnt", deadline_ns=deadline_ns) != daemon_ns["mnt"]:
                raise ValueError("storage path is outside daemon mount namespace")
            storage_fd = _open_directory(self._storage_root, deadline_ns=deadline_ns)
            try:
                storage_stat = _fstat(storage_fd, deadline_ns=deadline_ns)
            finally:
                os.close(storage_fd)
            mounts = parse_mountinfo(
                _read_text(proc / str(self._daemon_pid) / "mountinfo", 2 * 1024 * 1024, deadline_ns=deadline_ns)
            )
            mount = mount_for_path(mounts, self._storage_root)
            api = _linux_os_api()
            if (api.major(storage_stat.st_dev), api.minor(storage_stat.st_dev)) != (
                mount.device_major, mount.device_minor
            ):
                raise ValueError("storage device disagrees with mount table")
            boot_id_after = _read_text(proc / "sys/kernel/random/boot_id", 128, deadline_ns=deadline_ns).strip()
            daemon_start_after = _proc_starttime(proc, self._daemon_pid, deadline_ns=deadline_ns)
            supervisor_start_after = _proc_starttime(proc, self._supervisor_pid, deadline_ns=deadline_ns)
            daemon_ns_after = {
                name: _namespace_ref(proc, self._daemon_pid, name, deadline_ns=deadline_ns)
                for name in _NAMESPACE_NAMES
            }
            supervisor_ns_after = {
                name: _namespace_ref(proc, self._supervisor_pid, name, deadline_ns=deadline_ns)
                for name in _NAMESPACE_NAMES
            }
            storage_fd_after = _open_directory(self._storage_root, deadline_ns=deadline_ns)
            try:
                storage_stat_after = _fstat(storage_fd_after, deadline_ns=deadline_ns)
            finally:
                os.close(storage_fd_after)
            mounts_after = parse_mountinfo(
                _read_text(proc / str(self._daemon_pid) / "mountinfo", 2 * 1024 * 1024, deadline_ns=deadline_ns)
            )
            if (boot_id != boot_id_after or daemon_start != daemon_start_after
                    or supervisor_start != supervisor_start_after
                    or daemon_ns != daemon_ns_after or supervisor_ns != supervisor_ns_after
                    or storage_stat.st_dev != storage_stat_after.st_dev
                    or storage_stat.st_ino != storage_stat_after.st_ino
                    or mount != mount_for_path(mounts_after, self._storage_root)):
                raise ValueError("identity or storage changed during observation")
            sampled_ns = time.monotonic_ns()
            if sampled_ns >= deadline_ns:
                raise TimeoutError("Linux identity observation deadline expired")
            fixture = LinuxIdentityFixture(
                boot_id=boot_id,
                sampled_ns=sampled_ns,
                daemon_pid=self._daemon_pid,
                daemon_start_ticks=daemon_start,
                supervisor_pid=self._supervisor_pid,
                supervisor_start_ticks=supervisor_start,
                pid_namespace=daemon_ns["pid"],
                mount_namespace=daemon_ns["mnt"],
                cgroup_namespace=daemon_ns["cgroup"],
                network_namespace=daemon_ns["net"],
                user_namespace=daemon_ns["user"],
                storage_device_major=mount.device_major,
                storage_device_minor=mount.device_minor,
                storage_mount_id=mount.mount_id,
                storage_root_inode=storage_stat.st_ino,
            )
            return FixtureLinuxIdentityProvider(fixture).identify(deadline_ns)
        except TimeoutError:
            raise
        except (OSError, ValueError):
            raise RuntimeError("Linux identity observation failed closed") from None


@dataclass(frozen=True)
class LinuxCgroupV2Snapshot:
    """Read-only cgroup measurements; configured limits are not enforcement proof."""

    started_ns: int
    sampled_ns: int
    cgroup_mount_id: int
    cgroup_hierarchy_depth: int
    available_controllers: tuple[str, ...]
    cgroup_path_digest: str
    memory_current_bytes: int
    memory_peak_bytes: int
    memory_limit_bytes: int | None
    cpu_usage_usec: int
    cpu_quota_usec: int | None
    cpu_period_usec: int
    pids_current: int
    pids_limit: int | None
    oom_events: int
    oom_kill_events: int
    source_digest: str
    target_membership_stable_during_read: bool
    enforcement_status: str = "not_verified"


class LinuxCgroupV2Observer:
    """Read one PID's cgroup-v2 counters without changing controller state."""

    def __init__(self, target_pid: int, proc_root: str = "/proc") -> None:
        _bounded_uint(target_pid, positive=True)
        _absolute_components(proc_root)
        self._target_pid = target_pid
        self._proc_root = Path(proc_root)

    def observe(self, deadline_ns: int) -> LinuxCgroupV2Snapshot:
        require_linux(sys.platform)
        _deadline(deadline_ns)
        started_ns = time.monotonic_ns()
        if started_ns >= deadline_ns:
            raise TimeoutError("Linux cgroup observation deadline expired")
        proc = self._proc_root
        stage = "target_namespace"
        try:
            target_ns = _namespace_ref(proc, self._target_pid, "mnt", deadline_ns=deadline_ns)
            if target_ns != _namespace_ref(proc, os.getpid(), "mnt", deadline_ns=deadline_ns):
                raise ValueError("target mount namespace differs")
            stage = "process_identity_before"
            start_before = _proc_starttime(proc, self._target_pid, deadline_ns=deadline_ns)
            stage = "membership_before"
            membership_before = parse_unified_cgroup(
                _read_text(proc / str(self._target_pid) / "cgroup", deadline_ns=deadline_ns)
            )
            stage = "mount_table_before"
            mounts_before = parse_mountinfo(
                _read_text(proc / str(self._target_pid) / "mountinfo", 2 * 1024 * 1024, deadline_ns=deadline_ns)
            )
            stage = "mount_resolution_before"
            mount_before = _mount_for_cgroup(mounts_before, membership_before)
            stage = "relative_path"
            relative = _relative_cgroup_path(mount_before, membership_before)
            stage = "cgroup_directory"
            parent_fd = _open_directory(mount_before.mountpoint, deadline_ns=deadline_ns)
            try:
                cgroup_fd = _open_relative_directory(parent_fd, relative, deadline_ns=deadline_ns)
            finally:
                os.close(parent_fd)
            try:
                stage = "cgroup_files"
                values = {name: _read_at(cgroup_fd, name, deadline_ns=deadline_ns) for name in _CGROUP_FILES}
                controllers_after = _read_at(cgroup_fd, "cgroup.controllers", deadline_ns=deadline_ns)
            finally:
                os.close(cgroup_fd)
            stage = "membership_after"
            membership_after = parse_unified_cgroup(
                _read_text(proc / str(self._target_pid) / "cgroup", deadline_ns=deadline_ns)
            )
            stage = "mount_table_after"
            mounts_after = parse_mountinfo(
                _read_text(proc / str(self._target_pid) / "mountinfo", 2 * 1024 * 1024, deadline_ns=deadline_ns)
            )
            stage = "mount_resolution_after"
            mount_after = _mount_for_cgroup(mounts_after, membership_after)
            stage = "process_identity_after"
            start_after = _proc_starttime(proc, self._target_pid, deadline_ns=deadline_ns)
            sampled_ns = time.monotonic_ns()
            if sampled_ns >= deadline_ns:
                raise TimeoutError("Linux cgroup observation deadline expired")
            stage = "sample_consistency"
            if (start_before != start_after or membership_before != membership_after
                    or mount_before != mount_after):
                raise ValueError("target identity or membership changed during sample")
            stage = "controller_list"
            available_controllers = parse_cgroup_controllers(values["cgroup.controllers"])
            stage = "controller_consistency"
            if available_controllers != parse_cgroup_controllers(controllers_after):
                raise ValueError("available cgroup controllers changed during sample")
            stage = "cpu_max"
            cpu_quota, cpu_period = _parse_cpu_max(values["cpu.max"])
            stage = "cpu_stats"
            cpu_stats = _parse_key_values(values["cpu.stat"])
            stage = "memory_events"
            memory_events = _parse_key_values(values["memory.events"])
            stage = "required_counters"
            if ("usage_usec" not in cpu_stats
                    or not {"oom", "oom_kill"}.issubset(memory_events)):
                raise ValueError("required cgroup counters are missing")
            stage = "memory_current"
            memory_current = _parse_counter(values["memory.current"])
            stage = "memory_peak"
            memory_peak = _parse_counter(values["memory.peak"])
            stage = "memory_limit"
            memory_limit = _parse_limit(values["memory.max"])
            cpu_usage = cpu_stats["usage_usec"]
            stage = "pids_current"
            pids_current = _parse_counter(values["pids.current"])
            stage = "pids_limit"
            pids_limit = _parse_limit(values["pids.max"])
            oom = memory_events["oom"]
            oom_kill = memory_events["oom_kill"]
            stage = "snapshot_assembly"
            path_digest = _hash({"path": membership_before})
            measurements = {
                "cgroup_hierarchy_depth": len(relative),
                "available_controllers": available_controllers,
                "memory_current": memory_current,
                "memory_peak": memory_peak,
                "memory_limit": memory_limit,
                "cpu_usage_usec": cpu_usage,
                "cpu_quota_usec": cpu_quota,
                "cpu_period_usec": cpu_period,
                "pids_current": pids_current,
                "pids_limit": pids_limit,
                "oom_events": oom,
                "oom_kill_events": oom_kill,
            }
            return LinuxCgroupV2Snapshot(
                started_ns=started_ns,
                sampled_ns=sampled_ns,
                cgroup_mount_id=mount_before.mount_id,
                cgroup_hierarchy_depth=len(relative),
                available_controllers=available_controllers,
                cgroup_path_digest=path_digest,
                memory_current_bytes=memory_current,
                memory_peak_bytes=memory_peak,
                memory_limit_bytes=memory_limit,
                cpu_usage_usec=cpu_usage,
                cpu_quota_usec=cpu_quota,
                cpu_period_usec=cpu_period,
                pids_current=pids_current,
                pids_limit=pids_limit,
                oom_events=oom,
                oom_kill_events=oom_kill,
                source_digest=_hash({
                    "mount_id": mount_before.mount_id,
                    "path_digest": path_digest,
                    "measurements": measurements,
                }),
                target_membership_stable_during_read=True,
            )
        except TimeoutError:
            raise
        except OSError as exc:
            error_name = errno.errorcode.get(exc.errno, "UNKNOWN")
            raise LinuxCgroupObservationError(f"cgroup_io_{error_name}") from None
        except ValueError:
            raise LinuxCgroupObservationError(f"cgroup_{stage}_invalid") from None


@dataclass(frozen=True)
class LinuxFilesystemSnapshot:
    """Filesystem-wide counters; not per-session storage consumption."""

    started_ns: int
    sampled_ns: int
    mount_id: int
    path_digest: str
    total_bytes: int
    used_bytes: int
    available_bytes: int
    source_digest: str


def observe_filesystem(path: str, deadline_ns: int) -> LinuxFilesystemSnapshot:
    """Read statvfs counters for an exact no-symlink directory."""
    require_linux(sys.platform)
    _deadline(deadline_ns)
    started_ns = time.monotonic_ns()
    if started_ns >= deadline_ns:
        raise TimeoutError("filesystem observation deadline expired")
    try:
        fd = _open_directory(path, deadline_ns=deadline_ns)
        try:
            mounts_before = parse_mountinfo(
                _read_text(Path("/proc/self/mountinfo"), 2 * 1024 * 1024, deadline_ns=deadline_ns)
            )
            mount_before = mount_for_path(mounts_before, path)
            api = _linux_os_api()
            info = _fstatvfs(api, fd, deadline_ns=deadline_ns)
            file_info = _fstat(fd, deadline_ns=deadline_ns)
            if (api.major(file_info.st_dev), api.minor(file_info.st_dev)) != (
                mount_before.device_major, mount_before.device_minor
            ):
                raise ValueError("filesystem device disagrees with mount table")
            mounts_after = parse_mountinfo(
                _read_text(Path("/proc/self/mountinfo"), 2 * 1024 * 1024, deadline_ns=deadline_ns)
            )
            if mount_for_path(mounts_after, path) != mount_before:
                raise ValueError("filesystem mount changed during observation")
            sampled_ns = time.monotonic_ns()
            if sampled_ns >= deadline_ns:
                raise TimeoutError("filesystem observation deadline expired")
            unit = info.f_frsize
            if unit <= 0 or min(info.f_blocks, info.f_bfree, info.f_bavail) < 0:
                raise ValueError("invalid statvfs counters")
            total = info.f_blocks * unit
            used = (info.f_blocks - info.f_bfree) * unit
            available = info.f_bavail * unit
            if any(value < 0 or value > _MAX_COUNTER for value in (total, used, available)):
                raise ValueError("filesystem counters outside bounds")
            path_digest = _hash({"path": path})
            return LinuxFilesystemSnapshot(
                started_ns=started_ns,
                sampled_ns=sampled_ns,
                mount_id=mount_before.mount_id,
                path_digest=path_digest,
                total_bytes=total,
                used_bytes=used,
                available_bytes=available,
                source_digest=_hash({
                    "mount_id": mount_before.mount_id,
                    "path_digest": path_digest,
                    "total": total,
                    "used": used,
                    "available": available,
                }),
            )
        finally:
            os.close(fd)
    except TimeoutError:
        raise
    except (OSError, ValueError):
        raise RuntimeError("Linux filesystem observation failed closed") from None


@dataclass(frozen=True)
class LinuxRegularFileSnapshot:
    """Exact file metadata for ALT-07; file content is never read."""

    started_ns: int
    sampled_ns: int
    mount_id: int
    path_digest: str
    file_size_bytes: int
    link_count: int
    source_digest: str


def observe_regular_file(path: str, deadline_ns: int) -> LinuxRegularFileSnapshot:
    """Read one regular file's size through no-follow descriptors, not content."""
    require_linux(sys.platform)
    _deadline(deadline_ns)
    started_ns = time.monotonic_ns()
    if started_ns >= deadline_ns:
        raise TimeoutError("file observation deadline expired")
    components = _absolute_components(path)
    if not components:
        raise ValueError("file path cannot be filesystem root")
    leaf = components[-1]
    parent_path = "/" + "/".join(components[:-1])
    try:
        proc_root = Path("/proc")
        mounts_before = parse_mountinfo(
            _read_text(proc_root / "self/mountinfo", 2 * 1024 * 1024, deadline_ns=deadline_ns)
        )
        mount_before = mount_for_path(mounts_before, path)
        parent_fd = _open_directory(parent_path, deadline_ns=deadline_ns)
        flags = os.O_RDONLY | getattr(os, "O_CLOEXEC", 0) | getattr(os, "O_NOFOLLOW", 0)
        flags |= getattr(os, "O_NONBLOCK", 0)
        first_fd = second_fd = -1
        try:
            first_fd = _open_at(parent_fd, leaf, flags, deadline_ns=deadline_ns)
            first = _fstat(first_fd, deadline_ns=deadline_ns)
            if not stat.S_ISREG(first.st_mode) or first.st_size < 0:
                raise ValueError("observed object is not a bounded regular file")
            api = _linux_os_api()
            if (api.major(first.st_dev), api.minor(first.st_dev)) != (
                mount_before.device_major, mount_before.device_minor
            ):
                raise ValueError("file device disagrees with mount table")
            mounts_after = parse_mountinfo(
                _read_text(proc_root / "self/mountinfo", 2 * 1024 * 1024, deadline_ns=deadline_ns)
            )
            if mount_for_path(mounts_after, path) != mount_before:
                raise ValueError("file mount changed during observation")
            second_fd = _open_at(parent_fd, leaf, flags, deadline_ns=deadline_ns)
            second = _fstat(second_fd, deadline_ns=deadline_ns)
            if (first.st_dev, first.st_ino, first.st_size, first.st_nlink) != (
                second.st_dev, second.st_ino, second.st_size, second.st_nlink
            ):
                raise ValueError("file identity or size changed during observation")
            if first.st_size > _MAX_COUNTER:
                raise ValueError("file size exceeds observation bound")
            sampled_ns = time.monotonic_ns()
            if sampled_ns >= deadline_ns:
                raise TimeoutError("file observation deadline expired")
            path_digest = _hash({"path": path})
            facts = {
                "mount_id": mount_before.mount_id,
                "path_digest": path_digest,
                "file_size_bytes": first.st_size,
                "link_count": first.st_nlink,
            }
            return LinuxRegularFileSnapshot(
                started_ns=started_ns,
                sampled_ns=sampled_ns,
                mount_id=mount_before.mount_id,
                path_digest=path_digest,
                file_size_bytes=first.st_size,
                link_count=first.st_nlink,
                source_digest=_hash(facts),
            )
        finally:
            if second_fd >= 0:
                os.close(second_fd)
            if first_fd >= 0:
                os.close(first_fd)
            os.close(parent_fd)
    except TimeoutError:
        raise
    except (OSError, ValueError):
        raise RuntimeError("Linux file observation failed closed") from None


def decode_posix_acl_xattr(raw: bytes) -> tuple[PosixAclEntry, ...]:
    """Decode Linux POSIX ACL xattr v2 bytes into existing normalized entries."""
    if type(raw) is not bytes or len(raw) < 4 or (len(raw) - 4) % 8:
        raise ValueError("invalid POSIX ACL xattr length")
    if len(raw) > 4 + 8 * _MAX_ACL_ENTRIES:
        raise ValueError("POSIX ACL xattr exceeds entry bound")
    version, = struct.unpack_from("<I", raw, 0)
    if version != _POSIX_ACL_XATTR_VERSION:
        raise ValueError("unsupported POSIX ACL xattr version")
    decoded: list[PosixAclEntry] = []
    seen: set[tuple[str, str | None]] = set()
    order: list[tuple[int, int]] = []
    named = False
    for offset in range(4, len(raw), 8):
        tag, permissions, qualifier = struct.unpack_from("<HHI", raw, offset)
        item = _ACL_TAGS.get(tag)
        if item is None or permissions > 7:
            raise ValueError("invalid POSIX ACL xattr entry")
        name, rank = item
        if name in {"user", "group"}:
            if qualifier == 0xFFFFFFFF:
                raise ValueError("named POSIX ACL entry lacks identifier")
            value = str(qualifier)
            named = True
            order.append((rank, qualifier))
        else:
            if qualifier != 0xFFFFFFFF:
                raise ValueError("base POSIX ACL entry has identifier")
            value = None
            order.append((rank, 0))
        key = (name, value)
        if key in seen:
            raise ValueError("duplicate POSIX ACL xattr entry")
        seen.add(key)
        permission_text = "".join(
            letter if permissions & bit else "-"
            for letter, bit in (("r", 4), ("w", 2), ("x", 1))
        )
        decoded.append(PosixAclEntry(name, value, permission_text))
    required = {("user_obj", None), ("group_obj", None), ("other", None)}
    if not required.issubset(seen):
        raise ValueError("POSIX ACL xattr lacks base entries")
    if named and ("mask", None) not in seen:
        raise ValueError("named POSIX ACL xattr lacks mask")
    if order != sorted(order):
        raise ValueError("POSIX ACL xattr entries are not canonical")
    return tuple(decoded)


def _validate_acl_mode(entries: tuple[PosixAclEntry, ...], mode: int) -> None:
    """Check Linux ACL owner/group-class/other bits match inode mode bits."""
    permissions = {entry.tag: entry.permissions for entry in entries}

    def bits(value: str) -> int:
        return sum(
            bit for character, bit in zip(value, (4, 2, 1), strict=True)
            if character != "-"
        )

    owner = bits(permissions["user_obj"])
    group = bits(permissions.get("mask", permissions["group_obj"]))
    other = bits(permissions["other"])
    expected = (owner << 6) | (group << 3) | other
    if stat.S_IMODE(mode) & 0o777 != expected:
        raise ValueError("POSIX ACL and inode mode disagree")


@dataclass(frozen=True)
class LinuxPosixCustodyObservation:
    """Local path facts only; never an external-anchor or trust decision."""

    started_ns: int
    sampled_ns: int
    path_digest: str
    evidence_digest: str
    component_count: int
    extended_access_acl_count: int
    default_acl_count: int
    group_or_other_writable_mode_count: int
    external_anchor_verified: bool = False
    trust_decision: str = "not_made"


def _acl_xattr(
    fd: int,
    name: str,
    *,
    deadline_ns: int | None = None,
) -> bytes | None:
    try:
        _check_deadline(deadline_ns)
        value = _linux_os_api().getxattr(fd, name)
        _check_deadline(deadline_ns)
        return value
    except OSError as exc:
        if exc.errno == errno.ENODATA:
            return None
        raise


def inspect_posix_custody(path: str, deadline_ns: int) -> LinuxPosixCustodyObservation:
    """Hash ownership/mode/ACL facts of ancestors; make no trust decision."""
    require_linux(sys.platform)
    _deadline(deadline_ns)
    started_ns = time.monotonic_ns()
    if started_ns >= deadline_ns:
        raise TimeoutError("custody inspection deadline expired")
    components = _absolute_components(path)
    if not components:
        raise ValueError("custody path cannot be filesystem root")
    root_fd = _open_directory("/", deadline_ns=deadline_ns)
    descriptors: list[tuple[int, str]] = [(root_fd, "/")]
    try:
        proc_root = Path("/proc")
        mount_namespace_before = _namespace_ref(proc_root, os.getpid(), "mnt", deadline_ns=deadline_ns)
        mounts_before = parse_mountinfo(
            _read_text(proc_root / "self/mountinfo", 2 * 1024 * 1024, deadline_ns=deadline_ns)
        )

        def capture(fd: int, component_path: str,
                    mounts: tuple[MountInfo, ...]) -> dict[str, object]:
            info = _fstat(fd, deadline_ns=deadline_ns)
            if not stat.S_ISDIR(info.st_mode):
                raise ValueError("custody path component is not a directory")
            mount = mount_for_path(mounts, component_path)
            api = _linux_os_api()
            if (api.major(info.st_dev), api.minor(info.st_dev)) != (
                mount.device_major, mount.device_minor
            ):
                raise ValueError("custody path device disagrees with mount table")
            access = _acl_xattr(fd, "system.posix_acl_access", deadline_ns=deadline_ns)
            default = _acl_xattr(fd, "system.posix_acl_default", deadline_ns=deadline_ns)
            if access is not None:
                _validate_acl_mode(decode_posix_acl_xattr(access), info.st_mode)
            if default is not None:
                decode_posix_acl_xattr(default)
            mode = stat.S_IMODE(info.st_mode)
            return {
                "path": component_path,
                "mount_id": mount.mount_id,
                "device": info.st_dev,
                "inode": info.st_ino,
                "uid": info.st_uid,
                "gid": info.st_gid,
                "mode": mode,
                "nlink": info.st_nlink,
                "access_acl": None if access is None else access.hex(),
                "default_acl": None if default is None else default.hex(),
            }

        evidence = [capture(root_fd, "/", mounts_before)]
        current_path = ""
        for component in components:
            current_path += "/" + component
            flags = os.O_RDONLY | getattr(os, "O_DIRECTORY", 0)
            flags |= getattr(os, "O_CLOEXEC", 0) | getattr(os, "O_NOFOLLOW", 0)
            next_fd = _open_at(descriptors[-1][0], component, flags, deadline_ns=deadline_ns)
            descriptors.append((next_fd, current_path))
            evidence.append(capture(next_fd, current_path, mounts_before))
        mounts_after = parse_mountinfo(
            _read_text(proc_root / "self/mountinfo", 2 * 1024 * 1024, deadline_ns=deadline_ns)
        )
        if _namespace_ref(proc_root, os.getpid(), "mnt", deadline_ns=deadline_ns) != mount_namespace_before:
            raise ValueError("mount namespace changed during custody inspection")
        after = [capture(fd, item, mounts_after) for fd, item in descriptors]
        if after != evidence:
            raise ValueError("path metadata or mount changed during custody inspection")
        sampled_ns = time.monotonic_ns()
        if sampled_ns >= deadline_ns:
            raise TimeoutError("custody inspection deadline expired")
        path_digest = _hash({"path": path})
        writable_count = 0
        for item in evidence:
            mode = item["mode"]
            if type(mode) is int and mode & (stat.S_IWGRP | stat.S_IWOTH):
                writable_count += 1
        return LinuxPosixCustodyObservation(
            started_ns=started_ns,
            sampled_ns=sampled_ns,
            path_digest=path_digest,
            evidence_digest=_hash({"path_digest": path_digest, "components": evidence}),
            component_count=len(evidence),
            extended_access_acl_count=sum(
                item["access_acl"] is not None for item in evidence
            ),
            default_acl_count=sum(item["default_acl"] is not None for item in evidence),
            group_or_other_writable_mode_count=writable_count,
        )
    except TimeoutError:
        raise
    except (OSError, ValueError):
        raise RuntimeError("Linux POSIX custody inspection failed closed") from None
    finally:
        for fd, _ in reversed(descriptors):
            os.close(fd)
