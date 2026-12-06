"""Integrated preparation-only controller with invented Docker observations."""
import hashlib
import json
import tarfile
from dataclasses import replace
from threading import Barrier, BrokenBarrierError, Thread

import pytest
from test_b06_direct_executor import BASE_CONFIG, container, encoded, image
from test_b06_direct_image import evidence, plan
from test_b06_direct_transfer import archive, row

from scripts import prepare_b06_direct_client as clientmod
from scripts import prepare_b06_direct_controller as control
from scripts import prepare_b06_direct_executor as executor
from scripts import prepare_b06_direct_image as direct
from scripts import prepare_b06_direct_intent as intent
from scripts import prepare_b06_direct_monitor as monitor
from scripts import prepare_b06_direct_profile as profilemod
from scripts import prepare_b06_direct_transfer as transfer

CID = "c" * 64
IDENTITY = monitor.StorageIdentity("d" * 64, "e" * 64, "f" * 64)
FREE = 30 * monitor.GIB
TICK = 100_000_000


@pytest.fixture
def bundle(tmp_path, monkeypatch, request):
    files = {"Dockerfile": b"recipe", "requirements/public-dev.txt": b"lock", "LICENSE": b"license",
             "scripts/__init__.py": b"", "scripts/prepare_b06_qualification.py": b"status",
             **{f"src/mirrormind/f{i}.py": b"source" for i in range(124)},
             **{f"wheelhouse/f{i}-1-py3-none-any.whl": b"wheel" for i in range(38)}}
    m = {name: row(data) for name, data in files.items()}
    monkeypatch.setattr(direct, "MANIFEST", direct._hash(m))
    monkeypatch.setattr(direct, "STAGE_BYTES", sum(len(x) for x in files.values()))
    monkeypatch.setattr(executor, "BASE_CONFIG", hashlib.sha256(BASE_CONFIG).hexdigest())
    mapped = {direct.stage_destination(n): b for n, b in files.items() if direct.stage_destination(n)}

    def tar_of(items):
        return archive([(n, b"", tarfile.DIRTYPE) for n in sorted(transfer._directories(items))]
                       + [(n, data, tarfile.REGTYPE) for n, data in sorted(items.items())])

    app = tar_of({n: b for n, b in mapped.items() if n.startswith("app/")})
    offline = tar_of({n: b for n, b in mapped.items() if n.startswith("offline/")})
    target = tmp_path / "fixture-export.partial"
    target.write_bytes(b"fictional-image-bytes")
    p = plan()
    e = evidence(p)
    e["export"]["bytes"] = target.stat().st_size
    e["export"]["sha256"] = hashlib.sha256(target.read_bytes()).hexdigest()
    journal = None
    client = None
    mode = getattr(request, 'param', None)
    if mode == 'client':
        executable = tmp_path / "docker.exe"
        executable.write_bytes(b"fictional client")
        raw = json.dumps({"Name": clientmod.CONTEXT, "Metadata": {"Description": "fixture"},
                          "Endpoints": {"docker": {"Host": clientmod.ENDPOINT, "SkipTLSVerify": False}}}).encode()
        client = clientmod.ClientBinding(executable, tmp_path / "config", hashlib.sha256(executable.read_bytes()).hexdigest(),
                                         hashlib.sha256(raw).hexdigest())
        client.metadata_path.parent.mkdir(parents=True)
        client.metadata_path.write_bytes(raw)
    if mode == 'profile':
        exe = tmp_path / "docker.exe"
        exe.write_bytes(b"fictional client")
        system = tmp_path / "Windows"
        system.mkdir()
        client = profilemod.prepare_profile(tmp_path, p, exe, hashlib.sha256(exe.read_bytes()).hexdigest(), system)
    if mode in {'durable', 'client', 'profile'}:
        journal = intent.IntentJournal(tmp_path / 'integrated.db', p, IDENTITY, 0,
                                       client.digest if client else '1'*64, '2'*64)
        request.addfinalizer(journal.close)
    c = control.Controller(p, IDENTITY, 0, m, BASE_CONFIG, journal=journal, client=client)
    return c, e, {"inspect": {"container": encoded(container())}, "transfer": {"archive": tar_of(mapped)},
                  "readback": {"app": app, "offline": offline}, "verify": {"app": app},
                  "commit": {"image": encoded(image())}, "export": {"file": target}}


def preflight(now):
    return control.Preflight(IDENTITY, now, FREE, FREE)


def sample(now, step, export_bytes):
    return monitor.Sample(IDENTITY, CID, now, 0 if step == "create" else 1024,
                          FREE, FREE, export_bytes if step == "export" else 0)


def advance(bundle, end):
    c, evidence, artifacts = bundle
    for i, step in enumerate(direct.STEPS[:direct.STEPS.index(end)]):
        begin, finish = (2*i+1)*TICK, (2*i+2)*TICK
        c.begin(step, begin, preflight=preflight(begin) if step in {"review", "create"} else None)
        c.finish(step, evidence[step], finish,
                 sample=None if step == "review" else sample(finish, step, evidence["export"]["bytes"]),
                 artifacts=artifacts.get(step))
    return c


def test_full_sequence_checks_artifact_bytes_and_never_authorizes(bundle):
    c, e, a = bundle
    advance(bundle, "export")
    c.begin("export", 17*TICK)
    result = c.finish("export", e["export"], 18*TICK, sample=sample(18*TICK, "export", e["export"]["bytes"]),
                      artifacts=a["export"])
    assert result["fictional_complete"] and result["completed"] == list(direct.STEPS)
    assert result["monitor"]["fictional_samples"] == 8
    assert result["transfer_sha256"] == hashlib.sha256(a["transfer"]["archive"]).hexdigest()
    assert not any(result[k] for k in (
        "durable_intent_verified", "live_executor_implemented", "actual_enforcement_verified",
        "artifact_admission", "execution_authorized", "campaign_authorized", "operational_release",
    ))
    with pytest.raises(RuntimeError, match="disabled"):
        c.live_execute()


def test_concurrent_begin_calls_serialize_and_fail_closed(bundle, monkeypatch):
    c, _, _ = bundle
    preflight_barrier = Barrier(2)

    def synchronized_preflight(*_args):
        try:
            preflight_barrier.wait(timeout=0.2)
        except BrokenBarrierError:
            pass

    monkeypatch.setattr(control, "_preflight", synchronized_preflight)
    start_barrier = Barrier(3)
    outcomes = []

    def begin():
        start_barrier.wait(timeout=2)
        try:
            c.begin("review", TICK, preflight=preflight(TICK))
        except ValueError:
            outcomes.append("refused")
        else:
            outcomes.append("started")

    threads = [Thread(target=begin) for _ in range(2)]
    for thread in threads:
        thread.start()
    start_barrier.wait(timeout=2)
    for thread in threads:
        thread.join(timeout=3)

    assert all(not thread.is_alive() for thread in threads)
    assert sorted(outcomes) == ["refused", "started"]
    assert c.status()["terminal_failure"] == "review"


@pytest.mark.parametrize("bad", ["missing", "stale", "reserve", "identity"])
def test_preflight_required(bundle, bad):
    c, _, _ = bundle
    pf = preflight(TICK)
    if bad == "missing":
        pf = None
    elif bad == "stale":
        pf = replace(pf, sampled_ns=0)
    elif bad == "reserve":
        pf = replace(pf, backing_free_bytes=0)
    else:
        pf = replace(pf, identity=replace(IDENTITY, daemon="a"*64))
    with pytest.raises(ValueError):
        c.begin("review", 4*10**9 if bad == "stale" else TICK, preflight=pf)
    assert c.status()["terminal_failure"] == "review"


@pytest.mark.parametrize("step", ["inspect", "transfer", "readback", "verify", "commit", "export"])
def test_artifact_corruption_stops_controller(bundle, step):
    c, e, a = bundle
    advance(bundle, step)
    i = direct.STEPS.index(step)
    start, finish = (2*i+1)*TICK, (2*i+2)*TICK
    c.begin(step, start)
    bad = dict(a[step])
    if step == "export":
        bad["file"].write_bytes(b"changed")
    else:
        bad[next(iter(bad))] = b"invalid"
    with pytest.raises(ValueError):
        c.finish(step, e[step], finish, sample=sample(finish, step, e["export"]["bytes"]), artifacts=bad)
    assert c.status()["terminal_failure"] == step
    with pytest.raises(ValueError):
        c.begin(step, finish)


def test_missing_sample_and_stale_tick_recovery(bundle):
    c, e, _ = bundle
    advance(bundle, "install")
    c.begin("install", 11*TICK)
    with pytest.raises(ValueError):
        c.tick(10*TICK+monitor.MAX_SAMPLE_NS+1)
    obs = monitor.Observation(IDENTITY.daemon, CID, "/"+c.plan.name, direct.BASE, "running", "no", False)
    result = c.recovery(obs, c.interrupted.failed_ns)
    assert result["decision"] == "PROPOSE_EXACT_ID_STOP" and not result["execution_authorized"]
    with pytest.raises(ValueError):
        c.finish("install", e["install"], c.interrupted.failed_ns)


def test_create_failure_has_no_confirmed_identity(bundle):
    c, e, _ = bundle
    advance(bundle, "create")
    c.begin("create", 3*TICK, preflight=preflight(3*TICK))
    with pytest.raises(ValueError):
        c.finish("create", e["create"], 4*TICK)
    assert c.interrupted.container_id is None
    assert c.recovery(None, 4*TICK)["decision"] == "UNCERTAIN_OPERATOR_REQUIRED"


def test_pending_step_cannot_be_reentered(bundle):
    c, _, _ = bundle
    c.begin("review", TICK, preflight=preflight(TICK))
    with pytest.raises(ValueError):
        c.begin("review", 2*TICK, preflight=preflight(2*TICK))
    assert c.status()["terminal_failure"] == "review"


def test_completion_requires_sample(bundle):
    c, e, a = bundle
    advance(bundle, "inspect")
    c.begin("inspect", 5*TICK)
    with pytest.raises(ValueError):
        c.finish("inspect", e["inspect"], 6*TICK, artifacts=a["inspect"])
    assert c.status()["terminal_failure"] == "inspect"


def test_export_readback_bound(tmp_path):
    path = tmp_path / "fixture"
    path.write_bytes(b"abc")
    assert control.verify_export_file(path, 3) == (3, hashlib.sha256(b"abc").hexdigest())
    with pytest.raises(ValueError):
        control.verify_export_file(path, 2)
