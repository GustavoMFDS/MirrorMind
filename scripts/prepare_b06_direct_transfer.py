"""Bounded, nonextracting direct-image transfer and fictional coordination."""
from __future__ import annotations

import hashlib
import io
import tarfile
from pathlib import Path, PurePosixPath

from scripts import prepare_b06_direct_image as direct
from scripts.validate_b06_build_context import _checked_stat, _read_regular, _safe_name

MAX_ARCHIVE = 64 * 1024 * 1024
MAX_MEMBERS = 512
MAX_EVIDENCE = 65536


def _directories(names):
    return {parent.as_posix() for name in names for parent in PurePosixPath(name).parents
            if parent.as_posix() != "."}


def transfer_archive(root: Path, manifest: dict[str, dict[str, object]]) -> bytes:
    """Read exact reviewed file bytes once; construct no filesystem output."""
    expected = direct.transfer_manifest(manifest)
    _checked_stat(root, directory=True)
    directories = _directories(manifest)
    seen = set()
    files = {}
    for path in sorted(root.iterdir()):
        _visit(root, path, directories, manifest, seen, files)
    if set(files) != set(manifest) or seen != directories | set(manifest):
        raise ValueError("stage inventory changed")
    out = io.BytesIO()
    with tarfile.open(fileobj=out, mode="w", format=tarfile.USTAR_FORMAT) as archive:
        for name in sorted(_directories(expected)):
            info = tarfile.TarInfo(name)
            info.type = tarfile.DIRTYPE
            info.mode = 0o755
            archive.addfile(info)
        for name, data in sorted(files.items()):
            destination = direct.stage_destination(name)
            if destination is None:
                continue
            info = tarfile.TarInfo(destination)
            info.mode = 0o644
            info.size = len(data)
            archive.addfile(info, io.BytesIO(data))
    value = out.getvalue()
    if len(value) > MAX_ARCHIVE:
        raise ValueError("archive exceeds bound")
    verify_archive(value, expected)
    return value


def _visit(root, path, directories, manifest, seen, files):
    name = _safe_name(path.relative_to(root).as_posix())
    if name in seen or len(seen) >= MAX_MEMBERS:
        raise ValueError("duplicate or oversized stage")
    seen.add(name)
    if name in directories:
        _checked_stat(path, directory=True)
        for child in sorted(path.iterdir()):
            _visit(root, child, directories, manifest, seen, files)
    elif name in manifest:
        row = manifest[name]
        size = row["bytes"]
        if type(size) is not int or not 0 <= size <= MAX_ARCHIVE:
            raise ValueError("stage size outside bound")
        data = _read_regular(path, size)
        if len(data) != size or hashlib.sha256(data).hexdigest() != row["sha256"]:
            raise ValueError("staged bytes changed")
        files[name] = data
    else:
        raise ValueError("unexpected stage path")


def verify_archive(data: bytes, expected: dict[str, dict[str, object]]) -> dict[str, object]:
    """Parse a narrow uncompressed TAR subset without extraction or decompression."""
    if type(data) is not bytes or not 1024 <= len(data) <= MAX_ARCHIVE or len(data) % 512:
        raise ValueError("invalid archive size")
    if not expected or len(expected) > MAX_MEMBERS:
        raise ValueError("invalid expected inventory")
    directories = _directories(expected)
    seen = set()
    found = set()
    offset = 0
    while offset + 512 <= len(data):
        header = data[offset:offset+512]
        if not any(header):
            if len(data) - offset < 1024 or any(data[offset:]):
                raise ValueError("invalid archive terminator or trailing data")
            break
        if len(seen) >= MAX_MEMBERS:
            raise ValueError("archive member bound exceeded")
        try:
            info = tarfile.TarInfo.frombuf(header, "utf-8", "strict")
        except (tarfile.HeaderError, UnicodeError, ValueError) as exc:
            raise ValueError("invalid archive header") from exc
        name = _safe_name(info.name.rstrip("/") if info.isdir() else info.name)
        if name.casefold() in seen or info.linkname or info.pax_headers or info.type not in (tarfile.REGTYPE, tarfile.DIRTYPE):
            raise ValueError("unsupported or duplicate member")
        seen.add(name.casefold())
        if info.uid != 0 or info.gid != 0 or info.mode != (0o755 if info.isdir() else 0o644):
            raise ValueError("unexpected archive permissions")
        start = offset + 512
        end = start + info.size
        padded = start + ((info.size + 511) // 512) * 512
        if info.size < 0 or padded > len(data) or any(data[end:padded]):
            raise ValueError("invalid archive member size or padding")
        if info.isdir():
            if info.size or name not in directories:
                raise ValueError("unexpected archive directory")
        else:
            row = expected.get(name)
            if row is None or info.size != row["bytes"] or hashlib.sha256(data[start:end]).hexdigest() != row["sha256"]:
                raise ValueError("archive file differs from expected bytes")
            found.add(name)
        offset = padded
    else:
        raise ValueError("missing archive terminator")
    if found != set(expected) or seen != {name.casefold() for name in directories | set(expected)}:
        raise ValueError("incomplete archive inventory")
    return {"files": len(found), "bytes": sum(expected[n]["bytes"] for n in found),
            "archive_sha256": hashlib.sha256(data).hexdigest(), "execution_authorized": False}


def verify_readback(app: bytes, offline: bytes, expected: dict[str, dict[str, object]]) -> dict[str, object]:
    """Readback archives must contain their exact app/offline subtree and root."""
    result = []
    for prefix, data in (("app/", app), ("offline/", offline)):
        subset = {n: row for n, row in expected.items() if n.startswith(prefix)}
        result.append(verify_archive(data, subset))
    return {"files": sum(x["files"] for x in result), "subtrees": result,
            "actual_transfer_verified": False, "execution_authorized": False}


class FictionalCoordinator:
    """No transport or callbacks; a bounded receipt consumer only."""

    def __init__(self, plan: direct.Plan, started_ns: int):
        direct.validate_plan(plan)
        if type(started_ns) is not int or started_ns < 0:
            raise ValueError("invalid monotonic start")
        self.plan = plan
        self.state = direct.Review(plan.digest)
        self.last_ns = self.started_ns = started_ns

    def accept(self, step: str, evidence: dict[str, object], now_ns: int):
        try:
            if type(now_ns) is not int or now_ns < self.last_ns or now_ns - self.started_ns >= self.plan.duration_seconds * 10**9:
                raise ValueError("clock regression or deadline")
            if type(evidence) is not dict or len(evidence) > 32:
                raise ValueError("evidence shape bound")
            # Narrow evidence grammar before serializing: no nested objects or huge strings.
            for key, value in evidence.items():
                if type(key) is not str or len(key) > 128:
                    raise ValueError("evidence key bound")
                values = value if type(value) is list else [value]
                if len(values) > 32 or any(type(x) not in (str, int, bool) or
                        (type(x) is str and len(x) > 1024) or
                        (type(x) is int and not -(2**63) <= x < 2**63) for x in values):
                    raise ValueError("evidence value bound")
            if len(str(evidence).encode()) > MAX_EVIDENCE:
                raise ValueError("evidence size bound")
            self.state = direct.next_review(self.plan, self.state, step, evidence)
            self.last_ns = now_ns
        except (ValueError, TypeError, KeyError, OverflowError):
            self.state = direct.stop_review(self.plan, self.state)
            raise
        return direct.status(self.plan, self.state)

    def live_execute(self):
        raise RuntimeError("B-06 live Docker execution is disabled in this candidate")
