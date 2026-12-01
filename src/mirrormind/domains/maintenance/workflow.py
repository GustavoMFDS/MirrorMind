"""Fixed, offline, non-authorizing synthetic maintenance evaluation."""
from __future__ import annotations

import json
from dataclasses import asdict
from typing import Any

from mirrormind.domains.maintenance.contracts import PROTOCOL_SHA256, DailyRecord, GeneratorKind
from mirrormind.domains.maintenance.generator import generate_history, validate_history
from mirrormind.domains.maintenance.metrics import diagnostics
from mirrormind.domains.maintenance.report_contract import MaintenanceReport
from mirrormind.domains.maintenance.risk import RiskEstimate, fit_hazard, risk_for_age
from mirrormind.domains.maintenance.temporal import (
    CALIBRATION_ORIGINS,
    TEST_ORIGINS,
    origin_states,
    target_labels,
)
from mirrormind.domains.maintenance.trace import canonical_digest, trace_policy_study

KINDS: tuple[GeneratorKind, ...] = ("fixed", "misspecified")


def evaluate_phase(records: tuple[DailyRecord, ...], origins: tuple[int, ...]) -> dict[str, Any]:
    """Prequential prediction; score only after all origin forecasts have been made."""
    if origins not in (CALIBRATION_ORIGINS, TEST_ORIGINS):
        raise ValueError("only frozen evaluation phases are supported")
    predictions: list[tuple[RiskEstimate, ...]] = []
    for origin in origins:
        fit = fit_hazard(records, origin)
        estimates: list[RiskEstimate] = []
        for state in origin_states(records, origin):
            if state.reason is not None:
                estimates.append(RiskEstimate(None, None, state.reason))
            else:
                assert state.age_days is not None
                estimates.append(risk_for_age(fit, state.age_days))
        predictions.append(tuple(estimates))
    pairs = tuple(pair for origin, forecasts in zip(origins, predictions, strict=True)
                  for pair in zip(forecasts, target_labels(records, origin), strict=True))
    return {"origins": origins, "diagnostics": asdict(diagnostics(pairs)),
            "forecast_sha256": canonical_digest([[asdict(p) for p in row] for row in predictions])}


def build_report() -> dict[str, Any]:
    """Generate exactly the two frozen cohorts in memory; output aggregate results only."""
    studies = []
    for kind in KINDS:
        records = generate_history(kind)
        validate_history(records, assets=64, days=182)
        trace, comparison = trace_policy_study(kind, records)
        studies.append({"kind": kind, "calibration_diagnostic": evaluate_phase(records, CALIBRATION_ORIGINS),
                        "test_prequential": evaluate_phase(records, TEST_ORIGINS),
                        "policy_study": comparison, "trace": trace.model_dump(mode="json"),
                        "trace_sha256": trace.result_sha256})
    payload = {"schema": "mirrormind.maintenance.synthetic_report.v1", "protocol_sha256": PROTOCOL_SHA256,
               "scope": "fictional offline experimental study only", "evaluation": "prequential; not fixed untouched holdout",
               "limitations": ["No real data, calibrated uncertainty, causal inference or policy optimality.",
                               "Local test double only; no WorldKernel or equipment interface.",
                               "Logical trace timestamps, not execution attestations."],
               "human_review": "pending", "action_authorized": False, "writes_performed": False,
               "worldkernel_invoked": False, "studies": studies}
    return {**payload, "report_sha256": canonical_digest(payload)}


def report_bytes() -> bytes:
    """Deterministic report bytes; no runtime timings or wall-clock values."""
    data = (json.dumps(build_report(), sort_keys=True, separators=(",", ":"), ensure_ascii=True, allow_nan=False) + "\n").encode("ascii")
    MaintenanceReport.model_validate_json(data)
    return data
