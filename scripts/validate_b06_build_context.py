"""Read-only checks on an explicitly staged B-06 context; no extraction or execution."""
from __future__ import annotations

import base64
import csv
import hashlib
import io
import json
import os
import re
import stat
import subprocess
import zipfile
from email import policy
from email.parser import BytesParser
from pathlib import Path, PurePosixPath

from packaging.requirements import Requirement
from packaging.tags import parse_tag
from packaging.utils import canonicalize_name, parse_wheel_filename
from packaging.version import Version

from scripts.check_b06_build_inputs import check_wheel_inventory, parse_lock

_MAX_WHEEL = 128 * 1024 * 1024
_MAX_EXPANDED = 512 * 1024 * 1024
_MAX_MEMBERS = 20_000
_MAX_CONTEXT = 1024 * 1024 * 1024
_MAX_CONTEXT_EXPANDED = 2 * 1024 * 1024 * 1024
_MAX_SOURCE = 8 * 1024 * 1024
_MAX_METADATA = 2 * 1024 * 1024
_FIXED = {"docker/b06/Dockerfile": "Dockerfile", "requirements/public-dev.txt": "requirements/public-dev.txt",
          "scripts/__init__.py": "scripts/__init__.py",
          "scripts/prepare_b06_qualification.py": "scripts/prepare_b06_qualification.py", "LICENSE": "LICENSE"}


def _sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _safe_name(name: str, *, archive_member: bool = False) -> str:
    # Parentheses are literal characters in Linux wheel members, not shell syntax.
    # Staging paths and wheel filenames retain the narrower original alphabet.
    alphabet = r"[A-Za-z0-9_.+ ()-]+" if archive_member else r"[A-Za-z0-9_.+ -]+"
    if (not name or len(name) > 512 or not name.isascii() or "\\" in name
            or any(not re.fullmatch(alphabet, part) or part in {".", ".."}
                   or part.endswith((".", " ")) or part.split(".")[0].upper() in {
                       "CON", "PRN", "AUX", "NUL", *(f"COM{i}" for i in range(1, 10)),
                       *(f"LPT{i}" for i in range(1, 10)),
                   } for part in name.split("/"))):
        raise ValueError("unsafe relative path")
    return name


def _checked_stat(path: Path, *, directory: bool) -> os.stat_result:
    info = path.lstat()
    if (stat.S_ISLNK(info.st_mode) or getattr(info, "st_file_attributes", 0) & 0x400
            or (not stat.S_ISDIR(info.st_mode) if directory else
                not stat.S_ISREG(info.st_mode) or info.st_nlink != 1)):
        raise ValueError("unsupported file type or link")
    return info


def _read_regular(path: Path, limit: int) -> bytes:
    before = _checked_stat(path, directory=False)
    if before.st_size > limit:
        raise ValueError("file exceeds size bound")
    with path.open("rb") as stream:
        data = stream.read(limit + 1)
    after = _checked_stat(path, directory=False)
    identity = lambda x: (x.st_dev, x.st_ino, x.st_size, x.st_mtime_ns, x.st_ctime_ns)
    if len(data) != before.st_size or len(data) > limit or identity(before) != identity(after):
        raise ValueError("file changed during inspection")
    return data


def _metadata(archive: zipfile.ZipFile, name: str):
    if archive.getinfo(name).file_size > _MAX_METADATA:
        raise ValueError("wheel metadata exceeds size bound")
    message = BytesParser(policy=policy.default).parsebytes(archive.read(name))
    if message.defects:
        raise ValueError("malformed wheel metadata")
    return message


def inspect_wheel(filename: str, data: bytes) -> dict[str, object]:
    """Inspect ZIP and RECORD bytes, never extract, import, or load a wheel."""
    _safe_name(filename)
    if "/" in filename or len(data) > _MAX_WHEEL:
        raise ValueError("invalid wheel input")
    name, version, _, tags = parse_wheel_filename(filename)
    if not any(t.platform == "any" or re.fullmatch(r"(?:manylinux[0-9_]*|musllinux_[0-9_]+|linux)_x86_64", t.platform)
               for t in tags):
        raise ValueError("wheel has no Linux AMD64 or universal platform tag")
    try:
        with zipfile.ZipFile(io.BytesIO(data)) as archive:
            infos = archive.infolist()
            if len(infos) > _MAX_MEMBERS or sum(i.file_size for i in infos) > _MAX_EXPANDED:
                raise ValueError("wheel expansion exceeds bound")
            files = {}
            paths = set()
            for info in infos:
                member = _safe_name(info.filename.rstrip("/") if info.is_dir() else info.filename,
                                    archive_member=True)
                key = member.casefold()
                mode = stat.S_IFMT(info.external_attr >> 16)
                if (info.orig_filename != info.filename or key in paths or info.flag_bits & 1 or info.compress_type not in {0, 8}
                        or mode not in ({0, stat.S_IFDIR} if info.is_dir() else {0, stat.S_IFREG})):
                    raise ValueError("unsupported or duplicate wheel member")
                paths.add(key)
                if not info.is_dir():
                    files[member] = info
            file_keys = {x.casefold() for x in files}
            if any(any(parent.as_posix().casefold() in file_keys
                       for parent in PurePosixPath(member).parents if parent.as_posix() != ".")
                   for member in paths):
                raise ValueError("wheel file/directory collision")
            roots = {member.split("/")[0] for member in files if member.split("/")[0].endswith(".dist-info")}
            if len(roots) != 1:
                raise ValueError("wheel requires one dist-info directory")
            root = roots.pop()
            stem, sep, ver = root.removesuffix(".dist-info").rpartition("-")
            if not sep or canonicalize_name(stem) != name or Version(ver) != version:
                raise ValueError("wheel dist-info identity mismatch")
            meta, wheel, record = (f"{root}/{part}" for part in ("METADATA", "WHEEL", "RECORD"))
            if not {meta, wheel, record}.issubset(files) or files[record].file_size > _MAX_METADATA:
                raise ValueError("missing or oversized wheel metadata")
            m = _metadata(archive, meta)
            w = _metadata(archive, wheel)
            if (len(m.get_all("Name", [])) != 1 or len(m.get_all("Version", [])) != 1
                    or canonicalize_name(m["Name"]) != name or Version(m["Version"]) != version):
                raise ValueError("wheel metadata identity mismatch")
            if w.get_all("Wheel-Version") != ["1.0"] or w.get_all("Root-Is-Purelib") not in (["true"], ["false"]):
                raise ValueError("unsupported wheel metadata version")
            declared = set().union(*(parse_tag(tag) for tag in w.get_all("Tag", [])))
            if declared != tags:
                raise ValueError("wheel filename/metadata tag mismatch")
            if any(Requirement(value).url for value in m.get_all("Requires-Dist", [])):
                raise ValueError("wheel contains direct dependency reference")
            seen = set()
            for row in csv.reader(io.StringIO(archive.read(record).decode("utf-8"), newline=""), strict=True):
                if len(row) != 3 or row[0] not in files or row[0] in seen:
                    raise ValueError("invalid RECORD membership")
                member, digest, size = row
                seen.add(member)
                if member == record:
                    if digest or size:
                        raise ValueError("RECORD must omit its own digest and size")
                    continue
                if (size != str(files[member].file_size) or not re.fullmatch(r"sha256=[A-Za-z0-9_-]{43}", digest)):
                    raise ValueError("invalid RECORD hash or size")
                actual = hashlib.sha256()
                with archive.open(files[member]) as stream:
                    for block in iter(lambda: stream.read(65536), b""):
                        actual.update(block)
                encoded = base64.urlsafe_b64encode(actual.digest()).decode().rstrip("=")
                if digest != "sha256=" + encoded:
                    raise ValueError("wheel RECORD digest mismatch")
            if seen != set(files):
                raise ValueError("unrecorded wheel file")
            review = sorted(member for member in files if member.lower().endswith(".pth")
                            or PurePosixPath(member).name.lower() in {"sitecustomize.py", "usercustomize.py"}
                            or ".data/scripts/" in member.lower())
            return {"sha256": _sha(data), "files": len(files), "expanded_bytes": sum(i.file_size for i in infos),
                    "startup_or_script_review_paths": review, "record_verified": True,
                    "abi_verified": False, "provenance_verified": False, "admitted": False}
    except (zipfile.BadZipFile, UnicodeError, csv.Error, RuntimeError, KeyError) as exc:
        raise ValueError("invalid wheel archive") from exc


def git_sources(repo: Path, commit: str) -> dict[str, tuple[str, bytes]]:
    """Return the allowlisted committed blobs; do not use working-copy bytes."""
    if not re.fullmatch(r"[0-9a-f]{40}", commit):
        raise ValueError("exact commit SHA required")
    def git(*args: str) -> bytes:
        return subprocess.check_output(["git", "--no-replace-objects", "-C", str(repo), *args], timeout=30)
    if git("cat-file", "-t", commit).strip() != b"commit":
        raise ValueError("expected a commit object")
    result = {}
    for raw in git("ls-tree", "-rz", commit, "--", *_FIXED, "src").split(b"\0"):
        if not raw:
            continue
        header, path = raw.decode("utf-8").split("\t", 1)
        mode, kind, blob = header.split()
        if mode not in {"100644", "100755"} or kind != "blob" or not re.fullmatch(r"[0-9a-f]{40}", blob):
            raise ValueError("unsupported Git tree entry")
        destination = _safe_name(_FIXED.get(path, path))
        if path not in _FIXED and (not path.startswith("src/mirrormind/") or not path.endswith(".py") or any(part.startswith(".") or part == "__pycache__" for part in path.split("/"))):
            raise ValueError("outside source allowlist")
        if destination in result or len(result) >= 1024 or int(git("cat-file", "-s", blob)) > _MAX_SOURCE:
            raise ValueError("source bound exceeded")
        data = git("cat-file", "blob", blob)
        if len(data) > _MAX_SOURCE or hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data, usedforsecurity=False).hexdigest() != blob:
            raise ValueError("Git blob mismatch")
        result[destination] = (blob, data)
    if not set(_FIXED.values()).issubset(result) or not any(x.startswith("src/") for x in result):
        raise ValueError("missing required Git inputs")
    return result


def validate_context(root: Path, sources: dict[str, tuple[str, bytes]]) -> dict[str, object]:
    """Read an isolated, operator-controlled staging tree; no build authorization."""
    root = root.absolute()
    for ancestor in (root, *root.parents):
        _checked_stat(ancestor, directory=True)
    entries = parse_lock(sources["requirements/public-dev.txt"][1].decode("utf-8"))
    allowed_dirs = {p.as_posix() for name in sources for p in PurePosixPath(name).parents if p.as_posix() != "."}
    allowed_dirs.add("wheelhouse")
    inventory = {}
    wheels = {}
    total = 0
    expanded = 0
    seen = set()
    def visit(directory: Path) -> None:
        nonlocal total, expanded
        for path in sorted(directory.iterdir()):
            name = _safe_name(path.relative_to(root).as_posix())
            key = name.casefold()
            if key in seen or len(seen) >= 2048:
                raise ValueError("duplicate or oversized context inventory")
            seen.add(key)
            if name in allowed_dirs:
                _checked_stat(path, directory=True)
                visit(path)
                continue
            is_wheel = name.startswith("wheelhouse/") and name.count("/") == 1 and name.endswith(".whl")
            if name not in sources and not is_wheel:
                raise ValueError("unexpected context path")
            data = _read_regular(path, _MAX_WHEEL if is_wheel else _MAX_SOURCE)
            total += len(data)
            if total > _MAX_CONTEXT:
                raise ValueError("context exceeds total size bound")
            if is_wheel:
                filename = path.name
                digest = _sha(data)
                check_wheel_inventory(entries, {filename: digest})
                wheels[filename] = inspect_wheel(filename, data)
                expanded += int(wheels[filename]["expanded_bytes"])
                if expanded > _MAX_CONTEXT_EXPANDED:
                    raise ValueError("context expansion exceeds total bound")
                inventory[name] = {"sha256": digest, "bytes": len(data)}
            else:
                blob, expected = sources[name]
                if data != expected:
                    raise ValueError("staged source differs from Git blob")
                inventory[name] = {"sha256": _sha(data), "bytes": len(data), "git_blob": blob}
    visit(root)
    if "wheelhouse" not in seen:
        raise ValueError("missing staged wheelhouse directory")
    if not set(sources).issubset(inventory):
        raise ValueError("missing staged Git input")
    wheel_status = check_wheel_inventory(entries, {name: str(item["sha256"]) for name, item in wheels.items()})
    return {"manifest": inventory, "manifest_sha256": _sha(json.dumps(inventory, sort_keys=True, separators=(",", ":")).encode()),
            "wheel_checks": wheels, "wheel_inventory": wheel_status, "source_bytes_verified": True,
            "build_authorized": False, "campaign_authorized": False, "operational_release": False}


def validate_staged_context(repo: Path, commit: str, root: Path) -> dict[str, object]:
    """Bind a reviewed staging snapshot to an explicit local commit; no build action."""
    result = validate_context(root, git_sources(repo, commit))
    return {"source_commit": commit, **result}
