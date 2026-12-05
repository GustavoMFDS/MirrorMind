"""Exclusive minimal Docker client profile; inert command proposals only."""
from __future__ import annotations

import hashlib
import os
from dataclasses import dataclass
from pathlib import Path

from scripts import prepare_b06_direct_client as client
from scripts import prepare_b06_direct_image as direct
from scripts.validate_b06_build_context import _checked_stat, _read_regular

CONFIG = b'{"auths":{},"currentContext":"desktop-linux"}\n'
META = b'{"Endpoints":{"docker":{"Host":"npipe:////./pipe/dockerDesktopLinuxEngine","SkipTLSVerify":false}},"Metadata":{"Description":"B-06 isolated preparation"},"Name":"desktop-linux"}\n'
META_PATH = f"config/contexts/meta/{client.CONTEXT_ID}/meta.json"
FILES = {"config/config.json": CONFIG, META_PATH: META}
DIRS = ("config", "config/contexts", "config/contexts/meta",
        f"config/contexts/meta/{client.CONTEXT_ID}", "home", "temp", "work")


def _directory(path: Path):
    if not path.is_absolute() or ".." in path.parts:
        raise ValueError("absolute normalized directory required")
    for part in (*path.parents, path):
        _checked_stat(part, directory=True)


def _write_new(path: Path, data: bytes):
    with path.open("xb") as stream:
        if stream.write(data) != len(data):
            raise OSError("short profile write")
        stream.flush()
        os.fsync(stream.fileno())


@dataclass(frozen=True)
class IsolatedClient:
    plan: direct.Plan
    root: Path
    executable: Path
    executable_sha256: str
    system_root: Path

    def _validate_paths(self):
        direct.validate_plan(self.plan)
        if self.root.name != f"b06-client-{self.plan.session}":
            raise ValueError("profile session path mismatch")
        _directory(self.root.parent)
        _directory(self.system_root)
        client._absolute_regular(self.executable)

    @property
    def binding(self):
        return client.ClientBinding(self.executable, self.root / "config",
                                    self.executable_sha256, hashlib.sha256(META).hexdigest())

    @property
    def digest(self):
        direct.validate_plan(self.plan)
        return direct._hash({"schema": 1, "plan": self.plan.digest, "session": self.plan.session,
                             "binding": self.binding.digest, "root": str(self.root),
                             "system_root": str(self.system_root),
                             "files": {k: hashlib.sha256(v).hexdigest() for k, v in FILES.items()},
                             "environment": self.environment()})

    def environment(self):
        """A new mapping, never a copy of os.environ; not a sandbox."""
        return {"SystemRoot": str(self.system_root), "WINDIR": str(self.system_root),
                "USERPROFILE": str(self.root / "home"), "HOME": str(self.root / "home"),
                "TEMP": str(self.root / "temp"), "TMP": str(self.root / "temp"),
                "DOCKER_CONFIG": str(self.root / "config"), "PATH": "",
                "OTEL_SDK_DISABLED": "true"}

    def verify_fixture_binding(self):
        self._validate_paths()
        _directory(self.root)
        expected = set(DIRS) | set(FILES)
        actual = set()
        for rel in ("", *DIRS):
            directory = self.root / rel
            _checked_stat(directory, directory=True)
            for entry in directory.iterdir():
                key = entry.relative_to(self.root).as_posix()
                if key not in expected or key in actual:
                    raise ValueError("unexpected profile entry")
                _checked_stat(entry, directory=key in DIRS)
                actual.add(key)
        if actual != expected:
            raise ValueError("profile inventory mismatch")
        for rel, data in FILES.items():
            if _read_regular(self.root / rel, client.MAX_META) != data:
                raise ValueError("profile bytes mismatch")
        self.binding.verify_fixture_binding()
        return {"client_binding_sha256": self.digest, "profile_inventory_verified": True,
                "daemon_identity_verified": False, "protected_custody_verified": False,
                "execution_authorized": False}

    def propose(self, plan: direct.Plan, step: str, container_id: str | None = None):
        """Return exact inert argv, cwd and environment, never invoke a process."""
        if plan != self.plan:
            raise ValueError("profile plan mismatch")
        self.verify_fixture_binding()
        args = direct.command_for(plan, step, container_id)
        if args[:3] != ("docker", "--context", client.CONTEXT):
            raise ValueError("unexpected command prefix")
        return {"argv": (str(self.executable), "--config", str(self.root / "config"), *args[1:]),
                "cwd": str(self.root / "work"), "environment": self.environment(),
                "execution_authorized": False}


def prepare_profile(parent: Path, plan: direct.Plan, executable: Path, executable_sha256: str,
                    system_root: Path):
    """Exclusive new directory, preserve partial files on failure; no process launch."""
    direct.validate_plan(plan)
    profile = IsolatedClient(plan, parent / f"b06-client-{plan.session}", executable,
                             executable_sha256, system_root)
    profile._validate_paths()
    direct._hex(executable_sha256, 64)
    if executable.name.lower() != "docker.exe" or client._file_digest(executable) != executable_sha256:
        raise ValueError("client executable mismatch")
    profile.root.mkdir()
    for rel in DIRS:
        (profile.root / rel).mkdir()
    for rel, data in FILES.items():
        _write_new(profile.root / rel, data)
    profile.verify_fixture_binding()
    return profile
