"""Offline Linux ALT-03 fixtures; these tests do not run Linux or alter the host."""
from __future__ import annotations

from dataclasses import replace

import pytest

from scripts import prepare_b06_alt02_contracts as c
from scripts import prepare_b06_alt03_linux as linux


def identity_fixture(**overrides):
    fields = {
        "boot_id": "a8e7d5b8-1d3a-4db8-9a0e-4c5504d47852",
        "sampled_ns": 100,
        "daemon_pid": 44,
        "daemon_start_ticks": 1200,
        "supervisor_pid": 55,
        "supervisor_start_ticks": 2200,
        "pid_namespace": linux.NamespaceRef(4, 1001),
        "mount_namespace": linux.NamespaceRef(4, 1002),
        "cgroup_namespace": linux.NamespaceRef(4, 1003),
        "network_namespace": linux.NamespaceRef(4, 1004),
        "user_namespace": linux.NamespaceRef(4, 1005),
        "storage_device_major": 8,
        "storage_device_minor": 1,
        "storage_mount_id": 37,
        "storage_root_inode": 10001,
    }
    fields.update(overrides)
    return linux.LinuxIdentityFixture(**fields)


def cgroup_fixture():
    return {
        "memory.peak": "104857600\n",
        "memory.max": "536870912\n",
        "cpu.max": "100000 100000\n",
        "pids.max": "32\n",
        "memory.events": "low 0\nhigh 0\nmax 0\noom 0\noom_kill 0\n",
    }


def test_linux_fixture_identity_binds_boot_process_namespaces_and_storage():
    first = linux.FixtureLinuxIdentityProvider(identity_fixture()).identify(200)
    same = linux.FixtureLinuxIdentityProvider(identity_fixture()).identify(200)
    assert first == same and first.platform == "linux"
    daemon_restart = linux.FixtureLinuxIdentityProvider(
        identity_fixture(daemon_start_ticks=1201)
    ).identify(200)
    namespace_change = linux.FixtureLinuxIdentityProvider(
        identity_fixture(network_namespace=linux.NamespaceRef(4, 9999))
    ).identify(200)
    storage_change = linux.FixtureLinuxIdentityProvider(
        identity_fixture(storage_mount_id=38)
    ).identify(200)
    assert first.generation == same.generation == daemon_restart.generation
    assert first.runtime != daemon_restart.runtime
    assert first.runtime != namespace_change.runtime
    assert first.storage != storage_change.storage
    assert first.runtime not in {"44", "55"}


@pytest.mark.parametrize("field,value", [
    ("boot_id", "not-a-uuid"), ("daemon_pid", 0),
    ("daemon_start_ticks", True), ("storage_mount_id", 0),
    ("pid_namespace", "pid:[1001]"),
])
def test_linux_identity_fixture_rejects_invalid_or_unrepresentable_fields(field, value):
    with pytest.raises(ValueError):
        linux.FixtureLinuxIdentityProvider(identity_fixture(**{field: value}))


def test_linux_identity_fixture_obeys_caller_deadline():
    provider = linux.FixtureLinuxIdentityProvider(identity_fixture(sampled_ns=201))
    with pytest.raises(ValueError, match="late"):
        provider.identify(200)


def test_linux_event_fixture_reuses_sequence_completeness_contract():
    identity = linux.FixtureLinuxIdentityProvider(identity_fixture()).identify(200)
    window = c.Window(
        identity=identity, source="a" * 64, before=4, after=5,
        started_ns=100, finished_ns=150, complete=True,
        events=(c.Event(5, "unrelated"),),
    )
    collector = linux.FixtureLinuxEventCollector(window)
    assert collector.collect(4, 200) is window
    with pytest.raises(ValueError, match="continuity"):
        linux.FixtureLinuxEventCollector(replace(
            window, events=(c.Event(6, "unrelated"),), after=5,
        )).collect(4, 200)
    with pytest.raises(ValueError, match="event continuity"):
        linux.FixtureLinuxEventCollector(replace(
            window, events=(c.Event(5, "changed"),),
        )).collect(4, 200)
    with pytest.raises(ValueError, match="deadline"):
        collector.collect(4, 149)


def test_cgroup_fixture_observer_reuses_existing_parser_without_claiming_enforcement():
    identity = linux.FixtureLinuxIdentityProvider(identity_fixture()).identify(200)
    files = cgroup_fixture()
    observer = linux.FixtureLinuxCgroupV2Observer(identity, "b" * 64, files, 150)
    files["memory.peak"] = "1"
    observed = observer.inspect_fixture(200)
    assert observed.memory_peak_bytes == 104857600
    assert observed.memory_max_bytes == 536870912
    assert observed.cpu_quota_us == 100000 and observed.cpu_period_us == 100000
    assert observed.pids_max == 32
    assert observed.membership_verified is False
    assert observed.enforcement_verified is False
    assert observed.source == "operator_supplied_fixture"
    unlimited = linux.FixtureLinuxCgroupV2Observer(
        identity, "b" * 64,
        {**cgroup_fixture(), "memory.max": "max", "cpu.max": "max 100000",
         "pids.max": "max"}, 150,
    ).inspect_fixture(200)
    assert unlimited.memory_max_bytes is None
    assert unlimited.cpu_quota_us is None and unlimited.pids_max is None


def test_cgroup_fixture_observer_rejects_late_and_malformed_snapshots():
    identity = linux.FixtureLinuxIdentityProvider(identity_fixture()).identify(200)
    late = linux.FixtureLinuxCgroupV2Observer(identity, "b" * 64, cgroup_fixture(), 201)
    with pytest.raises(ValueError, match="late"):
        late.inspect_fixture(200)
    malformed = linux.FixtureLinuxCgroupV2Observer(
        identity, "b" * 64, {**cgroup_fixture(), "cpu.max": "max"}, 150,
    )
    with pytest.raises(ValueError, match="cpu.max"):
        malformed.inspect_fixture(200)


def test_posix_acl_fixture_applies_mask_to_group_class_permissions():
    entries = (
        linux.PosixAclEntry("user_obj", None, "rw-"),
        linux.PosixAclEntry("user", "1001", "rwx"),
        linux.PosixAclEntry("group_obj", None, "rw-"),
        linux.PosixAclEntry("group", "1002", "rwx"),
        linux.PosixAclEntry("mask", None, "r--"),
        linux.PosixAclEntry("other", None, "---"),
    )
    report = linux.evaluate_posix_acl_fixture(
        access_acl=entries, default_acl=(), owner_uid=1000, expected_owner_uid=1000,
        mode_bits=0o640, link_count=1, device_major=8, device_minor=1,
        mount_id=37, inode=10001, regular_file=True,
    )
    assert report["fixture_assessment"] == "no_untrusted_write_in_supplied_acl"
    assert report["operational_custody_verified"] is False
    assert report["eligible_for_acceptance"] is False


def test_posix_acl_fixture_refuses_effective_group_write():
    entries = (
        linux.PosixAclEntry("user_obj", None, "rw-"),
        linux.PosixAclEntry("group_obj", None, "rw-"),
        linux.PosixAclEntry("other", None, "---"),
    )
    report = linux.evaluate_posix_acl_fixture(
        access_acl=entries, default_acl=(), owner_uid=1000, expected_owner_uid=1000,
        mode_bits=0o660, link_count=1, device_major=8, device_minor=1,
        mount_id=37, inode=10001, regular_file=True,
    )
    assert report["fixture_assessment"] == "refused"


@pytest.mark.parametrize("entries,default_acl,mode_bits", [
    ((linux.PosixAclEntry("user_obj", None, "rw-"),
      linux.PosixAclEntry("user", "1001", "rwx"),
      linux.PosixAclEntry("group_obj", None, "---"),
      linux.PosixAclEntry("other", None, "---")), (), 0o600),
    ((linux.PosixAclEntry("user_obj", None, "rw-"),
      linux.PosixAclEntry("group_obj", None, "---"),
      linux.PosixAclEntry("other", None, "---")),
     (linux.PosixAclEntry("user_obj", None, "rwx"),), 0o600),
])
def test_posix_acl_fixture_rejects_missing_mask_or_unreviewed_defaults(
        entries, default_acl, mode_bits):
    with pytest.raises(ValueError):
        linux.evaluate_posix_acl_fixture(
            access_acl=entries, default_acl=default_acl,
            owner_uid=1000, expected_owner_uid=1000, mode_bits=mode_bits,
            link_count=1, device_major=8, device_minor=1,
            mount_id=37, inode=10001, regular_file=True,
        )


@pytest.mark.parametrize("adapter,method", [
    (linux.BlockedLinuxResourceEnforcer(), "inspect_enforcement"),
    (linux.BlockedLinuxProcessSupervisor(), "inspect_cleanup"),
    (linux.BlockedLinuxCustodyVerifier(), "inspect_custody"),
])
def test_live_linux_controls_remain_blocked_and_fail_closed(adapter, method):
    assert adapter.status == "BLOCKED"
    with pytest.raises(linux.LinuxAdapterBlocked):
        getattr(adapter, method)(200)


def test_linux_fixture_window_composes_offline_without_authority():
    identity = linux.FixtureLinuxIdentityProvider(identity_fixture()).identify(400)
    source = "a" * 64
    policy = "b" * 64
    event = c.Event(1, "unrelated")
    before = c.Window(identity, source, 0, 1, 100, 120, True, (event,))
    after = c.Window(identity, source, 0, 1, 130, 150, True, (event,))
    collected = linux.FixtureLinuxEventCollector(before).collect(0, 400)
    assert collected is before
    record = c.OfflineAcquisition(
        initial_identity=identity, before=before,
        resources=c.Resources(identity, 125, 1000, 100),
        enforcement=c.Enforcement(identity, policy, "c" * 64, 126),
        cleanup=c.ProcessReceipt(identity, 127, 0, True),
        custody=c.Custody(identity, "d" * 64, 128, False),
        after=after, final_identity=identity,
    )
    session = c.OfflineSession(identity, source, policy, 0, 0, 500, 200)
    session.reconcile(record, 100, 400, 250)
    result = session.status
    assert result["accepted"] == 1 and result["cursor"] == 1
    assert result["execution_authorized"] is False
    assert result["operational_monitoring_verified"] is False
    assert result["enforcement_verified"] is False
