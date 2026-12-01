"""Strict daily-record contracts for the frozen synthetic maintenance protocol."""
from __future__ import annotations

from datetime import UTC, datetime, timedelta
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

PROTOCOL_SHA256 = "5fd2856344706014867d51f7f7c238f7b0bef89c2368fba6e4558e0b0f7f7482"
EPOCH = datetime(2020, 1, 1, tzinfo=UTC)
ASSETS = 64
DAYS = 182
MAX_AGE = 245
GeneratorKind = Literal["fixed", "misspecified"]


class DailyRecord(BaseModel):
    """One complete immutable fictional asset-day, with two distinct clocks."""

    model_config = ConfigDict(strict=True, frozen=True, extra="forbid")
    asset_index: int = Field(ge=0, lt=ASSETS)
    day_index: int = Field(ge=0, lt=DAYS)
    start_age_days: int = Field(ge=0, le=MAX_AGE)
    end_age_days: int = Field(ge=0, le=MAX_AGE)
    operating: bool
    failure: bool
    repair_due_start: bool
    repair_due_next: bool
    observed_at: datetime
    available_at: datetime

    @model_validator(mode="after")
    def validate_record(self) -> DailyRecord:
        boundary = EPOCH + timedelta(days=self.day_index + 1)
        for stamp in (self.observed_at, self.available_at):
            if stamp.utcoffset() != timedelta(0):
                raise ValueError("timestamps must be UTC-aware")
        if self.observed_at != boundary:
            raise ValueError("observation must be at day end")
        if self.available_at - boundary not in tuple(timedelta(days=i) for i in range(3)):
            raise ValueError("availability must be 0..2 whole days after observation")
        if self.operating == self.repair_due_start:
            raise ValueError("operating and repair-due states conflict")
        if self.failure and not self.operating:
            raise ValueError("failure requires exposure")
        if self.repair_due_next != self.failure:
            raise ValueError("next-day repair must match failure")
        expected_age = self.start_age_days + 1 if self.operating else 0
        if self.end_age_days != expected_age:
            raise ValueError("invalid age transition")
        if self.day_index == 0 and (self.start_age_days != self.asset_index or self.repair_due_start):
            raise ValueError("invalid initial fictional state")
        return self
