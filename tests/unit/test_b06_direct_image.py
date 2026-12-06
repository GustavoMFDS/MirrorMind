"""Static and fictional review-only B-06 direct image protocol."""
from dataclasses import replace

import pytest

from scripts import prepare_b06_direct_image as direct

HEAD = "a" * 40
SESSION = "b" * 32
CID = "c" * 64
IID = "sha256:" + "d" * 64


def plan():
    return direct.make_plan(HEAD, SESSION)


def evidence(p):
    return {
        "review": {"artifact_review": True, "revised_rev05_review": True,
                   "owner_execution_approved": True, "custody_reviewed": True,
                   "client_context_verified": True, "output_tag_absent": True,
                   "monitored_preparation_budget_reviewed": True},
        "create": {"container_id": CID, "base": direct.BASE, "created": True},
        "inspect": {"container_id": CID, "base": direct.BASE, "state": "created", "network": "none",
                    "privileged": False, "mounts": [], "ports": [], "devices": [], "cap_add": [],
                    "cap_drop": ["ALL"], "no_new_privileges": True, "memory_bytes": direct.PREP_MEMORY,
                    "memory_swap_bytes": direct.PREP_MEMORY, "nano_cpus": 2000000000, "pids": 64,
                    "restart": "no", "user": "0:0", "env_exact_reviewed": True,
                    "security_profile_reviewed": True, "entrypoint_exact": True,
                    "storage_monitor_armed": True, "independent_timeout_recovery_verified": True},
        **{step: {"container_id": CID, "manifest": direct.MANIFEST, "destination_files": 166,
                  "exact_bytes_verified": True, "stopped": True, "no_extra_paths": True}
           for step in ("transfer", "readback")},
        "install": {"container_id": CID, "exit_code": 0, "stopped": True, "timed_out": False,
                    "oom": False, "network_boundary_verified": True, "resource_bounds_verified": True,
                    "daemon_scope_reviewed": True, "storage_samples_complete": True},
        "verify": {"container_id": CID, "stopped": True, "dependencies_verified": True,
                   "source_bytes_verified": True, "rootfs_diff_reviewed": True, "offline_removed": True,
                   "no_credentials_verified": True},
        "commit": {"container_id": CID, "image_id": IID, "tag": p.tag, "config_verified": True,
                   "user": "10001:10001", "entrypoint_verified": True, "cmd_empty": True,
                   "no_credentials_verified": True},
        "export": {"image_id": IID, "bytes": 1024, "sha256": "e" * 64,
                   "image_contents_verified": True, "export_verified": True},
    }


def before(p, step):
    state = direct.Review(p.digest)
    for current in direct.STEPS[:direct.STEPS.index(step)]:
        state = direct.next_review(p, state, current, evidence(p)[current])
    return state


def test_fixed_plan_and_inert_commands():
    p = plan()
    assert p == plan()
    argv = direct.command_for(p, "create")
    for flag in ("--pull=never", "--network=none", "--cap-drop=ALL", "--security-opt=no-new-privileges",
                 "--memory=1g", "--memory-swap=1g", "--pids-limit=64", "--restart=no"):
        assert flag in argv
    assert not any(a in argv for a in ("--privileged", "--mount", "-v", "-p", "--device", "build", "buildx", "pull"))
    for proxy in direct.PROXIES:
        assert proxy.endswith("=") and proxy in argv
    assert "--no-index" in direct.INSTALLER and "--require-hashes" in direct.INSTALLER
    assert direct.command_for(p, "transfer", CID)[-2:] == ("-", CID + ":/")
    assert direct.command_for(p, "readback_app", CID)[-2:] == (CID + ":/app", "-")
    assert direct.command_for(p, "readback_offline", CID)[-2:] == (CID + ":/offline", "-")
    commit = direct.command_for(p, "commit", CID)
    assert "--change=USER 10001:10001" in commit and "--change=CMD []" in commit
    assert commit[-2:] == (CID, p.tag)
    assert not direct.status(p, direct.Review(p.digest))["executor_implemented"]


@pytest.mark.parametrize("changes", [{"head": "../"}, {"session": "*"}, {"duration_seconds": 301},
                                      {"create_argv": ("docker", "build")}, {"manifest": "f" * 64}])
def test_plan_tampering_rejected(changes):
    with pytest.raises(ValueError):
        direct.validate_plan(replace(plan(), **changes))


@pytest.mark.parametrize("step,cid", [("build", CID), ("pull", CID), ("commit", "*"), ("install", None)])
def test_command_outside_scope_rejected(step, cid):
    with pytest.raises(ValueError):
        direct.command_for(plan(), step, cid)


@pytest.mark.parametrize("path", ["../file.py", "src/mirrormind/../secret.py", "wheelhouse/../../a.whl",
                                   "src/mirrormind/a.ps1", "results/data.json", "scripts/other.py", ".git/config"])
def test_transfer_path_rejected(path):
    with pytest.raises(ValueError):
        direct.stage_destination(path)


def test_exact_transfer_mapping_with_fictional_manifest(monkeypatch):
    row = {"bytes": 1, "sha256": "a" * 64}
    m = {"Dockerfile": row, "requirements/public-dev.txt": row, "LICENSE": row,
         "scripts/__init__.py": row, "scripts/prepare_b06_qualification.py": row,
         **{f"src/mirrormind/f{i}.py": row for i in range(124)},
         **{f"wheelhouse/f{i}-1-py3-none-any.whl": row for i in range(38)}}
    monkeypatch.setattr(direct, "MANIFEST", direct._hash(m))
    monkeypatch.setattr(direct, "STAGE_BYTES", 167)
    mapped = direct.transfer_manifest(m)
    assert len(mapped) == 166 and "Dockerfile" not in mapped
    assert mapped["offline/public-dev.txt"] == row and mapped["app/src/mirrormind/f0.py"] == row
    m["LICENSE"] = {"bytes": 2, "sha256": "a" * 64}
    with pytest.raises(ValueError, match="unreviewed"):
        direct.transfer_manifest(m)


def test_complete_fictional_sequence_never_authorizes():
    p = plan(); state = before(p, "export")
    state = direct.next_review(p, state, "export", evidence(p)["export"])
    report = direct.status(p, state)
    assert report["fictional_sequence_complete"]
    assert not any(report[k] for k in ("execution_authorized", "artifact_admission", "operational_release",
                                      "campaign_authorized", "actual_enforcement_verified"))
    with pytest.raises(ValueError):
        direct.next_review(p, state, "export", evidence(p)["export"])


@pytest.mark.parametrize("step,change", [
    ("review", {"revised_rev05_review": False}), ("review", {"owner_execution_approved": 1}),
    ("inspect", {"network": "bridge"}), ("inspect", {"privileged": True}),
    ("inspect", {"mounts": ["foreign"]}), ("inspect", {"env_exact_reviewed": False}),
    ("inspect", {"storage_monitor_armed": False}), ("inspect", {"container_id": "f" * 64}),
    ("readback", {"manifest": "0" * 64}), ("install", {"timed_out": True}),
    ("install", {"oom": True}), ("verify", {"offline_removed": False}),
    ("commit", {"image_id": direct.BASE}), ("commit", {"user": "0:0"}),
    ("export", {"bytes": direct.OUTPUT_MAX + 1}),
])
def test_missing_or_divergent_evidence_rejected(step, change):
    p = plan(); state = before(p, step)
    with pytest.raises(ValueError):
        direct.next_review(p, state, step, {**evidence(p)[step], **change})


def test_out_of_order_and_terminal_stop():
    p = plan(); state = direct.Review(p.digest)
    with pytest.raises(ValueError):
        direct.next_review(p, state, "create", evidence(p)["create"])
    state = before(p, "install")
    stopped = direct.stop_review(p, state)
    assert direct.status(p, stopped)["fictional_stopped"]
    with pytest.raises(ValueError):
        direct.next_review(p, stopped, "install", evidence(p)["install"])
