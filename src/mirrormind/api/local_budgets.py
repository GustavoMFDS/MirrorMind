"""Transactional owner and tenant budget ledger for local synthetic jobs only."""
from __future__ import annotations

import json
import re
import sqlite3
from collections.abc import Iterable
from typing import Self

from pydantic import BaseModel, ConfigDict, Field, StrictInt, StrictStr, model_validator

MAX_COUNTER = (1 << 63) - 1
MAX_BUDGET_GENERATION = 2
_VERSION = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,63}$")
COUNTER_FIELDS = (
    "simulation_runs",
    "transitions",
    "model_calls",
    "input_tokens",
    "output_tokens",
    "wall_ms",
)
_RESERVED_COLUMNS = tuple(f"reserved_{field}" for field in COUNTER_FIELDS)
_USED_COLUMNS = tuple(f"used_{field}" for field in COUNTER_FIELDS)

BUDGET_POLICY_TABLE = """CREATE TABLE budget_policy (
    singleton INTEGER PRIMARY KEY CHECK(singleton = 1),
    policy_json TEXT NOT NULL
) STRICT"""

BUDGET_RESERVATIONS_TABLE = """CREATE TABLE budget_reservations (
    job_id TEXT NOT NULL,
    generation INTEGER NOT NULL CHECK(generation BETWEEN 0 AND 2),
    policy_version TEXT NOT NULL,
    status TEXT NOT NULL CHECK(status IN ('reserved','settled','forfeited','released')),
    reserved_simulation_runs INTEGER NOT NULL CHECK(reserved_simulation_runs >= 0),
    reserved_transitions INTEGER NOT NULL CHECK(reserved_transitions >= 0),
    reserved_model_calls INTEGER NOT NULL CHECK(reserved_model_calls >= 0),
    reserved_input_tokens INTEGER NOT NULL CHECK(reserved_input_tokens >= 0),
    reserved_output_tokens INTEGER NOT NULL CHECK(reserved_output_tokens >= 0),
    reserved_wall_ms INTEGER NOT NULL CHECK(reserved_wall_ms >= 0),
    used_simulation_runs INTEGER,
    used_transitions INTEGER,
    used_model_calls INTEGER,
    used_input_tokens INTEGER,
    used_output_tokens INTEGER,
    used_wall_ms INTEGER,
    PRIMARY KEY(job_id, generation),
    CHECK((status = 'reserved' AND used_simulation_runs IS NULL
           AND used_transitions IS NULL AND used_model_calls IS NULL
           AND used_input_tokens IS NULL AND used_output_tokens IS NULL
           AND used_wall_ms IS NULL)
       OR (status <> 'reserved' AND used_simulation_runs IS NOT NULL
           AND used_transitions IS NOT NULL AND used_model_calls IS NOT NULL
           AND used_input_tokens IS NOT NULL AND used_output_tokens IS NOT NULL
           AND used_wall_ms IS NOT NULL)),
    CHECK(status <> 'released' OR (used_simulation_runs = 0
           AND used_transitions = 0 AND used_model_calls = 0
           AND used_input_tokens = 0 AND used_output_tokens = 0
           AND used_wall_ms = 0))
) STRICT"""


class BudgetLimit(ValueError):
    """A local owner or tenant reservation would exceed its supplied policy."""


class LocalBudgetUsage(BaseModel):
    """Strict synthetic resource counters; values are not money or provider bills."""

    model_config = ConfigDict(extra="forbid", frozen=True, strict=True, revalidate_instances="always")
    simulation_runs: StrictInt = Field(ge=0, le=MAX_COUNTER)
    transitions: StrictInt = Field(ge=0, le=MAX_COUNTER)
    model_calls: StrictInt = Field(ge=0, le=MAX_COUNTER)
    input_tokens: StrictInt = Field(ge=0, le=MAX_COUNTER)
    output_tokens: StrictInt = Field(ge=0, le=MAX_COUNTER)
    wall_ms: StrictInt = Field(ge=0, le=MAX_COUNTER)

    def plus(self, other: LocalBudgetUsage) -> LocalBudgetUsage:
        if type(other) is not LocalBudgetUsage:
            raise ValueError("invalid synthetic budget counters")
        values = {name: getattr(self, name) + getattr(other, name) for name in COUNTER_FIELDS}
        return LocalBudgetUsage.model_validate(values)

    def fits_within(self, limit: LocalBudgetUsage) -> bool:
        if type(limit) is not LocalBudgetUsage:
            raise ValueError("invalid synthetic budget limit")
        return all(getattr(self, name) <= getattr(limit, name) for name in COUNTER_FIELDS)


class LocalBudgetPolicy(BaseModel):
    """Explicit immutable local policy; no defaults, calendar reset, or production claim."""

    model_config = ConfigDict(extra="forbid", frozen=True, strict=True, revalidate_instances="always")
    version: StrictStr
    owner_limit: LocalBudgetUsage
    tenant_limit: LocalBudgetUsage

    @model_validator(mode="after")
    def validate_version(self) -> Self:
        if not _VERSION.fullmatch(self.version):
            raise ValueError("invalid local budget policy version")
        return self


def _zero() -> LocalBudgetUsage:
    return LocalBudgetUsage(**{field: 0 for field in COUNTER_FIELDS})


def _canonical_policy(policy: LocalBudgetPolicy) -> str:
    return json.dumps(policy.model_dump(mode="json"), sort_keys=True, separators=(",", ":"))


def install_budget_schema(con: sqlite3.Connection, policy: LocalBudgetPolicy | None) -> None:
    """Create versioned local ledger tables and optionally persist an explicit policy."""
    con.execute(BUDGET_POLICY_TABLE)
    con.execute(BUDGET_RESERVATIONS_TABLE)
    if policy is not None:
        con.execute(
            "INSERT INTO budget_policy(singleton,policy_json) VALUES(1,?)",
            (_canonical_policy(policy),),
        )


def read_budget_policy(con: sqlite3.Connection) -> LocalBudgetPolicy | None:
    rows = con.execute("SELECT singleton,policy_json FROM budget_policy ORDER BY singleton").fetchall()
    if not rows:
        return None
    if len(rows) != 1 or rows[0]["singleton"] != 1 or type(rows[0]["policy_json"]) is not str:
        raise ValueError("invalid persisted local budget policy")
    try:
        policy = LocalBudgetPolicy.model_validate_json(rows[0]["policy_json"])
        if _canonical_policy(policy) != rows[0]["policy_json"]:
            raise ValueError
        return policy
    except (ValueError, TypeError):
        raise ValueError("invalid persisted local budget policy") from None


def _usage_from_row(row: sqlite3.Row, columns: tuple[str, ...]) -> LocalBudgetUsage:
    return LocalBudgetUsage.model_validate({
        field: row[column] for field, column in zip(COUNTER_FIELDS, columns, strict=True)
    })


def _charge_from_row(row: sqlite3.Row) -> LocalBudgetUsage:
    if row["status"] == "reserved" or row["status"] == "forfeited":
        return _usage_from_row(row, _RESERVED_COLUMNS)
    if row["status"] == "settled":
        return _usage_from_row(row, _USED_COLUMNS)
    return _zero()


def _owner(row: sqlite3.Row) -> tuple[str, str, str]:
    return row["issuer"], row["subject"], row["tenant"]


def _charge_totals(
    con: sqlite3.Connection,
    *,
    policy_version: str,
    owner: tuple[str, str, str],
    scope: str,
    exclude: tuple[str, int] | None = None,
) -> LocalBudgetUsage:
    scope_values: tuple[str, ...]
    if scope == "owner":
        clauses = "j.issuer=? AND j.subject=? AND j.tenant=?"
        scope_values = owner
    elif scope == "tenant":
        clauses = "j.issuer=? AND j.tenant=?"
        scope_values = (owner[0], owner[2])
    else:
        raise ValueError("invalid local budget scope")
    rows = con.execute(
        "SELECT r.* FROM budget_reservations r JOIN jobs j ON j.job_id=r.job_id "
        f"WHERE r.policy_version=? AND {clauses}",
        (policy_version, *scope_values),
    ).fetchall()
    total = _zero()
    for row in rows:
        if exclude == (row["job_id"], row["generation"]):
            continue
        total = total.plus(_charge_from_row(row))
    return total


def ensure_budget_capacity(
    con: sqlite3.Connection,
    policy: LocalBudgetPolicy,
    owner: tuple[str, str, str],
    requested: LocalBudgetUsage,
    *,
    exclude: tuple[str, int] | None = None,
) -> None:
    """Check both owner and tenant lifetime caps inside the caller's write transaction."""
    if type(policy) is not LocalBudgetPolicy or type(requested) is not LocalBudgetUsage:
        raise ValueError("invalid local budget reservation")
    owner_total = _charge_totals(
        con, policy_version=policy.version, owner=owner, scope="owner", exclude=exclude
    ).plus(requested)
    tenant_total = _charge_totals(
        con, policy_version=policy.version, owner=owner, scope="tenant", exclude=exclude
    ).plus(requested)
    if (not owner_total.fits_within(policy.owner_limit)
            or not tenant_total.fits_within(policy.tenant_limit)):
        raise BudgetLimit("local synthetic budget exhausted")


def _insert_reservation(
    con: sqlite3.Connection,
    *,
    job_id: str,
    generation: int,
    policy: LocalBudgetPolicy,
    reserved: LocalBudgetUsage,
) -> None:
    columns = ",".join(_RESERVED_COLUMNS)
    placeholders = ",".join("?" for _ in _RESERVED_COLUMNS)
    con.execute(
        "INSERT INTO budget_reservations(job_id,generation,policy_version,status," + columns
        + ") VALUES(?,?,?,'reserved'," + placeholders + ")",
        (job_id, generation, policy.version, *(getattr(reserved, field) for field in COUNTER_FIELDS)),
    )


def reserve_initial_budget(
    con: sqlite3.Connection,
    *,
    job_id: str,
    owner: tuple[str, str, str],
    policy: LocalBudgetPolicy,
    reserved: LocalBudgetUsage,
) -> None:
    ensure_budget_capacity(con, policy, owner, reserved)
    _insert_reservation(
        con, job_id=job_id, generation=0, policy=policy, reserved=reserved
    )


def prepare_attempt_budget(
    con: sqlite3.Connection,
    *,
    job_id: str,
    previous_generation: int,
    generation: int,
    owner: tuple[str, str, str],
    policy: LocalBudgetPolicy,
    reserved: LocalBudgetUsage,
) -> None:
    """Bind first reservation to its claim or reserve a fenced retry atomically."""
    if previous_generation == 0 and generation == 1:
        cursor = con.execute(
            "UPDATE budget_reservations SET generation=1 WHERE job_id=? AND generation=0 "
            "AND policy_version=? AND status='reserved'",
            (job_id, policy.version),
        )
        if cursor.rowcount != 1:
            raise ValueError("missing initial local budget reservation")
        return
    ensure_budget_capacity(con, policy, owner, reserved)
    _insert_reservation(
        con, job_id=job_id, generation=generation, policy=policy, reserved=reserved
    )


def reserve_model_allowance(
    con: sqlite3.Connection,
    *,
    job_id: str,
    generation: int,
    owner: tuple[str, str, str],
    policy: LocalBudgetPolicy,
    additional: LocalBudgetUsage,
) -> LocalBudgetUsage:
    """Extend a live fenced reservation before a synthetic provider call."""
    if (type(additional) is not LocalBudgetUsage or additional.simulation_runs
            or additional.transitions or additional.wall_ms
            or ((additional.input_tokens or additional.output_tokens)
                and not additional.model_calls)):
        raise ValueError("provider allowance may contain only model counters")
    row = con.execute(
        "SELECT * FROM budget_reservations WHERE job_id=? AND generation=?",
        (job_id, generation),
    ).fetchone()
    if (row is None or row["status"] != "reserved"
            or row["policy_version"] != policy.version):
        raise ValueError("missing live local budget reservation")
    current = _usage_from_row(row, _RESERVED_COLUMNS)
    updated = current.plus(additional)
    ensure_budget_capacity(
        con, policy, owner, updated, exclude=(job_id, generation)
    )
    assignments = ",".join(f"{column}=?" for column in _RESERVED_COLUMNS)
    con.execute(
        f"UPDATE budget_reservations SET {assignments} WHERE job_id=? AND generation=? "
        "AND status='reserved'",
        (*(getattr(updated, field) for field in COUNTER_FIELDS), job_id, generation),
    )
    return additional


def settle_budget(
    con: sqlite3.Connection,
    *,
    job_id: str,
    generation: int,
    actual: LocalBudgetUsage,
) -> None:
    row = con.execute(
        "SELECT * FROM budget_reservations WHERE job_id=? AND generation=?",
        (job_id, generation),
    ).fetchone()
    if row is None or row["status"] != "reserved":
        raise ValueError("missing live local budget reservation")
    reserved = _usage_from_row(row, _RESERVED_COLUMNS)
    if not actual.fits_within(reserved):
        raise BudgetLimit("synthetic usage exceeded its reservation")
    assignments = ",".join(f"{column}=?" for column in _USED_COLUMNS)
    con.execute(
        f"UPDATE budget_reservations SET status='settled',{assignments} "
        "WHERE job_id=? AND generation=? AND status='reserved'",
        (*(getattr(actual, field) for field in COUNTER_FIELDS), job_id, generation),
    )


def close_budget_for_transition(
    con: sqlite3.Connection,
    *,
    row: sqlite3.Row,
    next_state: str,
) -> None:
    """Forfeit uncertain running work; release queued work that never started."""
    if row["state"] == "running":
        generation = row["generation"]
        status = "forfeited"
    elif row["state"] == "queued" and row["attempt"] == 0 and next_state in {
        "cancelled", "timed_out", "failed"
    }:
        generation = 0
        status = "released"
    else:
        return
    reservation = con.execute(
        "SELECT * FROM budget_reservations WHERE job_id=? AND generation=?",
        (row["job_id"], generation),
    ).fetchone()
    if reservation is None or reservation["status"] != "reserved":
        return
    reserved = _usage_from_row(reservation, _RESERVED_COLUMNS)
    used = reserved if status == "forfeited" else _zero()
    assignments = ",".join(f"{column}=?" for column in _USED_COLUMNS)
    con.execute(
        f"UPDATE budget_reservations SET status='{status}',{assignments} "
        "WHERE job_id=? AND generation=? AND status='reserved'",
        (*(getattr(used, field) for field in COUNTER_FIELDS), row["job_id"], generation),
    )


def validate_budget_storage(
    con: sqlite3.Connection,
    jobs: Iterable[sqlite3.Row],
) -> LocalBudgetPolicy | None:
    """Validate policy, every fence/status link, counters and aggregate quota totals."""
    policy = read_budget_policy(con)
    job_rows = tuple(jobs)
    job_by_id = {row["job_id"]: row for row in job_rows}
    reservations = con.execute(
        "SELECT r.*,j.issuer,j.subject,j.tenant FROM budget_reservations r "
        "LEFT JOIN jobs j ON j.job_id=r.job_id ORDER BY r.job_id,r.generation"
    ).fetchall()
    if len(reservations) > 64:
        raise ValueError("local budget ledger exceeds its reservation bound")
    if policy is None and reservations:
        raise ValueError("budget reservations lack an explicit policy")

    by_job: dict[str, dict[int, sqlite3.Row]] = {}
    owner_totals: dict[tuple[str, str, str], LocalBudgetUsage] = {}
    tenant_totals: dict[tuple[str, str], LocalBudgetUsage] = {}
    for reservation in reservations:
        job_id = reservation["job_id"]
        job = job_by_id.get(job_id)
        generation = reservation["generation"]
        status = reservation["status"]
        if (job is None or type(generation) is not int
                or not 0 <= generation <= MAX_BUDGET_GENERATION
                or generation in by_job.setdefault(job_id, {})
                or policy is None or reservation["policy_version"] != policy.version
                or status not in {"reserved", "settled", "forfeited", "released"}):
            raise ValueError("invalid persisted local budget reservation")
        reserved = _usage_from_row(reservation, _RESERVED_COLUMNS)
        if status == "reserved":
            if any(reservation[column] is not None for column in _USED_COLUMNS):
                raise ValueError("invalid persisted local budget reservation")
            if not ((job["state"] == "queued" and generation == 0 and job["attempt"] == 0)
                    or (job["state"] == "running" and generation == job["generation"])):
                raise ValueError("local budget reservation is not bound to a live job")
        else:
            used = _usage_from_row(reservation, _USED_COLUMNS)
            if status == "settled":
                if (job["state"] != "succeeded" or generation != job["generation"]
                        or not used.fits_within(reserved)):
                    raise ValueError("invalid settled local budget reservation")
            elif status == "forfeited":
                if (job["state"] not in {"queued", "running", "failed", "cancelled", "timed_out", "succeeded"}
                        or generation > job["generation"]
                        or (job["state"] == "succeeded" and generation == job["generation"])
                        or used != reserved):
                    raise ValueError("invalid forfeited local budget reservation")
            elif (job["state"] not in {"failed", "cancelled", "timed_out"}
                    or generation != 0 or job["attempt"] != 0 or used != _zero()):
                raise ValueError("invalid released local budget reservation")

        by_job[job_id][generation] = reservation
        owner = _owner(reservation)
        tenant = (owner[0], owner[2])
        charge = _charge_from_row(reservation)
        owner_totals[owner] = owner_totals.get(owner, _zero()).plus(charge)
        tenant_totals[tenant] = tenant_totals.get(tenant, _zero()).plus(charge)

    if policy is not None:
        for job in job_rows:
            history = by_job.get(job["job_id"], {})
            expected_generations = ({0} if job["attempt"] == 0
                                    else set(range(1, job["attempt"] + 1)))
            if set(history) != expected_generations:
                raise ValueError("local budget generation history is incomplete")
            if job["state"] == "running":
                active = history.get(job["generation"])
                if active is None or active["status"] != "reserved":
                    raise ValueError("running job lacks a live budget reservation")
            if job["state"] == "succeeded":
                settled = history.get(job["generation"])
                if settled is None or settled["status"] != "settled":
                    raise ValueError("successful job lacks a settled budget reservation")
            if job["attempt"] > 0:
                for generation in range(1, job["attempt"] + 1):
                    if generation not in history:
                        raise ValueError("job budget fence history is incomplete")
        if any(not value.fits_within(policy.owner_limit) for value in owner_totals.values()):
            raise ValueError("persisted owner budget exceeds its policy")
        if any(not value.fits_within(policy.tenant_limit) for value in tenant_totals.values()):
            raise ValueError("persisted tenant budget exceeds its policy")
    return policy
