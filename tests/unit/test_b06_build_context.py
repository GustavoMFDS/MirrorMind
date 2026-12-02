"""Static archive/context checks using only invented wheel bytes and local Git objects."""
import base64
import csv
import hashlib
import io
import stat
import subprocess
import zipfile
from pathlib import Path

import pytest

from scripts import validate_b06_build_context as context

FILENAME = "example-1.0-py3-none-any.whl"
ROOT = "example-1.0.dist-info"


def wheel(*, extra=None, name="example", tag="py3-none-any", bad_record=False, unrecorded=False):
    files = {"example/__init__.py": b"# fictional fixture\n",
             f"{ROOT}/METADATA": f"Metadata-Version: 2.1\nName: {name}\nVersion: 1.0\n\n".encode(),
             f"{ROOT}/WHEEL": f"Wheel-Version: 1.0\nRoot-Is-Purelib: true\nTag: {tag}\n\n".encode()}
    files.update(extra or {})
    stream = io.StringIO(newline="")
    writer = csv.writer(stream)
    for path, data in files.items():
        digest = base64.urlsafe_b64encode(hashlib.sha256(data).digest()).decode().rstrip("=")
        writer.writerow([path, "sha256=" + ("a" * 43 if bad_record else digest), len(data)])
    writer.writerow([f"{ROOT}/RECORD", "", ""])
    files[f"{ROOT}/RECORD"] = stream.getvalue().encode()
    if unrecorded:
        files["unrecorded.py"] = b"# ignored fixture"
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for path, data in files.items():
            archive.writestr(path, data)
    return out.getvalue()


def test_wheel_record_checks_bytes_without_executing_startup_file():
    payload = wheel(extra={"example.pth": b"import nonexistent_fictional_module\n"})
    result = context.inspect_wheel(FILENAME, payload)
    assert result["record_verified"] is True
    assert result["sha256"] == hashlib.sha256(payload).hexdigest()
    assert result["startup_or_script_review_paths"] == ["example.pth"]
    assert result["abi_verified"] is False and result["admitted"] is False


@pytest.mark.parametrize("extra", [
    {"../escape.py": b"x"}, {"/absolute.py": b"x"}, {"example\\bad.py": b"x"},
    {"EXAMPLE/__init__.py": b"x"}, {"example/__init__.py/child.py": b"x"},
    {"CON.txt": b"x"}, {"example/../other.py": b"x"},
])
def test_wheel_rejects_unsafe_member_paths(extra):
    with pytest.raises(ValueError):
        context.inspect_wheel(FILENAME, wheel(extra=extra))


@pytest.mark.parametrize("kwargs", [{"bad_record": True}, {"unrecorded": True},
                                      {"name": "other"}, {"tag": "cp311-cp311-win_amd64"}])
def test_wheel_rejects_record_or_metadata_divergence(kwargs):
    with pytest.raises(ValueError):
        context.inspect_wheel(FILENAME, wheel(**kwargs))


def test_wheel_rejects_symlink_and_expansion_bound(monkeypatch):
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w") as archive:
        info = zipfile.ZipInfo("link")
        info.create_system = 3
        info.external_attr = (stat.S_IFLNK | 0o777) << 16
        archive.writestr(info, "target")
    with pytest.raises(ValueError, match="unsupported or duplicate"):
        context.inspect_wheel(FILENAME, out.getvalue())
    monkeypatch.setattr(context, "_MAX_EXPANDED", 1)
    with pytest.raises(ValueError, match="expansion"):
        context.inspect_wheel(FILENAME, wheel())


def stage(tmp_path):
    payload = wheel()
    lock = f"example==1.0 --hash=sha256:{hashlib.sha256(payload).hexdigest()}\n".encode()
    files = {"Dockerfile": b"# fictional recipe\n", "requirements/public-dev.txt": lock,
             "src/mirrormind/__init__.py": b"# raw Git bytes\n"}
    sources = {name: (hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data,
                                  usedforsecurity=False).hexdigest(), data) for name, data in files.items()}
    for name, data in files.items():
        path = tmp_path / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    (tmp_path / "wheelhouse").mkdir()
    (tmp_path / "wheelhouse" / FILENAME).write_bytes(payload)
    return sources


def test_context_validates_exact_bytes_and_reports_no_admission(tmp_path):
    sources = stage(tmp_path)
    report = context.validate_context(tmp_path, sources)
    assert report["source_bytes_verified"] is True
    assert report["wheel_inventory"]["hash_inventory_complete"] is True
    assert report["wheel_checks"][FILENAME]["admitted"] is False
    assert report["build_authorized"] is False and report["campaign_authorized"] is False
    assert context.validate_context(tmp_path, sources) == report
    (tmp_path / "src/mirrormind/__init__.py").write_bytes(b"# raw Git bytes\r\n")
    with pytest.raises(ValueError, match="differs from Git blob"):
        context.validate_context(tmp_path, sources)


@pytest.mark.parametrize("name", [".env", ".dockerignore", "wheelhouse/extra.tar.gz", "src/secret.txt"])
def test_context_rejects_unlisted_files(tmp_path, name):
    sources = stage(tmp_path)
    (tmp_path / name).write_bytes(b"synthetic")
    with pytest.raises(ValueError, match="unexpected context path"):
        context.validate_context(tmp_path, sources)


def test_context_rejects_tampered_wheel_before_inspection(tmp_path, monkeypatch):
    sources = stage(tmp_path)
    (tmp_path / "wheelhouse" / FILENAME).write_bytes(b"changed")
    monkeypatch.setattr(context, "inspect_wheel", lambda *_: pytest.fail("unlocked wheel inspected"))
    with pytest.raises(ValueError, match="digest"):
        context.validate_context(tmp_path, sources)


def test_context_rejects_linked_input(tmp_path):
    import os
    sources = stage(tmp_path)
    target = tmp_path / "src/mirrormind/__init__.py"
    original = tmp_path.parent / (tmp_path.name + "-original.py")
    target.rename(original)
    try:
        os.link(original, target)
        with pytest.raises(ValueError, match="link"):
            context.validate_context(tmp_path, sources)
    finally:
        original.unlink()


def test_git_sources_exact_committed_blobs_not_working_copy(tmp_path):
    repo = Path(__file__).resolve().parents[2]
    commit = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=repo, text=True).strip()
    sources = context.git_sources(repo, commit)
    assert "Dockerfile" in sources and "src/mirrormind/__init__.py" in sources
    for name, (blob, data) in sources.items():
        assert hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data,
                            usedforsecurity=False).hexdigest() == blob
        assert name.startswith("src/mirrormind/") or name in context._FIXED.values()
    for name, (_, data) in sources.items():
        target = tmp_path / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
    (tmp_path / "wheelhouse").mkdir()
    report = context.validate_context(tmp_path, sources)
    assert report["source_bytes_verified"] is True
    assert report["wheel_inventory"]["present"] == 0
    assert report["wheel_inventory"]["hash_inventory_complete"] is False
    assert report["build_authorized"] is False
    with pytest.raises(ValueError, match="exact commit"):
        context.git_sources(repo, "HEAD")


def test_context_total_expansion_bound(tmp_path, monkeypatch):
    sources = stage(tmp_path)
    monkeypatch.setattr(context, "_MAX_CONTEXT_EXPANDED", 1)
    with pytest.raises(ValueError, match="total bound"):
        context.validate_context(tmp_path, sources)


def test_literal_parentheses_allowed_only_inside_wheel_members():
    member = "setuptools/script (dev).tmpl"
    report = context.inspect_wheel(FILENAME, wheel(extra={member: b"fictional template"}))
    assert report["record_verified"] is True
    assert report["admitted"] is False
    with pytest.raises(ValueError, match="unsafe relative path"):
        context._safe_name(member)
    for unsafe in ("../script (dev).tmpl", "a/(b)/../c", "a/(b);c", "a/(b)$(c)",
                   "a/CON (dev)/../NUL.txt", "a/(b) ", "a/(b).", "a/(b):c"):
        with pytest.raises(ValueError):
            context.inspect_wheel(FILENAME, wheel(extra={unsafe: b"fictional"}))
    with pytest.raises(ValueError, match="unsupported or duplicate"):
        context.inspect_wheel(FILENAME, wheel(extra={member: b"a", member.upper(): b"b"}))
    with pytest.raises(ValueError, match="RECORD digest mismatch"):
        context.inspect_wheel(FILENAME, wheel(extra={member: b"fictional"}, bad_record=True))
