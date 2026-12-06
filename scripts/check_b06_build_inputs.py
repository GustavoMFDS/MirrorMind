"""Static inventory for an unapproved B-06 offline image; never invokes Docker."""
from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path

from packaging.markers import default_environment
from packaging.requirements import Requirement
from packaging.utils import canonicalize_name, parse_wheel_filename

_ROOT = Path(__file__).resolve().parents[1]
_SHA = re.compile(r"[0-9a-f]{64}")
_BASE = re.compile(r"(?:docker\.io/library/)?python@sha256:[0-9a-f]{64}")
_TARGET = {
    "implementation_name": "cpython", "implementation_version": "3.11.0",
    "os_name": "posix", "platform_machine": "x86_64", "platform_python_implementation": "CPython",
    "platform_release": "", "platform_system": "Linux", "platform_version": "",
    "python_full_version": "3.11.0", "python_version": "3.11", "sys_platform": "linux",
    "extra": "",
}


def parse_lock(raw: str) -> dict[str, dict[str, object]]:
    """Read only pinned/hash-locked requirements; reject options and direct references."""
    entries = {}
    for line in raw.replace("\r\n", "\n").replace("\\\n", " ").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        parts = re.split(r"\s+--hash=sha256:", line)
        requirement = Requirement(parts[0].strip())
        if requirement.url or len(requirement.specifier) != 1 or requirement.extras:
            raise ValueError("unsupported lock requirement")
        spec = next(iter(requirement.specifier))
        if spec.operator != "==" or "*" in spec.version or len(parts) < 2:
            raise ValueError("requirement must have exact version and hashes")
        hashes = [item.strip() for item in parts[1:]]
        if any(_SHA.fullmatch(item) is None for item in hashes):
            raise ValueError("invalid lock hash")
        # Patch-sensitive markers need an exact approved base interpreter, not a guess.
        if requirement.marker and any(field in str(requirement.marker) for field in (
            "python_full_version", "implementation_version", "platform_release", "platform_version",
        )):
            raise ValueError("lock needs exact target marker environment review")
        if requirement.marker and not requirement.marker.evaluate({**default_environment(), **_TARGET}):
            continue
        name = canonicalize_name(requirement.name)
        if name in entries or name in {"worldkernel", "mirrormind"}:
            raise ValueError("duplicate or outside-scope lock requirement")
        entries[name] = {"version": spec.version, "allowed_hashes": sorted(set(hashes))}
    if not entries:
        raise ValueError("empty target dependency inventory")
    return entries


def check_wheel_inventory(entries: dict[str, dict[str, object]],
                          wheels: dict[str, str]) -> dict[str, object]:
    """Compare names/versions/hashes only, not wheel safety or target ABI compatibility."""
    found = set()
    for filename, digest in wheels.items():
        if (not re.fullmatch(r"[A-Za-z0-9_.+-]+\.whl", filename)
                or type(digest) is not str or _SHA.fullmatch(digest) is None):
            raise ValueError("invalid wheel inventory entry")
        name, version, _, _ = parse_wheel_filename(filename)
        if name in found or name not in entries:
            raise ValueError("unexpected or duplicate wheel")
        entry = entries[name]
        if str(version) != entry["version"] or digest not in entry["allowed_hashes"]:
            raise ValueError("wheel version or digest does not match lock")
        found.add(name)
    return {"present": len(found), "missing": sorted(set(entries) - found),
            "hash_inventory_complete": found == set(entries),
            "linux_abi_verified": False, "provenance_verified": False, "build_authorized": False}


def validate_base_reference(reference: str) -> None:
    if type(reference) is not str or _BASE.fullmatch(reference) is None:
        raise ValueError("require immutable Python image digest; tags are not accepted")


def preparation_inventory() -> dict[str, object]:
    lock = (_ROOT / "requirements/public-dev.txt").read_bytes()
    entries = parse_lock(lock.decode("utf-8"))
    return {"status": "specification_only", "target": "linux/amd64 CPython 3.11",
            "lock_sha256": hashlib.sha256(lock).hexdigest(),
            "dependencies": {name: item["version"] for name, item in sorted(entries.items())},
            "dependency_count": len(entries), "base_image": None,
            "wheel_inventory": check_wheel_inventory(entries, {}),
            "build_authorized": False, "campaign_authorized": False,
            "operational_release": False}


if __name__ == "__main__":
    print(json.dumps(preparation_inventory(), indent=2, sort_keys=True))
