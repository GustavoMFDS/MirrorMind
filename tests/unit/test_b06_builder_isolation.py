"""Synthetic-only tests; no firewall commands or real policy objects."""
from dataclasses import replace

import pytest

from scripts import prepare_b06_builder_isolation as iso

SESSION = "a" * 32


def inventory():
    return iso.Inventory(iso._BACKEND, "b" * 64, iso._WSL, ("docker-desktop",), 0,
                         ("existing-windows",), ("existing-hyperv",), "c" * 64,
                         True, True, False, True, True)


def test_exact_scope_plan_is_deterministic_and_inert():
    p = iso.plan(inventory(), SESSION)
    assert p == iso.plan(inventory(), SESSION)
    assert len(p.rules) == 2 and p.maximum_duration_seconds == 600
    assert [r.target for r in p.rules] == [iso._BACKEND, iso._WSL]
    assert all(r.direction == "Outbound" and r.action == "Block" for r in p.rules)
    assert iso.preparation_status()["apply_executor_available"] is False
    assert iso.preparation_status()["execution_authorized"] is False


@pytest.mark.parametrize("changes", [
    {"backend_path": r"C:\Windows\System32\svchost.exe"}, {"wsl_creator": "*"},
    {"backend_sha256": "bad"}, {"baseline_policy_sha256": "bad"},
    {"wsl_distributions": ("docker-desktop", "Ubuntu")}, {"running_containers": 1},
    {"running_containers": False}, {"console_operator_confirmed": False},
    {"independent_recovery_confirmed": False}, {"remote_only": True},
    {"watchdog_reviewed": False}, {"unrelated_workloads_absent": False},
    {"windows_rule_names": (f"MIRRORMIND-B06-{SESSION}-DOCKER",)},
    {"hyperv_rule_names": (f"MirrorMind-B06-{SESSION}-docker",)},
    {"windows_rule_names": ("x", "X")},
])
def test_plan_refuses_unsafe_scope_or_missing_recovery(changes):
    with pytest.raises(ValueError):
        iso.plan(replace(inventory(), **changes), SESSION)


@pytest.mark.parametrize("session", ["", "*", "x" * 32, "a" * 33])
def test_session_is_strict(session):
    with pytest.raises(ValueError):
        iso.plan(inventory(), session)


def test_partial_apply_only_exact_journaled_rule_is_candidate():
    p = iso.plan(inventory(), SESSION)
    report = iso.rollback_review(p, (p.rules[0],), p.baseline_policy_sha256, (p.rules[0].name,))
    assert report["candidate_exact_owned_removals"] == [p.rules[0].name]
    assert report["restoration_verified"] is False and report["execution_authorized"] is False


def test_no_removal_for_unjournaled_modified_or_foreign_rule():
    p = iso.plan(inventory(), SESSION)
    for rule, names in ((p.rules[0], ()), (replace(p.rules[0], action="Allow"), (p.rules[0].name,)),
                        (replace(p.rules[0], name="foreign"), (p.rules[0].name,))):
        r = iso.rollback_review(p, (rule,), p.baseline_policy_sha256, names)
        assert r["candidate_exact_owned_removals"] == [] and r["requires_local_operator"] is True
    with pytest.raises(ValueError):
        iso.rollback_review(p, (), p.baseline_policy_sha256, ("foreign",))


def test_baseline_drift_blocks_removal_proposal():
    p = iso.plan(inventory(), SESSION)
    r = iso.rollback_review(p, p.rules, "d" * 64, tuple(x.name for x in p.rules))
    assert r["candidate_exact_owned_removals"] == [] and r["requires_local_operator"] is True


def test_modified_plan_rejected():
    p = iso.plan(inventory(), SESSION)
    for bad in (replace(p, maximum_duration_seconds=601), replace(p, plan_sha256="a" * 64),
                replace(p, rules=(replace(p.rules[0], target="*"), p.rules[1]))):
        with pytest.raises(ValueError):
            iso.rollback_review(bad, (), p.baseline_policy_sha256, ())


def test_reported_recovery_requires_rule_absence_baseline_and_connectivity():
    p = iso.plan(inventory(), SESSION)
    for names, baseline, remote in (((p.rules[0].name,), p.baseline_policy_sha256, True),
                                    ((), "d" * 64, True), ((), p.baseline_policy_sha256, False)):
        r = iso.restoration_review(p, names, baseline, remote)
        assert r["reported_recovery_complete"] is False
    r = iso.restoration_review(p, (), p.baseline_policy_sha256, True)
    assert r["reported_recovery_complete"] is True
    assert r["restoration_verified"] is False and r["isolation_verified"] is False
