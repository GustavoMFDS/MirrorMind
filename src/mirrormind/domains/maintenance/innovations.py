"""Canonical hash innovations; no mutable global randomness or I/O."""
from __future__ import annotations

import hashlib
import json
from typing import Literal

from mirrormind.domains.maintenance.contracts import ASSETS, DAYS, MAX_AGE, GeneratorKind

VERSION = "maintenance.synthetic.v1"
Channel = Literal["failure", "delay"]


def history_innovation(kind: GeneratorKind, asset_index: int, day_index: int, channel: Channel) -> int:
    """Return the first unsigned 64 bits of the frozen canonical history hash."""
    if kind not in ("fixed", "misspecified") or channel not in ("failure", "delay"):
        raise ValueError("unknown generator or channel")
    if type(asset_index) is not int or not 0 <= asset_index < ASSETS:
        raise ValueError("invalid asset index")
    if type(day_index) is not int or not 0 <= day_index < DAYS:
        raise ValueError("invalid day index")
    seed = 317 if kind == "fixed" else 811
    payload = json.dumps([VERSION, kind, seed, asset_index, day_index, channel], separators=(",", ":"), ensure_ascii=True)
    return int.from_bytes(hashlib.sha256(payload.encode("ascii")).digest()[:8], "big")


def hazard_ppm(kind: GeneratorKind, asset_index: int, exposure_day: int) -> int:
    """Frozen fictional hazard on the positive exposure-day number."""
    if kind not in ("fixed", "misspecified"):
        raise ValueError("unknown generator")
    if type(asset_index) is not int or not 0 <= asset_index < ASSETS:
        raise ValueError("invalid asset index")
    if type(exposure_day) is not int or not 1 <= exposure_day <= MAX_AGE:
        raise ValueError("invalid exposure day")
    if kind == "fixed":
        return 2000 if exposure_day <= 30 else 8000 if exposure_day <= 60 else 20000
    return min(50000, (2000 + 150 * exposure_day) * (1 + asset_index % 2))


def failure_from_draw(draw: int, ppm: int) -> bool:
    """Exact integer threshold comparison, including both endpoints."""
    if type(draw) is not int or not 0 <= draw < 2**64:
        raise ValueError("invalid draw")
    if type(ppm) is not int or not 0 <= ppm <= 1_000_000:
        raise ValueError("invalid probability")
    return draw < ppm * 2**64 // 1_000_000
