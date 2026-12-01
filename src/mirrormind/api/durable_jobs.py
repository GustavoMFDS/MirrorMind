"""Local synthetic job admission and storage. No worker/dispatch path yet."""
from __future__ import annotations

import json
import re
import sqlite3
import time
import uuid
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from datetime import date
from hashlib import sha256
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, StrictInt

from mirrormind.domains.retail.synthetic_decision_workflow import SyntheticDecisionWorkflowRequest

from .auth import AuthenticatedPrincipal
from .resource_authorization import ResourceAuthorizer, ResourceDenied

MAX_JOBS = 32
MAX_OWNER_JOBS = 8
DEADLINE_MS = 120_000
MAX_INPUT_BYTES = 4096
SCHEMA_VERSION = 1
_KEY = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]{0,127}")
_ID = re.compile(r"[0-9a-f]{32}")
_KIND: Literal["retail.synthetic_decision.v1"] = "retail.synthetic_decision.v1"
_TABLE = """CREATE TABLE jobs (
    job_id TEXT PRIMARY KEY NOT NULL,
    issuer TEXT NOT NULL, subject TEXT NOT NULL, tenant TEXT NOT NULL,
    kind TEXT NOT NULL CHECK(kind = 'retail.synthetic_decision.v1'),
    idem TEXT NOT NULL, input_json TEXT NOT NULL, input_sha256 TEXT NOT NULL,
    created_ms INTEGER NOT NULL, deadline_ms INTEGER NOT NULL,
    state TEXT NOT NULL CHECK(state IN ('queued','cancelled','timed_out')),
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
    state: Literal["queued", "cancelled", "timed_out"]
    input_sha256: str
    created_ms: int
    deadline_ms: int
    action_authorized: Literal[False] = False
    writes_performed: Literal[False] = False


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
        return JobReceipt(job_id=row["job_id"], state=row["state"], input_sha256=row["input_sha256"],
                          created_ms=row["created_ms"], deadline_ms=row["deadline_ms"])
    except (ValueError, TypeError, KeyError, IndexError):
        raise ValueError("invalid persisted job") from None


class JobStore:
    """Separate explicit local SQLite store; trusted operator owns path, clock and authority.

    This increment deliberately cannot claim or launch work. Current grants are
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
    def _settle(con: sqlite3.Connection, row: sqlite3.Row, now: int, *, cancel: bool = False) -> JobReceipt:
        receipt = _receipt(row)
        if now < receipt.created_ms:
            raise ValueError("job clock precedes creation")
        if receipt.state == "queued":
            state = "timed_out" if now >= receipt.deadline_ms else "cancelled" if cancel else "queued"
            if state != "queued":
                con.execute("UPDATE jobs SET state=? WHERE job_id=? AND state='queued'", (state, receipt.job_id))
                return JobReceipt.model_validate({**receipt.model_dump(), "state": state})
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
            con.execute("INSERT INTO jobs VALUES(?,?,?,?,?,?,?,?,?,?,?)",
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
