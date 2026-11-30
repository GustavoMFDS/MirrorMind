"""Small gate candidate regressions. No real quality checks run."""
import runpy
from pathlib import Path
from subprocess import CompletedProcess, TimeoutExpired

import pytest

M = runpy.run_path(str(Path(__file__).resolve().parents[2] / "scripts/local_quality_gate.py"))
G = M["run_gate"].__globals__
HEAD = "a" * 40
TREE = "b" * 40


@pytest.fixture
def fake(monkeypatch):
    state = {"head": HEAD, "tree": TREE, "dirty": "", "env": {"lock_sha256": "x"}, "calls": []}

    def git(*args):
        if args == ("rev-parse", "HEAD"):
            return state["head"]
        if args == ("rev-parse", "HEAD^{tree}"):
            return state["tree"]
        if args[0] == "status":
            assert "--untracked-files=all" in args
            return state["dirty"]
        raise AssertionError(args)

    def runner(command, **kwargs):
        state["calls"].append(command)
        assert kwargs["env"]["PYTHONPATH"] == str(G["ROOT"] / "src")
        return CompletedProcess(command, 0)

    monkeypatch.setitem(G, "_git", git)
    monkeypatch.setitem(G, "_environment", lambda: state["env"].copy())
    monkeypatch.setattr(G["subprocess"], "run", runner)
    return state


def test_manifest():
    assert [n for n, _ in G["CHECKS"]] == [
        "lock_input", "pip_check", "pytest", "ruff", "catalog", "atlas",
        "evidence", "capabilities", "mypy", "mypy_retrieval",
    ]
    assert "examples" in dict(G["CHECKS"])["ruff"]


@pytest.mark.parametrize("bad", ["abc", "A"*40, "a"*39, "a"*41, ""])
def test_bad_sha(fake, bad):
    with pytest.raises(ValueError, match="exact full"):
        M["run_gate"](bad)
    assert not fake["calls"]


@pytest.mark.parametrize("field,value", [("head","c"*40),("dirty","?? new.py"),("dirty"," M x.py")])
def test_initial_refusal(fake, field, value):
    fake[field] = value
    with pytest.raises(ValueError):
        M["run_gate"](HEAD)
    assert not fake["calls"]


def test_success(fake, monkeypatch):
    monkeypatch.setenv("PYTHONPATH", "wrong")
    monkeypatch.setenv("PYTEST_ADDOPTS", "-k skip")
    monkeypatch.setenv("PYTHONOPTIMIZE", "2")
    env = G["_child_env"]()
    assert "PYTEST_ADDOPTS" not in env and "PYTHONOPTIMIZE" not in env
    result = M["run_gate"](HEAD)
    assert result["passed"] is True and result["integrity_preserved"] is True
    assert result["status"] == "local_gate_passed_not_official_ci"
    assert result["official_github_actions_status"] == "not_checked_by_this_script"
    assert result["head_sha"] == HEAD and result["tree_sha"] == TREE
    assert len(fake["calls"]) == len(result["checks"]) == len(result["durations_seconds"]) == 10
    assert all(x >= 0 for x in result["durations_seconds"].values())


@pytest.mark.parametrize("mode,code", [("failure",1),("timeout",124),("oserror",124)])
def test_failure(fake, monkeypatch, mode, code):
    def runner(command, **kwargs):
        if mode == "timeout":
            raise TimeoutExpired(command, timeout=900)
        if mode == "oserror":
            raise OSError("fixture")
        return CompletedProcess(command, 1)

    monkeypatch.setattr(G["subprocess"], "run", runner)
    result = M["run_gate"](HEAD)
    assert not result["passed"]
    assert result["checks"] == [{"check": "lock_input", "exit_code": code}]


@pytest.mark.parametrize("field,value", [
    ("head","c"*40),("tree","c"*40),("dirty"," M x.py"),("env",{"lock_sha256":"y"}),
])
def test_mutation_during_gate(fake, monkeypatch, field, value):
    def runner(command, **kwargs):
        fake["calls"].append(command)
        fake[field] = value
        return CompletedProcess(command, 0)

    monkeypatch.setattr(G["subprocess"], "run", runner)
    result = M["run_gate"](HEAD)
    assert not result["passed"] and not result["integrity_preserved"]
    assert len(fake["calls"]) == (10 if field == "env" else 1)


def test_receipt_no_overwrite(fake, tmp_path):
    target = tmp_path / "receipt.json"
    target.write_text("original")
    assert M["main"](["--expected-head", HEAD, "--receipt", str(target)]) == 2
    assert target.read_text() == "original"
    assert not fake["calls"]


def test_receipt_exclusive_success(fake, tmp_path):
    target = tmp_path / "receipt.json"
    assert M["main"](["--expected-head", HEAD, "--receipt", str(target)]) == 0
    assert '"receipt_schema": 2' in target.read_text()
    assert M["main"](["--expected-head", HEAD, "--receipt", str(target)]) == 2


def test_receipt_reject_source(fake):
    assert M["main"](["--expected-head", HEAD, "--receipt", str(G["ROOT"] / "new.py")]) == 2
    assert not fake["calls"]


def test_receipt_race(fake, tmp_path, monkeypatch):
    target = tmp_path / "receipt.json"
    def race(head):
        target.write_text("other writer")
        return {"passed": True}
    monkeypatch.setitem(G, "run_gate", race)
    assert M["main"](["--expected-head", HEAD, "--receipt", str(target)]) == 2
    assert target.read_text() == "other writer"
