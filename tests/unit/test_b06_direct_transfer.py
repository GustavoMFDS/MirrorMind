"""Static transfer and fictional coordinator tests; no Docker operations."""
import hashlib
import io
import tarfile

import pytest

from scripts import prepare_b06_direct_image as direct
from scripts import prepare_b06_direct_transfer as transfer


def row(data):
    return {"bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}


def archive(entries):
    out = io.BytesIO()
    with tarfile.open(fileobj=out, mode="w", format=tarfile.USTAR_FORMAT) as t:
        for name, data, kind in entries:
            item = tarfile.TarInfo(name)
            item.type = kind
            item.mode = 0o755 if kind == tarfile.DIRTYPE else 0o644
            item.size = len(data)
            if kind in (tarfile.SYMTYPE, tarfile.LNKTYPE):
                item.linkname = "foreign"
            t.addfile(item, io.BytesIO(data))
    return out.getvalue()


@pytest.fixture
def stage(tmp_path, monkeypatch):
    files = {"Dockerfile": b"recipe", "requirements/public-dev.txt": b"lock", "LICENSE": b"license",
             "scripts/__init__.py": b"", "scripts/prepare_b06_qualification.py": b"status",
             **{f"src/mirrormind/f{i}.py": b"source" for i in range(124)},
             **{f"wheelhouse/f{i}-1-py3-none-any.whl": b"wheel" for i in range(38)}}
    m = {name: row(data) for name, data in files.items()}
    monkeypatch.setattr(direct, "MANIFEST", direct._hash(m))
    monkeypatch.setattr(direct, "STAGE_BYTES", sum(len(x) for x in files.values()))
    for name, data in files.items():
        path = tmp_path / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    return tmp_path, m


def test_exact_deterministic_archive(stage):
    root, m = stage
    data = transfer.transfer_archive(root, m)
    assert data == transfer.transfer_archive(root, m)
    assert transfer.verify_archive(data, direct.transfer_manifest(m))["files"] == 166


@pytest.mark.parametrize("change", ["extra", "missing", "changed", "empty_dir"])
def test_stage_drift_refused(stage, change):
    root, m = stage
    if change == "extra":
        (root / "foreign").write_bytes(b"x")
    elif change == "missing":
        (root / "LICENSE").unlink()
    elif change == "changed":
        (root / "LICENSE").write_bytes(b"changed")
    else:
        (root / "empty").mkdir()
    with pytest.raises(ValueError):
        transfer.transfer_archive(root, m)


EXPECTED = {"app/a": row(b"hello")}
ENTRIES = [("app", b"", tarfile.DIRTYPE), ("app/a", b"hello", tarfile.REGTYPE)]


@pytest.mark.parametrize("entries", [
    ENTRIES + [("app/a", b"hello", tarfile.REGTYPE)],
    ENTRIES + [("app/A", b"hello", tarfile.REGTYPE)],
    ENTRIES + [("../escape", b"x", tarfile.REGTYPE)],
    ENTRIES + [("app/link", b"", tarfile.SYMTYPE)],
    ENTRIES + [("app/link", b"", tarfile.LNKTYPE)],
    ENTRIES + [("app/device", b"", tarfile.CHRTYPE)],
    ENTRIES + [("app/extra", b"x", tarfile.REGTYPE)],
    ENTRIES[:1], [("app/a", b"hello", tarfile.REGTYPE)],
    [ENTRIES[0], ("app/a", b"other", tarfile.REGTYPE)],
])
def test_unsafe_or_divergent_archive_rejected(entries):
    with pytest.raises(ValueError):
        transfer.verify_archive(archive(entries), EXPECTED)


@pytest.mark.parametrize("change", ["trailing", "truncated", "padding", "header", "size"])
def test_archive_byte_integrity(change):
    data = bytearray(archive(ENTRIES))
    if change == "trailing":
        data[-1] = 1
    elif change == "truncated":
        data = data[:1536]
    elif change == "padding":
        data[1540] = 1
    elif change == "header":
        data[0] ^= 1
    else:
        data.pop()
    with pytest.raises(ValueError):
        transfer.verify_archive(bytes(data), EXPECTED)


def test_subtree_readback():
    expected = {**EXPECTED, "offline/lock": row(b"lock")}
    app = archive(ENTRIES)
    offline = archive([("offline", b"", tarfile.DIRTYPE), ("offline/lock", b"lock", tarfile.REGTYPE)])
    result = transfer.verify_readback(app, offline, expected)
    assert result["files"] == 2 and not result["actual_transfer_verified"]
    with pytest.raises(ValueError):
        transfer.verify_readback(offline, app, expected)


def review_evidence():
    return {"artifact_review": True, "revised_rev05_review": True, "owner_execution_approved": True,
            "custody_reviewed": True, "client_context_verified": True, "output_tag_absent": True,
                   "monitored_preparation_budget_reviewed": True}


@pytest.mark.parametrize("step,evidence,now", [
    ("review", review_evidence(), 300_000_000_100), ("review", review_evidence(), 99),
    ("create", {}, 101), ("review", {**review_evidence(), "extra": "x" * 1025}, 101),
    ("review", {**review_evidence(), "extra": {}}, 101),
    ("review", {**review_evidence(), "artifact_review": False}, 101),
])
def test_terminal_refusal(step, evidence, now):
    p = direct.make_plan("a" * 40, "b" * 32)
    c = transfer.FictionalCoordinator(p, 100)
    with pytest.raises(ValueError):
        c.accept(step, evidence, now)
    assert c.state.stopped
    with pytest.raises(ValueError):
        c.accept("review", review_evidence(), 101)


def test_live_executor_refuses_and_monotonic_sequence():
    p = direct.make_plan("a" * 40, "b" * 32)
    c = transfer.FictionalCoordinator(p, 100)
    assert c.accept("review", review_evidence(), 101)["fictional_completed"] == ["review"]
    with pytest.raises(RuntimeError, match="disabled"):
        c.live_execute()
    with pytest.raises(ValueError):
        c.accept("create", {"container_id": "c" * 64, "base": direct.BASE, "created": True}, 100)
    assert c.state.stopped
