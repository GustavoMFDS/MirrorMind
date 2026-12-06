"""Read-only guest adapter: fixtures never start WSL or Docker."""
import json

import pytest
from test_b06_direct_endpoint import BASE as ENDPOINT
from test_b06_direct_host_storage import values
from test_b06_direct_image import plan
from test_b06_direct_profile import isolated as isolated_fixture

from scripts import prepare_b06_direct_generation as gen
from scripts import prepare_b06_direct_guest as guest
from scripts import prepare_b06_direct_host_storage as host
from scripts import prepare_b06_direct_image as direct

isolated = isolated_fixture
VM = "00000000-0000-0000-0000-000000000001"
CONTROLLER = "00000000-0000-0000-0000-000000000002"
DAEMON = "00000000-0000-0000-0000-000000000003"
DEVICE = f"/sys/devices/{CONTROLLER}/host0/target0:0:0/0:0:0:3"
WWID = "naa." + "a"*32
INFO = "|".join(map(json.dumps, (DAEMON, "linux", "/var/lib/docker", "29.10.1", "overlayfs", "2"))).encode()
GUEST = (f"PID=172\nSTART=1641\nDEVICE={DEVICE}\nWWID={WWID}\n"
         "Filesystem 1024-blocks Used Available Capacity Mounted on\n"
         "/dev/sdd 1055762868 2585584 999473812 0% /mnt/docker-desktop-disk\n"
         "/dev/sdd 1055762868 2585584 999473812 0% /mnt/docker-desktop-disk\n").encode()


def context():
    pair = values()
    obs = host.evaluate(plan(), pair, pair, 0, 1)
    def identity(row):
        return direct._hash({k: row[k] for k in ("path", "volume", "device", "inode")})
    g = gen.Generation(direct._hash(DAEMON), direct._hash(VM), direct._hash(CONTROLLER),
                       direct._hash([DEVICE, WWID]), direct._hash(["172", "1641"]),
                       identity(obs["observations"][2]), identity(obs["observations"][3]), 11127)
    return g, obs


def test_passive_state_encoding():
    assert not guest.running(b"")
    assert guest.running("docker-desktop\r\n".encode("utf-16-le"))
    assert guest.running("\ufeffUbuntu\r\ndocker-desktop\r\n".encode("utf-16-le"))
    assert not guest.running("Ubuntu\r\n".encode("utf-16-le"))


@pytest.mark.parametrize("data", [b"x", b"x"*16386, " docker-desktop\r\n".encode("utf-16-le"),
                                 "docker-desktop\nDocker\nDocker\n".encode("utf-16-le")])
def test_listing_rejects_invalid(data):
    with pytest.raises(ValueError):
        guest.running(data)


def test_metrics_reconcile():
    g, obs = context()
    result = guest.reconcile(g, VM, CONTROLLER, 11127, INFO, GUEST, obs)
    assert result.generation == g
    assert result.guest_free == 999473812*1024
    assert result.backing_free == obs["backing_available"]


@pytest.mark.parametrize("data", [GUEST.replace(b"PID=172", b"PID=0"),
                                 GUEST.replace(b"/0:0:0:3", b"/0:0:0:4"),
                                 GUEST.replace(b"/dev/sdd", b"/dev/sda", 1),
                                 GUEST.replace(b"999473812", b"9999999999999999"),
                                 GUEST.replace(b"WWID=naa.", b"WWID=bad."),
                                 GUEST+b"extra\n"])
def test_guest_refuses_malformed(data):
    with pytest.raises(ValueError):
        guest.decode_guest(data, CONTROLLER)


@pytest.mark.parametrize("data", [INFO.replace(b'"linux"', b'"windows"'),
                                 INFO.replace(b'"overlayfs"', b'"other"'),
                                 INFO.replace(b'"/var/lib/docker"', b'"/other"'),
                                 INFO.replace(b'"2"', b'2'), INFO+b'|"extra"'])
def test_daemon_refuses_malformed(data):
    with pytest.raises(ValueError):
        guest.decode_daemon(data)


def test_changed_epoch_rejected():
    g, obs = context()
    with pytest.raises(ValueError, match="generation changed"):
        guest.reconcile(g, VM, CONTROLLER, 11127, INFO, GUEST.replace(b"START=1641", b"START=1642"), obs)


@pytest.mark.parametrize("state,approval,message", [(False, True, "WSL stopped"),
                                                    (True, False, "approval required")])
def test_no_dispatch_without_running_and_approval(isolated, monkeypatch, state, approval, message):
    g, _ = context()
    monkeypatch.setattr(guest, "passive_state", lambda *a, **kw: state)
    monkeypatch.setattr(guest.exe, "_bounded_process", lambda *a, **kw: pytest.fail("unexpected dispatch"))
    with pytest.raises(ValueError, match=message):
        guest.measure(isolated, g, VM, CONTROLLER, 11127, None, None, "a"*64, 10,
                      wake_race_accepted=approval)


def test_fixed_read_only_sequence_fixture(isolated, monkeypatch):
    g, obs = context()
    calls = []
    monkeypatch.setattr(guest, "DOCKER_EXE", isolated.executable)
    monkeypatch.setattr(guest, "passive_state", lambda *a, **kw: True)
    monkeypatch.setattr(guest.sup, "read_host", lambda *a, **kw: obs)
    attestations = []
    def attest(*a, **kw):
        attestations.append(1)
        return ENDPOINT
    monkeypatch.setattr(guest.endpoint, "read", attest)
    def transport(argv, data, **kw):
        calls.append(argv)
        if argv[0] == str(guest.WSL):
            assert argv[1:] == ("-d", "docker-desktop", "-u", "root", "--", "sh", "-s")
            assert data == guest.GUEST
            assert kw["direct_launch"] is True and kw["await_job_exit"] is True
            return guest.exe.ProcessResult(GUEST, b"", 0)
        assert argv[5:7] == ("info", "--format")
        assert not kw.get("await_job_exit")
        assert kw["cwd"] == isolated.root / "work" and kw["env"] == isolated.environment()
        assert not data
        return guest.exe.ProcessResult(INFO, b"", 0)
    monkeypatch.setattr(guest.exe, "_bounded_process", transport)
    result = guest.measure(isolated, g, VM, CONTROLLER, 11127, None, None, "a"*64, 100,
                           expected_endpoint=ENDPOINT, wake_race_accepted=True, clock=lambda: 1)
    assert result.generation == g and len(calls) == 3 and len(attestations) == 6
    assert result.endpoint_digest == ENDPOINT.digest


def test_endpoint_required_before_dispatch(isolated, monkeypatch):
    g, _ = context()
    monkeypatch.setattr(guest, "DOCKER_EXE", isolated.executable)
    monkeypatch.setattr(guest, "passive_state", lambda *a, **kw: True)
    monkeypatch.setattr(guest.exe, "_bounded_process", lambda *a, **kw: pytest.fail("unexpected dispatch"))
    with pytest.raises(ValueError, match="expected endpoint"):
        guest.measure(isolated, g, VM, CONTROLLER, 11127, None, None, "a"*64, 100,
                      wake_race_accepted=True, clock=lambda: 1)


def test_endpoint_drift_prevents_daemon_dispatch(isolated, monkeypatch):
    from dataclasses import replace

    g, _ = context()
    monkeypatch.setattr(guest, "DOCKER_EXE", isolated.executable)
    monkeypatch.setattr(guest, "passive_state", lambda *a, **kw: True)
    monkeypatch.setattr(guest.endpoint, "read", lambda *a, **kw: replace(ENDPOINT, pid=999))
    monkeypatch.setattr(guest.exe, "_bounded_process", lambda *a, **kw: pytest.fail("unexpected dispatch"))
    with pytest.raises(ValueError, match="epoch changed"):
        guest.measure(isolated, g, VM, CONTROLLER, 11127, None, None, "a"*64, 100,
                      expected_endpoint=ENDPOINT, wake_race_accepted=True, clock=lambda: 1)


@pytest.mark.parametrize("stage", ["initial WSL state", "initial endpoint", "first daemon", "guest", "host", "second daemon"])
def test_transport_refusal_attributed_to_stage(isolated, monkeypatch, stage):
    g, obs = context()
    calls = []
    def refuse():
        raise guest.exe.TransportRefusal("unexpected surviving job processes; exe=python.exe; active=1")

    def passive(*args, **kwargs):
        if stage == "initial WSL state":
            refuse()
        return True

    def attest(*args, **kwargs):
        if stage == "initial endpoint":
            refuse()
        return ENDPOINT

    def host(*args, **kwargs):
        if stage == "host":
            refuse()
        return obs

    def transport(argv, data, **kwargs):
        if argv[0] == str(guest.WSL):
            calls.append("guest")
            if stage == "guest":
                refuse()
            return guest.exe.ProcessResult(GUEST, b"", 0)
        label = "first daemon" if "first daemon" not in calls else "second daemon"
        calls.append(label)
        if stage == label:
            refuse()
        return guest.exe.ProcessResult(INFO, b"", 0)

    monkeypatch.setattr(guest, "DOCKER_EXE", isolated.executable)
    monkeypatch.setattr(guest, "passive_state", passive)
    monkeypatch.setattr(guest.endpoint, "read", attest)
    monkeypatch.setattr(guest.sup, "read_host", host)
    monkeypatch.setattr(guest.exe, "_bounded_process", transport)
    with pytest.raises(guest.exe.TransportRefusal, match=f"^{stage}: unexpected surviving"):
        guest.measure(isolated, g, VM, CONTROLLER, 11127, None, None, "a"*64, 100,
                      expected_endpoint=ENDPOINT, wake_race_accepted=True, clock=lambda: 1)
    expected = {
        "initial WSL state": [], "initial endpoint": [], "first daemon": ["first daemon"],
        "guest": ["first daemon", "guest"], "host": ["first daemon", "guest"],
        "second daemon": ["first daemon", "guest", "second daemon"],
    }
    assert calls == expected[stage]


def test_host_worker_exact_binding_required(isolated, monkeypatch):
    g, _ = context()
    monkeypatch.setattr(guest, "passive_state", lambda *a, **kw: pytest.fail("dispatch"))
    with pytest.raises(ValueError, match="exact host worker"):
        guest.measure(isolated, g, VM, CONTROLLER, 11127, None, None, "a"*64, 100,
                      expected_endpoint=ENDPOINT, wake_race_accepted=True, host_worker=object())


def test_bound_host_worker_used(isolated, monkeypatch):
    from scripts.prepare_b06_direct_host_worker import HostWorker

    g, obs = context()
    worker = object.__new__(HostWorker)
    worker.plan, worker.backing, worker.export = isolated.plan, None, None
    calls = []
    def read(self, p, backing, export, deadline):
        assert (p, backing, export, deadline) == (isolated.plan, None, None, 100)
        calls.append("host")
        return obs
    monkeypatch.setattr(HostWorker, "read", read)
    monkeypatch.setattr(guest, "DOCKER_EXE", isolated.executable)
    monkeypatch.setattr(guest, "passive_state", lambda *a, **kw: True)
    monkeypatch.setattr(guest.endpoint, "read", lambda *a, **kw: ENDPOINT)
    monkeypatch.setattr(guest.sup, "read_host", lambda *a, **kw: pytest.fail("one-shot fallback"))
    monkeypatch.setattr(guest.exe, "_bounded_process", lambda argv, *a, **kw:
                        guest.exe.ProcessResult(GUEST if argv[0] == str(guest.WSL) else INFO, b"", 0))
    result = guest.measure(isolated, g, VM, CONTROLLER, 11127, None, None, "a"*64, 100,
                           expected_endpoint=ENDPOINT, wake_race_accepted=True,
                           host_worker=worker, clock=lambda: 1)
    assert result.generation == g and calls == ["host"]


def test_bound_endpoint_worker_used(isolated, monkeypatch):
    from scripts.prepare_b06_direct_endpoint_worker import EndpointWorker

    g, obs = context()
    worker = object.__new__(EndpointWorker)
    worker.expected = ENDPOINT
    calls = []
    def read(self, expected, deadline, *, wake_race_accepted):
        assert expected == ENDPOINT and deadline == 100 and wake_race_accepted is True
        calls.append("endpoint")
        return expected
    monkeypatch.setattr(EndpointWorker, "read", read)
    monkeypatch.setattr(guest, "DOCKER_EXE", isolated.executable)
    monkeypatch.setattr(guest, "passive_state", lambda *a, **kw: True)
    monkeypatch.setattr(guest.endpoint, "read", lambda *a, **kw: pytest.fail("one-shot fallback"))
    monkeypatch.setattr(guest.sup, "read_host", lambda *a, **kw: obs)
    monkeypatch.setattr(guest.exe, "_bounded_process", lambda argv, *a, **kw:
                        guest.exe.ProcessResult(GUEST if argv[0] == str(guest.WSL) else INFO, b"", 0))
    result = guest.measure(isolated, g, VM, CONTROLLER, 11127, None, None, "a"*64, 100,
                           expected_endpoint=ENDPOINT, wake_race_accepted=True,
                           endpoint_worker=worker, clock=lambda: 1)
    assert result.endpoint_digest == ENDPOINT.digest and calls == ["endpoint"]*6


def test_bound_wsl_worker_preserves_all_guards(isolated, monkeypatch):
    from scripts.prepare_b06_direct_wsl_worker import WslWorker

    g, obs = context()
    worker = object.__new__(WslWorker)
    worker.wsl_sha256 = "a"*64
    calls = []
    def read(self, sha, deadline):
        assert sha == "a"*64 and deadline == 100
        calls.append("WSL")
        return True
    monkeypatch.setattr(WslWorker, "read", read)
    monkeypatch.setattr(guest, "DOCKER_EXE", isolated.executable)
    monkeypatch.setattr(guest, "passive_state", lambda *a, **kw: pytest.fail("fallback"))
    monkeypatch.setattr(guest.endpoint, "read", lambda *a, **kw: ENDPOINT)
    monkeypatch.setattr(guest.sup, "read_host", lambda *a, **kw: obs)
    monkeypatch.setattr(guest.exe, "_bounded_process", lambda argv, *a, **kw:
                        guest.exe.ProcessResult(GUEST if argv[0] == str(guest.WSL) else INFO, b"", 0))
    result = guest.measure(isolated, g, VM, CONTROLLER, 11127, None, None, "a"*64, 100,
                           expected_endpoint=ENDPOINT, wake_race_accepted=True,
                           wsl_worker=worker, clock=lambda: 1)
    assert result.generation == g and calls == ["WSL"]*11


TIMED_STAGES = (
    "initial WSL state", "initial profile", "initial WSL state", "initial endpoint",
    "first WSL state", "first before WSL state", "first before endpoint",
    "first daemon", "first after WSL state", "first after endpoint", "first daemon decode",
    "guest WSL state", "guest", "host",
    "second WSL state", "second before WSL state", "second before endpoint",
    "second daemon", "second after WSL state", "second after endpoint",
    "daemon comparison", "final profile", "final WSL state", "final WSL state",
    "final endpoint", "reconcile",
)


def _timing_fixture(isolated, monkeypatch, *, persistent, failure=None):
    from scripts.prepare_b06_direct_endpoint_worker import EndpointWorker
    from scripts.prepare_b06_direct_host_worker import HostWorker
    from scripts.prepare_b06_direct_wsl_worker import WslWorker

    g, obs = context()
    calls = []
    monkeypatch.setattr(guest, "DOCKER_EXE", isolated.executable)

    def record(label, value):
        calls.append(label)
        if label == failure:
            raise guest.exe.TransportRefusal("fixture confidential payload")
        return value

    def transport(argv, data, **kw):
        if argv[0] == str(guest.WSL):
            assert data == guest.GUEST and kw["direct_launch"] and kw["await_job_exit"]
            return record("guest", guest.exe.ProcessResult(GUEST, b"", 0))
        assert not data and argv[5:7] == ("info", "--format")
        return record("daemon", guest.exe.ProcessResult(INFO, b"", 0))

    monkeypatch.setattr(guest.exe, "_bounded_process", transport)
    workers = {}
    if persistent:
        w = object.__new__(WslWorker)
        w.wsl_sha256 = "a"*64
        e = object.__new__(EndpointWorker)
        e.expected = ENDPOINT
        h = object.__new__(HostWorker)
        h.plan, h.backing, h.export = isolated.plan, None, None
        def wsl_read(self, sha, deadline):
            assert sha == "a"*64 and deadline == 100
            return record("wsl", True)
        def endpoint_read(self, expected, deadline, *, wake_race_accepted):
            assert expected == ENDPOINT and deadline == 100 and wake_race_accepted is True
            return record("endpoint", ENDPOINT)
        def host_read(self, p, backing, export, deadline):
            assert (p, backing, export, deadline) == (isolated.plan, None, None, 100)
            return record("host", obs)
        monkeypatch.setattr(WslWorker, "read", wsl_read)
        monkeypatch.setattr(EndpointWorker, "read", endpoint_read)
        monkeypatch.setattr(HostWorker, "read", host_read)
        monkeypatch.setattr(guest, "passive_state", lambda *a, **kw: pytest.fail("fallback"))
        monkeypatch.setattr(guest.endpoint, "read", lambda *a, **kw: pytest.fail("fallback"))
        monkeypatch.setattr(guest.sup, "read_host", lambda *a, **kw: pytest.fail("fallback"))
        workers = {"wsl_worker": w, "endpoint_worker": e, "host_worker": h}
    else:
        monkeypatch.setattr(guest, "passive_state", lambda *a, **kw: record("wsl", True))
        monkeypatch.setattr(guest.endpoint, "read", lambda *a, **kw: record("endpoint", ENDPOINT))
        monkeypatch.setattr(guest.sup, "read_host", lambda *a, **kw: record("host", obs))

    def run(*, clock=lambda: 1, **kw):
        return guest.measure(isolated, g, VM, CONTROLLER, 11127, None, None, "a"*64, 100,
                             expected_endpoint=ENDPOINT, wake_race_accepted=True,
                             clock=clock, **workers, **kw)
    return run, calls


@pytest.mark.parametrize("persistent", [False, True])
def test_opt_in_timings_preserve_sequence_and_metrics(isolated, monkeypatch, persistent):
    run, calls = _timing_fixture(isolated, monkeypatch, persistent=persistent)
    monkeypatch.setattr(guest, "_timing_clock", lambda: pytest.fail("disabled clock read"))
    baseline = run()
    original = calls.copy()
    calls.clear()
    ticks = iter(range(0, 1000, 7))
    monkeypatch.setattr(guest, "_timing_clock", lambda: next(ticks))
    timings = []
    observed = run(timings=timings)
    assert observed == baseline and calls == original
    assert {name: calls.count(name) for name in set(calls)} == {
        "wsl": 11, "endpoint": 6, "daemon": 2, "guest": 1, "host": 1}
    assert timings == [{"stage": stage, "elapsed_ns": 7, "returned": True}
                       for stage in TIMED_STAGES]


@pytest.mark.parametrize("failure,stage", [("endpoint", "initial endpoint"),
                                          ("guest", "guest"), ("host", "host")])
def test_timings_partial_refusal_no_retry(isolated, monkeypatch, failure, stage):
    run, calls = _timing_fixture(isolated, monkeypatch, persistent=True, failure=failure)
    ticks = iter(range(0, 1000, 11))
    monkeypatch.setattr(guest, "_timing_clock", lambda: next(ticks))
    timings = []
    with pytest.raises(guest.exe.TransportRefusal, match=f"^{stage}:"):
        run(timings=timings)
    expected = TIMED_STAGES[:TIMED_STAGES.index(stage)+1]
    assert timings == [{"stage": name, "elapsed_ns": 11, "returned": name != stage}
                       for name in expected]
    assert calls[-1] == failure and calls.count(failure) == 1
    assert "confidential" not in json.dumps(timings)


@pytest.mark.parametrize("sink", [(), {}, [None]])
def test_invalid_timing_sink_refused_before_dispatch(isolated, monkeypatch, sink):
    run, calls = _timing_fixture(isolated, monkeypatch, persistent=False)
    with pytest.raises(ValueError, match="empty timing list"):
        run(timings=sink)
    assert not calls


def test_timing_return_is_not_endpoint_acceptance(isolated, monkeypatch):
    from dataclasses import replace

    run, calls = _timing_fixture(isolated, monkeypatch, persistent=False)
    monkeypatch.setattr(guest.endpoint, "read", lambda *a, **kw: replace(ENDPOINT, pid=999))
    ticks = iter(range(0, 1000, 7))
    monkeypatch.setattr(guest, "_timing_clock", lambda: next(ticks))
    timings = []
    with pytest.raises(ValueError, match="epoch changed"):
        run(timings=timings)
    assert calls == ["wsl", "wsl"]
    assert timings[-1] == {"stage": "initial endpoint", "elapsed_ns": 7, "returned": True}
    assert len(timings) == 4


def test_complete_timings_do_not_override_deadline(isolated, monkeypatch):
    run, calls = _timing_fixture(isolated, monkeypatch, persistent=True)
    deadline_ticks = iter((1, 1, 1, 101))
    timing_ticks = iter(range(0, 1000, 7))
    monkeypatch.setattr(guest, "_timing_clock", lambda: next(timing_ticks))
    timings = []
    with pytest.raises(ValueError, match="deadline"):
        run(timings=timings, clock=lambda: next(deadline_ticks))
    assert len(calls) == 21
    assert [row["stage"] for row in timings] == list(TIMED_STAGES)
    assert all(row["returned"] for row in timings)
