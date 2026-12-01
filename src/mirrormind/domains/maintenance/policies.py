"""Paired local synthetic policy transitions; never an equipment interface."""
from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from typing import Literal

from mirrormind.domains.maintenance.contracts import ASSETS, DailyRecord, GeneratorKind
from mirrormind.domains.maintenance.innovations import VERSION, failure_from_draw, hazard_ppm
from mirrormind.domains.maintenance.risk import HazardFit, fit_hazard, risk_for_age
from mirrormind.domains.maintenance.temporal import as_of_records

Policy = Literal["corrective_only", "age_scheduled", "risk_threshold"]
POLICIES: tuple[Policy, ...] = ("corrective_only", "age_scheduled", "risk_threshold")
ORIGIN = 126
HORIZON = 28
REPLICATIONS = 32
SEED = 2718
MAX_TRANSITIONS = ASSETS * HORIZON * REPLICATIONS * len(POLICIES)


@dataclass(frozen=True, slots=True)
class InitialAsset:
    asset_index: int
    age_days: int

    def __post_init__(self) -> None:
        if type(self.asset_index) is not int or not 0 <= self.asset_index < ASSETS:
            raise ValueError("invalid asset index")
        if type(self.age_days) is not int or not 0 <= self.age_days <= self.asset_index + ORIGIN:
            raise ValueError("invalid initial age")


@dataclass(frozen=True, slots=True)
class PolicyMetrics:
    operating_days: int
    planned_days: int
    corrective_days: int
    failures: int
    pending_repairs: int
    risk_abstentions: int

    @property
    def planned_downtime_hours(self) -> int:
        return 24 * self.planned_days

    @property
    def unplanned_downtime_hours(self) -> int:
        return 24 * self.corrective_days

    @property
    def downtime_hours(self) -> int:
        return self.planned_downtime_hours + self.unplanned_downtime_hours

    @property
    def cost_units(self) -> int:
        return 10 * self.planned_days + 40 * self.corrective_days + self.downtime_hours

    @property
    def availability(self) -> float:
        return self.operating_days / (self.operating_days + self.planned_days + self.corrective_days)

    @property
    def maintenance_count(self) -> int:
        return self.planned_days + self.corrective_days


@dataclass(frozen=True, slots=True)
class PairedRun:
    replication: int
    corrective_only: PolicyMetrics
    age_scheduled: PolicyMetrics
    risk_threshold: PolicyMetrics

    @property
    def cost_deltas(self) -> tuple[int, int]:
        return (self.age_scheduled.cost_units - self.corrective_only.cost_units,
                self.risk_threshold.cost_units - self.corrective_only.cost_units)


@dataclass(frozen=True, slots=True)
class Comparison:
    kind: GeneratorKind
    selected: tuple[InitialAsset, ...]
    excluded_missing_or_late: int
    excluded_repair_due: int
    fit: HazardFit
    runs: tuple[PairedRun, ...]

    @property
    def abstained(self) -> bool:
        return not self.selected


def simulation_innovation(kind: GeneratorKind, replication: int, asset_index: int, day: int) -> int:
    """A draw keyed by exogenous coordinates only, independent of policy."""
    if kind not in ("fixed", "misspecified"):
        raise ValueError("unknown generator")
    if type(replication) is not int or not 0 <= replication < REPLICATIONS:
        raise ValueError("invalid replication")
    if type(asset_index) is not int or not 0 <= asset_index < ASSETS:
        raise ValueError("invalid asset index")
    if type(day) is not int or not ORIGIN <= day < ORIGIN + HORIZON:
        raise ValueError("invalid simulation day")
    payload = json.dumps([VERSION, kind, SEED, replication, asset_index, day, "failure"], separators=(",", ":"), ensure_ascii=True)
    return int.from_bytes(hashlib.sha256(payload.encode("ascii")).digest()[:8], "big")


def _simulate(kind: GeneratorKind, policy: Policy, assets: tuple[InitialAsset, ...], fit: HazardFit,
              replication: int, days: int) -> PolicyMetrics:
    operating = planned = corrective = failures = pending = abstentions = 0
    for asset in assets:
        age = asset.age_days
        repair_due = False
        for day in range(ORIGIN, ORIGIN + days):
            if repair_due:
                corrective += 1
                age = 0
                repair_due = False
                continue
            preventive = policy == "age_scheduled" and age >= 60
            if policy == "risk_threshold":
                estimate = risk_for_age(fit, age)
                if estimate.risk is None:
                    abstentions += 1
                else:
                    preventive = age >= 1 and estimate.risk >= 0.10
            if preventive:
                planned += 1
                age = 0
                continue
            operating += 1
            repair_due = failure_from_draw(simulation_innovation(kind, replication, asset.asset_index, day),
                                           hazard_ppm(kind, asset.asset_index, age + 1))
            failures += int(repair_due)
            age += 1
        pending += int(repair_due)
    if operating + planned + corrective != len(assets) * days or failures != corrective + pending:
        raise RuntimeError("policy accounting invariant violated")
    return PolicyMetrics(operating, planned, corrective, failures, pending, abstentions)


def simulate_pair(kind: GeneratorKind, assets: tuple[InitialAsset, ...], fit: HazardFit,
                  replication: int, *, days: int = HORIZON) -> PairedRun:
    """Bounded paired run, with independent state per alternative; short prefixes for tests."""
    if kind not in ("fixed", "misspecified") or type(replication) is not int or not 0 <= replication < REPLICATIONS:
        raise ValueError("invalid simulation coordinates")
    if type(days) is not int or not 1 <= days <= HORIZON:
        raise ValueError("invalid simulation horizon")
    if not isinstance(assets, tuple) or not 1 <= len(assets) <= ASSETS:
        raise ValueError("invalid asset selection")
    if any(not isinstance(a, InitialAsset) for a in assets):
        raise TypeError("expected initial asset")
    if tuple(a.asset_index for a in assets) != tuple(sorted({a.asset_index for a in assets})):
        raise ValueError("duplicate or noncanonical asset selection")
    if not isinstance(fit, HazardFit):
        raise TypeError("expected hazard fit")
    if len(assets) * days * len(POLICIES) > MAX_TRANSITIONS:
        raise ValueError("transition budget exceeded")
    return PairedRun(replication, *(_simulate(kind, policy, assets, fit, replication, days) for policy in POLICIES))


def compare_policies(kind: GeneratorKind, records: tuple[DailyRecord, ...]) -> Comparison:
    """Use only origin-126 available evidence; freeze fit and initial selection across runs."""
    if kind not in ("fixed", "misspecified"):
        raise ValueError("unknown generator")
    available = as_of_records(records, ORIGIN)
    last = {r.asset_index: r for r in available if r.day_index == ORIGIN - 1}
    selected = tuple(InitialAsset(i, last[i].end_age_days) for i in sorted(last) if not last[i].repair_due_next)
    missing = ASSETS - len(last)
    repairing = len(last) - len(selected)
    fit = fit_hazard(available, ORIGIN)
    if len(selected) * HORIZON * REPLICATIONS * len(POLICIES) > MAX_TRANSITIONS:
        raise ValueError("transition budget exceeded")
    runs = tuple(simulate_pair(kind, selected, fit, r) for r in range(REPLICATIONS)) if selected else ()
    return Comparison(kind, selected, missing, repairing, fit, runs)
