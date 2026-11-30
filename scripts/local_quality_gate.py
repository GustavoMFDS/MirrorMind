#!/usr/bin/env python3
"""Local quality gate candidate; not official GitHub Actions evidence."""
from __future__ import annotations

import argparse
import hashlib
import importlib.metadata
import json
import os
import re
import subprocess
import sys
from datetime import UTC, datetime
from pathlib import Path
from time import monotonic

ROOT = Path(__file__).resolve().parents[1]
CHECKS: tuple[tuple[str, tuple[str, ...]], ...] = (
    ("lock_input", ("scripts/check_public_lock.py",)),
    ("pip_check", ("-m", "pip", "check")),
    ("pytest", ("-m", "pytest", "-q", "-rs")),
    ("ruff", ("-m", "ruff", "check", "src", "tests", "examples")),
    ("catalog", ("scripts/docs/catalog.py", "--check")),
    ("atlas", ("scripts/docs/coverage.py", "--check")),
    ("evidence", ("scripts/docs/evidence.py", "--check")),
    ("capabilities", ("scripts/docs/capabilities.py", "--check")),
    ("mypy", ("-m", "mypy", "--warn-unused-ignores", "src/mirrormind")),
    ("mypy_retrieval", ("-m", "mypy", "--strict", "src/mirrormind/modules/retrieval")),
)
TIMEOUT = 900


def _git(*args: str) -> str:
    result = subprocess.run(
        ("git", *args), cwd=ROOT, capture_output=True, text=True,
        check=True, timeout=30,
    )
    return result.stdout.strip()


def _snapshot(expected_head: str) -> str:
    if _git("rev-parse", "HEAD") != expected_head:
        raise ValueError("HEAD changed or does not match expected_head")
    if _git("status", "--porcelain", "--untracked-files=all"):
        raise ValueError("checkout dirty (tracked or visible untracked files)")
    tree = _git("rev-parse", "HEAD^{tree}")
    if not re.fullmatch(r"[0-9a-f]{40}", tree):
        raise ValueError("invalid Git tree")
    return tree


def _environment() -> dict[str, object]:
    # Inventory is informational, not proof of the installation's provenance.
    packages = sorted(
        (str(d.metadata["Name"]), d.version)
        for d in importlib.metadata.distributions()
    )
    payload = json.dumps(packages, separators=(",", ":"), ensure_ascii=True).encode()
    lock = ROOT / "requirements/public-dev.txt"
    return {
        "python_version": sys.version.split()[0],
        "installed_inventory_sha256": hashlib.sha256(payload).hexdigest(),
        "installed_distribution_count": len(packages),
        "lock_sha256": hashlib.sha256(lock.read_bytes()).hexdigest(),
        "installation_provenance": "not_verified",
    }


def _child_env() -> dict[str, str]:
    env = os.environ.copy()
    for key in ("PYTHONPATH", "PYTHONHOME", "PYTHONOPTIMIZE",
                "PYTEST_ADDOPTS", "PYTEST_PLUGINS"):
        env.pop(key, None)
    env["PYTHONPATH"] = str(ROOT / "src")
    return env


def run_gate(expected_head: str) -> dict[str, object]:
    if not re.fullmatch(r"[0-9a-f]{40}", expected_head):
        raise ValueError("expected_head must be an exact full lowercase Git SHA")
    if sys.flags.optimize:
        raise ValueError("optimized interpreter is not accepted")
    tree = _snapshot(expected_head)
    environment = _environment()
    env = _child_env()
    records: list[dict[str, str | int]] = []
    durations: dict[str, float] = {}
    started = monotonic()
    integrity = True
    integrity_error = None
    for name, args in CHECKS:
        if _snapshot(expected_head) != tree:
            raise ValueError("Git tree changed before check")
        begin = monotonic()
        try:
            completed = subprocess.run(
                (sys.executable, *args), cwd=ROOT, check=False, timeout=TIMEOUT, env=env,
            )
            code = completed.returncode
        except (OSError, subprocess.TimeoutExpired):
            code = 124
        durations[name] = round(monotonic() - begin, 6)
        records.append({"check": name, "exit_code": code})
        try:
            if _snapshot(expected_head) != tree:
                raise ValueError("Git tree changed")
        except (ValueError, OSError, subprocess.SubprocessError):
            integrity = False
            integrity_error = "revision or worktree integrity check failed"
        if code or not integrity:
            break
    try:
        if _snapshot(expected_head) != tree or _environment() != environment:
            raise ValueError("revision or environment inventory changed")
    except (ValueError, OSError, subprocess.SubprocessError):
        integrity = False
        integrity_error = "final revision or environment integrity check failed"
    passed = integrity and len(records) == len(CHECKS) and all(
        item["exit_code"] == 0 for item in records
    )
    return {
        "receipt_schema": 2,
        "status": "local_gate_passed_not_official_ci" if passed
                  else "local_gate_failed_or_incomplete",
        "repository": "MirrorMind",
        "head_sha": expected_head,
        "tree_sha": tree,
        "checked_at_utc": datetime.now(UTC).isoformat(),
        "python_executable": Path(sys.executable).name,
        "checks": records,
        "durations_seconds": durations,
        "total_seconds": round(monotonic() - started, 6),
        "environment": environment,
        "integrity_preserved": integrity,
        "integrity_error": integrity_error,
        "official_github_actions_status": "not_checked_by_this_script",
        "passed": passed,
    }


def _receipt_target(path: Path) -> Path:
    target = path.resolve()
    root = ROOT.resolve()
    if target.is_relative_to(root) and not target.is_relative_to(root / "results"):
        raise ValueError("receipt inside checkout must be under ignored results/")
    if target.exists() or path.is_symlink():
        raise ValueError("receipt already exists or is a symlink")
    if not target.parent.is_dir():
        raise ValueError("receipt parent does not exist")
    if target.is_relative_to(root):
        relative = target.relative_to(root).as_posix()
        # git check-ignore exits nonzero if the path is not ignored.
        _git("check-ignore", "--", relative)
    return target


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--expected-head", required=True)
    parser.add_argument("--receipt", type=Path)
    opts = parser.parse_args(argv)
    try:
        target = _receipt_target(opts.receipt) if opts.receipt else None
        receipt = run_gate(opts.expected_head)
        summary = json.dumps(receipt, indent=2, sort_keys=True) + "\n"
        if target is not None:
            with target.open("x", encoding="utf-8") as out:
                out.write(summary)
        print(summary, end="")
        return 0 if receipt["passed"] else 1
    except (ValueError, OSError, subprocess.SubprocessError) as exc:
        print(f"Local gate refused: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
