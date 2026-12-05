"""Frozen B-06 context preflight and fixture copy primitive; never admits artifacts."""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path

from scripts import prepare_b06_direct_image as direct
from scripts import prepare_b06_direct_transfer as transfer
from scripts.validate_b06_build_context import _checked_stat, _read_regular

RECEIPT_SHA = "dab53f970a169f00a23afd9d945df8809cd745b57e15e4ceda00b3eca55c5f29"
ARCHIVE_SHA = "458618669b797c66cba7ee2bb3a546ec05809ce2385dcdab72abe1c2227a924a"
ARCHIVE_BYTES = 39280640


def _absolute(path: Path, *, directory: bool):
    if not path.is_absolute() or ".." in path.parts:
        raise ValueError("absolute normalized path required")
    for parent in path.parents:
        _checked_stat(parent, directory=True)
    _checked_stat(path, directory=directory)


def _manifest(receipt: Path):
    _absolute(receipt, directory=False)
    raw = _read_regular(receipt, 1024 * 1024)
    if hashlib.sha256(raw).hexdigest() != RECEIPT_SHA:
        raise ValueError("historical receipt digest mismatch")
    obj = json.loads(raw.decode("utf-8-sig"))
    manifest = obj["context"]["manifest"]
    direct.transfer_manifest(manifest)
    if obj["context"]["manifest_sha256"] != direct.MANIFEST or obj["artifact_admission"] is not False:
        raise ValueError("unexpected source receipt state")
    return manifest


def _verify(root, manifest):
    _absolute(root, directory=True)
    archive = transfer.transfer_archive(root, manifest)
    if len(archive) != ARCHIVE_BYTES or hashlib.sha256(archive).hexdigest() != ARCHIVE_SHA:
        raise ValueError("frozen archive mismatch")
    return archive


def preflight(plan: direct.Plan, source: Path, receipt: Path, custody_root: Path):
    """Verify source and propose a new destination, without creating it."""
    direct.validate_plan(plan)
    _absolute(custody_root, directory=True)
    manifest = _manifest(receipt)
    _verify(source, manifest)
    if source == custody_root or source in custody_root.parents or custody_root in source.parents:
        raise ValueError("overlapping source and custody")
    destination = custody_root / ("b06-stage-" + plan.session)
    if destination.exists() or destination.is_symlink():
        raise ValueError("destination already exists")
    return {"plan": plan.digest, "session": plan.session, "source": str(source),
            "destination": str(destination), "source_receipt_sha256": RECEIPT_SHA,
            "manifest_sha256": direct.MANIFEST, "archive_sha256": ARCHIVE_SHA,
            "archive_bytes": ARCHIVE_BYTES, "files": len(manifest),
            "source_bytes_verified": True, "destination_verified": False,
            "protected_custody_verified": False, "artifact_admission": False,
            "execution_authorized": False}


def compare_after_copy(plan: direct.Plan, source: Path, receipt: Path, custody_root: Path):
    """Read-only comparison after a separately authorized transfer; no authority."""
    direct.validate_plan(plan)
    _absolute(custody_root, directory=True)
    if source == custody_root or source in custody_root.parents or custody_root in source.parents:
        raise ValueError("overlapping source and custody")
    destination = custody_root / ("b06-stage-" + plan.session)
    manifest = _manifest(receipt)
    before = _verify(source, manifest)
    after = _verify(destination, manifest)
    if before != after:
        raise ValueError("source and destination archive differ")
    if _verify(source, manifest) != before:
        raise ValueError("source drift during comparison")
    return {"plan": plan.digest, "session": plan.session, "source": str(source),
            "destination": str(destination), "manifest_sha256": direct.MANIFEST,
            "source_receipt_sha256": RECEIPT_SHA, "archive_sha256": ARCHIVE_SHA,
            "files": len(manifest), "source_and_destination_bytes_match": True,
            "protected_custody_verified": False, "artifact_admission": False,
            "execution_authorized": False}

def _directory_identity(path):
    _absolute(path, directory=True)
    info = _checked_stat(path, directory=True)
    return (info.st_dev, info.st_ino)


def _exclusive_write(path, data):
    with path.open("xb") as stream:
        if stream.write(data) != len(data):
            raise OSError("short stage copy")
        stream.flush()
        os.fsync(stream.fileno())


def _copy_frozen_stage(plan: direct.Plan, source: Path, receipt: Path, custody_root: Path):
    """Preparation primitive for fixture review; not an authorized operational entrypoint.

    Preserve partial output on failure. Repeated path checks are not handle-based
    custody, and no untrusted or concurrent writer may be assumed excluded.
    """
    proposal = preflight(plan, source, receipt, custody_root)
    manifest = _manifest(receipt)
    parent_identity = _directory_identity(custody_root)
    source_identity = _directory_identity(source)
    destination = Path(proposal["destination"])
    snapshot = {}
    seen = set()
    directories = transfer._directories(manifest)
    for path in sorted(source.iterdir()):
        transfer._visit(source, path, directories, manifest, seen, snapshot)
    if set(snapshot) != set(manifest) or seen != directories | set(manifest):
        raise ValueError("stage inventory changed")
    if sum(len(data) for data in snapshot.values()) != direct.STAGE_BYTES:
        raise ValueError("snapshot size mismatch")
    if _directory_identity(source) != source_identity or _directory_identity(custody_root) != parent_identity:
        raise ValueError("directory identity drift")
    destination.mkdir()
    identities = {destination: _directory_identity(destination)}

    def verify_chain(path):
        if _directory_identity(custody_root) != parent_identity:
            raise ValueError("custody parent drift")
        for parent in (path, *path.parents):
            if parent in identities and _directory_identity(parent) != identities[parent]:
                raise ValueError("destination directory drift")

    for rel in sorted(directories, key=lambda value: (value.count("/"), value)):
        path = destination / rel
        verify_chain(path.parent)
        path.mkdir()
        identities[path] = _directory_identity(path)
    for rel, data in sorted(snapshot.items()):
        path = destination / rel
        verify_chain(path.parent)
        _exclusive_write(path, data)
        if _read_regular(path, len(data)) != data:
            raise ValueError("destination immediate readback mismatch")
    for directory in identities:
        verify_chain(directory)
    if _directory_identity(source) != source_identity:
        raise ValueError("source directory drift")
    result = compare_after_copy(plan, source, receipt, custody_root)
    if _directory_identity(source) != source_identity:
        raise ValueError("source directory drift")
    for directory in identities:
        verify_chain(directory)
    return {**result, "copied_files": len(snapshot), "copied_bytes": direct.STAGE_BYTES,
            "copy_verified": True, "operational_transfer_authorized": False}
