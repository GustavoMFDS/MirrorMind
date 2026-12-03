"""Read-only host volume observation, never an operational daemon binding."""
from __future__ import annotations

import ctypes
import os
import re
import time
from dataclasses import asdict, dataclass
from pathlib import Path

from scripts import prepare_b06_direct_image as direct
from scripts import prepare_b06_direct_monitor as monitor
from scripts.validate_b06_build_context import _checked_stat

_GUID = re.compile(r"\\\\\?\\Volume\{[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}\}\\", re.IGNORECASE)


@dataclass(frozen=True)
class VolumeObservation:
    path: str
    directory: bool
    mount: str
    volume: str
    device: int
    inode: int
    available: int
    free: int
    total: int
    file_bytes: int | None

    def validate(self):
        if type(self.path) is not str or not self.path or type(self.directory) is not bool:
            raise ValueError("invalid path observation")
        if type(self.mount) is not str or not self.mount or type(self.volume) is not str or not _GUID.fullmatch(self.volume):
            raise ValueError("invalid volume identity")
        for n in (self.device, self.inode, self.available, self.free, self.total):
            monitor._uint(n)
        if self.inode == 0 or not 0 <= self.available <= self.free <= self.total or self.total == 0:
            raise ValueError("invalid volume counters")
        if self.directory:
            if self.file_bytes is not None:
                raise ValueError("directory has file length")
        else:
            monitor._uint(self.file_bytes)
            if self.file_bytes == 0:
                raise ValueError("empty backing file")

    @property
    def identity(self):
        return self.path, self.directory, self.mount.casefold(), self.volume.casefold(), self.device, self.inode


def _native_volume(path: Path, directory: bool):
    if os.name != "nt":
        raise OSError("Windows observation only")
    if not path.is_absolute() or ".." in path.parts:
        raise ValueError("absolute normalized path required")
    for parent in path.parents:
        _checked_stat(parent, directory=True)
    before = _checked_stat(path, directory=directory)
    k = ctypes.WinDLL("kernel32", use_last_error=True)
    from ctypes import wintypes
    k.GetVolumePathNameW.argtypes = [wintypes.LPCWSTR, wintypes.LPWSTR, wintypes.DWORD]
    k.GetVolumeNameForVolumeMountPointW.argtypes = [wintypes.LPCWSTR, wintypes.LPWSTR, wintypes.DWORD]
    k.GetDiskFreeSpaceExW.argtypes = [wintypes.LPCWSTR, *([ctypes.POINTER(ctypes.c_ulonglong)] * 3)]
    for fn in (k.GetVolumePathNameW, k.GetVolumeNameForVolumeMountPointW, k.GetDiskFreeSpaceExW):
        fn.restype = wintypes.BOOL
    mount = ctypes.create_unicode_buffer(32768)
    volume = ctypes.create_unicode_buffer(1024)
    if not k.GetVolumePathNameW(str(path), mount, len(mount)):
        raise ctypes.WinError(ctypes.get_last_error())
    if not k.GetVolumeNameForVolumeMountPointW(mount.value, volume, len(volume)):
        raise ctypes.WinError(ctypes.get_last_error())
    available, total, free = (ctypes.c_ulonglong() for _ in range(3))
    if not k.GetDiskFreeSpaceExW(mount.value, ctypes.byref(available), ctypes.byref(total), ctypes.byref(free)):
        raise ctypes.WinError(ctypes.get_last_error())
    after = _checked_stat(path, directory=directory)
    if (before.st_dev, before.st_ino, before.st_size, before.st_mtime_ns) != (
            after.st_dev, after.st_ino, after.st_size, after.st_mtime_ns):
        raise ValueError("object drift during volume query")
    result = VolumeObservation(str(path), directory, mount.value, volume.value.lower(),
                               after.st_dev, after.st_ino, available.value, free.value, total.value,
                               None if directory else after.st_size)
    result.validate()
    return result


def evaluate(plan: direct.Plan, first, second, started_ns, finished_ns):
    """Compare two host observations, never convert them into monitor samples."""
    direct.validate_plan(plan)
    for n in (started_ns, finished_ns):
        monitor._uint(n)
    if not 0 <= finished_ns - started_ns <= monitor.MAX_SAMPLE_NS:
        raise ValueError("host observation interval exceeded")
    if type(first) is not tuple or type(second) is not tuple or len(first) != 2 or len(second) != 2:
        raise ValueError("invalid host observation pair")
    for pair in (first, second):
        for value in pair:
            if type(value) is not VolumeObservation:
                raise ValueError("invalid volume observation")
            value.validate()
        if pair[0].directory or not pair[1].directory:
            raise ValueError("invalid backing/export roles")
    for a, b in zip(first, second):
        if a.identity != b.identity or a.file_bytes != b.file_bytes or a.total != b.total:
            raise ValueError("host identity or backing length drift")
    same = second[0].volume.casefold() == second[1].volume.casefold()
    required_backing = monitor.MIN_RESERVE + monitor.WRITABLE_BUDGET + (plan.output_max_bytes if same else 0)
    required_export = monitor.MIN_RESERVE + plan.output_max_bytes + (monitor.WRITABLE_BUDGET if same else 0)
    backing_available = min(first[0].available, second[0].available)
    export_available = min(first[1].available, second[1].available)
    if same:
        if len({x.total for x in (*first, *second)}) != 1:
            raise ValueError("shared volume total mismatch")
        backing_available = export_available = min(backing_available, export_available)
    return {"plan": plan.digest, "observations": [asdict(x) for x in (*first, *second)],
            "elapsed_ns": finished_ns - started_ns, "same_host_volume": same,
            "backing_required": required_backing, "export_required": required_export,
            "backing_available": backing_available, "export_available": export_available,
            "host_capacity_screen": "NO_LISTED_DEFICIT" if backing_available >= required_backing
            and export_available >= required_export else "REFUSED",
            "active_backing_verified": False, "guest_capacity_verified": False,
            "daemon_identity_verified": False, "execution_authorized": False}


def observe(plan: direct.Plan, backing: Path, export: Path):
    """Measure host volumes only; do not start a service or open a VHDX for writing."""
    direct.validate_plan(plan)
    started = time.monotonic_ns()
    first = (_native_volume(backing, False), _native_volume(export, True))
    second = (_native_volume(backing, False), _native_volume(export, True))
    return evaluate(plan, first, second, started, time.monotonic_ns())
