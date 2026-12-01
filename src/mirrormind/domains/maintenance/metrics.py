"""Matched-pair diagnostics for frozen synthetic risk forecasts."""
from __future__ import annotations

from dataclasses import dataclass
from itertools import pairwise
from math import isfinite, log

from mirrormind.domains.maintenance.risk import RiskEstimate, RiskReason

BINS = (0.0, 0.05, 0.1, 0.2, 0.4, 1.0)
EPSILON = 1e-12
MAX_PAIRS = 512
REASONS: tuple[RiskReason, ...] = ("origin_record_missing_or_late", "repair_due", "global_exposure_insufficient", "required_band_exposure_insufficient")


@dataclass(frozen=True, slots=True)
class ReliabilityBin:
    lower: float
    upper: float
    count: int
    mean_risk: float | None
    observed_fraction: float | None


@dataclass(frozen=True, slots=True)
class Scores:
    brier: float | None
    log_loss: float | None
    reliability: tuple[ReliabilityBin, ...]


@dataclass(frozen=True, slots=True)
class Diagnostics:
    total_pairs: int
    eligible: int
    abstentions: tuple[tuple[RiskReason, int], ...]
    known_labels: int
    unknown_labels: int
    scored_pairs: int
    baseline_only_eligible: int
    candidate: Scores
    pooled: Scores


def _probability(value: float) -> None:
    if type(value) not in (float, int) or not isfinite(value) or not 0 <= value <= 1:
        raise ValueError("invalid probability")


def _scores(pairs: list[tuple[float, int]]) -> Scores:
    bins: list[ReliabilityBin] = []
    for index, (lower, upper) in enumerate(pairwise(BINS)):
        selected = [(p, y) for p, y in pairs if lower <= p and (p < upper or (index == len(BINS) - 2 and p == 1))]
        n = len(selected)
        bins.append(ReliabilityBin(lower, upper, n, sum(p for p, _ in selected) / n if n else None, sum(y for _, y in selected) / n if n else None))
    if not pairs:
        return Scores(None, None, tuple(bins))
    loss = 0.0
    for p, y in pairs:
        clipped = min(1 - EPSILON, max(EPSILON, p))
        loss -= log(clipped if y else 1 - clipped)
    return Scores(sum((p - y) ** 2 for p, y in pairs) / len(pairs), loss / len(pairs), tuple(bins))


def diagnostics(pairs: tuple[tuple[RiskEstimate, int | None], ...]) -> Diagnostics:
    """Compute both scores on the exact same eligible, known-label denominator."""
    if not isinstance(pairs, tuple) or len(pairs) > MAX_PAIRS:
        raise ValueError("invalid bounded evaluation pairs")
    counts = dict.fromkeys(REASONS, 0)
    known = eligible = baseline_only = 0
    candidate: list[tuple[float, int]] = []
    pooled: list[tuple[float, int]] = []
    for estimate, label in pairs:
        if label is not None and (type(label) is not int or label not in (0, 1)):
            raise ValueError("invalid label")
        known += int(label is not None)
        if estimate.pooled_risk is not None:
            _probability(estimate.pooled_risk)
        if estimate.risk is None:
            if estimate.reason not in REASONS:
                raise ValueError("abstention requires known reason")
            assert estimate.reason is not None
            counts[estimate.reason] += 1
            baseline_only += int(estimate.pooled_risk is not None)
            continue
        _probability(estimate.risk)
        if estimate.reason is not None or estimate.pooled_risk is None:
            raise ValueError("inconsistent eligible forecast")
        eligible += 1
        if label is not None:
            candidate.append((estimate.risk, label))
            pooled.append((estimate.pooled_risk, label))
    return Diagnostics(len(pairs), eligible, tuple(counts.items()), known, len(pairs) - known, len(candidate), baseline_only, _scores(candidate), _scores(pooled))
