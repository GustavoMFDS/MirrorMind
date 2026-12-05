"""Inert direct-image protocol. No Docker invocation, execution or admission."""
from __future__ import annotations

import hashlib
import json
import re
from dataclasses import asdict, dataclass

BASE = "sha256:0f6686ddd2ccdb042d2b5b15f1cc6f015b2fdf5dc159fcccd9d4ad9d70904898"
MANIFEST = "46b26fc40fc89118b063982fce10a10a0cfc7bdeaf0c6394672348b23a25282a"
STAGE_BYTES = 39139000
CONTEXT = ("docker", "--context", "desktop-linux", "container")
PREP_MEMORY = 1024 * 1024 * 1024
OUTPUT_MAX = 2 * 1024 * 1024 * 1024
PROXIES = tuple(f"{key}=" for key in (
    "HTTP_PROXY", "HTTPS_PROXY", "FTP_PROXY", "NO_PROXY", "ALL_PROXY",
    "http_proxy", "https_proxy", "ftp_proxy", "no_proxy", "all_proxy",
))
ENV = ("PYTHONDONTWRITEBYTECODE=1", "PYTHONNOUSERSITE=1", "PYTHONUNBUFFERED=1",
       "PYTHONPATH=/app/src", "PIP_NO_INDEX=1", "PIP_DISABLE_PIP_VERSION_CHECK=1",
       "PIP_CONFIG_FILE=/dev/null", *PROXIES)
# Literal installer argv for review only. Never executed by this module.
INSTALLER = (
    "import subprocess,sys,shutil; "
    "subprocess.run([sys.executable,'-I','-B','-m','pip','--isolated','install',"
    "'--no-index','--no-cache-dir','--ignore-installed','--only-binary=:all:',"
    "'--require-hashes','--find-links=/offline/wheelhouse','-r','/offline/public-dev.txt'],"
    "check=True,timeout=240); "
    "subprocess.run([sys.executable,'-I','-B','-m','pip','--isolated','check'],"
    "check=True,timeout=30); shutil.rmtree('/offline')"
)
STEPS = ("review", "create", "inspect", "transfer", "readback", "install", "verify", "commit", "export")


def _hash(value: object) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def _hex(value: str, count: int) -> None:
    if type(value) is not str or not re.fullmatch(rf"[0-9a-f]{{{count}}}", value):
        raise ValueError("invalid exact identity")


@dataclass(frozen=True)
class Plan:
    head: str
    session: str
    manifest: str
    base: str
    name: str
    tag: str
    create_argv: tuple[str, ...]
    duration_seconds: int
    output_max_bytes: int
    digest: str


def make_plan(head: str, session: str) -> Plan:
    _hex(head, 40)
    _hex(session, 32)
    name = f"mirrormind-b06-direct-{session}"
    tag = f"mirrormind-b06-direct:{head[:12]}-{session}"
    args = (*CONTEXT, "create", "--name", name, "--pull=never", "--platform=linux/amd64",
            "--network=none", "--ipc=private", "--cgroupns=private", "--cap-drop=ALL",
            "--security-opt=no-new-privileges", "--user=0:0", "--restart=no",
            "--memory=1g", "--memory-swap=1g", "--cpus=2", "--pids-limit=64",
            "--log-driver=local", "--log-opt=max-size=1m", "--log-opt=max-file=2",
            "--workdir=/app", "--entrypoint=/usr/local/bin/python",
            *(arg for env in ENV for arg in ("--env", env)), BASE, "-I", "-B", "-c", INSTALLER)
    fields = {"head": head, "session": session, "manifest": MANIFEST, "base": BASE, "name": name,
              "tag": tag, "create_argv": args, "duration_seconds": 300, "output_max_bytes": OUTPUT_MAX}
    return Plan(**fields, digest=_hash(fields))


def validate_plan(plan: Plan) -> None:
    if type(plan) is not Plan or plan != make_plan(plan.head, plan.session):
        raise ValueError("modified plan")
    if type(plan.duration_seconds) is not int or type(plan.output_max_bytes) is not int:
        raise ValueError("invalid plan limits")


def stage_destination(name: str) -> str | None:
    """Map reviewed staged paths; Dockerfile is evidence only, not installed."""
    if name == "Dockerfile":
        return None
    if name == "requirements/public-dev.txt":
        return "offline/public-dev.txt"
    if name in {"LICENSE", "scripts/__init__.py", "scripts/prepare_b06_qualification.py"}:
        return "app/" + name
    if re.fullmatch(r"src/mirrormind/(?:[A-Za-z0-9_]+/)*[A-Za-z0-9_]+\.py", name):
        return "app/" + name
    if re.fullmatch(r"wheelhouse/[A-Za-z0-9_.+-]+\.whl", name):
        return "offline/" + name
    raise ValueError("outside exact staging path grammar")


def transfer_manifest(manifest: dict[str, dict[str, object]]) -> dict[str, dict[str, object]]:
    if type(manifest) is not dict or len(manifest) != 167 or _hash(manifest) != MANIFEST:
        raise ValueError("unreviewed source manifest")
    result = {}
    total = 0
    wheels = 0
    for name, row in manifest.items():
        dest = stage_destination(name)
        n = row["bytes"]
        digest = row["sha256"]
        if type(n) is not int or n < 0 or not isinstance(digest, str):
            raise ValueError("invalid manifest entry")
        _hex(digest, 64)
        total += n
        wheels += name.startswith("wheelhouse/")
        if dest is not None:
            if dest.casefold() in {k.casefold() for k in result}:
                raise ValueError("destination collision")
            result[dest] = {"bytes": n, "sha256": digest}
    if total != STAGE_BYTES or wheels != 38 or len(result) != 166:
        raise ValueError("stage inventory mismatch")
    return result


def command_for(plan: Plan, step: str, container_id: str | None = None) -> tuple[str, ...]:
    """Nonexecuting argv proposal. Identity must be confirmed independently."""
    validate_plan(plan)
    if step == "create" and container_id is None:
        return plan.create_argv
    if container_id is None:
        raise ValueError("exact container identity required")
    _hex(container_id, 64)
    if step == "inspect":
        return (*CONTEXT, "inspect", container_id)
    if step == "transfer":
        return (*CONTEXT, "cp", "-", container_id + ":/")
    if step in {"readback_app", "readback_offline"}:
        return (*CONTEXT, "cp", container_id + (":/app" if step == "readback_app" else ":/offline"), "-")
    if step == "install":
        return (*CONTEXT, "start", "--attach", container_id)
    if step == "commit":
        return (*CONTEXT, "commit", "--change=USER 10001:10001",
                '--change=ENTRYPOINT ["python","-m","scripts.prepare_b06_qualification"]',
                "--change=CMD []", "--change=WORKDIR /app", container_id, plan.tag)
    raise ValueError("no command for requested step")


@dataclass(frozen=True)
class Review:
    plan_digest: str
    completed: tuple[str, ...] = ()
    container_id: str | None = None
    image_id: str | None = None
    stopped: bool = False


def next_review(plan: Plan, state: Review, step: str, evidence: dict[str, object]) -> Review:
    """Fictional ordered receipt checks. Supplied evidence is not actual enforcement."""
    validate_plan(plan)
    if (type(state) is not Review or state.plan_digest != plan.digest or state.stopped
            or state.completed != STEPS[:len(state.completed)] or len(state.completed) >= len(STEPS)
            or step != STEPS[len(state.completed)] or type(evidence) is not dict):
        raise ValueError("invalid or replayed sequence")
    if state.container_id is not None:
        _hex(state.container_id, 64)
    if len(state.completed) >= 2 and state.container_id is None:
        raise ValueError("missing container identity")
    cid, iid = state.container_id, state.image_id
    if step == "review":
        expected = {"artifact_review": True, "revised_rev05_review": True,
                    "owner_execution_approved": True, "custody_reviewed": True,
                    "client_context_verified": True, "output_tag_absent": True,
                    "monitored_preparation_budget_reviewed": True}
    elif step == "create":
        cid = evidence.get("container_id")
        _hex(cid, 64)
        expected = {"container_id": cid, "base": BASE, "created": True}
    elif step == "inspect":
        expected = {"container_id": cid, "base": BASE, "state": "created", "network": "none",
                    "privileged": False, "mounts": [], "ports": [], "devices": [],
                    "cap_add": [], "cap_drop": ["ALL"], "no_new_privileges": True,
                    "memory_bytes": PREP_MEMORY, "memory_swap_bytes": PREP_MEMORY,
                    "nano_cpus": 2000000000, "pids": 64, "restart": "no", "user": "0:0",
                    "env_exact_reviewed": True, "security_profile_reviewed": True,
                    "entrypoint_exact": True, "storage_monitor_armed": True,
                    "independent_timeout_recovery_verified": True}
    elif step in {"transfer", "readback"}:
        expected = {"container_id": cid, "manifest": MANIFEST, "destination_files": 166,
                    "exact_bytes_verified": True, "stopped": True, "no_extra_paths": True}
    elif step == "install":
        expected = {"container_id": cid, "exit_code": 0, "stopped": True, "timed_out": False,
                    "oom": False, "network_boundary_verified": True, "resource_bounds_verified": True,
                    "daemon_scope_reviewed": True, "storage_samples_complete": True}
    elif step == "verify":
        expected = {"container_id": cid, "stopped": True, "dependencies_verified": True,
                    "source_bytes_verified": True, "rootfs_diff_reviewed": True,
                    "offline_removed": True, "no_credentials_verified": True}
    elif step == "commit":
        iid = evidence.get("image_id")
        if type(iid) is not str or not iid.startswith("sha256:"):
            raise ValueError("invalid image ID")
        _hex(iid[7:], 64)
        if iid == BASE:
            raise ValueError("result cannot be unchanged base")
        expected = {"container_id": cid, "image_id": iid, "tag": plan.tag,
                    "config_verified": True, "user": "10001:10001", "entrypoint_verified": True,
                    "cmd_empty": True, "no_credentials_verified": True}
    else:
        if type(iid) is not str or not iid.startswith("sha256:"):
            raise ValueError("missing committed image identity")
        _hex(iid[7:], 64)
        size = evidence.get("bytes")
        if type(size) is not int or not 0 < size <= plan.output_max_bytes:
            raise ValueError("output bound exceeded")
        digest = evidence.get("sha256")
        _hex(digest, 64)
        expected = {"image_id": iid, "bytes": size, "sha256": digest,
                    "image_contents_verified": True, "export_verified": True}
    # Canonical JSON comparison distinguishes booleans from integer lookalikes.
    if _hash(evidence) != _hash(expected):
        raise ValueError("missing or divergent fictional evidence")
    return Review(plan.digest, (*state.completed, step), cid, iid)


def stop_review(plan: Plan, state: Review) -> Review:
    """Terminal fictional stop; no retry, cleanup or mutation is dispatched."""
    validate_plan(plan)
    if type(state) is not Review or state.plan_digest != plan.digest or state.completed != STEPS[:len(state.completed)]:
        raise ValueError("invalid review state")
    return Review(state.plan_digest, state.completed, state.container_id, state.image_id, True)


def status(plan: Plan, state: Review) -> dict[str, object]:
    validate_plan(plan)
    if type(state) is not Review or state.plan_digest != plan.digest or state.completed != STEPS[:len(state.completed)]:
        raise ValueError("invalid review state")
    return {"plan": asdict(plan), "fictional_completed": list(state.completed),
            "fictional_stopped": state.stopped,
            "fictional_sequence_complete": state.completed == STEPS and not state.stopped,
            "executor_implemented": False, "actual_enforcement_verified": False,
            "execution_authorized": False, "artifact_admission": False,
            "campaign_authorized": False, "operational_release": False}
