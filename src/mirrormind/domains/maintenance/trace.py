"""Non-authorizing trace of the local synthetic maintenance policy study."""
from __future__ import annotations

import hashlib
import json
from dataclasses import asdict
from datetime import timedelta
from typing import Any

from mirrormind.core.decision_trace import (
    ConditionalOutcomeV2,
    DecisionTraceV2,
    EvidenceReference,
    ExecutionEvidence,
    ForecastEstimate,
    HumanReview,
    MissingEvidence,
    ModelingAssumption,
    ObservedFact,
    OutcomeMetric,
)
from mirrormind.domains.maintenance.contracts import (
    EPOCH,
    PROTOCOL_SHA256,
    DailyRecord,
    GeneratorKind,
)
from mirrormind.domains.maintenance.policies import (
    ORIGIN,
    POLICIES,
    SEED,
    Comparison,
    compare_policies,
)
from mirrormind.domains.maintenance.risk import risk_for_age
from mirrormind.domains.maintenance.temporal import as_of_records

ENGINE = "maintenance.synthetic.local_policy_test_double.v1"
MODEL = "maintenance.synthetic.hazard.v1:sha256:" + PROTOCOL_SHA256


def canonical_digest(value: Any) -> str:
    """Canonical local JSON digest, not authenticated provenance."""
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":"),
                                     ensure_ascii=True, allow_nan=False).encode("ascii")).hexdigest()


def comparison_payload(comparison: Comparison) -> dict[str, Any]:
    """Preserve integer counts, derived metrics and paired deltas for every replication."""
    runs = []
    for run in comparison.runs:
        alternatives = {}
        for policy in POLICIES:
            metrics = getattr(run, policy)
            alternatives[policy] = {**asdict(metrics), "planned_downtime_hours": metrics.planned_downtime_hours,
                                    "unplanned_downtime_hours": metrics.unplanned_downtime_hours,
                                    "availability": metrics.availability, "cost_units": metrics.cost_units,
                                    "maintenance_count": metrics.maintenance_count}
        runs.append({"replication": run.replication, "alternatives": alternatives, "cost_deltas": run.cost_deltas})
    return {"kind": comparison.kind, "selected": [asdict(a) for a in comparison.selected],
            "excluded_missing_or_late": comparison.excluded_missing_or_late,
            "excluded_repair_due": comparison.excluded_repair_due, "fit": asdict(comparison.fit),
            "runs": runs, "abstained": comparison.abstained}


def trace_policy_study(kind: GeneratorKind, records: tuple[DailyRecord, ...]) -> tuple[DecisionTraceV2, dict[str, Any]]:
    """Run the local comparison from eligible evidence and trace only its actual outputs."""
    available = as_of_records(records, ORIGIN)
    comparison = compare_policies(kind, available)
    payload = comparison_payload(comparison)
    snapshot = canonical_digest([r.model_dump(mode="json") for r in available])
    result = canonical_digest(payload)
    cutoff = EPOCH + timedelta(days=ORIGIN)
    # Logical reproducible timestamps, not an attestation of wall-clock execution.
    created = cutoff + timedelta(microseconds=1)
    identity = canonical_digest([PROTOCOL_SHA256, kind, snapshot])
    facts = tuple(ObservedFact(fact_id=f"fact-{field}-{band}", value=count, unit="asset_days" if field == "exposure" else "failures",
                               observed_at=cutoff, evidence_refs=("evidence-eligible-prefix",))
                  for field, counts in (("exposure", comparison.fit.exposures), ("failure", comparison.fit.failures))
                  for band, count in enumerate(counts))
    evidence = (EvidenceReference(evidence_id="evidence-eligible-prefix", source_ref="synthetic_history_prefix",
                                  snapshot_ref=f"sha256:{snapshot}", provenance_ref=f"protocol:sha256:{PROTOCOL_SHA256}",
                                  available_at=cutoff),)
    age_facts = tuple(ObservedFact(fact_id=f"fact-age-{a.asset_index}", value=a.age_days, unit="completed_exposure_days",
                                  observed_at=cutoff, evidence_refs=("evidence-eligible-prefix",)) for a in comparison.selected)
    facts += age_facts
    forecasts_list = []
    for asset in comparison.selected:
        estimate = risk_for_age(comparison.fit, asset.age_days)
        if estimate.risk is not None:
            forecasts_list.append(ForecastEstimate(forecast_id=f"risk-{asset.asset_index}", target_ref=f"asset-{asset.asset_index:03d}:first_failure_7d",
                                                   value=estimate.risk, unit="probability", model_card_ref=MODEL,
                                                   fact_refs=tuple(f.fact_id for f in facts[:6]) + (f"fact-age-{asset.asset_index}",)))
    forecasts = tuple(forecasts_list)
    assumptions = (ModelingAssumption(assumption_id="assumption-synthetic", statement="Fictional hazard, reset, delay and cost assumptions only; no real equipment claims."),
                   ModelingAssumption(assumption_id="assumption-pairing", statement="Independent policy states with shared coordinate-keyed innovations; no causal or optimality inference."),
                   ModelingAssumption(assumption_id="assumption-cost", statement="Planned service costs 10 units, corrective repair 40, downtime one unit per hour; 24h service; pending repairs not charged beyond horizon."),
                   ModelingAssumption(assumption_id="assumption-risk", statement="Risk >=0.10 and age >=1 triggers preventive service; age-scheduled threshold 60; missing risk falls back to corrective only."))
    # Core V2 requires a real forecast reference for every outcome. Do not fabricate
    # one when all initial risks abstain; keep any executed comparison in payload.
    outcomes: tuple[ConditionalOutcomeV2, ...] = ()
    execution: tuple[ExecutionEvidence, ...] = ()
    if comparison.runs and forecasts:
        execution = (ExecutionEvidence(execution_id="execution-local-comparison", engine_contract_ref=ENGINE,
                                       role="selected_output", result_sha256=result,
                                       provenance_ref="python:mirrormind.domains.maintenance.policies.compare_policies", produced_at=created),)
        n = len(comparison.runs)
        outcomes = tuple(ConditionalOutcomeV2(outcome_id=f"outcome-{policy}", alternative_ref=policy,
                         engine_contract_ref=ENGINE, execution_evidence_refs=("execution-local-comparison",),
                         forecast_refs=tuple(f.forecast_id for f in forecasts), assumption_refs=tuple(a.assumption_id for a in assumptions),
                         metrics=tuple(OutcomeMetric(name=name, value=sum(getattr(getattr(run, policy), field) for run in comparison.runs) / n, unit=unit)
                                       for name, field, unit in (("mean_failures", "failures", "failures_per_replication"),
                                       ("mean_planned_downtime", "planned_downtime_hours", "hours_per_replication"),
                                       ("mean_unplanned_downtime", "unplanned_downtime_hours", "hours_per_replication"),
                                       ("mean_cost", "cost_units", "synthetic_cost_units_per_replication"),
                                       ("mean_availability", "availability", "fraction"),
                                       ("mean_pending_repairs", "pending_repairs", "repairs_per_replication"))), seed=SEED, runs=n)
                         for policy in POLICIES)
    blocked = tuple(o.outcome_id for o in outcomes) or tuple(f.forecast_id for f in forecasts) or (facts[0].fact_id,)
    gaps = [MissingEvidence(gap_id="gap-real-data", description="No real dataset, empirical validation, calibrated uncertainty or external engine execution.", blocks_refs=blocked)]
    if not forecasts:
        gaps.append(MissingEvidence(gap_id="gap-risk-abstention", description="No eligible initial risk estimate; V2 outcome links omitted rather than fabricated. See comparison payload for any local fallback execution.", blocks_refs=blocked))
    trace = DecisionTraceV2(trace_id=f"trace-maintenance-{identity}", decision_ref=f"decision-maintenance-{identity}", revision=1,
                            question="How do the three fictional maintenance policies compare under frozen assumptions?",
                            cutoff_at=cutoff, created_at=created, evidence=evidence, observations=facts,
                            forecasts=forecasts, assumptions=assumptions, outcomes=outcomes, execution_evidence=execution,
                            missing_evidence=tuple(gaps), human_review=HumanReview(status="pending"))
    return trace, {"comparison": payload, "comparison_sha256": result, "eligible_prefix_sha256": snapshot,
                   "protocol_sha256": PROTOCOL_SHA256, "action_authorized": False, "writes_performed": False,
                   "worldkernel_invoked": False, "trace_outcomes_omitted": bool(comparison.runs and not forecasts)}
