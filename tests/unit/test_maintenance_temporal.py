"""Hand-authored temporal fixtures, independent of experimental outcomes."""
from datetime import timedelta

import pytest

from mirrormind.domains.maintenance.contracts import EPOCH, DailyRecord
from mirrormind.domains.maintenance.temporal import (
    CALIBRATION_ORIGINS,
    LABEL_CUTOFF,
    TEST_ORIGINS,
    as_of_records,
    origin_state,
    target_label,
    target_labels,
)


def day_row(day: int, *, delay: int = 0, failure: bool = False, asset: int = 0) -> DailyRecord:
    boundary = EPOCH + timedelta(days=day + 1)
    return DailyRecord(asset_index=asset, day_index=day, start_age_days=asset + day,
                       end_age_days=asset + day + 1, operating=True, failure=failure,
                       repair_due_start=False, repair_due_next=failure,
                       observed_at=boundary, available_at=boundary + timedelta(days=delay))


def test_maintenance_as_of_excludes_unavailable_events() -> None:
    rows = (day_row(0), day_row(1, delay=2), day_row(2), day_row(3))
    assert as_of_records(rows, 3) == (rows[0], rows[2])
    assert origin_state(rows, 0, 3).age_days == 3
    assert origin_state(rows, 0, 2).reason == "origin_record_missing_or_late"


def test_maintenance_future_mutation_does_not_affect_origin() -> None:
    prefix = (day_row(0), day_row(1))
    first = prefix + (day_row(2, failure=True),)
    second = prefix + (day_row(2), day_row(2))
    assert as_of_records(first, 2) == as_of_records(second, 2) == prefix
    assert origin_state(first, 0, 2) == origin_state(second, 0, 2)


def test_maintenance_as_of_rejects_duplicate_and_discontinuous_available_rows() -> None:
    row = day_row(1)
    with pytest.raises(ValueError, match="duplicate"):
        as_of_records((row, row), 2)
    bad = DailyRecord.model_validate({**row.model_dump(), "start_age_days": 9, "end_age_days": 10})
    with pytest.raises(ValueError, match="discontinuous"):
        as_of_records((day_row(0), bad), 2)


def test_maintenance_origin_repair_due_abstains() -> None:
    assert origin_state((day_row(0, failure=True),), 0, 1).reason == "repair_due"


def test_maintenance_target_requires_complete_window_or_first_failure() -> None:
    rows = tuple(day_row(i) for i in range(8))
    assert target_label(rows, 0, 1) == 0
    assert target_label(rows[:-1], 0, 1) is None
    assert target_label((rows[0], rows[1], day_row(2, failure=True)), 0, 1) == 1
    assert target_label((rows[0], day_row(2, failure=True)), 0, 1) is None
    assert target_label((day_row(0, delay=1), *rows[1:]), 0, 1) is None


def test_maintenance_rolling_origins_use_only_disjoint_future_windows() -> None:
    assert CALIBRATION_ORIGINS == (84, 91, 98, 105, 112, 119)
    assert TEST_ORIGINS == (126, 133, 140, 147, 154, 161, 168, 175)
    origins = CALIBRATION_ORIGINS + TEST_ORIGINS
    windows = [set(range(origin, origin + 7)) for origin in origins]
    assert len(set.union(*windows)) == 7 * len(windows)
    assert LABEL_CUTOFF == EPOCH + timedelta(days=184)


@pytest.mark.parametrize("origin", [True, 0, 176])
def test_maintenance_origin_rejects_invalid_bounds(origin: int) -> None:
    with pytest.raises(ValueError):
        as_of_records((), origin)


def _with_age(row: DailyRecord, age: int) -> DailyRecord:
    return DailyRecord.model_validate({**row.model_dump(), "start_age_days": age,
                                       "end_age_days": age + 1 if row.operating else 0})


@pytest.mark.parametrize("reverse", [False, True])
def test_maintenance_target_conflict_before_failure_is_unknown(reverse: bool) -> None:
    rows = (day_row(0), day_row(1), _with_age(day_row(2, failure=True), 9))
    rows = rows[::-1] if reverse else rows
    assert target_label(rows, 0, 1) is None
    assert target_labels(rows, 1)[0] is None


@pytest.mark.parametrize("reverse", [False, True])
def test_maintenance_target_confirmed_failure_survives_later_conflict(reverse: bool) -> None:
    rows = (day_row(0), day_row(1, failure=True), day_row(2))
    rows = rows[::-1] if reverse else rows
    assert target_label(rows, 0, 1) == 1
    assert target_labels(rows, 1)[0] == 1


def test_maintenance_target_conflicting_asset_does_not_poison_batch() -> None:
    rows = (day_row(0), day_row(1), _with_age(day_row(2, failure=True), 9),
            *(day_row(i, asset=1) for i in range(8)))
    assert target_labels(rows, 1)[:2] == (None, 0)
    assert target_label(rows, 1, 1) == 0


def test_maintenance_target_conflict_without_failure_is_unknown() -> None:
    rows = tuple(_with_age(day_row(i), 9) if i == 3 else day_row(i) for i in range(8))
    assert target_label(rows, 0, 1) is None
    assert target_labels(rows, 1)[0] is None


def test_maintenance_target_still_rejects_duplicates_and_invalid_rows_after_failure() -> None:
    prefix = (day_row(0), day_row(1, failure=True))
    duplicate = prefix + (day_row(2), day_row(2))
    invalid = prefix + (day_row(2).model_copy(update={"end_age_days": 999}),)
    for rows in (duplicate, invalid):
        with pytest.raises(ValueError):
            target_label(rows, 0, 1)
        with pytest.raises(ValueError):
            target_labels(rows, 1)


def test_maintenance_target_origin_boundary_conflict_is_unknown() -> None:
    rows = (day_row(0), _with_age(day_row(1, failure=True), 9))
    assert target_label(rows, 0, 1) is None
    assert target_labels(rows, 1)[0] is None
