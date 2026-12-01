"""Structural tests only; no calibration or test-phase histories opened."""
from datetime import timedelta
from typing import Literal

import pytest

from mirrormind.domains.maintenance import generator
from mirrormind.domains.maintenance.contracts import EPOCH
from mirrormind.domains.maintenance.generator import generate_history, validate_history


@pytest.mark.parametrize("kind", ["fixed", "misspecified"])
def test_maintenance_prefix_is_deterministic(kind: Literal["fixed", "misspecified"]) -> None:
    short = generate_history(kind, assets=3, days=5)
    long = generate_history(kind, assets=3, days=9)
    assert short == generate_history(kind, assets=3, days=5)
    assert short == tuple(row for row in long if row.day_index < 5)
    assert len(short) == 15
    assert all(row.observed_at == EPOCH + timedelta(days=row.day_index + 1) for row in short)


def test_maintenance_repair_transition_with_controlled_draw(monkeypatch: pytest.MonkeyPatch) -> None:
    def draw(kind: str, asset_index: int, day_index: int, channel: str) -> int:
        return 0 if channel == "delay" or day_index == 0 else 2**64 - 1

    monkeypatch.setattr(generator, "history_innovation", draw)
    first, repair, last = generate_history("fixed", assets=1, days=3)
    assert first.operating and first.failure and first.repair_due_next
    assert not repair.operating and not repair.failure and repair.end_age_days == 0
    assert last.operating and not last.failure and last.start_age_days == 0


def test_maintenance_history_rejects_bad_sequence() -> None:
    records = generate_history("fixed", assets=1, days=3)
    with pytest.raises(ValueError):
        validate_history((records[0], records[0], records[2]), assets=1, days=3)
    with pytest.raises(ValueError):
        validate_history(records[::-1], assets=1, days=3)
    with pytest.raises(ValueError):
        validate_history(records[:-1], assets=1, days=3)
    second = records[1]
    bad = type(second).model_validate({**second.model_dump(), "start_age_days": 10, "end_age_days": 11})
    with pytest.raises(ValueError, match="discontinuous"):
        validate_history((records[0], bad, records[2]), assets=1, days=3)


@pytest.mark.parametrize(("assets", "days"), [(True, 1), (0, 1), (65, 1), (1, False), (1, 0), (1, 183)])
def test_maintenance_generator_rejects_unbounded_inputs(assets: int, days: int) -> None:
    with pytest.raises(ValueError):
        generate_history("fixed", assets=assets, days=days)
