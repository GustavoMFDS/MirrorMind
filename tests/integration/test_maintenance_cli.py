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


def _isolated_cli(module: str, other_domain: str, *args: str) -> subprocess.CompletedProcess[str]:
    """Run the actual default CLI while denying cross-domain/engine imports and workers."""
    return _run("-c", """
import importlib.abc
import runpy
import subprocess
import sys
module, other_domain, *args = sys.argv[1:]
blocked = (other_domain, 'worldkernel', 'mirrormind.modules.simulation.worldkernel')
def denied(name):
    return any(name.startswith(prefix) for prefix in blocked)
assert not any(denied(name) for name in sys.modules)
class DenyOtherDomainAndEngine(importlib.abc.MetaPathFinder):
    def find_spec(self, fullname, path=None, target=None):
        if denied(fullname):
            raise AssertionError('unexpected import: ' + fullname)
def deny_worker(*args, **kwargs):
    raise AssertionError('unexpected subprocess launch')
sys.meta_path.insert(0, DenyOtherDomainAndEngine())
subprocess.Popen = deny_worker
sys.argv = [module, *args]
try:
    runpy.run_module(module, run_name='__main__', alter_sys=True)
except SystemExit as exc:
    assert exc.code == 0, exc.code
assert not any(denied(name) for name in sys.modules)
""", module, other_domain, *args)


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

    result = _isolated_cli('examples.m4_synthetic_maintenance', 'mirrormind.domains.retail')
    assert result.returncode == 0, result.stderr
    report = MaintenanceReport.model_validate_json(result.stdout)
    assert report.action_authorized is report.writes_performed is report.worldkernel_invoked is False
    assert len(report.studies) == 2
    assert all(s.test_prequential.diagnostics.total_pairs == 512 for s in report.studies)
    assert all('records' not in s for s in json.loads(result.stdout)['studies'])


def test_retail_default_cli_independent_of_maintenance_and_optional_engine() -> None:
    import json

    from mirrormind.core.decision_trace import DecisionTraceV2

    result = _isolated_cli('examples.m1_retail_decision_workflow',
                           'mirrormind.domains.maintenance', '--replications', '2')
    assert result.returncode == 0, result.stderr
    report = json.loads(result.stdout)
    assert report['worldkernel_execution'] == 'worldkernel_not_invoked'
    assert report['action_authorized'] is False
    assert report['simulation']['selected_result_source'] == 'policy_test_double'
    trace = DecisionTraceV2.model_validate(report['trace'])
    assert trace.result_sha256 == report['trace_sha256']
