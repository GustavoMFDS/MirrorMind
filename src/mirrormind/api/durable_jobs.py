"""Local synthetic job admission, storage and fenced reservations. No worker launch yet."""
from __future__ import annotations

import json
import re
import sqlite3
import time
import uuid
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from dataclasses import dataclass
from datetime import date
from hashlib import sha256
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, StrictInt, model_validator

from mirrormind.domains.retail.synthetic_decision_workflow import SyntheticDecisionWorkflowRequest

from .auth import AuthenticatedPrincipal
from .resource_authorization import ResourceAuthorizer, ResourceDenied, ResourceGrant

MAX_JOBS = 32
MAX_OWNER_JOBS = 8
DEADLINE_MS = 120_000
MAX_INPUT_BYTES = 4096
SCHEMA_VERSION = 2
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
    state TEXT NOT NULL CHECK(state IN ('queued','running','cancelled','timed_out','failed')),
    attempt INTEGER NOT NULL DEFAULT 0 CHECK(attempt BETWEEN 0 AND 2),
    generation INTEGER NOT NULL DEFAULT 0 CHECK(generation = attempt),
    started_ms INTEGER, lease_until_ms INTEGER,
    failure_code TEXT CHECK(failure_code IN ('authority_denied','attempts_exhausted','worker_failed','invalid_output')),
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
    state: Literal["queued", "running", "cancelled", "timed_out", "failed"]
    attempt: StrictInt = Field(ge=0, le=MAX_ATTEMPTS)
    generation: StrictInt = Field(ge=0, le=MAX_ATTEMPTS)
    failure_code: FailureCode | None = None
    input_sha256: str
    created_ms: int
    deadline_ms: int
    action_authorized: Literal[False] = False
    writes_performed: Literal[False] = False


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
                             attempt=row["attempt"], generation=row["generation"], failure_code=row["failure_code"])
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
        if receipt.state == "queued" and receipt.attempt >= MAX_ATTEMPTS:
            raise ValueError
        return receipt
    except (ValueError, TypeError, KeyError, IndexError):
        raise ValueError("invalid persisted job") from None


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
        """Reserve at most one row atomically; no execution path in this increment."""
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
