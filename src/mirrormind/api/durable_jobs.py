"""Local synthetic job admission, persistence, fencing and result validation."""
from __future__ import annotations

import json
import os
import re
import sqlite3
import tempfile
import threading
import time
import uuid
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from dataclasses import dataclass
from datetime import date
from hashlib import sha256
from math import ceil, isfinite
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, StrictInt, model_validator

from mirrormind.core.decision_trace import DecisionTraceV2
from mirrormind.domains.retail.policy_simulation import HORIZON_DAYS, POLICY_IDS
from mirrormind.domains.retail.synthetic_decision_workflow import (
    WORKFLOW_SCHEMA_VERSION,
    SyntheticDecisionWorkflowRequest,
    _canonical_json_sha256,
    _decision_identity_sha256,
    _versioned_artifact_digests,
)

from .auth import AuthenticatedPrincipal
from .local_budgets import (
    BUDGET_POLICY_TABLE,
    BUDGET_RESERVATIONS_TABLE,
    BudgetLimit,
    LocalBudgetPolicy,
    LocalBudgetUsage,
    close_budget_for_transition,
    install_budget_schema,
    prepare_attempt_budget,
    reserve_initial_budget,
    reserve_model_allowance,
    settle_budget,
    validate_budget_storage,
)
from .resource_authorization import ResourceAuthorizer, ResourceDenied, ResourceGrant

MAX_JOBS = 32
MAX_OWNER_JOBS = 8
DEADLINE_MS = 120_000
MAX_INPUT_BYTES = 4096
SCHEMA_VERSION = 4
MAX_RESULT_BYTES = 262_144
MAX_BACKUP_BYTES = MAX_JOBS * (MAX_INPUT_BYTES + MAX_RESULT_BYTES + 16_384) + 1_048_576
BACKUP_TIMEOUT_SECONDS = 2.0
LEASE_MS = 45_000
EXECUTION_MS = 30_000
MAX_ATTEMPTS = 2
_MAX_CLOCK = 253402300799999
FailureCode = Literal[
    "authority_denied", "attempts_exhausted", "worker_failed", "invalid_output",
    "invalid_usage", "budget_exhausted",
]
_KEY = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]{0,127}")
_ID = re.compile(r"[0-9a-f]{32}")
_KIND: Literal["retail.synthetic_decision.v1"] = "retail.synthetic_decision.v1"
_DEMAND_SCENARIO_COUNT = 3
_TABLE = """CREATE TABLE jobs (
    job_id TEXT PRIMARY KEY NOT NULL,
    issuer TEXT NOT NULL, subject TEXT NOT NULL, tenant TEXT NOT NULL,
    kind TEXT NOT NULL CHECK(kind = 'retail.synthetic_decision.v1'),
    idem TEXT NOT NULL, input_json TEXT NOT NULL, input_sha256 TEXT NOT NULL,
    created_ms INTEGER NOT NULL, deadline_ms INTEGER NOT NULL,
    state TEXT NOT NULL CHECK(state IN ('queued','running','cancelled','timed_out','failed','succeeded')),
    attempt INTEGER NOT NULL DEFAULT 0 CHECK(attempt BETWEEN 0 AND 2),
    generation INTEGER NOT NULL DEFAULT 0 CHECK(generation = attempt),
    started_ms INTEGER, lease_until_ms INTEGER,
    result_json TEXT, result_sha256 TEXT,
    failure_code TEXT CHECK(failure_code IN ('authority_denied','attempts_exhausted','worker_failed','invalid_output','invalid_usage','budget_exhausted')),
    CHECK((state = 'succeeded' AND attempt > 0 AND result_json IS NOT NULL AND result_sha256 IS NOT NULL)
          OR (state <> 'succeeded' AND result_json IS NULL AND result_sha256 IS NULL)),
    CHECK((state = 'running' AND attempt > 0 AND started_ms IS NOT NULL AND lease_until_ms IS NOT NULL)
          OR (state <> 'running' AND started_ms IS NULL AND lease_until_ms IS NULL)),
    CHECK((state = 'failed' AND failure_code IS NOT NULL) OR (state <> 'failed' AND failure_code IS NULL)),
    UNIQUE(issuer, subject, tenant, kind, idem),
    CHECK(deadline_ms = created_ms + 120000)
) STRICT"""
_SCHEMA_V3_TABLE = """CREATE TABLE jobs (
    job_id TEXT PRIMARY KEY NOT NULL,
    issuer TEXT NOT NULL, subject TEXT NOT NULL, tenant TEXT NOT NULL,
    kind TEXT NOT NULL CHECK(kind = 'retail.synthetic_decision.v1'),
    idem TEXT NOT NULL, input_json TEXT NOT NULL, input_sha256 TEXT NOT NULL,
    created_ms INTEGER NOT NULL, deadline_ms INTEGER NOT NULL,
    state TEXT NOT NULL CHECK(state IN ('queued','running','cancelled','timed_out','failed','succeeded')),
    attempt INTEGER NOT NULL DEFAULT 0 CHECK(attempt BETWEEN 0 AND 2),
    generation INTEGER NOT NULL DEFAULT 0 CHECK(generation = attempt),
    started_ms INTEGER, lease_until_ms INTEGER,
    result_json TEXT, result_sha256 TEXT,
    failure_code TEXT CHECK(failure_code IN ('authority_denied','attempts_exhausted','worker_failed','invalid_output')),
    CHECK((state = 'succeeded' AND attempt > 0 AND result_json IS NOT NULL AND result_sha256 IS NOT NULL)
          OR (state <> 'succeeded' AND result_json IS NULL AND result_sha256 IS NULL)),
    CHECK((state = 'running' AND attempt > 0 AND started_ms IS NOT NULL AND lease_until_ms IS NOT NULL)
          OR (state <> 'running' AND started_ms IS NULL AND lease_until_ms IS NULL)),
    CHECK((state = 'failed' AND failure_code IS NOT NULL) OR (state <> 'failed' AND failure_code IS NULL)),
    UNIQUE(issuer, subject, tenant, kind, idem),
    CHECK(deadline_ms = created_ms + 120000)
) STRICT"""


class JobConflict(ValueError):
    """Same owner/key with a different normalized input."""


class JobLimit(ValueError):
    """Storage quota reached; never evict silently."""


class JobInput(BaseModel):
    """Narrow fixed fictional workload; not a generic worker specification."""

    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)
    schema_version: Literal["mirrormind.job_input.v1"] = "mirrormind.job_input.v1"
    kind: Literal["retail.synthetic_decision.v1"] = _KIND
    as_of: date
    replications: StrictInt = Field(ge=1, le=3)
    seed: StrictInt = Field(ge=0, le=(1 << 32) - 1 - 250)

    def workflow_request(self) -> SyntheticDecisionWorkflowRequest:
        return SyntheticDecisionWorkflowRequest(as_of=self.as_of, replications=self.replications,
                                                seed=self.seed)


class JobReceipt(BaseModel):
    """Minimized owner-visible status; no claims, identity or idempotency key."""

    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)
    schema_version: Literal["mirrormind.job_receipt.v1"] = "mirrormind.job_receipt.v1"
    job_id: str
    state: Literal["queued", "running", "cancelled", "timed_out", "failed", "succeeded"]
    attempt: StrictInt = Field(ge=0, le=MAX_ATTEMPTS)
    generation: StrictInt = Field(ge=0, le=MAX_ATTEMPTS)
    failure_code: FailureCode | None = None
    result_sha256: str | None = None
    input_sha256: str
    created_ms: int
    deadline_ms: int
    action_authorized: Literal[False] = False
    writes_performed: Literal[False] = False


class JobResult(BaseModel):
    """Versioned, validated fictional workflow result bound to one fenced job."""

    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)
    schema_version: Literal["mirrormind.job_result.v1"] = "mirrormind.job_result.v1"
    job_id: str
    generation: StrictInt = Field(ge=1, le=MAX_ATTEMPTS)
    input_sha256: str
    workflow: dict[str, object]
    result_sha256: str
    action_authorized: Literal[False] = False
    writes_performed: Literal[False] = False


class JobHealthSnapshot(BaseModel):
    """Internal aggregate health only; no owner or job identifier is exposed."""

    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)
    schema_version: Literal["mirrormind.local_job_health.v1"] = (
        "mirrormind.local_job_health.v1"
    )
    database_schema_version: StrictInt = Field(ge=SCHEMA_VERSION, le=SCHEMA_VERSION)
    schema_status: Literal["supported"] = "supported"
    queued: StrictInt = Field(ge=0, le=MAX_JOBS)
    running: StrictInt = Field(ge=0, le=MAX_JOBS)
    cancelled: StrictInt = Field(ge=0, le=MAX_JOBS)
    timed_out: StrictInt = Field(ge=0, le=MAX_JOBS)
    failed: StrictInt = Field(ge=0, le=MAX_JOBS)
    succeeded: StrictInt = Field(ge=0, le=MAX_JOBS)
    total: StrictInt = Field(ge=0, le=MAX_JOBS)

    @model_validator(mode="after")
    def totals_match_states(self) -> JobHealthSnapshot:
        if self.total != sum((self.queued, self.running, self.cancelled,
                              self.timed_out, self.failed, self.succeeded)):
            raise ValueError("job health totals must match state counts")
        return self


class JobBackupReceipt(BaseModel):
    """Non-identifying receipt for a validated local SQLite snapshot."""

    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)
    schema_version: Literal["mirrormind.local_job_backup.v1"] = (
        "mirrormind.local_job_backup.v1"
    )
    database_schema_version: StrictInt = Field(ge=SCHEMA_VERSION, le=SCHEMA_VERSION)
    job_count: StrictInt = Field(ge=0, le=MAX_JOBS)
    database_sha256: str = Field(pattern=r"^[0-9a-f]{64}$")


_WORKFLOW_FIELDS = frozenset(["action_authorized", "artifact_digests", "as_of", "decision_identity_sha256", "decision_status", "evaluation", "forecast", "forecast_evidence_receipt", "human_review", "ingestion_authorized", "schema_version", "simulation", "source_forecast_eligible", "source_status", "status", "trace", "trace_sha256", "uncertainty", "workflow_result_sha256", "worldkernel_execution", "writes_performed"])


def _json_bytes(value: object) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False,
                      allow_nan=False).encode("utf-8")


def _validate_workflow(output: object, request: JobInput) -> dict[str, object]:
    # The child is fixed trusted code; digests detect corruption, not hostile forgery.
    if type(output) is not dict or len(_json_bytes(output)) > MAX_RESULT_BYTES:
        raise ValueError("invalid workflow result")
    normalized: dict[str, object] = json.loads(_json_bytes(output))
    status = normalized.get("status")
    abstained = status == "abstained_required_history_unavailable"
    if status not in ("synthetic_comparison_ready_experimental", "abstained_required_history_unavailable"):
        raise ValueError("invalid workflow status")
    if set(normalized) != (_WORKFLOW_FIELDS | {"abstention"} if abstained else _WORKFLOW_FIELDS):
        raise ValueError("invalid workflow fields")
    if (normalized["schema_version"] != WORKFLOW_SCHEMA_VERSION or normalized["as_of"] != request.as_of.isoformat()
            or normalized["source_status"] != "fictional_fixture_not_authenticated_or_authorized"
            or normalized["decision_status"] != "comparison_only_no_policy_selection_or_authorization"
            or normalized["worldkernel_execution"] != "worldkernel_not_invoked"
            or normalized["human_review"] != "not_requested"
            or any(normalized[k] is not False for k in ("action_authorized", "writes_performed",
                                                   "ingestion_authorized", "source_forecast_eligible"))):
        raise ValueError("invalid workflow authority or identity")
    unsigned = dict(normalized)
    digest = unsigned.pop("workflow_result_sha256")
    if digest != _canonical_json_sha256(unsigned):
        raise ValueError("workflow digest mismatch")
    artifacts = _versioned_artifact_digests(normalized)
    if normalized["artifact_digests"] != artifacts:
        raise ValueError("artifact digest mismatch")
    simulation = normalized["simulation"]
    if not isinstance(simulation, dict):
        raise TypeError("invalid simulation")
    parity = {"reference_simulator_invoked": False, "status": "not_run", "result_sha256": None}
    if simulation.get("reference_parity") != parity:
        raise ValueError("unexpected reference engine")
    if abstained:
        abstention = normalized["abstention"]
        if (not isinstance(abstention, dict)
                or abstention.get("reason") != "seven_consecutive_published_days_are_required"
                or normalized["forecast"] != {"status": "not_run_due_to_incomplete_history",
                    "model": "seasonal_naive_lag7", "horizon_days": 28}
                or any(normalized[k] is not None for k in ("trace", "trace_sha256", "decision_identity_sha256"))
                or simulation != {"status": "not_run_due_to_forecast_abstention",
                    "policy_test_double_invoked": False, "policy_test_double_result_selected": False,
                    "selected_result_source": None, "reference_parity": parity}):
            raise ValueError("invalid abstention")
    else:
        identity = _decision_identity_sha256(request.workflow_request(), artifacts)
        trace = DecisionTraceV2.model_validate(normalized["trace"])
        comparison = simulation.get("result")
        if (normalized["decision_identity_sha256"] != identity or normalized["trace_sha256"] != trace.result_sha256
                or trace.decision_ref != "decision-retail-synthetic-" + identity
                or trace.human_review.status != "not_requested"
                or simulation.get("selected_result_source") != "policy_test_double"
                or simulation.get("policy_test_double_invoked") is not True
                or simulation.get("policy_test_double_result_selected") is not True
                or simulation.get("status") != "experimental_local_test_double_only"
                or not isinstance(comparison, dict)
                or comparison.get("schema_version") != "mirrormind.retail.policy_comparison.v1"
                or comparison.get("engine_execution") != "worldkernel_not_invoked"
                or comparison.get("engine_contract_ref") != "mirrormind.local.retail_policy_test_double.v1"
                or comparison.get("decision_status") != "comparison_only_no_policy_selection_or_authorization"
                or type(comparison.get("seed")) is not int or comparison["seed"] != request.seed
                or type(comparison.get("replications")) is not int or comparison["replications"] != request.replications):
            raise ValueError("invalid workflow trace or request binding")
    return dict(normalized)


def _result_payload(job_id: str, generation: int, request: JobInput, output: object) -> JobResult:
    workflow = _validate_workflow(output, request)
    payload = {"schema_version": "mirrormind.job_result.v1", "job_id": job_id,
               "generation": generation, "input_sha256": _digest(_canonical(request)),
               "workflow": workflow, "action_authorized": False, "writes_performed": False}
    result = JobResult.model_validate({**payload, "result_sha256": sha256(_json_bytes(payload)).hexdigest()})
    if len(_json_bytes(result.model_dump(mode="json"))) > MAX_RESULT_BYTES:
        raise ValueError("job result exceeds limit")
    return result


def _stored_result(row: sqlite3.Row, request: JobInput) -> JobResult:
    raw = row["result_json"]
    if type(raw) is not str or len(raw.encode("utf-8")) > MAX_RESULT_BYTES:
        raise ValueError("invalid persisted result")
    result = JobResult.model_validate_json(raw)
    expected = _result_payload(row["job_id"], row["generation"], request, result.workflow)
    if (result != expected or result.result_sha256 != row["result_sha256"]
            or _json_bytes(expected.model_dump(mode="json")) != raw.encode("utf-8")):
        raise ValueError("persisted result mismatch")
    return result


class DispatchGrant(BaseModel):
    """Fresh operator-owned fictional execution permission, never stored in a job."""

    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)
    issuer: str
    subject: str
    tenant_id: str
    kind: Literal["retail.synthetic_decision.v1"] = _KIND
    issued_ms: StrictInt = Field(ge=0, le=_MAX_CLOCK)
    expires_ms: StrictInt = Field(ge=0, le=_MAX_CLOCK)

    @model_validator(mode="after")
    def _validate_grant(self) -> DispatchGrant:
        ResourceGrant(issuer=self.issuer, subject=self.subject, tenant_id=self.tenant_id,
                      fixture_principal_id="dispatch-validation")
        if not 0 < self.expires_ms - self.issued_ms <= EXECUTION_MS:
            raise ValueError("invalid execution grant lifetime")
        return self


class DispatchSnapshot(BaseModel):
    """Bounded exact-owner local allowlist; removal denies subsequent checks."""

    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)
    grants: tuple[DispatchGrant, ...] = Field(max_length=64)

    @model_validator(mode="after")
    def _unique(self) -> DispatchSnapshot:
        if len({(g.issuer, g.subject, g.tenant_id, g.kind) for g in self.grants}) != len(self.grants):
            raise ValueError("duplicate dispatch grant")
        return self


@dataclass(frozen=True, slots=True)
class _Claim:
    """Internal fenced reservation; does not launch or authorize a process by itself."""

    job_id: str
    attempt: int
    generation: int
    started_ms: int
    lease_until_ms: int
    input_sha256: str
    request: JobInput



def _canonical(request: JobInput) -> str:
    if type(request) is not JobInput:
        raise ValueError("invalid job input")
    request = JobInput.model_validate(request.model_dump(mode="python"))
    request.workflow_request()
    payload = json.dumps(request.model_dump(mode="json"), sort_keys=True, separators=(",", ":"),
                         allow_nan=False)
    if len(payload.encode("utf-8")) > MAX_INPUT_BYTES:
        raise ValueError("job input exceeds limit")
    return payload


def _digest(payload: str) -> str:
    return sha256(payload.encode("utf-8")).hexdigest()


def _job_budget_reservation(request: JobInput) -> LocalBudgetUsage:
    """Reserve the fixed retail experiment's reviewed run and step counts."""
    simulation_runs = request.replications * len(POLICY_IDS) * _DEMAND_SCENARIO_COUNT
    return LocalBudgetUsage(
        simulation_runs=simulation_runs,
        transitions=simulation_runs * HORIZON_DAYS,
        model_calls=0,
        input_tokens=0,
        output_tokens=0,
        wall_ms=EXECUTION_MS,
    )


def _job_budget_actual(
    request: JobInput,
    *,
    wall_ms: int,
    model_usage: LocalBudgetUsage,
) -> LocalBudgetUsage:
    reserved_compute = _job_budget_reservation(request)
    return LocalBudgetUsage(
        simulation_runs=reserved_compute.simulation_runs,
        transitions=reserved_compute.transitions,
        model_calls=model_usage.model_calls,
        input_tokens=model_usage.input_tokens,
        output_tokens=model_usage.output_tokens,
        wall_ms=wall_ms,
    )


def _receipt(row: sqlite3.Row) -> JobReceipt:
    try:
        payload = row["input_json"]
        if type(payload) is not str or len(payload.encode("utf-8")) > MAX_INPUT_BYTES:
            raise ValueError
        request = JobInput.model_validate_json(payload)
        if _canonical(request) != payload or _digest(payload) != row["input_sha256"]:
            raise ValueError
        if not _ID.fullmatch(row["job_id"]) or row["kind"] != _KIND:
            raise ValueError
        if type(row["idem"]) is not str or not _KEY.fullmatch(row["idem"]):
            raise ValueError
        ResourceGrant(
            issuer=row["issuer"],
            subject=row["subject"],
            tenant_id=row["tenant"],
            fixture_principal_id="persisted-job-validation",
        )
        if not 0 <= row["created_ms"] <= row["deadline_ms"] <= 253402300799999:
            raise ValueError
        if row["deadline_ms"] != row["created_ms"] + DEADLINE_MS:
            raise ValueError
        receipt = JobReceipt(job_id=row["job_id"], state=row["state"], input_sha256=row["input_sha256"],
                             created_ms=row["created_ms"], deadline_ms=row["deadline_ms"],
                             attempt=row["attempt"], generation=row["generation"], failure_code=row["failure_code"],
                             result_sha256=row["result_sha256"])
        if receipt.generation != receipt.attempt or (receipt.state == "failed") != (receipt.failure_code is not None):
            raise ValueError
        if receipt.state == "running":
            if (receipt.attempt == 0 or type(row["started_ms"]) is not int
                    or type(row["lease_until_ms"]) is not int
                    or not receipt.created_ms <= row["started_ms"] < row["lease_until_ms"] <= receipt.deadline_ms
                    or row["lease_until_ms"] != min(row["started_ms"] + LEASE_MS, receipt.deadline_ms)):
                raise ValueError
        elif row["started_ms"] is not None or row["lease_until_ms"] is not None:
            raise ValueError
        if receipt.state == "succeeded":
            if receipt.attempt == 0:
                raise ValueError
            _stored_result(row, request)
        elif row["result_json"] is not None or receipt.result_sha256 is not None:
            raise ValueError
        if receipt.state == "queued" and receipt.attempt >= MAX_ATTEMPTS:
            raise ValueError
        return receipt
    except (ValueError, TypeError, KeyError, IndexError):
        raise ValueError("invalid persisted job") from None


def _local_database_path(path: Path, *, must_exist: bool) -> bool:
    if (not isinstance(path, Path) or not path.is_absolute() or path.is_symlink()
            or not path.parent.is_dir() or path.parent.resolve() != path.parent):
        return False
    if os.name == "nt" and path.drive.startswith("\\\\"):
        return False
    if must_exist:
        return path.is_file()
    return not path.exists()


def _validate_job_schema(con: sqlite3.Connection) -> None:
    version = con.execute("PRAGMA user_version").fetchone()[0]
    schema = con.execute(
        "SELECT type,name,sql FROM sqlite_schema WHERE name NOT LIKE 'sqlite_%' ORDER BY name"
    ).fetchall()
    expected = (
        ("table", "budget_policy", BUDGET_POLICY_TABLE),
        ("table", "budget_reservations", BUDGET_RESERVATIONS_TABLE),
        ("table", "jobs", _TABLE),
    )
    if version != SCHEMA_VERSION or tuple(tuple(row) for row in schema) != expected:
        raise ValueError("unsupported or corrupt local job database")


def _validate_job_collection(rows: list[sqlite3.Row]) -> int:
    """Check canonical row contracts, quotas, idempotency and global execution count."""
    if len(rows) > MAX_JOBS:
        raise ValueError("local job database exceeds its row limit")

    owner_counts: dict[tuple[str, str, str], int] = {}
    idempotency_keys: set[tuple[str, str, str, str, str]] = set()
    running_count = 0
    for row in rows:
        receipt = _receipt(row)
        owner = (row["issuer"], row["subject"], row["tenant"])
        owner_counts[owner] = owner_counts.get(owner, 0) + 1
        if owner_counts[owner] > MAX_OWNER_JOBS:
            raise ValueError("local job database exceeds owner quota")
        key = (*owner, row["kind"], row["idem"])
        if key in idempotency_keys:
            raise ValueError("duplicate persisted idempotency key")
        idempotency_keys.add(key)
        running_count += int(receipt.state == "running")
    if running_count > 1:
        raise ValueError("local job database exceeds running job limit")
    return len(rows)


def _validate_job_rows(con: sqlite3.Connection) -> tuple[int, LocalBudgetPolicy | None]:
    """Validate every canonical row, collection invariant and budget reservation."""
    rows = con.execute(
        "SELECT * FROM jobs ORDER BY created_ms,job_id LIMIT ?", (MAX_JOBS + 1,)
    ).fetchall()
    count = _validate_job_collection(rows)
    policy = validate_budget_storage(con, rows)
    return count, policy


def _connect_job_database_readonly(path: Path, *, timeout: float = 0.25) -> sqlite3.Connection:
    con = sqlite3.connect(
        path.as_uri() + "?mode=ro", uri=True, timeout=timeout, isolation_level=None
    )
    con.setlimit(sqlite3.SQLITE_LIMIT_LENGTH, 1_048_576)
    con.row_factory = sqlite3.Row
    con.execute("PRAGMA trusted_schema=OFF")
    return con


_NO_EXPECTED_POLICY = object()


def _validate_job_database(
    path: Path,
    *,
    expected_budget_policy: LocalBudgetPolicy | None | object = _NO_EXPECTED_POLICY,
) -> int:
    """Check exact schema, SQLite integrity and every semantic invariant."""
    if (not _local_database_path(path, must_exist=True)
            or path.stat().st_size > MAX_BACKUP_BYTES):
        raise ValueError("invalid local job database")
    try:
        con = _connect_job_database_readonly(path)
    except sqlite3.DatabaseError:
        raise ValueError("invalid local job database") from None
    try:
        con.execute("BEGIN")
        _validate_job_schema(con)
        integrity = con.execute("PRAGMA integrity_check").fetchone()[0]
        if integrity != "ok":
            raise ValueError("unsupported or corrupt local job database")
        count, policy = _validate_job_rows(con)
        if expected_budget_policy is not _NO_EXPECTED_POLICY and policy != expected_budget_policy:
            raise ValueError("local budget policy does not match the persisted store")
        con.commit()
        return count
    except sqlite3.DatabaseError:
        con.rollback()
        raise ValueError("invalid local job database") from None
    except BaseException:
        con.rollback()
        raise
    finally:
        con.close()


def _database_sha256(path: Path) -> str:
    digest = sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(65_536), b""):
            digest.update(block)
    return digest.hexdigest()


def _copy_job_database(
    source: Path,
    destination: Path,
    *,
    expected_budget_policy: LocalBudgetPolicy | None | object = _NO_EXPECTED_POLICY,
) -> JobBackupReceipt:
    if (not _local_database_path(source, must_exist=True)
            or source.stat().st_size > MAX_BACKUP_BYTES):
        raise ValueError("invalid local job database path")
    if destination.exists():
        raise ValueError("backup destination already exists")
    if (not _local_database_path(destination, must_exist=False)
            or source.resolve() == destination.resolve()):
        raise ValueError("invalid local job database path")
    temp_fd, temp_name = tempfile.mkstemp(
        prefix=".mirrormind-job-copy-", suffix=".sqlite", dir=destination.parent
    )
    os.close(temp_fd)
    temp_path = Path(temp_name)
    deadline = time.monotonic() + BACKUP_TIMEOUT_SECONDS
    source_con: sqlite3.Connection | None = None
    target_con: sqlite3.Connection | None = None
    try:
        try:
            source_con = _connect_job_database_readonly(source, timeout=0.1)
            target_con = sqlite3.connect(
                temp_path.as_uri() + "?mode=rw", uri=True, timeout=0.1, isolation_level=None
            )
            source_con.execute("BEGIN")
            _validate_job_schema(source_con)
            if source_con.execute("PRAGMA integrity_check").fetchone()[0] != "ok":
                raise ValueError("unsupported or corrupt local job database")
            _count, source_policy = _validate_job_rows(source_con)
            if (expected_budget_policy is not _NO_EXPECTED_POLICY
                    and source_policy != expected_budget_policy):
                raise ValueError("local budget policy does not match the persisted store")

            def check_backup_deadline(_status: int, _remaining: int, _total: int) -> None:
                if time.monotonic() >= deadline:
                    raise TimeoutError("local job backup deadline exceeded")

            source_con.backup(
                target_con, pages=256, progress=check_backup_deadline, sleep=0.01
            )
            if time.monotonic() >= deadline:
                raise TimeoutError("local job backup deadline exceeded")
        except TimeoutError:
            raise ValueError("local job database backup timed out") from None
        except sqlite3.OperationalError as exc:
            if getattr(exc, "sqlite_errorcode", None) in {
                sqlite3.SQLITE_BUSY, sqlite3.SQLITE_LOCKED,
            } or "locked" in str(exc).lower() or "busy" in str(exc).lower():
                raise ValueError("local job database backup timed out") from None
            raise ValueError("invalid local job database") from None
        except sqlite3.DatabaseError:
            raise ValueError("invalid local job database") from None
        finally:
            if target_con is not None:
                target_con.close()
            if source_con is not None:
                source_con.close()

        count = _validate_job_database(
            temp_path, expected_budget_policy=expected_budget_policy
        )
        if time.monotonic() >= deadline:
            raise ValueError("local job database backup timed out")
        receipt = JobBackupReceipt(
            database_schema_version=SCHEMA_VERSION,
            job_count=count,
            database_sha256=_database_sha256(temp_path),
        )
        try:
            # Hard-link installation is atomic and fails if destination appeared meanwhile.
            os.link(temp_path, destination)
        except FileExistsError:
            raise ValueError("backup destination already exists") from None
        except OSError:
            raise ValueError("backup destination could not be installed") from None
        return receipt
    finally:
        try:
            temp_path.unlink(missing_ok=True)
        except OSError:
            pass


def _migrate_v3_job_database(source: Path, destination: Path) -> None:
    """Copy a valid schema-3 store to schema 4 without changing the source file."""
    if (not _local_database_path(source, must_exist=True)
            or source.stat().st_size > MAX_BACKUP_BYTES):
        raise ValueError("invalid local job database path")
    if destination.exists():
        raise ValueError("migration destination already exists")
    if not _local_database_path(destination, must_exist=False):
        raise ValueError("invalid local job database path")
    temp_fd, temp_name = tempfile.mkstemp(
        prefix=".mirrormind-job-migration-", suffix=".sqlite", dir=destination.parent
    )
    os.close(temp_fd)
    temp_path = Path(temp_name)
    deadline = time.monotonic() + BACKUP_TIMEOUT_SECONDS
    source_con: sqlite3.Connection | None = None
    target_con: sqlite3.Connection | None = None
    try:
        try:
            source_con = _connect_job_database_readonly(source, timeout=0.1)
            source_con.execute("BEGIN")
            version = source_con.execute("PRAGMA user_version").fetchone()[0]
            schema = source_con.execute(
                "SELECT type,name,sql FROM sqlite_schema WHERE name NOT LIKE 'sqlite_%'"
            ).fetchall()
            if version != 3 or len(schema) != 1 or tuple(schema[0]) != (
                "table", "jobs", _SCHEMA_V3_TABLE,
            ):
                raise ValueError("unsupported or corrupt schema-3 local job database")
            if source_con.execute("PRAGMA integrity_check").fetchone()[0] != "ok":
                raise ValueError("unsupported or corrupt schema-3 local job database")
            rows = source_con.execute(
                "SELECT * FROM jobs ORDER BY created_ms,job_id LIMIT ?", (MAX_JOBS + 1,)
            ).fetchall()
            _validate_job_collection(rows)
            target_con = sqlite3.connect(
                temp_path.as_uri() + "?mode=rw", uri=True, timeout=0.1, isolation_level=None
            )

            def check_migration_deadline(_status: int, _remaining: int, _total: int) -> None:
                if time.monotonic() >= deadline:
                    raise TimeoutError("local job migration deadline exceeded")

            source_con.backup(
                target_con, pages=256, progress=check_migration_deadline, sleep=0.01
            )
            if time.monotonic() >= deadline:
                raise TimeoutError("local job migration deadline exceeded")
            target_con.execute("BEGIN IMMEDIATE")
            target_con.execute("ALTER TABLE jobs RENAME TO jobs_legacy_v3")
            target_con.execute(_TABLE)
            target_con.execute("INSERT INTO jobs SELECT * FROM jobs_legacy_v3")
            target_con.execute("DROP TABLE jobs_legacy_v3")
            install_budget_schema(target_con, None)
            target_con.execute(f"PRAGMA user_version={SCHEMA_VERSION}")
            target_con.commit()
        except TimeoutError:
            raise ValueError("local job schema migration timed out") from None
        except sqlite3.OperationalError as exc:
            if getattr(exc, "sqlite_errorcode", None) in {
                sqlite3.SQLITE_BUSY, sqlite3.SQLITE_LOCKED,
            } or "locked" in str(exc).lower() or "busy" in str(exc).lower():
                raise ValueError("local job schema migration timed out") from None
            raise ValueError("invalid local job schema migration source") from None
        except sqlite3.DatabaseError:
            raise ValueError("invalid local job schema migration source") from None
        finally:
            if target_con is not None:
                target_con.close()
            if source_con is not None:
                source_con.close()

        _validate_job_database(temp_path, expected_budget_policy=None)
        if time.monotonic() >= deadline:
            raise ValueError("local job schema migration timed out")
        try:
            os.link(temp_path, destination)
        except FileExistsError:
            raise ValueError("migration destination already exists") from None
        except OSError:
            raise ValueError("migration destination could not be installed") from None
    finally:
        try:
            temp_path.unlink(missing_ok=True)
        except OSError:
            pass


class JobStore:
    """Local SQLite state, owner admission, quota accounting and fenced job transitions.

    `LocalJobSupervisor` owns process creation. Current grants are rechecked at
    each owner operation; persisted identity and a claim alone are not execution
    authority.
    """

    def __init__(self, path: Path, authority: ResourceAuthorizer, *, create: bool = False,
                 clock: Callable[[], int] | None = None,
                 budget_policy: LocalBudgetPolicy | None = None) -> None:
        if (not isinstance(path, Path) or not path.is_absolute() or path.is_symlink()
                or not path.parent.is_dir() or path.parent.resolve() != path.parent
                or type(authority) is not ResourceAuthorizer
                or (budget_policy is not None and type(budget_policy) is not LocalBudgetPolicy)):
            raise ValueError("invalid local job store configuration")
        self._path = path
        self._authority = authority
        self._budget_policy = budget_policy
        self._clock = clock if clock is not None else lambda: time.time_ns() // 1_000_000
        self._last_now: int | None = None
        self._clock_lock = threading.Lock()
        if create:
            try:
                with path.open("xb"):
                    pass
            except FileExistsError:
                raise ValueError("job store already exists") from None
            with self._connection(check_schema=False) as con:
                con.execute(_TABLE)
                install_budget_schema(con, budget_policy)
                con.execute(f"PRAGMA user_version={SCHEMA_VERSION}")
        elif not path.is_file():
            raise ValueError("job store does not exist")
        with self._connection():
            pass

    @property
    def path(self) -> Path:
        return self._path

    def health_snapshot(self) -> JobHealthSnapshot:
        """Return state totals only; exceptions indicate an unavailable store."""
        with self._connection() as con:
            counts = {state: 0 for state in
                      ("queued", "running", "cancelled", "timed_out", "failed", "succeeded")}
            for row in con.execute("SELECT state,count(*) AS n FROM jobs GROUP BY state"):
                counts[row["state"]] = row["n"]
            return JobHealthSnapshot(
                database_schema_version=SCHEMA_VERSION,
                queued=counts["queued"], running=counts["running"],
                cancelled=counts["cancelled"], timed_out=counts["timed_out"],
                failed=counts["failed"], succeeded=counts["succeeded"],
                total=sum(counts.values()),
            )

    def backup_to(self, destination: Path) -> JobBackupReceipt:
        """Create a validated SQLite snapshot at a new local path without overwrite."""
        return _copy_job_database(self._path, destination)

    @classmethod
    def migrate_schema_v3(
        cls,
        source: Path,
        destination: Path,
        authority: ResourceAuthorizer,
        *,
        clock: Callable[[], int] | None = None,
    ) -> JobStore:
        """Copy a valid v3 database to v4; preserve the source and add no budget policy."""
        if type(authority) is not ResourceAuthorizer:
            raise ValueError("invalid local job store authority")
        _migrate_v3_job_database(source, destination)
        return cls(destination, authority, clock=clock)

    @classmethod
    def restore_from(cls, source: Path, destination: Path, authority: ResourceAuthorizer,
                     *, clock: Callable[[], int] | None = None,
                     budget_policy: LocalBudgetPolicy | None = None) -> JobStore:
        """Restore a validated snapshot to a new path; never replace a live store."""
        if type(authority) is not ResourceAuthorizer:
            raise ValueError("invalid local job store authority")
        if budget_policy is not None and type(budget_policy) is not LocalBudgetPolicy:
            raise ValueError("invalid local job store budget policy")
        _copy_job_database(
            source, destination, expected_budget_policy=budget_policy
        )
        return cls(destination, authority, clock=clock, budget_policy=budget_policy)

    @contextmanager
    def _connection(self, *, check_schema: bool = True) -> Iterator[sqlite3.Connection]:
        if self._path.is_symlink() or not self._path.is_file():
            raise ValueError("job store unavailable")
        con = sqlite3.connect(self._path.as_uri() + "?mode=rw", uri=True, timeout=2,
                              isolation_level=None)
        con.setlimit(sqlite3.SQLITE_LIMIT_LENGTH, 1_048_576)
        con.row_factory = sqlite3.Row
        try:
            con.execute("PRAGMA trusted_schema=OFF")
            con.execute("BEGIN IMMEDIATE")
            if check_schema:
                try:
                    _validate_job_schema(con)
                except ValueError:
                    raise ValueError("unsupported job store schema") from None
                _row_count, stored_policy = _validate_job_rows(con)
                if stored_policy != self._budget_policy:
                    raise ValueError("local budget policy does not match the persisted store")
            yield con
            con.commit()
        except BaseException:
            con.rollback()
            raise
        finally:
            con.close()

    def _now(self) -> int:
        with self._clock_lock:
            value = self._clock()
            if type(value) is not int or not 0 <= value <= 253402300799999 - DEADLINE_MS:
                raise ValueError("invalid job clock")
            if self._last_now is not None and value < self._last_now:
                raise ValueError("job clock moved backwards")
            self._last_now = value
            return value

    def _owner(self, principal: AuthenticatedPrincipal,
               operation: Literal["submit", "read", "cancel"]) -> tuple[str, str, str]:
        self._authority.authorize_job(principal, operation)
        return principal.issuer, principal.subject, principal.tenant_id

    @staticmethod
    def _find(con: sqlite3.Connection, owner: tuple[str, str, str], job_id: str) -> sqlite3.Row:
        if type(job_id) is not str or not _ID.fullmatch(job_id):
            raise ResourceDenied()
        row = con.execute("SELECT * FROM jobs WHERE issuer=? AND subject=? AND tenant=? AND job_id=?",
                          (*owner, job_id)).fetchone()
        if row is None:
            raise ResourceDenied()
        return row

    @staticmethod
    def _transition(con: sqlite3.Connection, row: sqlite3.Row, state: str,
                    failure: FailureCode | None = None) -> JobReceipt:
        cursor = con.execute("UPDATE jobs SET state=?, failure_code=?, started_ms=NULL, lease_until_ms=NULL "
                             "WHERE job_id=? AND state=? AND generation=?",
                             (state, failure, row["job_id"], row["state"], row["generation"]))
        if cursor.rowcount != 1:
            raise ValueError("job transition conflict")
        close_budget_for_transition(con, row=row, next_state=state)
        updated = con.execute("SELECT * FROM jobs WHERE job_id=?", (row["job_id"],)).fetchone()
        return _receipt(updated)

    @classmethod
    def _settle(cls, con: sqlite3.Connection, row: sqlite3.Row, now: int, *, cancel: bool = False) -> JobReceipt:
        receipt = _receipt(row)
        if now < receipt.created_ms or (receipt.state == "running" and now < row["started_ms"]):
            raise ValueError("job clock precedes creation or claim")
        if receipt.state not in ("queued", "running"):
            return receipt
        if now >= receipt.deadline_ms:
            return cls._transition(con, row, "timed_out")
        if cancel:
            return cls._transition(con, row, "cancelled")
        if receipt.state == "running" and now >= row["lease_until_ms"]:
            if receipt.attempt >= MAX_ATTEMPTS:
                return cls._transition(con, row, "failed", "attempts_exhausted")
            return cls._transition(con, row, "queued")
        return receipt

    def submit(self, principal: AuthenticatedPrincipal, idem: str, request: JobInput) -> JobReceipt:
        owner = self._owner(principal, "submit")
        if type(idem) is not str or not _KEY.fullmatch(idem):
            raise ValueError("invalid idempotency key")
        payload = _canonical(request)
        digest = _digest(payload)
        with self._connection() as con:
            now = self._now()
            row = con.execute("SELECT * FROM jobs WHERE issuer=? AND subject=? AND tenant=? AND kind=? AND idem=?",
                              (*owner, _KIND, idem)).fetchone()
            if row is not None:
                existing = _receipt(row)
                if existing.input_sha256 != digest or row["input_json"] != payload:
                    raise JobConflict("idempotency conflict")
                return self._settle(con, row, now)
            if (con.execute("SELECT count(*) FROM jobs").fetchone()[0] >= MAX_JOBS or
                con.execute("SELECT count(*) FROM jobs WHERE issuer=? AND subject=? AND tenant=?", owner).fetchone()[0] >= MAX_OWNER_JOBS):
                raise JobLimit("job storage limit reached")
            job_id = uuid.uuid4().hex
            con.execute("INSERT INTO jobs(job_id,issuer,subject,tenant,kind,idem,input_json,input_sha256,created_ms,deadline_ms,state) VALUES(?,?,?,?,?,?,?,?,?,?,?)",
                        (job_id, *owner, _KIND, idem, payload, digest, now, now + DEADLINE_MS, "queued"))
            if self._budget_policy is not None:
                reserve_initial_budget(
                    con,
                    job_id=job_id,
                    owner=owner,
                    policy=self._budget_policy,
                    reserved=_job_budget_reservation(request),
                )
            return _receipt(self._find(con, owner, job_id))

    def get(self, principal: AuthenticatedPrincipal, job_id: str) -> JobReceipt:
        owner = self._owner(principal, "read")
        with self._connection() as con:
            return self._settle(con, self._find(con, owner, job_id), self._now())

    def cancel(self, principal: AuthenticatedPrincipal, job_id: str) -> JobReceipt:
        owner = self._owner(principal, "cancel")
        with self._connection() as con:
            return self._settle(con, self._find(con, owner, job_id), self._now(), cancel=True)

    def _dispatch_allowed(self, row: sqlite3.Row,
                          source: Callable[[], DispatchSnapshot | None]) -> bool:
        owner = (row["issuer"], row["subject"], row["tenant"])
        if not self._authority.permits_job_dispatch(owner):
            return False
        try:
            raw = source()
            if type(raw) is not DispatchSnapshot:
                return False
            snapshot = DispatchSnapshot.model_validate(raw.model_dump(mode="python"))
        except Exception:  # noqa: BLE001 - unavailable local authority fails closed
            return False
        now = self._now()
        return any((g.issuer, g.subject, g.tenant_id) == owner and g.kind == _KIND
                   and g.issued_ms <= now < g.expires_ms for g in snapshot.grants)

    def _claim(self, source: Callable[[], DispatchSnapshot | None]) -> _Claim | None:
        """Reserve one row atomically for the fixed local supervisor."""
        with self._connection() as con:
            now = self._now()
            rows = con.execute("SELECT * FROM jobs ORDER BY created_ms,job_id LIMIT 33").fetchall()
            if len(rows) > MAX_JOBS:
                raise ValueError("job storage limit exceeded")
            for row in rows:
                self._settle(con, row, now)
            if con.execute("SELECT 1 FROM jobs WHERE state='running'").fetchone() is not None:
                return None
            candidates = con.execute("SELECT * FROM jobs WHERE state='queued' ORDER BY created_ms,job_id").fetchall()
            for row in candidates:
                receipt = _receipt(row)
                request = JobInput.model_validate_json(row["input_json"])
                allowed = self._dispatch_allowed(row, source)
                now = self._now()
                if self._settle(con, row, now).state != "queued":
                    continue
                if not allowed:
                    self._transition(con, row, "failed", "authority_denied")
                    continue
                next_generation = receipt.generation + 1
                if self._budget_policy is not None:
                    try:
                        prepare_attempt_budget(
                            con,
                            job_id=receipt.job_id,
                            previous_generation=receipt.generation,
                            generation=next_generation,
                            owner=(row["issuer"], row["subject"], row["tenant"]),
                            policy=self._budget_policy,
                            reserved=_job_budget_reservation(request),
                        )
                    except BudgetLimit:
                        self._transition(con, row, "failed", "budget_exhausted")
                        continue
                lease = min(now + LEASE_MS, receipt.deadline_ms)
                cursor = con.execute("UPDATE jobs SET state='running', attempt=attempt+1, generation=generation+1, "
                                     "started_ms=?, lease_until_ms=? WHERE job_id=? AND state='queued' AND generation=?",
                                     (now, lease, receipt.job_id, receipt.generation))
                if cursor.rowcount != 1:
                    raise ValueError("claim conflict")
                return _Claim(receipt.job_id, receipt.attempt + 1, receipt.generation + 1,
                              now, lease, receipt.input_sha256, request)
            return None

    @staticmethod
    def _matching_claim(con: sqlite3.Connection, claim: _Claim) -> sqlite3.Row | None:
        if type(claim) is not _Claim:
            raise ValueError("invalid internal claim")
        row = con.execute("SELECT * FROM jobs WHERE job_id=?", (claim.job_id,)).fetchone()
        if row is None:
            return None
        receipt = _receipt(row)
        if (receipt.state != "running" or receipt.generation != claim.generation
                or receipt.attempt != claim.attempt or receipt.input_sha256 != claim.input_sha256
                or row["started_ms"] != claim.started_ms or row["lease_until_ms"] != claim.lease_until_ms
                or _canonical(claim.request) != row["input_json"]):
            return None
        return row

    def _check_claim(self, claim: _Claim, source: Callable[[], DispatchSnapshot | None]) -> bool:
        with self._connection() as con:
            row = self._matching_claim(con, claim)
            if row is None:
                return False
            now = self._now()
            if self._settle(con, row, now).state != "running":
                return False
            if now >= claim.started_ms + EXECUTION_MS:
                self._transition(con, row, "timed_out")
                return False
            allowed = self._dispatch_allowed(row, source)
            now = self._now()
            if self._settle(con, row, now).state != "running":
                return False
            if now >= claim.started_ms + EXECUTION_MS:
                self._transition(con, row, "timed_out")
                return False
            if not allowed:
                self._transition(con, row, "failed", "authority_denied")
                return False
            return True

    def reserve_model_allowance(
        self,
        claim: _Claim,
        additional: LocalBudgetUsage,
        source: Callable[[], DispatchSnapshot | None],
    ) -> LocalBudgetUsage | None:
        """Reserve synthetic model counters before a local provider adapter is invoked."""
        if self._budget_policy is None:
            raise ValueError("local budget policy is not configured")
        if type(additional) is not LocalBudgetUsage:
            raise ValueError("invalid synthetic model allowance")
        if not self._check_claim(claim, source):
            return None
        with self._connection() as con:
            row = self._matching_claim(con, claim)
            if row is None or self._settle(con, row, self._now()).state != "running":
                return None
            return reserve_model_allowance(
                con,
                job_id=claim.job_id,
                generation=claim.generation,
                owner=(row["issuer"], row["subject"], row["tenant"]),
                policy=self._budget_policy,
                additional=additional,
            )

    def _timeout_claim(self, claim: _Claim) -> bool:
        """Persist the supervisor's monotonic hard deadline for the exact live fence."""
        with self._connection() as con:
            row = self._matching_claim(con, claim)
            if row is None:
                return False
            if self._settle(con, row, self._now()).state != "running":
                return False
            self._transition(con, row, "timed_out")
            return True

    def _fail_claim(self, claim: _Claim, code: Literal["worker_failed", "invalid_output"]) -> bool:
        if code not in ("worker_failed", "invalid_output"):
            raise ValueError("invalid worker failure")
        with self._connection() as con:
            row = self._matching_claim(con, claim)
            if row is None:
                return False
            now = self._now()
            if self._settle(con, row, now).state != "running":
                return False
            if now >= claim.started_ms + EXECUTION_MS:
                self._transition(con, row, "timed_out")
                return False
            self._transition(con, row, "failed", code)
            return True

    def _complete_claim(self, claim: _Claim, output: object,
                        source: Callable[[], DispatchSnapshot | None], *,
                        monotonic_started: float | None = None,
                        model_usage: LocalBudgetUsage | None = None) -> bool:
        """Commit only a validated result under current authority and the exact live fence."""
        if monotonic_started is not None and (
            type(monotonic_started) is not float or not isfinite(monotonic_started)
            or monotonic_started > time.monotonic()
        ):
            raise ValueError("invalid monotonic execution start")

        def attempt_timed_out() -> bool:
            return (monotonic_started is not None
                    and time.monotonic() - monotonic_started >= EXECUTION_MS / 1000)
        with self._connection() as con:
            row = self._matching_claim(con, claim)
            if row is None:
                return False
            now = self._now()
            if self._settle(con, row, now).state != "running":
                return False
            if now >= claim.started_ms + EXECUTION_MS or attempt_timed_out():
                self._transition(con, row, "timed_out")
                return False
            try:
                result = _result_payload(claim.job_id, claim.generation, claim.request, output)
            except (ValueError, TypeError, KeyError, RecursionError, OverflowError):
                if attempt_timed_out():
                    self._transition(con, row, "timed_out")
                else:
                    self._transition(con, row, "failed", "invalid_output")
                return False
            if attempt_timed_out():
                self._transition(con, row, "timed_out")
                return False
            allowed = self._dispatch_allowed(row, source)
            now = self._now()
            if self._settle(con, row, now).state != "running":
                return False
            if now >= claim.started_ms + EXECUTION_MS or attempt_timed_out():
                self._transition(con, row, "timed_out")
                return False
            if not allowed:
                self._transition(con, row, "failed", "authority_denied")
                return False
            if self._budget_policy is not None:
                reservation = con.execute(
                    "SELECT * FROM budget_reservations WHERE job_id=? AND generation=?",
                    (claim.job_id, claim.generation),
                ).fetchone()
                if reservation is None or reservation["status"] != "reserved":
                    self._transition(con, row, "failed", "invalid_usage")
                    return False
                reserved_model_calls = reservation["reserved_model_calls"]
                reserved_input_tokens = reservation["reserved_input_tokens"]
                reserved_output_tokens = reservation["reserved_output_tokens"]
                if (model_usage is None and any((reserved_model_calls,
                        reserved_input_tokens, reserved_output_tokens))):
                    self._transition(con, row, "failed", "invalid_usage")
                    return False
                reported = model_usage or LocalBudgetUsage(**{
                    field: 0 for field in ("simulation_runs", "transitions", "model_calls",
                                           "input_tokens", "output_tokens", "wall_ms")
                })
                if (type(reported) is not LocalBudgetUsage or reported.simulation_runs
                        or reported.transitions or reported.wall_ms):
                    self._transition(con, row, "failed", "invalid_usage")
                    return False
                elapsed_ms = (EXECUTION_MS if monotonic_started is None else
                              max(0, ceil((time.monotonic() - monotonic_started) * 1000)))
                try:
                    settle_budget(
                        con,
                        job_id=claim.job_id,
                        generation=claim.generation,
                        actual=_job_budget_actual(
                            claim.request, wall_ms=elapsed_ms, model_usage=reported
                        ),
                    )
                except (BudgetLimit, ValueError):
                    self._transition(con, row, "failed", "invalid_usage")
                    return False
            elif model_usage is not None:
                raise ValueError("local budget policy is not configured")
            cursor = con.execute("UPDATE jobs SET state='succeeded',started_ms=NULL,lease_until_ms=NULL,"
                "result_json=?,result_sha256=? WHERE job_id=? AND state='running' AND generation=?",
                (_json_bytes(result.model_dump(mode="json")).decode("utf-8"), result.result_sha256,
                 claim.job_id, claim.generation))
            if cursor.rowcount != 1:
                raise ValueError("job completion conflict")
            return True

    def result(self, principal: AuthenticatedPrincipal, job_id: str) -> JobResult:
        owner = self._owner(principal, "read")
        with self._connection() as con:
            row = self._find(con, owner, job_id)
            receipt = self._settle(con, row, self._now())
            if receipt.state != "succeeded":
                raise ValueError("job result unavailable")
            return _stored_result(row, JobInput.model_validate_json(row["input_json"]))
