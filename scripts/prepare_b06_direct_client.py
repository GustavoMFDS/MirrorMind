"""Read-only client file binding; no Docker invocation or daemon attestation."""
from __future__ import annotations

import hashlib
from dataclasses import dataclass
from pathlib import Path

from scripts import prepare_b06_direct_executor as executor
from scripts import prepare_b06_direct_image as direct
from scripts.validate_b06_build_context import _checked_stat, _read_regular

CONTEXT = "desktop-linux"
ENDPOINT = "npipe:////./pipe/dockerDesktopLinuxEngine"
CONTEXT_ID = hashlib.sha256(CONTEXT.encode()).hexdigest()
MAX_EXE = 128 * 1024 * 1024
MAX_META = 16 * 1024


def _absolute_regular(path: Path):
    if not path.is_absolute() or ".." in path.parts:
        raise ValueError("absolute normalized path required")
    for parent in path.parents:
        _checked_stat(parent, directory=True)
    _checked_stat(path, directory=False)


def _bounded_file_digest(path: Path, max_bytes: int):
    _absolute_regular(path)
    before = _checked_stat(path, directory=False)
    if not 0 < before.st_size <= max_bytes:
        raise ValueError("client executable size bound")
    digest = hashlib.sha256()
    size = 0
    with path.open("rb") as stream:
        while chunk := stream.read(65536):
            size += len(chunk)
            if size > max_bytes:
                raise ValueError("client executable grew beyond bound")
            digest.update(chunk)
    after = _checked_stat(path, directory=False)
    identity = lambda s: (s.st_dev, s.st_ino, s.st_size, s.st_mtime_ns, s.st_ctime_ns)
    if size != before.st_size or identity(before) != identity(after):
        raise ValueError("client executable changed during measurement")
    return digest.hexdigest()


def _file_digest(path: Path):
    return _bounded_file_digest(path, MAX_EXE)


def _verify_context(raw: bytes):
    if not 0 < len(raw) <= MAX_META:
        raise ValueError("context metadata size bound")
    obj = executor._strict_json(b"[" + raw + b"]")
    if set(obj) != {"Name", "Metadata", "Endpoints"} or obj["Name"] != CONTEXT:
        raise ValueError("unexpected context metadata")
    metadata = obj["Metadata"]
    if (type(metadata) is not dict or set(metadata) not in ({"Description"}, {"Description", "GODEBUG", "otel"})
            or type(metadata["Description"]) is not str or len(metadata["Description"]) > 256):
        raise ValueError("unexpected context description")
    extra_metadata = set(metadata) != {"Description"}
    if extra_metadata:
        otel = metadata["otel"]
        if (metadata["GODEBUG"] != "x509negativeserial=1" or type(otel) is not dict
                or set(otel) != {"OTEL_EXPORTER_OTLP_ENDPOINT"}
                or type(otel["OTEL_EXPORTER_OTLP_ENDPOINT"]) is not str
                or not 0 < len(otel["OTEL_EXPORTER_OTLP_ENDPOINT"]) <= 2048):
            raise ValueError("unexpected context runtime metadata")
    expected = {"docker": {"Host": ENDPOINT, "SkipTLSVerify": False}}
    if direct._hash(obj["Endpoints"]) != direct._hash(expected):
        raise ValueError("unexpected Docker endpoint")
    return extra_metadata


@dataclass(frozen=True)
class ClientBinding:
    executable: Path
    config_root: Path
    executable_sha256: str
    context_sha256: str

    @property
    def metadata_path(self):
        return self.config_root / "contexts" / "meta" / CONTEXT_ID / "meta.json"

    @property
    def digest(self):
        direct._hex(self.executable_sha256, 64)
        direct._hex(self.context_sha256, 64)
        return direct._hash({"schema": 1, "executable": str(self.executable),
                             "config_root": str(self.config_root),
                             "executable_sha256": self.executable_sha256,
                             "context_sha256": self.context_sha256,
                             "context": CONTEXT, "endpoint": ENDPOINT})

    def verify(self):
        """Recheck pinned local bytes, not provenance, ACLs or daemon identity."""
        digest = self.digest
        if self.executable.name.lower() != "docker.exe":
            raise ValueError("unexpected executable name")
        if _file_digest(self.executable) != self.executable_sha256:
            raise ValueError("client executable digest mismatch")
        _absolute_regular(self.metadata_path)
        raw = _read_regular(self.metadata_path, MAX_META)
        if hashlib.sha256(raw).hexdigest() != self.context_sha256:
            raise ValueError("context metadata digest mismatch")
        extra_metadata = _verify_context(raw)
        return {"client_binding_sha256": digest, "local_files_match": True, "runtime_metadata_present": extra_metadata,
                "daemon_identity_verified": False, "protected_custody_verified": False,
                "execution_authorized": False}

    def verify_fixture_binding(self):
        """Refuse extra runtime metadata even when its bytes are pinned."""
        result = self.verify()
        if result["runtime_metadata_present"]:
            raise ValueError("context runtime metadata requires isolation review")
        return result
