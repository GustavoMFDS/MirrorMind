"""Contract and hash-vector tests; no evaluation histories or labels generated."""
from datetime import timedelta

import pytest
from pydantic import ValidationError

from mirrormind.domains.maintenance.contracts import EPOCH, DailyRecord
from mirrormind.domains.maintenance.innovations import (
    failure_from_draw,
    hazard_ppm,
    history_innovation,
)


def record(**updates: object) -> DailyRecord:
    data = {"asset_index": 0, "day_index": 1, "start_age_days": 1, "end_age_days": 2,
                "operating": True, "failure": False, "repair_due_start": False, "repair_due_next": False,
                "observed_at": EPOCH + timedelta(days=2), "available_at": EPOCH + timedelta(days=3)}
    data.update(updates)
    return DailyRecord.model_validate(data)


def test_maintenance_record_clocks_and_immutability() -> None:
    item = record()
    assert item.available_at - item.observed_at == timedelta(days=1)
    with pytest.raises(ValidationError):
        item.operating = False


@pytest.mark.parametrize("updates", [
    {"asset_index": True}, {"day_index": 182}, {"failure": "false"}, {"extra": 1},
    {"end_age_days": 9}, {"failure": True}, {"repair_due_start": True},
    {"observed_at": EPOCH}, {"available_at": EPOCH},
    {"available_at": EPOCH + timedelta(days=5)},
    {"observed_at": (EPOCH + timedelta(days=2)).replace(tzinfo=None)},
])
def test_maintenance_record_rejects_invalid_inputs(updates: dict[str, object]) -> None:
    with pytest.raises(ValidationError):
        record(**updates)


def test_maintenance_repair_reset_and_initial_state() -> None:
    assert record(operating=False, repair_due_start=True, end_age_days=0).end_age_days == 0
    with pytest.raises(ValidationError):
        record(day_index=0, observed_at=EPOCH + timedelta(days=1), start_age_days=1)


def test_maintenance_canonical_hash_vectors() -> None:
    assert history_innovation("fixed", 0, 0, "failure") == 234981363545939784
    assert history_innovation("misspecified", 63, 181, "delay") == 7367936522743640081


def test_maintenance_hazard_boundaries_and_exact_threshold() -> None:
    assert [hazard_ppm("fixed", 0, age) for age in (1, 30, 31, 60, 61, 245)] == [2000, 2000, 8000, 8000, 20000, 20000]
    assert hazard_ppm("misspecified", 1, 245) == 50000
    threshold = 2000 * 2**64 // 1_000_000
    assert failure_from_draw(threshold - 1, 2000)
    assert not failure_from_draw(threshold, 2000)
    assert not failure_from_draw(0, 0)
    assert failure_from_draw(2**64 - 1, 1_000_000)
    with pytest.raises(ValueError):
        failure_from_draw(True, 2000)
