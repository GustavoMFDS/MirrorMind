"""Read-only admission preflight and comparison against fictional frozen stages."""
import hashlib
import json
import shutil

import pytest
from test_b06_direct_image import plan
from test_b06_direct_transfer import stage as stage_fixture

from scripts import prepare_b06_direct_admission as admission
from scripts import prepare_b06_direct_image as direct
from scripts import prepare_b06_direct_transfer as transfer

stage = stage_fixture


@pytest.fixture
def inputs(stage, tmp_path, monkeypatch):
    source, manifest = stage
    # Keep the immutable stage inventory separate from auxiliary files.
    source_dir = tmp_path / "source"
    source_dir.mkdir()
    for entry in list(source.iterdir()):
        if entry != source_dir:
            entry.rename(source_dir / entry.name)
    receipt = tmp_path / "receipt.json"
    raw = json.dumps({"context": {"manifest": manifest, "manifest_sha256": direct.MANIFEST},
                      "artifact_admission": False}).encode()
    receipt.write_bytes(raw)
    archive = transfer.transfer_archive(source_dir, manifest)
    monkeypatch.setattr(admission, "RECEIPT_SHA", hashlib.sha256(raw).hexdigest())
    monkeypatch.setattr(admission, "ARCHIVE_SHA", hashlib.sha256(archive).hexdigest())
    monkeypatch.setattr(admission, "ARCHIVE_BYTES", len(archive))
    custody = tmp_path / "custody"
    custody.mkdir()
    return plan(), source_dir, receipt, custody


def test_preflight_creates_nothing_and_does_not_authorize(inputs):
    result = admission.preflight(*inputs)
    assert result["files"] == 167 and result["source_bytes_verified"]
    assert not result["destination_verified"] and not result["artifact_admission"]
    assert not result["execution_authorized"] and not list(inputs[3].iterdir())


def test_comparison_of_exact_copies_never_admits(inputs):
    p, source, _, custody = inputs
    destination = custody / ("b06-stage-" + p.session)
    shutil.copytree(source, destination)
    result = admission.compare_after_copy(*inputs)
    assert result["source_and_destination_bytes_match"]
    assert not result["protected_custody_verified"] and not result["artifact_admission"]


@pytest.mark.parametrize("which", ["receipt", "source", "destination", "extra"])
def test_corruption_refused(inputs, which):
    p, source, receipt, custody = inputs
    destination = custody / ("b06-stage-" + p.session)
    shutil.copytree(source, destination)
    if which == "receipt":
        receipt.write_bytes(b"changed")
    elif which == "source":
        (source / "LICENSE").write_bytes(b"changed")
    elif which == "destination":
        (destination / "LICENSE").write_bytes(b"changed")
    else:
        (destination / "extra").write_bytes(b"extra")
    with pytest.raises(ValueError):
        admission.compare_after_copy(*inputs)


def test_existing_and_overlapping_destination_refused(inputs):
    p, source, receipt, custody = inputs
    (custody / ("b06-stage-" + p.session)).mkdir()
    with pytest.raises(ValueError, match="already exists"):
        admission.preflight(*inputs)
    with pytest.raises(ValueError, match="overlapping"):
        admission.preflight(p, source, receipt, source)

def test_exclusive_copy_includes_recipe_and_preserves_source(inputs):
    p, source, _, custody = inputs
    before = {f.relative_to(source): f.read_bytes() for f in source.rglob("*") if f.is_file()}
    result = admission._copy_frozen_stage(*inputs)
    dest = custody / ("b06-stage-" + p.session)
    assert result["copy_verified"] and result["copied_files"] == 167
    assert result["copied_bytes"] == sum(map(len, before.values()))
    assert not result["artifact_admission"] and not result["operational_transfer_authorized"]
    assert {f.relative_to(dest): f.read_bytes() for f in dest.rglob("*") if f.is_file()} == before
    assert {f.relative_to(source): f.read_bytes() for f in source.rglob("*") if f.is_file()} == before
    with pytest.raises(ValueError, match="already exists"):
        admission._copy_frozen_stage(*inputs)


def test_invalid_source_leaves_no_destination(inputs):
    _, source, _, custody = inputs
    (source / "Dockerfile").write_bytes(b"modified recipe")
    with pytest.raises(ValueError):
        admission._copy_frozen_stage(*inputs)
    assert not list(custody.iterdir())


def test_interrupted_copy_preserves_partial_files(inputs, monkeypatch):
    p, source, _, custody = inputs
    original = admission._exclusive_write
    calls = []

    def fail(path, data):
        if calls:
            raise OSError("fictional interruption")
        original(path, data)
        calls.append(path)

    monkeypatch.setattr(admission, "_exclusive_write", fail)
    with pytest.raises(OSError, match="interruption"):
        admission._copy_frozen_stage(*inputs)
    assert calls[0].read_bytes() == (source / calls[0].relative_to(custody / ("b06-stage-" + p.session))).read_bytes()
    with pytest.raises(ValueError, match="already exists"):
        admission._copy_frozen_stage(*inputs)


def test_destination_drift_at_readback_refused(inputs, monkeypatch):
    original = admission._exclusive_write

    def corrupt(path, data):
        original(path, data)
        path.write_bytes(data + b"changed")

    monkeypatch.setattr(admission, "_exclusive_write", corrupt)
    with pytest.raises(ValueError):
        admission._copy_frozen_stage(*inputs)


def test_source_drift_during_copy_refused(inputs, monkeypatch):
    _, source, _, _ = inputs
    original = admission._exclusive_write

    def drift(path, data):
        original(path, data)
        (source / "Dockerfile").write_bytes(b"changed")

    monkeypatch.setattr(admission, "_exclusive_write", drift)
    with pytest.raises(ValueError):
        admission._copy_frozen_stage(*inputs)
