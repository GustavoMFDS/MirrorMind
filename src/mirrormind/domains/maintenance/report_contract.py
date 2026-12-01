"""Strict, immutable validation of the frozen local maintenance report wire format."""
from __future__ import annotations

from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

from mirrormind.core.decision_trace import DecisionTraceV2
from mirrormind.domains.maintenance.contracts import PROTOCOL_SHA256, GeneratorKind
from mirrormind.domains.maintenance.metrics import BINS, REASONS
from mirrormind.domains.maintenance.risk import RiskReason
from mirrormind.domains.maintenance.temporal import CALIBRATION_ORIGINS, TEST_ORIGINS
from mirrormind.domains.maintenance.trace import canonical_digest

Count = Annotated[int, Field(ge=0, le=344064)]
Probability = Annotated[float, Field(ge=0, le=1)]
Digest = Annotated[str, Field(pattern=r"^[0-9a-f]{64}$")]


class _StrictReport(BaseModel):
    model_config = ConfigDict(strict=True, frozen=True, extra="forbid", allow_inf_nan=False)


class BinReport(_StrictReport):
    lower: Probability
    upper: Probability
    count: Count
    mean_risk: Probability | None
    observed_fraction: Probability | None


class ScoreReport(_StrictReport):
    brier: Probability | None
    log_loss: Annotated[float, Field(ge=0, le=28)] | None
    reliability: tuple[BinReport, ...] = Field(min_length=5, max_length=5)


class DiagnosticsReport(_StrictReport):
    total_pairs: Count
    eligible: Count
    abstentions: tuple[tuple[RiskReason, Count], ...] = Field(min_length=4, max_length=4)
    known_labels: Count
    unknown_labels: Count
    scored_pairs: Count
    baseline_only_eligible: Count
    candidate: ScoreReport
    pooled: ScoreReport

    @model_validator(mode="after")
    def check_denominators(self) -> DiagnosticsReport:
        if tuple(r for r, _ in self.abstentions) != REASONS or self.eligible + sum(n for _, n in self.abstentions) != self.total_pairs:
            raise ValueError("invalid abstention denominator")
        if self.known_labels + self.unknown_labels != self.total_pairs or self.scored_pairs > min(self.eligible, self.known_labels):
            raise ValueError("invalid scored denominator")
        if self.baseline_only_eligible > self.total_pairs - self.eligible:
            raise ValueError("invalid baseline-only denominator")
        for scores in (self.candidate, self.pooled):
            if sum(b.count for b in scores.reliability) != self.scored_pairs:
                raise ValueError("unmatched reliability denominator")
            if (scores.brier is None) != (self.scored_pairs == 0) or (scores.log_loss is None) != (self.scored_pairs == 0):
                raise ValueError("invalid empty scores")
            for i, b in enumerate(scores.reliability):
                if (b.lower, b.upper) != (BINS[i], BINS[i + 1]) or (b.mean_risk is None) != (b.count == 0) or (b.observed_fraction is None) != (b.count == 0):
                    raise ValueError("invalid reliability bin")
        return self


class PhaseReport(_StrictReport):
    origins: tuple[int, ...] = Field(min_length=6, max_length=8)
    diagnostics: DiagnosticsReport
    forecast_sha256: Digest

    @model_validator(mode="after")
    def check_phase(self) -> PhaseReport:
        if self.origins not in (CALIBRATION_ORIGINS, TEST_ORIGINS) or self.diagnostics.total_pairs != 64 * len(self.origins):
            raise ValueError("invalid frozen phase")
        return self


class InitialAssetReport(_StrictReport):
    asset_index: Annotated[int, Field(ge=0, lt=64)]
    age_days: Annotated[int, Field(ge=0, le=189)]

    @model_validator(mode="after")
    def check_age(self) -> InitialAssetReport:
        if self.age_days > self.asset_index + 126:
            raise ValueError("invalid initial age")
        return self


class FitReport(_StrictReport):
    exposures: tuple[Count, Count, Count]
    failures: tuple[Count, Count, Count]

    @model_validator(mode="after")
    def check_counts(self) -> FitReport:
        if sum(self.exposures) > 64 * 126 or any(f > e for f, e in zip(self.failures, self.exposures, strict=True)):
            raise ValueError("invalid fitted exposure counts")
        return self


class PolicyMetricReport(_StrictReport):
    operating_days: Count
    planned_days: Count
    corrective_days: Count
    failures: Count
    pending_repairs: Count
    risk_abstentions: Count
    planned_downtime_hours: Count
    unplanned_downtime_hours: Count
    availability: Probability
    cost_units: Count
    maintenance_count: Count

    @model_validator(mode="after")
    def check_accounting(self) -> PolicyMetricReport:
        days = self.operating_days + self.planned_days + self.corrective_days
        if not 1 <= days <= 64 * 28 or self.failures > self.operating_days or self.failures != self.corrective_days + self.pending_repairs:
            raise ValueError("invalid failure accounting")
        if (self.planned_downtime_hours != 24 * self.planned_days or self.unplanned_downtime_hours != 24 * self.corrective_days
                or self.cost_units != 34 * self.planned_days + 64 * self.corrective_days or self.maintenance_count != self.planned_days + self.corrective_days
                or self.availability != self.operating_days / days or self.risk_abstentions > self.operating_days):
            raise ValueError("invalid policy accounting")
        return self


class AlternativesReport(_StrictReport):
    corrective_only: PolicyMetricReport
    age_scheduled: PolicyMetricReport
    risk_threshold: PolicyMetricReport


class RunReport(_StrictReport):
    replication: Annotated[int, Field(ge=0, lt=32)]
    alternatives: AlternativesReport
    cost_deltas: tuple[int, int]

    @model_validator(mode="after")
    def check_deltas(self) -> RunReport:
        a = self.alternatives
        if self.cost_deltas != (a.age_scheduled.cost_units - a.corrective_only.cost_units, a.risk_threshold.cost_units - a.corrective_only.cost_units):
            raise ValueError("invalid paired cost deltas")
        if a.corrective_only.planned_days or a.corrective_only.risk_abstentions or a.age_scheduled.risk_abstentions:
            raise ValueError("invalid policy-specific count")
        return self


class ComparisonReport(_StrictReport):
    kind: GeneratorKind
    selected: tuple[InitialAssetReport, ...] = Field(max_length=64)
    excluded_missing_or_late: Count
    excluded_repair_due: Count
    fit: FitReport
    runs: tuple[RunReport, ...] = Field(max_length=32)
    abstained: bool

    @model_validator(mode="after")
    def check_comparison(self) -> ComparisonReport:
        ids = tuple(a.asset_index for a in self.selected)
        n = len(ids)
        if ids != tuple(sorted(set(ids))) or n + self.excluded_missing_or_late + self.excluded_repair_due != 64 or self.abstained != (n == 0):
            raise ValueError("invalid comparison selection")
        if tuple(r.replication for r in self.runs) != tuple(range(32 if n else 0)):
            raise ValueError("invalid replication set")
        for run in self.runs:
            for m in (run.alternatives.corrective_only, run.alternatives.age_scheduled, run.alternatives.risk_threshold):
                if m.operating_days + m.planned_days + m.corrective_days != 28 * n or m.pending_repairs > n:
                    raise ValueError("invalid asset-day accounting")
        return self


class PolicyStudyReport(_StrictReport):
    comparison: ComparisonReport
    comparison_sha256: Digest
    eligible_prefix_sha256: Digest
    protocol_sha256: Digest
    action_authorized: Literal[False]
    writes_performed: Literal[False]
    worldkernel_invoked: Literal[False]
    trace_outcomes_omitted: bool

    @model_validator(mode="after")
    def check_digest(self) -> PolicyStudyReport:
        if self.protocol_sha256 != PROTOCOL_SHA256 or canonical_digest(self.comparison.model_dump(mode="json")) != self.comparison_sha256:
            raise ValueError("invalid comparison digest")
        return self


class StudyReport(_StrictReport):
    kind: GeneratorKind
    calibration_diagnostic: PhaseReport
    test_prequential: PhaseReport
    policy_study: PolicyStudyReport
    trace: DecisionTraceV2
    trace_sha256: Digest

    @model_validator(mode="after")
    def check_trace(self) -> StudyReport:
        if self.kind != self.policy_study.comparison.kind or self.calibration_diagnostic.origins != CALIBRATION_ORIGINS or self.test_prequential.origins != TEST_ORIGINS:
            raise ValueError("invalid study identity")
        if self.trace.result_sha256 != self.trace_sha256 or self.trace.human_review.status != "pending":
            raise ValueError("invalid trace digest or review state")
        if any(e.result_sha256 != self.policy_study.comparison_sha256 for e in self.trace.execution_evidence):
            raise ValueError("invalid trace execution digest")
        omitted = bool(self.policy_study.comparison.runs and not self.trace.forecasts)
        if self.policy_study.trace_outcomes_omitted != omitted or len(self.trace.outcomes) != (3 if self.policy_study.comparison.runs and self.trace.forecasts else 0):
            raise ValueError("invalid trace outcome coverage")
        return self


class MaintenanceReport(_StrictReport):
    schema_version: Literal["mirrormind.maintenance.synthetic_report.v1"] = Field(alias="schema")
    protocol_sha256: Digest
    scope: Literal["fictional offline experimental study only"]
    evaluation: Literal["prequential; not fixed untouched holdout"]
    limitations: tuple[str, str, str]
    human_review: Literal["pending"]
    action_authorized: Literal[False]
    writes_performed: Literal[False]
    worldkernel_invoked: Literal[False]
    studies: tuple[StudyReport, StudyReport]
    report_sha256: Digest

    @model_validator(mode="after")
    def check_report(self) -> MaintenanceReport:
        if self.protocol_sha256 != PROTOCOL_SHA256 or tuple(s.kind for s in self.studies) != ("fixed", "misspecified"):
            raise ValueError("invalid protocol or study set")
        if canonical_digest(self.model_dump(mode="json", by_alias=True, exclude={"report_sha256"})) != self.report_sha256:
            raise ValueError("invalid report digest")
        return self
