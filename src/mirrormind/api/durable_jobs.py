"""Local synthetic job admission, persistence, fencing and result validation."""
from __future__ import annotations

import json
import os
import re
import sqlite3
import tempfile
import time
import uuid
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from dataclasses import dataclass
from datetime import date
from hashlib import sha256
from math import isfinite
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, StrictInt, model_validator

from mirrormind.core.decision_trace import DecisionTraceV2
from mirrormind.domains.retail.synthetic_decision_workflow import (
    WORKFLOW_SCHEMA_VERSION,
    SyntheticDecisionWorkflowRequest,
    _canonical_json_sha256,
    _decision_identity_sha256,
    _versioned_artifact_digests,
)

from .auth import AuthenticatedPrincipal
from .resource_authorization import ResourceAuthorizer, ResourceDenied, ResourceGrant

MAX_JOBS = 32
MAX_OWNER_JOBS = 8
DEADLINE_MS = 120_000
MAX_INPUT_BYTES = 4096
SCHEMA_VERSION = 3
MAX_RESULT_BYTES = 262_144
MAX_BACKUP_BYTES = MAX_JOBS * (MAX_INPUT_BYTES + MAX_RESULT_BYTES + 16_384) + 1_048_576
LEASE_MS = 45_000
EXECUTION_MS = 30_000
MAX_ATTEMPTS = 2
_MAX_CLOCK = 253402300799999
FailureCode = Literal["authority_denied", "attempts_exhausted", "worker_failed", "invalid_output"]
_KEY = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]{0,127}")
_ID = re.compile(r"[0-9a-f]{32}")
_KIND: Literal["retail.synthetic_decision.v1"] = "retail.synthetic_decision.v1"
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


def _validate_job_database(path: Path) -> int:
    """Check exact schema, SQLite integrity and every canonical stored row."""
    if (not _local_database_path(path, must_exist=True)
            or path.stat().st_size > MAX_BACKUP_BYTES):
        raise ValueError("invalid local job database")
    try:
        con = sqlite3.connect(path.as_uri() + "?mode=ro", uri=True, isolation_level=None)
    except sqlite3.DatabaseError:
        raise ValueError("invalid local job database") from None
    con.setlimit(sqlite3.SQLITE_LIMIT_LENGTH, 1_048_576)
    con.row_factory = sqlite3.Row
    try:
        con.execute("PRAGMA trusted_schema=OFF")
        con.execute("BEGIN")
        version = con.execute("PRAGMA user_version").fetchone()[0]
        schema = con.execute(
            "SELECT type,name,sql FROM sqlite_schema WHERE name NOT LIKE 'sqlite_%'"
        ).fetchall()
        integrity = con.execute("PRAGMA integrity_check").fetchone()[0]
        if (version != SCHEMA_VERSION or len(schema) != 1
                or tuple(schema[0]) != ("table", "jobs", _TABLE) or integrity != "ok"):
            raise ValueError("unsupported or corrupt local job database")
        rows = con.execute("SELECT * FROM jobs ORDER BY created_ms,job_id LIMIT ?",
                           (MAX_JOBS + 1,)).fetchall()
        if len(rows) > MAX_JOBS:
            raise ValueError("local job database exceeds its row limit")
        for row in rows:
            _receipt(row)
        con.commit()
        return len(rows)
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


def _copy_job_database(source: Path, destination: Path) -> JobBackupReceipt:
    if not _local_database_path(source, must_exist=True):
        raise ValueError("invalid local job database path")
    _validate_job_database(source)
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
    try:
        source_con = sqlite3.connect(
            source.as_uri() + "?mode=ro", uri=True, timeout=2, isolation_level=None
        )
        target_con = sqlite3.connect(
            temp_path.as_uri() + "?mode=rw", uri=True, timeout=2, isolation_level=None
        )
        try:
            source_con.execute("PRAGMA trusted_schema=OFF")
            source_con.backup(target_con, pages=256)
        except sqlite3.DatabaseError:
            raise ValueError("local job database copy failed") from None
        finally:
            target_con.close()
            source_con.close()

        count = _validate_job_database(temp_path)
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


class JobStore:
    """Separate explicit local SQLite store; trusted operator owns path, clock and authority.

    This increment reserves fenced claims but deliberately cannot launch work. Current grants are
    rechecked at each owner operation; a persisted row is not execution authority.
    """

    def __init__(self, path: Path, authority: ResourceAuthorizer, *, create: bool = False,
                 clock: Callable[[], int] | None = None) -> None:
        if (not isinstance(path, Path) or not path.is_absolute() or path.is_symlink()
                or not path.parent.is_dir() or path.parent.resolve() != path.parent
                or type(authority) is not ResourceAuthorizer):
            raise ValueError("invalid local job store configuration")
        self._path = path
        self._authority = authority
        self._clock = clock if clock is not None else lambda: time.time_ns() // 1_000_000
        self._last_now: int | None = None
        if create:
            try:
                with path.open("xb"):
                    pass
            except FileExistsError:
                raise ValueError("job store already exists") from None
            with self._connection(check_schema=False) as con:
                con.execute(_TABLE)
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
    def restore_from(cls, source: Path, destination: Path, authority: ResourceAuthorizer,
                     *, clock: Callable[[], int] | None = None) -> JobStore:
        """Restore a validated snapshot to a new path; never replace a live store."""
        if type(authority) is not ResourceAuthorizer:
            raise ValueError("invalid local job store authority")
        _copy_job_database(source, destination)
        return cls(destination, authority, clock=clock)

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
                version = con.execute("PRAGMA user_version").fetchone()[0]
                schema = con.execute("SELECT type,name,sql FROM sqlite_schema WHERE name NOT LIKE 'sqlite_%'").fetchall()
                if (version != SCHEMA_VERSION or len(schema) != 1 or tuple(schema[0]) != ("table", "jobs", _TABLE)):
                    raise ValueError("unsupported job store schema")
            yield con
            con.commit()
        except BaseException:
            con.rollback()
            raise
        finally:
            con.close()

    def _now(self) -> int:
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
                allowed = self._dispatch_allowed(row, source)
                now = self._now()
                if self._settle(con, row, now).state != "queued":
                    continue
                if not allowed:
                    self._transition(con, row, "failed", "authority_denied")
                    continue
                lease = min(now + LEASE_MS, receipt.deadline_ms)
                cursor = con.execute("UPDATE jobs SET state='running', attempt=attempt+1, generation=generation+1, "
                                     "started_ms=?, lease_until_ms=? WHERE job_id=? AND state='queued' AND generation=?",
                                     (now, lease, receipt.job_id, receipt.generation))
                if cursor.rowcount != 1:
                    raise ValueError("claim conflict")
                return _Claim(receipt.job_id, receipt.attempt + 1, receipt.generation + 1,
                              now, lease, receipt.input_sha256, JobInput.model_validate_json(row["input_json"]))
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
                        monotonic_started: float | None = None) -> bool:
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
