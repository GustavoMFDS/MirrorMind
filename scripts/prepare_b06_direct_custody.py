"""Conservative Windows descriptor survey classifier; never grants custody."""
from __future__ import annotations

import re

from scripts import prepare_b06_direct_image as direct

# FILE_WRITE_DATA/APPEND/EA/ATTRIBUTES, DELETE_CHILD, DELETE, WRITE_DAC,
# WRITE_OWNER, generic write/all, MAXIMUM_ALLOWED.
MUTATION = 0x00000002 | 0x00000004 | 0x00000010 | 0x00000040 | 0x00000100 | 0x00010000 | 0x00040000 | 0x00080000 | 0x40000000 | 0x10000000 | 0x02000000
BASE_TRUSTED = frozenset({"S-1-5-18", "S-1-5-32-544",
                          "S-1-5-80-956008885-3418522649-1831038044-1853292631-2271478464"})
MAX_OBJECTS = 128
MAX_ACES = 128


def _sid(value):
    if type(value) is not str or len(value) > 184 or not re.fullmatch(r"S-1-(?:[0-9]+-)*[0-9]+", value):
        raise ValueError("invalid SID")
    return value


def classify(rows, expected, profile_digest):
    """Classify raw descriptor observations, not Windows effective access."""
    direct._hex(profile_digest, 64)
    if (type(expected) is not dict or not 0 < len(expected) <= MAX_OBJECTS
            or any(type(p) is not str or not p or len(p) > 32767 or type(d) is not bool
                   for p, d in expected.items())):
        raise ValueError("invalid expected inventory")
    if type(rows) is not list or len(rows) > MAX_OBJECTS:
        raise ValueError("invalid descriptor inventory")
    seen = set()
    findings = []
    for row in rows:
        if type(row) is not dict or set(row) != {"path", "directory", "owner", "protected",
                                               "canonical", "dacl_present", "aces", "descriptor_sha256"}:
            raise ValueError("invalid descriptor record")
        path = row["path"]
        if type(path) is not str or path not in expected or path in seen or type(row["directory"]) is not bool or row["directory"] != expected[path]:
            raise ValueError("unexpected descriptor path")
        seen.add(path)
        direct._hex(row["descriptor_sha256"], 64)
        owner = _sid(row["owner"])
        for key in ("protected", "canonical", "dacl_present"):
            if type(row[key]) is not bool:
                raise ValueError("invalid descriptor flag")
        reasons = []
        if owner not in BASE_TRUSTED:
            reasons.append("owner_not_in_fixed_review_set")
        if not row["canonical"]:
            reasons.append("noncanonical_dacl")
        if not row["dacl_present"]:
            reasons.append("null_or_absent_dacl")
        aces = row["aces"]
        if type(aces) is not list or len(aces) > MAX_ACES:
            raise ValueError("invalid ACE inventory")
        for ace in aces:
            if type(ace) is not dict or set(ace) != {"type", "sid", "mask", "flags"}:
                raise ValueError("invalid ACE")
            kind, sid, mask, flags = (ace[k] for k in ("type", "sid", "mask", "flags"))
            if (type(kind) is not int or not 0 <= kind <= 255 or type(flags) is not int
                    or not 0 <= flags <= 255 or type(mask) is not int or not 0 <= mask <= 0xffffffff):
                raise ValueError("invalid ACE fields")
            if kind not in (0, 1) or flags & ~0x1f:
                reasons.append("unsupported_ace")
                continue
            _sid(sid)
            if flags & 0x08:
                continue
            # Never subtract deny ACEs or infer group/token membership.
            if kind == 0 and sid not in BASE_TRUSTED and mask & MUTATION:
                reasons.append("unreviewed_mutating_grant")
                if row["directory"] and mask & 0x40:
                    reasons.append("unreviewed_delete_child_grant")
        if reasons:
            findings.append({"path": path, "reasons": sorted(set(reasons))})
    missing = sorted(set(expected) - seen)
    return {"profile_digest": profile_digest, "objects_observed": len(seen),
            "objects_expected": len(expected), "missing": missing, "findings": findings,
            "descriptor_screen": "REFUSED" if findings or missing else "NO_LISTED_FINDINGS",
            "observation_sha256": direct._hash({"expected": expected, "rows": rows}),
            "effective_access_verified": False, "protected_custody_verified": False,
            "execution_authorized": False}
