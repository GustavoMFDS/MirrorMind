"""Offline structural tests; no live infrastructure."""
from dataclasses import replace

import pytest

from scripts import prepare_b06_alt02_contracts as c


def fixture():
    identity = c.Identity("linux", "a"*64, "b"*64, "c"*64)
    window = c.Window(identity, "d"*64, 10, 11, 100, 200, True,
                      (c.Event(11, "unrelated"),))
    return identity, window


@pytest.mark.parametrize("platform", ["linux", "windows"])
def test_valid_window_is_not_authority(platform):
    identity, window = fixture()
    identity = replace(identity, platform=platform)
    c.validate_window(replace(window, identity=identity), identity, "d"*64, 10, 0, 300, 250)
    assert not any(c.offline_status().values())


@pytest.mark.parametrize("changes", [
    {"complete": False}, {"before": 9}, {"after": 12},
    {"events": (c.Event(12, "unrelated"),)},
    {"events": (c.Event(11, "changed"),)},
    {"events": (c.Event(11, "unknown"),)},
    {"events": (c.Event(True, "unrelated"),)},
    {"source": "e"*64}, {"finished_ns": 301},
    {"started_ns": True}, {"finished_ns": 99},
])
def test_invalid_window_refused(changes):
    identity, window = fixture()
    with pytest.raises(ValueError):
        c.validate_window(replace(window, **changes), identity, "d"*64, 10, 0, 300, 250)


def test_generation_change_refused():
    identity, window = fixture()
    with pytest.raises(ValueError):
        c.validate_window(replace(window, identity=replace(identity, generation="f"*64)),
                          identity, "d"*64, 10, 0, 300, 250)


@pytest.mark.parametrize("deadline,now", [(300, 300), (3_000_000_001, 250)])
def test_deadline_refused(deadline, now):
    identity, window = fixture()
    with pytest.raises(ValueError):
        c.validate_window(window, identity, "d"*64, 10, 0, deadline, now)

def evidence_cases():
    identity, _ = fixture()
    return [
        (c.Resources(identity, 200, 1000, 10),
         lambda r: c.validate_resources(r, identity, 100, 300, 250, 1000, 10)),
        (c.Enforcement(identity, "d"*64, "e"*64, 200),
         lambda r: c.validate_enforcement(r, identity, "d"*64, 100, 300, 250)),
        (c.ProcessReceipt(identity, 200, 0, True),
         lambda r: c.validate_cleanup(r, identity, 100, 300, 250)),
        (c.Custody(identity, "e"*64, 200, False),
         lambda r: c.validate_custody(r, identity, 100, 300, 250)),
    ]


@pytest.mark.parametrize("index", range(4))
def test_evidence_binding(index):
    record, validate = evidence_cases()[index]
    validate(record)
    assert not any(c.offline_status().values())
    with pytest.raises(ValueError):
        validate(replace(record, identity=replace(record.identity, generation="f"*64)))


@pytest.mark.parametrize("index", range(4))
@pytest.mark.parametrize("timestamp", [99, 251, 300, True, -1])
def test_invalid_evidence_timestamp(index, timestamp):
    record, validate = evidence_cases()[index]
    field = "finished_ns" if index == 2 else "sampled_ns"
    with pytest.raises(ValueError):
        validate(replace(record, **{field: timestamp}))


@pytest.mark.parametrize("index,changes", [
    (0, {"free_bytes": 999}), (0, {"used_bytes": 11}),
    (0, {"free_bytes": True}), (0, {"used_bytes": -1}),
    (1, {"policy_digest": "f"*64}), (1, {"evidence_digest": "invalid"}),
    (2, {"remaining_processes": 1}), (2, {"remaining_processes": False}),
    (2, {"cleanup_verified": 1}), (2, {"cleanup_verified": False}),
    (3, {"ambiguous": True}), (3, {"ambiguous": 0}),
    (3, {"evidence_digest": ""}),
])
def test_invalid_evidence_refused(index, changes):
    record, validate = evidence_cases()[index]
    with pytest.raises(ValueError):
        validate(replace(record, **changes))


def acquisition():
    identity, before = fixture()
    before = replace(before, started_ns=100, finished_ns=110)
    after = replace(before, started_ns=230, finished_ns=240)
    return c.OfflineAcquisition(
        identity, before, c.Resources(identity, 150, 1000, 10),
        c.Enforcement(identity, "d"*64, "e"*64, 160),
        c.ProcessReceipt(identity, 170, 0, True),
        c.Custody(identity, "e"*64, 180, False), after, identity)


def session():
    identity, _ = fixture()
    return c.OfflineSession(identity, "d"*64, "d"*64, 10, 0, 1000, 10)


def test_reconciliation_advances_only_cursor():
    s = session()
    s.reconcile(acquisition(), 0, 300, 250)
    assert s.status == {**c.offline_status(), "refused": False, "accepted": 1, "cursor": 11}


@pytest.mark.parametrize("field", ["initial_identity", "final_identity"])
def test_session_generation_drift(field):
    r = acquisition()
    s = session()
    with pytest.raises(ValueError):
        s.reconcile(replace(r, **{field: replace(r.initial_identity, generation="f"*64)}),
                    0, 300, 250)
    assert s.status["refused"] is True
    assert s.status["cursor"] == 10
    with pytest.raises(ValueError):
        s.reconcile(r, 0, 300, 250)


@pytest.mark.parametrize("field,changes", [
    ("after", {"after": 10, "events": ()}),
    ("after", {"started_ns": 105}),
    ("before", {"complete": False}),
    ("resources", {"sampled_ns": 109}),
    ("resources", {"sampled_ns": 231}),
    ("resources", {"free_bytes": 999}),
    ("enforcement", {"policy_digest": "f"*64}),
    ("cleanup", {"remaining_processes": 1}),
    ("custody", {"ambiguous": True}),
])
def test_inconsistent_acquisition_is_sticky(field, changes):
    r = acquisition()
    s = session()
    with pytest.raises(ValueError):
        s.reconcile(replace(r, **{field: replace(getattr(r, field), **changes)}), 0, 300, 250)
    assert s.status["accepted"] == 0
    assert s.status["cursor"] == 10
    with pytest.raises(ValueError):
        s.reconcile(r, 0, 300, 250)


@pytest.mark.parametrize("start,deadline,now", [
    (0, 250, 250), (0, 300, 301), (True, 300, 250), (0, 300_000_000_001, 250),
])
def test_session_time_refusal(start, deadline, now):
    s = session()
    with pytest.raises(ValueError):
        s.reconcile(acquisition(), start, deadline, now)
    assert s.status["refused"]


def test_replay_refused_after_acceptance():
    s = session()
    s.reconcile(acquisition(), 0, 300, 250)
    with pytest.raises(ValueError):
        s.reconcile(acquisition(), 0, 300, 250)
    assert s.status["accepted"] == 1
    assert s.status["cursor"] == 11
    assert s.status["refused"]


def shifted_acquisition(index):
    r = acquisition()
    offset = index * 1000
    def window(w):
        return replace(w, before=10+index, after=11+index,
                       started_ns=w.started_ns+offset, finished_ns=w.finished_ns+offset,
                       events=(c.Event(11+index, "unrelated"),))
    return replace(r, before=window(r.before), after=window(r.after),
                   resources=replace(r.resources, sampled_ns=150+offset),
                   enforcement=replace(r.enforcement, sampled_ns=160+offset),
                   cleanup=replace(r.cleanup, finished_ns=170+offset),
                   custody=replace(r.custody, sampled_ns=180+offset))


def test_thirty_sequential_cycles():
    s = session()
    for i in range(30):
        s.reconcile(shifted_acquisition(i), i*1000, i*1000+300, i*1000+250)
    assert s.status["accepted"] == 30
    assert s.status["cursor"] == 40
    assert not s.status["refused"]


def test_concurrent_duplicate_only_one_acceptance():
    from concurrent.futures import ThreadPoolExecutor
    from threading import Barrier

    s = session()
    barrier = Barrier(2)

    def attempt():
        barrier.wait(timeout=5)
        try:
            s.reconcile(acquisition(), 0, 300, 250)
            return True
        except ValueError:
            return False

    with ThreadPoolExecutor(max_workers=2) as pool:
        a, b = pool.submit(attempt), pool.submit(attempt)
        assert sorted((a.result(timeout=5), b.result(timeout=5))) == [False, True]
    assert s.status["accepted"] == 1
    assert s.status["cursor"] == 11
    assert s.status["refused"]


def test_window_event_bound():
    identity, w = fixture()
    events = tuple(c.Event(i, "unrelated") for i in range(11, 1012))
    with pytest.raises(ValueError):
        c.validate_window(replace(w, events=events, after=1011),
                          identity, "d"*64, 10, 0, 300, 250)


def test_session_failure_preserves_accepted_prefix():
    s = session()
    s.reconcile(acquisition(), 0, 300, 250)
    r = shifted_acquisition(1)
    with pytest.raises(ValueError):
        s.reconcile(replace(r, custody=replace(r.custody, ambiguous=True)), 1000, 1300, 1250)
    assert s.status["accepted"] == 1 and s.status["cursor"] == 11
    with pytest.raises(ValueError):
        s.reconcile(r, 1000, 1300, 1250)


def test_rejects_forged_identity_type():
    identity, w = fixture()
    class Forged:
        def __eq__(self, other):
            return True
    with pytest.raises(ValueError):
        c.validate_window(replace(w, identity=Forged()), identity, "d"*64, 10, 0, 300, 250)
