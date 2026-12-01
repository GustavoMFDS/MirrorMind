"""Two-clock eligibility and separate retrospective labels for fictional maintenance."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Literal

from mirrormind.domains.maintenance.contracts import ASSETS, DAYS, EPOCH, DailyRecord

CALIBRATION_ORIGINS = tuple(range(84, 126, 7))
TEST_ORIGINS = tuple(range(126, 182, 7))
LABEL_CUTOFF = EPOCH + timedelta(days=184)
OriginReason = Literal["origin_record_missing_or_late", "repair_due"]


@dataclass(frozen=True, slots=True)
class OriginState:
    asset_index: int
    origin_day: int
    age_days: int | None
    reason: OriginReason | None


def _origin_boundary(origin_day: int) -> datetime:
    if type(origin_day) is not int or not 1 <= origin_day <= DAYS - 7:
        raise ValueError("invalid seven-day origin")
    return EPOCH + timedelta(days=origin_day)


def _asset(asset_index: int) -> None:
    if type(asset_index) is not int or not 0 <= asset_index < ASSETS:
        raise ValueError("invalid asset index")


def _bounded(records: tuple[DailyRecord, ...]) -> None:
    if not isinstance(records, tuple) or len(records) > ASSETS * DAYS:
        raise ValueError("invalid bounded record collection")


def _index_observed_rows(records: tuple[DailyRecord, ...], cutoff: datetime) -> dict[tuple[int, int], DailyRecord]:
    """Validate available individual rows and unique keys without interpreting transitions."""
    _bounded(records)
    indexed: dict[tuple[int, int], DailyRecord] = {}
    for row in records:
        if not isinstance(row, DailyRecord):
            raise TypeError("expected daily record")
        if row.observed_at > cutoff or row.available_at > cutoff:
            continue
        key = (row.asset_index, row.day_index)
        if key in indexed:
            raise ValueError("duplicate available asset-day")
        # Revalidate the available record, including objects created with model_construct.
        row = DailyRecord.model_validate(row.model_dump())
        indexed[key] = row
    return indexed


def _index_available(records: tuple[DailyRecord, ...], cutoff: datetime) -> dict[tuple[int, int], DailyRecord]:
    """Strict forecast prefix: reject any inconsistent available adjacent state."""
    indexed = _index_observed_rows(records, cutoff)
    for (asset, day), row in indexed.items():
        prior = indexed.get((asset, day - 1))
        if prior is not None and (row.start_age_days != prior.end_age_days or row.repair_due_start != prior.repair_due_next):
            raise ValueError("discontinuous available asset state")
    return indexed


def as_of_records(records: tuple[DailyRecord, ...], origin_day: int) -> tuple[DailyRecord, ...]:
    """Return only published, observed records, in canonical asset/day order."""
    indexed = _index_available(records, _origin_boundary(origin_day))
    return tuple(indexed[key] for key in sorted(indexed))


def origin_state(available: tuple[DailyRecord, ...], asset_index: int, origin_day: int) -> OriginState:
    """Resolve the immediately preceding available row; never fill gaps from later rows."""
    _asset(asset_index)
    indexed = _index_available(available, _origin_boundary(origin_day))
    return _state_from_index(indexed, asset_index, origin_day)


def _state_from_index(indexed: dict[tuple[int, int], DailyRecord], asset_index: int, origin_day: int) -> OriginState:
    last = indexed.get((asset_index, origin_day - 1))
    if last is None:
        return OriginState(asset_index, origin_day, None, "origin_record_missing_or_late")
    if last.repair_due_next:
        return OriginState(asset_index, origin_day, None, "repair_due")
    return OriginState(asset_index, origin_day, last.end_age_days, None)



def origin_states(records: tuple[DailyRecord, ...], origin_day: int) -> tuple[OriginState, ...]:
    """Resolve the whole cohort from one validated as-of index."""
    indexed = _index_available(records, _origin_boundary(origin_day))
    return tuple(_state_from_index(indexed, asset, origin_day) for asset in range(ASSETS))


def target_label(records: tuple[DailyRecord, ...], asset_index: int, origin_day: int) -> int | None:
    """Retrospective label only. Never feed this result or its rows into an as-of fit."""
    _asset(asset_index)
    _origin_boundary(origin_day)
    state = origin_state(records, asset_index, origin_day)
    if state.age_days is None:
        return None
    # Restrict retrospective validation to the target asset and window.
    _bounded(records)
    target = tuple(row for row in records if row.asset_index == asset_index and origin_day <= row.day_index < origin_day + 7)
    indexed = _index_observed_rows(target, LABEL_CUTOFF)
    return _label_from_index(indexed, state)


def _label_from_index(indexed: dict[tuple[int, int], DailyRecord], state: OriginState) -> int | None:
    if state.age_days is None:
        return None
    # Before the first failure, each day must continue the known operating state.
    # A gap or state conflict makes the label unknown; later transitions cannot
    # invalidate a failure already confirmed. Row contracts and unique keys
    # remain mandatory across the target window.
    age = state.age_days
    for day in range(state.origin_day, state.origin_day + 7):
        row = indexed.get((state.asset_index, day))
        if row is None or not row.operating or row.start_age_days != age:
            return None
        if row.failure:
            return 1
        age = row.end_age_days
    return 0


def target_labels(records: tuple[DailyRecord, ...], origin_day: int) -> tuple[int | None, ...]:
    """Batch retrospective labels; never return label rows to the predictor."""
    states = origin_states(records, origin_day)
    target = tuple(row for row in records if origin_day <= row.day_index < origin_day + 7)
    indexed = _index_observed_rows(target, LABEL_CUTOFF)
    return tuple(_label_from_index(indexed, state) for state in states)
