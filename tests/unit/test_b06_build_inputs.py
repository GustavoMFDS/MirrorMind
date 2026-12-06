"""Static B-06 image input tests; no engine, network, installation or wheel execution."""
import re

import pytest

from scripts import check_b06_build_inputs as inputs
from scripts import prepare_b06_direct_image as direct_image

DIGEST = "a" * 64


def test_inventory_real_public_lock_is_preparation_only():
    report = inputs.preparation_inventory()
    assert report["dependency_count"] > 0
    assert report["dependencies"]["pydantic"]
    assert "worldkernel" not in report["dependencies"]
    assert report["base_image"] is None
    assert report["wheel_inventory"]["present"] == 0
    assert report["wheel_inventory"]["hash_inventory_complete"] is False
    assert report["build_authorized"] is False
    assert report["campaign_authorized"] is False


def test_lock_continuations_and_target_markers_are_deterministic():
    raw = ("example==1.2.3 " + chr(92) + "\n    --hash=sha256:" + DIGEST + "\n"
           + 'windows-only==1.0; sys_platform == "win32" --hash=sha256:' + DIGEST + "\n")
    expected = {"example": {"version": "1.2.3", "allowed_hashes": [DIGEST]}}
    assert inputs.parse_lock(raw) == expected
    assert inputs.parse_lock(raw.replace("\n", "\r\n")) == expected


@pytest.mark.parametrize("raw", [
    "--index-url https://synthetic.invalid/simple",
    "example>=1 --hash=sha256:" + DIGEST,
    "example==1.* --hash=sha256:" + DIGEST,
    "example==1",
    "example==1 --hash=sha256:bad",
    "example @ https://synthetic.invalid/example.whl --hash=sha256:" + DIGEST,
    "worldkernel==1 --hash=sha256:" + DIGEST,
    'example==1; python_full_version > "3.11.1" --hash=sha256:' + DIGEST,
    ("example==1 --hash=sha256:" + DIGEST + "\n") * 2,
])
def test_lock_rejects_unsafe_or_unreviewed_input(raw):
    with pytest.raises(ValueError):
        inputs.parse_lock(raw)


def test_wheel_inventory_hash_match_is_not_provenance_or_abi_acceptance():
    entries = inputs.parse_lock("example==1.2.3 --hash=sha256:" + DIGEST)
    filename = "example-1.2.3-py3-none-any.whl"
    empty = inputs.check_wheel_inventory(entries, {})
    assert empty["missing"] == ["example"]
    report = inputs.check_wheel_inventory(entries, {filename: DIGEST})
    assert report["hash_inventory_complete"] is True
    assert report["linux_abi_verified"] is False
    assert report["provenance_verified"] is False
    assert report["build_authorized"] is False
    for wheels in ({filename: "b" * 64}, {"example-1.2.4-py3-none-any.whl": DIGEST},
                   {"other-1.2.3-py3-none-any.whl": DIGEST}, {"../" + filename: DIGEST},
                   {filename: DIGEST, "example-1.2.3-cp311-cp311-win_amd64.whl": DIGEST}):
        with pytest.raises(ValueError):
            inputs.check_wheel_inventory(entries, wheels)


def test_base_reference_has_no_mutable_tag_or_arbitrary_registry():
    inputs.validate_base_reference("python@sha256:" + DIGEST)
    assert re.fullmatch(r"sha256:[0-9a-f]{64}", direct_image.BASE)
    plan = direct_image.make_plan("a" * 40, "b" * 32)
    assert plan.base == direct_image.BASE
    assert direct_image.BASE in plan.create_argv
    direct_image.validate_plan(plan)
    inputs.validate_base_reference("docker.io/library/python@sha256:" + DIGEST)
    for reference in ("python:3.11-slim", "python:latest", "", "python@sha256:bad",
                      "other.invalid/python@sha256:" + DIGEST):
        with pytest.raises(ValueError):
            inputs.validate_base_reference(reference)


def test_docker_recipe_is_status_only_and_offline_install():
    recipe = (inputs._ROOT / "docker/b06/Dockerfile").read_text(encoding="utf-8")
    assert "ARG BASE_IMAGE_DIGEST\nFROM python@sha256:${BASE_IMAGE_DIGEST}\n" in recipe
    assert "FROM ${BASE_IMAGE}" not in recipe
    assert "RUN --network=none python -m pip --isolated install" in recipe
    for flag in ("--no-index", "--require-hashes", "--only-binary=:all:", "--ignore-installed"):
        assert flag in recipe
    assert "USER 10001:10001" in recipe
    assert 'ENTRYPOINT ["python", "-m", "scripts.prepare_b06_qualification"]' in recipe
    assert "EXPOSE" not in recipe and "uvicorn" not in recipe
    assert "COPY . " not in recipe


def test_docker_recipe_cannot_accept_mutable_or_unreviewed_base_reference():
    recipe = (inputs._ROOT / "docker/b06/Dockerfile").read_text(encoding="utf-8")
    references = [
        line.removeprefix("FROM ").split()[0]
        for line in recipe.splitlines()
        if line.startswith("FROM ")
    ]
    assert references == ["python@sha256:${BASE_IMAGE_DIGEST}"]
    assert "ARG BASE_IMAGE\n" not in recipe
    assert "FROM python:" not in recipe
    inputs.validate_base_reference("python@sha256:" + DIGEST)
