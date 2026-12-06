"""Read-only VHDX size metadata; never attach a disk or infer guest free space."""
from __future__ import annotations

import ctypes as c
import os
from pathlib import Path

from scripts import prepare_b06_direct_monitor as monitor
from scripts.validate_b06_build_context import _checked_stat


def validate_geometry(virtual, physical, block, sector, file_length):
    for value in (virtual, physical, block, sector, file_length):
        monitor._uint(value)
    if (sector not in (512, 4096) or block < 1024**2 or block > 256*1024**2
            or block & (block - 1) or not virtual or virtual % sector
            or not physical or physical != file_length):
        raise ValueError("invalid or inconsistent VHDX geometry")
    return {"virtual_bytes": virtual, "physical_bytes": physical, "block_bytes": block,
            "sector_bytes": sector, "guest_free_bytes": None, "active_backing_verified": False,
            "execution_authorized": False}


def _identity(info):
    return info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns, info.st_ctime_ns


def _native_size(path):
    if os.name != 'nt':
        raise OSError("Windows observation only")
    from ctypes import wintypes as w

    class Guid(c.Structure):
        _fields_ = [('a', w.DWORD), ('b', w.WORD), ('c', w.WORD), ('d', c.c_ubyte*8)]

    class Storage(c.Structure):
        _fields_ = [('device', w.DWORD), ('vendor', Guid)]

    class Open(c.Structure):
        _fields_ = [('version', w.DWORD), ('rwdepth', w.DWORD)]

    class Size(c.Structure):
        _fields_ = [('version', w.DWORD), ('virtual', c.c_ulonglong), ('physical', c.c_ulonglong),
                    ('block', w.DWORD), ('sector', w.DWORD)]

    v = c.WinDLL('virtdisk.dll', use_last_error=True)
    k = c.WinDLL('kernel32.dll', use_last_error=True)
    v.OpenVirtualDisk.argtypes = [c.POINTER(Storage), w.LPCWSTR, w.DWORD, w.DWORD, c.POINTER(Open), c.POINTER(w.HANDLE)]
    v.OpenVirtualDisk.restype = w.DWORD
    v.GetVirtualDiskInformation.argtypes = [w.HANDLE, c.POINTER(w.DWORD), c.c_void_p, c.POINTER(w.DWORD)]
    v.GetVirtualDiskInformation.restype = w.DWORD
    k.CloseHandle.argtypes = [w.HANDLE]
    k.CloseHandle.restype = w.BOOL
    storage = Storage(3, Guid(0xEC984AEC, 0xA0F9, 0x47e9,
                             (c.c_ubyte*8)(0x90, 0x1f, 0x71, 0x41, 0x5a, 0x66, 0x34, 0x5b)))
    handle = w.HANDLE()
    # VIRTUAL_DISK_ACCESS_GET_INFO, OPEN_VIRTUAL_DISK_FLAG_NONE.
    code = v.OpenVirtualDisk(c.byref(storage), str(path), 0x80000, 0, c.byref(Open(1, 1)), c.byref(handle))
    if code:
        raise c.WinError(code)
    try:
        data = Size()
        data.version = 1
        size, used = w.DWORD(c.sizeof(data)), w.DWORD()
        code = v.GetVirtualDiskInformation(handle, c.byref(size), c.byref(data), c.byref(used))
        if code:
            raise c.WinError(code)
        if data.version != 1 or size.value < c.sizeof(data):
            raise ValueError("unexpected VHDX information response")
        return data.virtual, data.physical, data.block, data.sector
    finally:
        k.CloseHandle(handle)


def observe(path: Path):
    """Only information access to an existing regular VHDX file."""
    if not path.is_absolute() or '..' in path.parts or path.suffix.lower() != '.vhdx':
        raise ValueError("absolute VHDX path required")
    for parent in path.parents:
        _checked_stat(parent, directory=True)
    before = _checked_stat(path, directory=False)
    geometry = _native_size(path)
    after = _checked_stat(path, directory=False)
    if _identity(before) != _identity(after):
        raise ValueError("VHDX identity or length drift")
    return {"path": str(path), "device": after.st_dev, "inode": after.st_ino,
            **validate_geometry(*geometry, after.st_size), "attachment_performed": False}
