"""Process-boundary regressions for the offline maintenance entrypoint."""
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def _run(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run([sys.executable, *args], cwd=ROOT,
                          env={**os.environ, "PYTHONPATH": str(ROOT / "src")},
                          capture_output=True, text=True, timeout=60, check=False)


def test_maintenance_shared_contracts_import_without_domain_implementations() -> None:
    result = _run("-c", """
import importlib.abc
import sys
class DenyDomains(importlib.abc.MetaPathFinder):
    def find_spec(self, fullname, path=None, target=None):
        if fullname.startswith(('mirrormind.domains.', 'worldkernel')):
            raise ImportError(fullname)
sys.meta_path.insert(0, DenyDomains())
from mirrormind.core.contracts import ScenarioSpec
from mirrormind.core.decision_trace import DecisionTraceV2
from mirrormind.modules.simulation.gateway import SimulationGateway
assert ScenarioSpec and DecisionTraceV2 and SimulationGateway
""")
    assert result.returncode == 0, result.stderr


def test_maintenance_imports_without_retail_or_worldkernel() -> None:
    result = _run("-c", """
import importlib.abc
import sys
class DenyOtherDomains(importlib.abc.MetaPathFinder):
    def find_spec(self, fullname, path=None, target=None):
        if fullname.startswith(('mirrormind.domains.retail', 'worldkernel')):
            raise ImportError(fullname)
sys.meta_path.insert(0, DenyOtherDomains())
from mirrormind.domains.maintenance.workflow import evaluate_phase
from mirrormind.domains.maintenance.temporal import CALIBRATION_ORIGINS
assert evaluate_phase((), CALIBRATION_ORIGINS)['diagnostics']['eligible'] == 0
""")
    assert result.returncode == 0, result.stderr


def test_maintenance_cli_rejects_unapproved_options() -> None:
    for option in ('--input', '--seed', '--threshold', '--output'):
        result = _run('-m', 'examples.m4_synthetic_maintenance', option, '1')
        assert result.returncode == 2 and not result.stdout


def test_maintenance_cli_produces_strict_local_report() -> None:
    import json

    from mirrormind.domains.maintenance.report_contract import MaintenanceReport

    result = _run('-m', 'examples.m4_synthetic_maintenance')
    assert result.returncode == 0, result.stderr
    report = MaintenanceReport.model_validate_json(result.stdout)
    assert report.action_authorized is report.writes_performed is report.worldkernel_invoked is False
    assert len(report.studies) == 2
    assert all(s.test_prequential.diagnostics.total_pairs == 512 for s in report.studies)
    assert all('records' not in s for s in json.loads(result.stdout)['studies'])
