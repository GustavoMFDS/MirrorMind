"""Bounded deterministic fictional histories. No external inputs or persistence."""
from __future__ import annotations

from datetime import timedelta

from mirrormind.domains.maintenance.contracts import ASSETS, DAYS, EPOCH, DailyRecord, GeneratorKind
from mirrormind.domains.maintenance.innovations import (
    failure_from_draw,
    hazard_ppm,
    history_innovation,
)


def validate_history(records: tuple[DailyRecord, ...], *, assets: int, days: int) -> None:
    """Validate complete canonical asset-major prefixes, separately from as-of fitting."""
    _bounds(assets, days)
    if not isinstance(records, tuple) or len(records) != assets * days:
        raise ValueError("incorrect history size")
    for index, record in enumerate(records):
        asset, day = divmod(index, days)
        if not isinstance(record, DailyRecord) or (record.asset_index, record.day_index) != (asset, day):
            raise ValueError("noncanonical, duplicate or missing asset-day")
        if day:
            previous = records[index - 1]
            if (record.start_age_days != previous.end_age_days
                    or record.repair_due_start != previous.repair_due_next):
                raise ValueError("discontinuous asset state")


def _bounds(assets: int, days: int) -> None:
    if type(assets) is not int or not 1 <= assets <= ASSETS:
        raise ValueError("invalid asset count")
    if type(days) is not int or not 1 <= days <= DAYS:
        raise ValueError("invalid day count")


def generate_history(kind: GeneratorKind, *, assets: int = ASSETS, days: int = DAYS) -> tuple[DailyRecord, ...]:
    """Generate the frozen cohort or a bounded prefix for structural tests."""
    _bounds(assets, days)
    if kind not in ("fixed", "misspecified"):
        raise ValueError("unknown generator")
    records: list[DailyRecord] = []
    for asset in range(assets):
        age = asset % 90
        repair_due = False
        for day in range(days):
            operating = not repair_due
            failure = operating and failure_from_draw(
                history_innovation(kind, asset, day, "failure"), hazard_ppm(kind, asset, age + 1)
            )
            next_age = age + 1 if operating else 0
            boundary = EPOCH + timedelta(days=day + 1)
            delay = history_innovation(kind, asset, day, "delay") % 3
            records.append(DailyRecord(
                asset_index=asset, day_index=day, start_age_days=age, end_age_days=next_age,
                operating=operating, failure=failure, repair_due_start=repair_due,
                repair_due_next=failure, observed_at=boundary,
                available_at=boundary + timedelta(days=delay),
            ))
            age, repair_due = next_age, failure
    result = tuple(records)
    validate_history(result, assets=assets, days=days)
    return result
