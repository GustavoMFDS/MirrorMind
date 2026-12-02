# Source symbol catalog (generated)

> GENERATED from Python AST. Do not edit manually. Source of truth: `src/`.
> This is a *static* declaration/import index, not a verified call graph,
> behavioral contract, runtime dependency graph or proof of correctness.

Generate: `python scripts/docs/catalog.py --write`.
Check: `python scripts/docs/catalog.py --check`.

## `mirrormind.__init__`

Source: [`src/mirrormind/__init__.py`](../../../src/mirrormind/__init__.py)

No top-level classes or functions.

## `mirrormind.api.__init__`

Source: [`src/mirrormind/api/__init__.py`](../../../src/mirrormind/api/__init__.py)

Static imports (including inside functions): `.app`

No top-level classes or functions.

## `mirrormind.api.app`

Source: [`src/mirrormind/api/app.py`](../../../src/mirrormind/api/app.py)

Static imports (including inside functions): `.auth`, `.routes`, `fastapi`, `mirrormind`

| Symbol | Kind | Signature | Docstring first line | Source |
| --- | --- | --- | --- | --- |
| `create_app` | function | `def create_app(oidc_settings: OIDCSettings \| None=None) -> FastAPI` | Build API with explicit OIDC configuration or fail-closed env settings. | [L11](../../../src/mirrormind/api/app.py#L11) |

## `mirrormind.api.auth`

Source: [`src/mirrormind/api/auth.py`](../../../src/mirrormind/api/auth.py)

Static imports (including inside functions): `__future__`, `collections.abc`, `dataclasses`, `fastapi`, `fastapi.security`, `http.client`, `json`, `jwt`, `jwt.exceptions`, `math`, `os`, `re`, `time`, `typing`, `urllib.error`, `urllib.parse`, `urllib.request`

| Symbol | Kind | Signature | Docstring first line | Source |
| --- | --- | --- | --- | --- |
| `_RejectRedirectHandler` | class | `class _RejectRedirectHandler` | Keep a fixed configured JWKS URI from silently redirecting elsewhere. | [L41](../../../src/mirrormind/api/auth.py#L41) |
| `_RejectRedirectHandler.redirect_request` | method | `def redirect_request(self, request, response, code, message, headers, new_url)` | — | [L44](../../../src/mirrormind/api/auth.py#L44) |
| `OIDCConfigurationError` | class | `class OIDCConfigurationError` | Raised when the service has incomplete or unsafe OIDC configuration. | [L48](../../../src/mirrormind/api/auth.py#L48) |
| `InvalidAccessToken` | class | `class InvalidAccessToken` | Raised for an invalid token without retaining its contents. | [L52](../../../src/mirrormind/api/auth.py#L52) |
| `IdentityProviderUnavailable` | class | `class IdentityProviderUnavailable` | Raised when the configured JWKS source cannot be reached safely. | [L56](../../../src/mirrormind/api/auth.py#L56) |
| `_InvalidJWKSResponse` | class | `class _InvalidJWKSResponse` | Raised when the configured JWKS source returns an unsafe response. | [L60](../../../src/mirrormind/api/auth.py#L60) |
| `OIDCSettings` | class | `class OIDCSettings` | Operator-owned issuer, audience, JWKS endpoint and claim-name mapping. | [L65](../../../src/mirrormind/api/auth.py#L65) |
| `OIDCSettings.__post_init__` | method | `def __post_init__(self) -> None` | — | [L74](../../../src/mirrormind/api/auth.py#L74) |
| `OIDCSettings.from_environment` | method | `def from_environment(cls) -> OIDCSettings \| None` | Load trusted deployment settings; incomplete configuration fails closed. | [L104](../../../src/mirrormind/api/auth.py#L104) |
| `_VerifiedIdentity` | class | `class _VerifiedIdentity` | Validated issuer claims kept in memory only for the current request. | [L134](../../../src/mirrormind/api/auth.py#L134) |
| `AuthenticatedPrincipal` | class | `class AuthenticatedPrincipal` | Minimal immutable request principal created only after JWT verification. | [L144](../../../src/mirrormind/api/auth.py#L144) |
| `_validate_https_url` | function | `def _validate_https_url(value: str, label: str) -> None` | Reject insecure or ambiguous operator-supplied identity endpoints. | [L153](../../../src/mirrormind/api/auth.py#L153) |
| `OIDCAuthenticator` | class | `class OIDCAuthenticator` | Verify bounded access tokens against one configured issuer and JWKS URI. | [L174](../../../src/mirrormind/api/auth.py#L174) |
| `OIDCAuthenticator.__init__` | method | `def __init__(self, settings: OIDCSettings, *, jwks_client: Any \| None=None) -> None` | — | [L177](../../../src/mirrormind/api/auth.py#L177) |
| `OIDCAuthenticator.authenticate` | method | `def authenticate(self, token: str) -> _VerifiedIdentity` | Validate token profile, key, signature and required identity claims. | [L186](../../../src/mirrormind/api/auth.py#L186) |
| `_BoundedPyJWKClient` | class | `class _BoundedPyJWKClient` | Use PyJWT key parsing while bounding and pinning JWKS HTTP responses. | [L228](../../../src/mirrormind/api/auth.py#L228) |
| `_BoundedPyJWKClient.fetch_data` | method | `def fetch_data(self) -> dict[str, Any]` | Fetch at most 256 KiB and 32 keys without following redirects. | [L231](../../../src/mirrormind/api/auth.py#L231) |
| `_identity_from_claims` | function | `def _identity_from_claims(claims: dict[str, Any], settings: OIDCSettings) -> _VerifiedIdentity` | Apply strict claim shape and resource-bound checks after signature validation. | [L272](../../../src/mirrormind/api/auth.py#L272) |
| `_bounded_identifier` | function | `def _bounded_identifier(value: Any, maximum_length: int) -> TypeGuard[str]` | Accept non-empty printable claim identifiers without changing their case. | [L317](../../../src/mirrormind/api/auth.py#L317) |
| `_numeric_date` | function | `def _numeric_date(value: Any) -> TypeGuard[int \| float]` | Accept finite numeric dates in the inclusive Unix range 0..253402300799. | [L326](../../../src/mirrormind/api/auth.py#L326) |
| `require_tenant_scope` | function | `def require_tenant_scope(required_scope: str) -> Callable[..., AuthenticatedPrincipal]` | Create a route dependency that binds a tenant selector to signed claims. | [L337](../../../src/mirrormind/api/auth.py#L337) |

## `mirrormind.api.durable_jobs`

Source: [`src/mirrormind/api/durable_jobs.py`](../../../src/mirrormind/api/durable_jobs.py)

Static imports (including inside functions): `.auth`, `.local_budgets`, `.resource_authorization`, `__future__`, `collections.abc`, `contextlib`, `dataclasses`, `datetime`, `hashlib`, `json`, `math`, `mirrormind.core.decision_trace`, `mirrormind.domains.retail.policy_simulation`, `mirrormind.domains.retail.synthetic_decision_workflow`, `os`, `pathlib`, `pydantic`, `re`, `sqlite3`, `tempfile`, `threading`, `time`, `typing`, `uuid`

| Symbol | Kind | Signature | Docstring first line | Source |
| --- | --- | --- | --- | --- |
| `JobConflict` | class | `class JobConflict` | Same owner/key with a different normalized input. | [L112](../../../src/mirrormind/api/durable_jobs.py#L112) |
| `JobLimit` | class | `class JobLimit` | Storage quota reached; never evict silently. | [L116](../../../src/mirrormind/api/durable_jobs.py#L116) |
| `JobInput` | class | `class JobInput` | Narrow fixed fictional workload; not a generic worker specification. | [L120](../../../src/mirrormind/api/durable_jobs.py#L120) |
| `JobInput.workflow_request` | method | `def workflow_request(self) -> SyntheticDecisionWorkflowRequest` | — | [L130](../../../src/mirrormind/api/durable_jobs.py#L130) |
| `JobReceipt` | class | `class JobReceipt` | Minimized owner-visible status; no claims, identity or idempotency key. | [L135](../../../src/mirrormind/api/durable_jobs.py#L135) |
| `JobResult` | class | `class JobResult` | Versioned, validated fictional workflow result bound to one fenced job. | [L153](../../../src/mirrormind/api/durable_jobs.py#L153) |
| `JobHealthSnapshot` | class | `class JobHealthSnapshot` | Internal aggregate health only; no owner or job identifier is exposed. | [L167](../../../src/mirrormind/api/durable_jobs.py#L167) |
| `JobHealthSnapshot.totals_match_states` | method | `def totals_match_states(self) -> JobHealthSnapshot` | — | [L185](../../../src/mirrormind/api/durable_jobs.py#L185) |
| `JobBackupReceipt` | class | `class JobBackupReceipt` | Non-identifying receipt for a validated local SQLite snapshot. | [L192](../../../src/mirrormind/api/durable_jobs.py#L192) |
| `_json_bytes` | function | `def _json_bytes(value: object) -> bytes` | — | [L207](../../../src/mirrormind/api/durable_jobs.py#L207) |
| `_validate_workflow` | function | `def _validate_workflow(output: object, request: JobInput) -> dict[str, object]` | — | [L212](../../../src/mirrormind/api/durable_jobs.py#L212) |
| `_result_payload` | function | `def _result_payload(job_id: str, generation: int, request: JobInput, output: object) -> JobResult` | — | [L277](../../../src/mirrormind/api/durable_jobs.py#L277) |
| `_stored_result` | function | `def _stored_result(row: sqlite3.Row, request: JobInput) -> JobResult` | — | [L288](../../../src/mirrormind/api/durable_jobs.py#L288) |
| `DispatchGrant` | class | `class DispatchGrant` | Fresh operator-owned fictional execution permission, never stored in a job. | [L300](../../../src/mirrormind/api/durable_jobs.py#L300) |
| `DispatchGrant._validate_grant` | method | `def _validate_grant(self) -> DispatchGrant` | — | [L312](../../../src/mirrormind/api/durable_jobs.py#L312) |
| `DispatchSnapshot` | class | `class DispatchSnapshot` | Bounded exact-owner local allowlist; removal denies subsequent checks. | [L320](../../../src/mirrormind/api/durable_jobs.py#L320) |
| `DispatchSnapshot._unique` | method | `def _unique(self) -> DispatchSnapshot` | — | [L327](../../../src/mirrormind/api/durable_jobs.py#L327) |
| `_Claim` | class | `class _Claim` | Internal fenced reservation; does not launch or authorize a process by itself. | [L334](../../../src/mirrormind/api/durable_jobs.py#L334) |
| `_canonical` | function | `def _canonical(request: JobInput) -> str` | — | [L347](../../../src/mirrormind/api/durable_jobs.py#L347) |
| `_digest` | function | `def _digest(payload: str) -> str` | — | [L359](../../../src/mirrormind/api/durable_jobs.py#L359) |
| `_job_budget_reservation` | function | `def _job_budget_reservation(request: JobInput) -> LocalBudgetUsage` | Reserve the fixed retail experiment's reviewed run and step counts. | [L363](../../../src/mirrormind/api/durable_jobs.py#L363) |
| `_job_budget_actual` | function | `def _job_budget_actual(request: JobInput, *, wall_ms: int, model_usage: LocalBudgetUsage) -> LocalBudgetUsage` | — | [L376](../../../src/mirrormind/api/durable_jobs.py#L376) |
| `_receipt` | function | `def _receipt(row: sqlite3.Row) -> JobReceipt` | — | [L393](../../../src/mirrormind/api/durable_jobs.py#L393) |
| `_local_database_path` | function | `def _local_database_path(path: Path, *, must_exist: bool) -> bool` | — | [L442](../../../src/mirrormind/api/durable_jobs.py#L442) |
| `_validate_job_schema` | function | `def _validate_job_schema(con: sqlite3.Connection) -> None` | — | [L453](../../../src/mirrormind/api/durable_jobs.py#L453) |
| `_validate_job_collection` | function | `def _validate_job_collection(rows: list[sqlite3.Row]) -> int` | Check canonical row contracts, quotas, idempotency and global execution count. | [L467](../../../src/mirrormind/api/durable_jobs.py#L467) |
| `_validate_job_rows` | function | `def _validate_job_rows(con: sqlite3.Connection) -> tuple[int, LocalBudgetPolicy \| None]` | Validate every canonical row, collection invariant and budget reservation. | [L491](../../../src/mirrormind/api/durable_jobs.py#L491) |
| `_connect_job_database_readonly` | function | `def _connect_job_database_readonly(path: Path, *, timeout: float=0.25) -> sqlite3.Connection` | — | [L501](../../../src/mirrormind/api/durable_jobs.py#L501) |
| `_validate_job_database` | function | `def _validate_job_database(path: Path, *, expected_budget_policy: LocalBudgetPolicy \| None \| object=_NO_EXPECTED_POLICY) -> int` | Check exact schema, SQLite integrity and every semantic invariant. | [L514](../../../src/mirrormind/api/durable_jobs.py#L514) |
| `_database_sha256` | function | `def _database_sha256(path: Path) -> str` | — | [L548](../../../src/mirrormind/api/durable_jobs.py#L548) |
| `_copy_job_database` | function | `def _copy_job_database(source: Path, destination: Path, *, expected_budget_policy: LocalBudgetPolicy \| None \| object=_NO_EXPECTED_POLICY) -> JobBackupReceipt` | — | [L556](../../../src/mirrormind/api/durable_jobs.py#L556) |
| `_migrate_v3_job_database` | function | `def _migrate_v3_job_database(source: Path, destination: Path) -> None` | Copy a valid schema-3 store to schema 4 without changing the source file. | [L643](../../../src/mirrormind/api/durable_jobs.py#L643) |
| `JobStore` | class | `class JobStore` | Local SQLite state, owner admission, quota accounting and fenced job transitions. | [L731](../../../src/mirrormind/api/durable_jobs.py#L731) |
| `JobStore.__init__` | method | `def __init__(self, path: Path, authority: ResourceAuthorizer, *, create: bool=False, clock: Callable[[], int] \| None=None, budget_policy: LocalBudgetPolicy \| None=None) -> None` | — | [L739](../../../src/mirrormind/api/durable_jobs.py#L739) |
| `JobStore.path` | method | `def path(self) -> Path` | — | [L769](../../../src/mirrormind/api/durable_jobs.py#L769) |
| `JobStore.health_snapshot` | method | `def health_snapshot(self) -> JobHealthSnapshot` | Return state totals only; exceptions indicate an unavailable store. | [L772](../../../src/mirrormind/api/durable_jobs.py#L772) |
| `JobStore.backup_to` | method | `def backup_to(self, destination: Path) -> JobBackupReceipt` | Create a validated SQLite snapshot at a new local path without overwrite. | [L787](../../../src/mirrormind/api/durable_jobs.py#L787) |
| `JobStore.migrate_schema_v3` | method | `def migrate_schema_v3(cls, source: Path, destination: Path, authority: ResourceAuthorizer, *, clock: Callable[[], int] \| None=None) -> JobStore` | Copy a valid v3 database to v4; preserve the source and add no budget policy. | [L792](../../../src/mirrormind/api/durable_jobs.py#L792) |
| `JobStore.restore_from` | method | `def restore_from(cls, source: Path, destination: Path, authority: ResourceAuthorizer, *, clock: Callable[[], int] \| None=None, budget_policy: LocalBudgetPolicy \| None=None) -> JobStore` | Restore a validated snapshot to a new path; never replace a live store. | [L807](../../../src/mirrormind/api/durable_jobs.py#L807) |
| `JobStore._connection` | method | `def _connection(self, *, check_schema: bool=True) -> Iterator[sqlite3.Connection]` | — | [L821](../../../src/mirrormind/api/durable_jobs.py#L821) |
| `JobStore._now` | method | `def _now(self) -> int` | — | [L847](../../../src/mirrormind/api/durable_jobs.py#L847) |
| `JobStore._owner` | method | `def _owner(self, principal: AuthenticatedPrincipal, operation: Literal['submit', 'read', 'cancel']) -> tuple[str, str, str]` | — | [L857](../../../src/mirrormind/api/durable_jobs.py#L857) |
| `JobStore._find` | method | `def _find(con: sqlite3.Connection, owner: tuple[str, str, str], job_id: str) -> sqlite3.Row` | — | [L863](../../../src/mirrormind/api/durable_jobs.py#L863) |
| `JobStore._transition` | method | `def _transition(con: sqlite3.Connection, row: sqlite3.Row, state: str, failure: FailureCode \| None=None) -> JobReceipt` | — | [L873](../../../src/mirrormind/api/durable_jobs.py#L873) |
| `JobStore._settle` | method | `def _settle(cls, con: sqlite3.Connection, row: sqlite3.Row, now: int, *, cancel: bool=False) -> JobReceipt` | — | [L885](../../../src/mirrormind/api/durable_jobs.py#L885) |
| `JobStore.submit` | method | `def submit(self, principal: AuthenticatedPrincipal, idem: str, request: JobInput) -> JobReceipt` | — | [L901](../../../src/mirrormind/api/durable_jobs.py#L901) |
| `JobStore.get` | method | `def get(self, principal: AuthenticatedPrincipal, job_id: str) -> JobReceipt` | — | [L932](../../../src/mirrormind/api/durable_jobs.py#L932) |
| `JobStore.cancel` | method | `def cancel(self, principal: AuthenticatedPrincipal, job_id: str) -> JobReceipt` | — | [L937](../../../src/mirrormind/api/durable_jobs.py#L937) |
| `JobStore._dispatch_allowed` | method | `def _dispatch_allowed(self, row: sqlite3.Row, source: Callable[[], DispatchSnapshot \| None]) -> bool` | — | [L942](../../../src/mirrormind/api/durable_jobs.py#L942) |
| `JobStore._claim` | method | `def _claim(self, source: Callable[[], DispatchSnapshot \| None]) -> _Claim \| None` | Reserve one row atomically for the fixed local supervisor. | [L958](../../../src/mirrormind/api/durable_jobs.py#L958) |
| `JobStore._matching_claim` | method | `def _matching_claim(con: sqlite3.Connection, claim: _Claim) -> sqlite3.Row \| None` | — | [L1006](../../../src/mirrormind/api/durable_jobs.py#L1006) |
| `JobStore._check_claim` | method | `def _check_claim(self, claim: _Claim, source: Callable[[], DispatchSnapshot \| None]) -> bool` | — | [L1020](../../../src/mirrormind/api/durable_jobs.py#L1020) |
| `JobStore.reserve_model_allowance` | method | `def reserve_model_allowance(self, claim: _Claim, additional: LocalBudgetUsage, source: Callable[[], DispatchSnapshot \| None]) -> LocalBudgetUsage \| None` | Reserve synthetic model counters before a local provider adapter is invoked. | [L1043](../../../src/mirrormind/api/durable_jobs.py#L1043) |
| `JobStore._timeout_claim` | method | `def _timeout_claim(self, claim: _Claim) -> bool` | Persist the supervisor's monotonic hard deadline for the exact live fence. | [L1069](../../../src/mirrormind/api/durable_jobs.py#L1069) |
| `JobStore._fail_claim` | method | `def _fail_claim(self, claim: _Claim, code: Literal['worker_failed', 'invalid_output']) -> bool` | — | [L1080](../../../src/mirrormind/api/durable_jobs.py#L1080) |
| `JobStore._complete_claim` | method | `def _complete_claim(self, claim: _Claim, output: object, source: Callable[[], DispatchSnapshot \| None], *, monotonic_started: float \| None=None, model_usage: LocalBudgetUsage \| None=None) -> bool` | Commit only a validated result under current authority and the exact live fence. | [L1096](../../../src/mirrormind/api/durable_jobs.py#L1096) |
| `JobStore.result` | method | `def result(self, principal: AuthenticatedPrincipal, job_id: str) -> JobResult` | — | [L1188](../../../src/mirrormind/api/durable_jobs.py#L1188) |

## `mirrormind.api.job_supervisor`

Source: [`src/mirrormind/api/job_supervisor.py`](../../../src/mirrormind/api/job_supervisor.py)

Static imports (including inside functions): `__future__`, `collections.abc`, `contextlib`, `ctypes`, `errno`, `importlib`, `logging`, `mirrormind.api`, `mirrormind.api.durable_jobs`, `mirrormind.api.job_worker_protocol`, `os`, `pathlib`, `queue`, `signal`, `subprocess`, `sys`, `threading`, `time`, `typing`

| Symbol | Kind | Signature | Docstring first line | Source |
| --- | --- | --- | --- | --- |
| `_worker_argv` | function | `def _worker_argv() -> list[str]` | Launch the fixed module in the current runtime without a Windows venv shim. | [L40](../../../src/mirrormind/api/job_supervisor.py#L40) |
| `_worker_environment` | function | `def _worker_environment() -> dict[str, str]` | Construct a minimal environment with no inherited credentials or overrides. | [L57](../../../src/mirrormind/api/job_supervisor.py#L57) |
| `_BoundedDispatchSource` | class | `class _BoundedDispatchSource` | Bound a trusted local authority callback and poison it after a timeout. | [L75](../../../src/mirrormind/api/job_supervisor.py#L75) |
| `_BoundedDispatchSource.__init__` | method | `def __init__(self, source: Callable[[], DispatchSnapshot \| None]) -> None` | — | [L78](../../../src/mirrormind/api/job_supervisor.py#L78) |
| `_BoundedDispatchSource.__call__` | method | `def __call__(self) -> DispatchSnapshot \| None` | — | [L84](../../../src/mirrormind/api/job_supervisor.py#L84) |
| `_BoundedReader` | class | `class _BoundedReader` | Drain a child pipe while retaining at most its declared byte budget. | [L116](../../../src/mirrormind/api/job_supervisor.py#L116) |
| `_BoundedReader.__init__` | method | `def __init__(self, pipe: IO[bytes], limit: int) -> None` | — | [L119](../../../src/mirrormind/api/job_supervisor.py#L119) |
| `_BoundedReader.start` | method | `def start(self) -> None` | — | [L127](../../../src/mirrormind/api/job_supervisor.py#L127) |
| `_BoundedReader._drain` | method | `def _drain(self) -> None` | — | [L130](../../../src/mirrormind/api/job_supervisor.py#L130) |
| `_BoundedReader.join` | method | `def join(self, timeout: float) -> bool` | — | [L146](../../../src/mirrormind/api/job_supervisor.py#L146) |
| `_BoundedReader.data` | method | `def data(self) -> bytes` | — | [L151](../../../src/mirrormind/api/job_supervisor.py#L151) |
| `_WindowsCtypesApi` | class | `class _WindowsCtypesApi` | Narrow typed view of Windows-only ctypes exports used by supervision. | [L155](../../../src/mirrormind/api/job_supervisor.py#L155) |
| `_WindowsMsvcrtApi` | class | `class _WindowsMsvcrtApi` | Narrow typed view of the CRT byte-range lock used on Windows. | [L162](../../../src/mirrormind/api/job_supervisor.py#L162) |
| `_windows_ctypes_api` | function | `def _windows_ctypes_api() -> _WindowsCtypesApi` | — | [L170](../../../src/mirrormind/api/job_supervisor.py#L170) |
| `_windows_msvcrt_api` | function | `def _windows_msvcrt_api() -> _WindowsMsvcrtApi` | — | [L176](../../../src/mirrormind/api/job_supervisor.py#L176) |
| `_windows_kernel32` | function | `def _windows_kernel32()` | — | [L182](../../../src/mirrormind/api/job_supervisor.py#L182) |
| `_create_windows_job` | function | `def _create_windows_job(process: subprocess.Popen[bytes]) -> int \| None` | — | [L202](../../../src/mirrormind/api/job_supervisor.py#L202) |
| `_signal_process_group` | function | `def _signal_process_group(pid: int, signal_name: str) -> None` | — | [L261](../../../src/mirrormind/api/job_supervisor.py#L261) |
| `_child_resource_baseline` | function | `def _child_resource_baseline() -> tuple[float, float] \| None` | — | [L268](../../../src/mirrormind/api/job_supervisor.py#L268) |
| `_child_resource_usage` | function | `def _child_resource_usage(process: subprocess.Popen[bytes], baseline: tuple[float, float] \| None) -> dict[str, int \| None] \| None` | Collect process CPU and peak working set where the host exposes them. | [L279](../../../src/mirrormind/api/job_supervisor.py#L279) |
| `_ProcessTree` | class | `class _ProcessTree` | Own a new process group and, on Windows, a kill-on-close job object. | [L359](../../../src/mirrormind/api/job_supervisor.py#L359) |
| `_ProcessTree.__init__` | method | `def __init__(self, process: subprocess.Popen[bytes]) -> None` | — | [L362](../../../src/mirrormind/api/job_supervisor.py#L362) |
| `_ProcessTree.terminate` | method | `def terminate(self) -> None` | — | [L368](../../../src/mirrormind/api/job_supervisor.py#L368) |
| `_ProcessTree.close` | method | `def close(self) -> None` | — | [L405](../../../src/mirrormind/api/job_supervisor.py#L405) |
| `_WorkerLock` | class | `class _WorkerLock` | Nonblocking per-store process and OS lock, retained through child reaping. | [L415](../../../src/mirrormind/api/job_supervisor.py#L415) |
| `_WorkerLock.__init__` | method | `def __init__(self, store_path: Path) -> None` | — | [L418](../../../src/mirrormind/api/job_supervisor.py#L418) |
| `_WorkerLock.acquire` | method | `def acquire(self) -> bool` | — | [L424](../../../src/mirrormind/api/job_supervisor.py#L424) |
| `_WorkerLock.release` | method | `def release(self) -> None` | — | [L469](../../../src/mirrormind/api/job_supervisor.py#L469) |
| `_exclusive_worker_lock` | function | `def _exclusive_worker_lock(store_path: Path) -> Iterator[bool]` | — | [L491](../../../src/mirrormind/api/job_supervisor.py#L491) |
| `_Termination` | class | `class _Termination` | — | [L501](../../../src/mirrormind/api/job_supervisor.py#L501) |
| `_Termination.__init__` | method | `def __init__(self) -> None` | — | [L502](../../../src/mirrormind/api/job_supervisor.py#L502) |
| `_Termination.reason` | method | `def reason(self) -> str \| None` | — | [L507](../../../src/mirrormind/api/job_supervisor.py#L507) |
| `_Termination.set_once` | method | `def set_once(self, reason: str) -> None` | — | [L511](../../../src/mirrormind/api/job_supervisor.py#L511) |
| `LocalJobSupervisor` | class | `class LocalJobSupervisor` | Run one owner-authorized synthetic job; no API route or configurable command. | [L517](../../../src/mirrormind/api/job_supervisor.py#L517) |
| `LocalJobSupervisor.__init__` | method | `def __init__(self, store: JobStore, dispatch_source: Callable[[], DispatchSnapshot \| None]) -> None` | — | [L520](../../../src/mirrormind/api/job_supervisor.py#L520) |
| `LocalJobSupervisor.last_worker_metrics` | method | `def last_worker_metrics(self) -> dict[str, int \| None] \| None` | Return CPU/peak-memory observations for the most recent child, if available. | [L529](../../../src/mirrormind/api/job_supervisor.py#L529) |
| `LocalJobSupervisor.run_once` | method | `def run_once(self) -> bool` | Claim and handle at most one job; False means busy or no executable claim. | [L533](../../../src/mirrormind/api/job_supervisor.py#L533) |
| `LocalJobSupervisor._execute` | method | `def _execute(self, claim: _Claim) -> bool` | — | [L546](../../../src/mirrormind/api/job_supervisor.py#L546) |

## `mirrormind.api.job_worker_protocol`

Source: [`src/mirrormind/api/job_worker_protocol.py`](../../../src/mirrormind/api/job_worker_protocol.py)

Static imports (including inside functions): `.durable_jobs`, `__future__`, `pydantic`, `typing`

| Symbol | Kind | Signature | Docstring first line | Source |
| --- | --- | --- | --- | --- |
| `SyntheticWorkerRequest` | class | `class SyntheticWorkerRequest` | Only a fenced job input and fixed code-owned workload cross stdin. | [L24](../../../src/mirrormind/api/job_worker_protocol.py#L24) |
| `SyntheticWorkerRequest._bind_input` | method | `def _bind_input(self) -> SyntheticWorkerRequest` | — | [L36](../../../src/mirrormind/api/job_worker_protocol.py#L36) |
| `SyntheticWorkerResponse` | class | `class SyntheticWorkerResponse` | The parent revalidates workflow semantics before persisting this output. | [L43](../../../src/mirrormind/api/job_worker_protocol.py#L43) |
| `encode_worker_request` | function | `def encode_worker_request(request: SyntheticWorkerRequest) -> bytes` | Return the one-line canonical request, including its newline terminator. | [L55](../../../src/mirrormind/api/job_worker_protocol.py#L55) |
| `decode_worker_response` | function | `def decode_worker_response(payload: bytes) -> SyntheticWorkerResponse` | Reject framing ambiguity and noncanonical responses before contract binding. | [L63](../../../src/mirrormind/api/job_worker_protocol.py#L63) |

## `mirrormind.api.local_budgets`

Source: [`src/mirrormind/api/local_budgets.py`](../../../src/mirrormind/api/local_budgets.py)

Static imports (including inside functions): `__future__`, `collections.abc`, `json`, `pydantic`, `re`, `sqlite3`, `typing`

| Symbol | Kind | Signature | Docstring first line | Source |
| --- | --- | --- | --- | --- |
| `BudgetLimit` | class | `class BudgetLimit` | A local owner or tenant reservation would exceed its supplied policy. | [L64](../../../src/mirrormind/api/local_budgets.py#L64) |
| `LocalBudgetUsage` | class | `class LocalBudgetUsage` | Strict synthetic resource counters; values are not money or provider bills. | [L68](../../../src/mirrormind/api/local_budgets.py#L68) |
| `LocalBudgetUsage.plus` | method | `def plus(self, other: LocalBudgetUsage) -> LocalBudgetUsage` | — | [L79](../../../src/mirrormind/api/local_budgets.py#L79) |
| `LocalBudgetUsage.fits_within` | method | `def fits_within(self, limit: LocalBudgetUsage) -> bool` | — | [L85](../../../src/mirrormind/api/local_budgets.py#L85) |
| `LocalBudgetPolicy` | class | `class LocalBudgetPolicy` | Explicit immutable local policy; no defaults, calendar reset, or production claim. | [L91](../../../src/mirrormind/api/local_budgets.py#L91) |
| `LocalBudgetPolicy.validate_version` | method | `def validate_version(self) -> Self` | — | [L100](../../../src/mirrormind/api/local_budgets.py#L100) |
| `_zero` | function | `def _zero() -> LocalBudgetUsage` | — | [L106](../../../src/mirrormind/api/local_budgets.py#L106) |
| `_canonical_policy` | function | `def _canonical_policy(policy: LocalBudgetPolicy) -> str` | — | [L110](../../../src/mirrormind/api/local_budgets.py#L110) |
| `install_budget_schema` | function | `def install_budget_schema(con: sqlite3.Connection, policy: LocalBudgetPolicy \| None) -> None` | Create versioned local ledger tables and optionally persist an explicit policy. | [L114](../../../src/mirrormind/api/local_budgets.py#L114) |
| `read_budget_policy` | function | `def read_budget_policy(con: sqlite3.Connection) -> LocalBudgetPolicy \| None` | — | [L125](../../../src/mirrormind/api/local_budgets.py#L125) |
| `_usage_from_row` | function | `def _usage_from_row(row: sqlite3.Row, columns: tuple[str, ...]) -> LocalBudgetUsage` | — | [L140](../../../src/mirrormind/api/local_budgets.py#L140) |
| `_charge_from_row` | function | `def _charge_from_row(row: sqlite3.Row) -> LocalBudgetUsage` | — | [L146](../../../src/mirrormind/api/local_budgets.py#L146) |
| `_owner` | function | `def _owner(row: sqlite3.Row) -> tuple[str, str, str]` | — | [L154](../../../src/mirrormind/api/local_budgets.py#L154) |
| `_charge_totals` | function | `def _charge_totals(con: sqlite3.Connection, *, policy_version: str, owner: tuple[str, str, str], scope: str, exclude: tuple[str, int] \| None=None) -> LocalBudgetUsage` | — | [L158](../../../src/mirrormind/api/local_budgets.py#L158) |
| `ensure_budget_capacity` | function | `def ensure_budget_capacity(con: sqlite3.Connection, policy: LocalBudgetPolicy, owner: tuple[str, str, str], requested: LocalBudgetUsage, *, exclude: tuple[str, int] \| None=None) -> None` | Check both owner and tenant lifetime caps inside the caller's write transaction. | [L188](../../../src/mirrormind/api/local_budgets.py#L188) |
| `_insert_reservation` | function | `def _insert_reservation(con: sqlite3.Connection, *, job_id: str, generation: int, policy: LocalBudgetPolicy, reserved: LocalBudgetUsage) -> None` | — | [L210](../../../src/mirrormind/api/local_budgets.py#L210) |
| `reserve_initial_budget` | function | `def reserve_initial_budget(con: sqlite3.Connection, *, job_id: str, owner: tuple[str, str, str], policy: LocalBudgetPolicy, reserved: LocalBudgetUsage) -> None` | — | [L227](../../../src/mirrormind/api/local_budgets.py#L227) |
| `prepare_attempt_budget` | function | `def prepare_attempt_budget(con: sqlite3.Connection, *, job_id: str, previous_generation: int, generation: int, owner: tuple[str, str, str], policy: LocalBudgetPolicy, reserved: LocalBudgetUsage) -> None` | Bind first reservation to its claim or reserve a fenced retry atomically. | [L241](../../../src/mirrormind/api/local_budgets.py#L241) |
| `reserve_model_allowance` | function | `def reserve_model_allowance(con: sqlite3.Connection, *, job_id: str, generation: int, owner: tuple[str, str, str], policy: LocalBudgetPolicy, additional: LocalBudgetUsage) -> LocalBudgetUsage` | Extend a live fenced reservation before a synthetic provider call. | [L267](../../../src/mirrormind/api/local_budgets.py#L267) |
| `settle_budget` | function | `def settle_budget(con: sqlite3.Connection, *, job_id: str, generation: int, actual: LocalBudgetUsage) -> None` | — | [L303](../../../src/mirrormind/api/local_budgets.py#L303) |
| `close_budget_for_transition` | function | `def close_budget_for_transition(con: sqlite3.Connection, *, row: sqlite3.Row, next_state: str) -> None` | Forfeit uncertain running work; release queued work that never started. | [L327](../../../src/mirrormind/api/local_budgets.py#L327) |
| `validate_budget_storage` | function | `def validate_budget_storage(con: sqlite3.Connection, jobs: Iterable[sqlite3.Row]) -> LocalBudgetPolicy \| None` | Validate policy, every fence/status link, counters and aggregate quota totals. | [L360](../../../src/mirrormind/api/local_budgets.py#L360) |

## `mirrormind.api.resource_authorization`

Source: [`src/mirrormind/api/resource_authorization.py`](../../../src/mirrormind/api/resource_authorization.py)

Static imports (including inside functions): `.auth`, `__future__`, `dataclasses`, `mirrormind.modules.agents.contracts`, `mirrormind.modules.agents.orchestrator`, `mirrormind.modules.agents.synthetic_tools`, `mirrormind.modules.retrieval.contracts`, `mirrormind.modules.retrieval.index`, `pydantic`, `re`, `typing`

| Symbol | Kind | Signature | Docstring first line | Source |
| --- | --- | --- | --- | --- |
| `ResourceDenied` | class | `class ResourceDenied` | Uniform denial independent of resource existence or identity details. | [L48](../../../src/mirrormind/api/resource_authorization.py#L48) |
| `ResourceDenied.__init__` | method | `def __init__(self) -> None` | — | [L51](../../../src/mirrormind/api/resource_authorization.py#L51) |
| `_Partition` | class | `class _Partition` | — | [L55](../../../src/mirrormind/api/resource_authorization.py#L55) |
| `_Partition.validate_issuer` | method | `def validate_issuer(cls, value: str) -> str` | — | [L62](../../../src/mirrormind/api/resource_authorization.py#L62) |
| `ResourceGrant` | class | `class ResourceGrant` | Exact synthetic grant keyed by issuer, subject and tenant, with opaque local ACL ID. | [L67](../../../src/mirrormind/api/resource_authorization.py#L67) |
| `ResourceGrant.validate_subject` | method | `def validate_subject(cls, value: str) -> str` | — | [L77](../../../src/mirrormind/api/resource_authorization.py#L77) |
| `ResourceGrant.unique_grants` | method | `def unique_grants(cls, value: tuple[str, ...]) -> tuple[str, ...]` | — | [L84](../../../src/mirrormind/api/resource_authorization.py#L84) |
| `TenantCorpus` | class | `class TenantCorpus` | Operator-owned bounded fictional corpus for exactly one issuer/tenant partition. | [L90](../../../src/mirrormind/api/resource_authorization.py#L90) |
| `TenantCorpus.validate_documents` | method | `def validate_documents(cls, value: tuple[EvidenceDocument, ...]) -> tuple[EvidenceDocument, ...]` | — | [L97](../../../src/mirrormind/api/resource_authorization.py#L97) |
| `ResourceAuthorizer` | class | `class ResourceAuthorizer` | Immutable local grant snapshot. Principals must come from a trusted verified boundary. | [L107](../../../src/mirrormind/api/resource_authorization.py#L107) |
| `ResourceAuthorizer.__init__` | method | `def __init__(self, grants: tuple[ResourceGrant, ...], corpora: tuple[TenantCorpus, ...]) -> None` | — | [L117](../../../src/mirrormind/api/resource_authorization.py#L117) |
| `ResourceAuthorizer._grant` | method | `def _grant(self, principal: AuthenticatedPrincipal, scope: str) -> ResourceGrant` | — | [L153](../../../src/mirrormind/api/resource_authorization.py#L153) |
| `ResourceAuthorizer.authorize_job` | method | `def authorize_job(self, principal: AuthenticatedPrincipal, operation: Literal['submit', 'read', 'cancel']) -> None` | Local synthetic job admission; not durable dispatch authority. | [L170](../../../src/mirrormind/api/resource_authorization.py#L170) |
| `ResourceAuthorizer.permits_job_dispatch` | method | `def permits_job_dispatch(self, owner: tuple[str, str, str]) -> bool` | Check the current local resource grant; does not confer execution authority. | [L181](../../../src/mirrormind/api/resource_authorization.py#L181) |
| `ResourceAuthorizer._index` | method | `def _index(self, grant: ResourceGrant) -> InMemoryEvidenceIndex` | — | [L186](../../../src/mirrormind/api/resource_authorization.py#L186) |
| `ResourceAuthorizer.search` | method | `def search(self, principal: AuthenticatedPrincipal, query: EvidenceQuery) -> EvidenceRetrievalResult` | Authorize before indexing; request filters may narrow but never enlarge access. | [L192](../../../src/mirrormind/api/resource_authorization.py#L192) |
| `ResourceAuthorizer.run` | method | `def run(self, principal: AuthenticatedPrincipal, request: AgentRunRequest, provider: AgentProvider) -> AgentRunReport` | Authorize the entire requested tool set before any provider turn or indexing. | [L205](../../../src/mirrormind/api/resource_authorization.py#L205) |

## `mirrormind.api.routes.__init__`

Source: [`src/mirrormind/api/routes/__init__.py`](../../../src/mirrormind/api/routes/__init__.py)

No top-level classes or functions.

## `mirrormind.api.routes.decisions`

Source: [`src/mirrormind/api/routes/decisions.py`](../../../src/mirrormind/api/routes/decisions.py)

Static imports (including inside functions): `...domains.retail.synthetic_decision_workflow`, `..auth`, `fastapi`, `typing`

| Symbol | Kind | Signature | Docstring first line | Source |
| --- | --- | --- | --- | --- |
| `compare_synthetic_retail_decisions` | function | `def compare_synthetic_retail_decisions(request: SyntheticDecisionWorkflowRequest, _principal: Annotated[AuthenticatedPrincipal, Depends(require_tenant_scope('decisions:execute'))]) -> dict[str, object]` | Return a deterministic fictional comparison without writes or engine I/O. | [L16](../../../src/mirrormind/api/routes/decisions.py#L16) |

## `mirrormind.api.routes.scenarios`

Source: [`src/mirrormind/api/routes/scenarios.py`](../../../src/mirrormind/api/routes/scenarios.py)

Static imports (including inside functions): `...core.contracts`, `..auth`, `fastapi`, `typing`

| Symbol | Kind | Signature | Docstring first line | Source |
| --- | --- | --- | --- | --- |
| `validate_scenario` | function | `def validate_scenario(spec: ScenarioSpec, _principal: Annotated[AuthenticatedPrincipal, Depends(require_tenant_scope('scenarios:validate'))]) -> dict[str, object]` | — | [L13](../../../src/mirrormind/api/routes/scenarios.py#L13) |

## `mirrormind.api.routes.system`

Source: [`src/mirrormind/api/routes/system.py`](../../../src/mirrormind/api/routes/system.py)

Static imports (including inside functions): `fastapi`

| Symbol | Kind | Signature | Docstring first line | Source |
| --- | --- | --- | --- | --- |
| `health` | function | `def health() -> dict[str, str]` | — | [L8](../../../src/mirrormind/api/routes/system.py#L8) |
| `capabilities` | function | `def capabilities() -> dict[str, object]` | — | [L13](../../../src/mirrormind/api/routes/system.py#L13) |

## `mirrormind.api.synthetic_job_worker`

Source: [`src/mirrormind/api/synthetic_job_worker.py`](../../../src/mirrormind/api/synthetic_job_worker.py)

Static imports (including inside functions): `.durable_jobs`, `.job_worker_protocol`, `__future__`, `ctypes`, `mirrormind.domains.retail.synthetic_decision_workflow`, `os`, `signal`, `sys`, `threading`, `typing`

| Symbol | Kind | Signature | Docstring first line | Source |
| --- | --- | --- | --- | --- |
| `_install_parent_guard` | function | `def _install_parent_guard() -> threading.Event \| None` | Fail closed unless the code-owned supervisor process remains alive. | [L22](../../../src/mirrormind/api/synthetic_job_worker.py#L22) |
| `_run` | function | `def _run() -> int` | — | [L99](../../../src/mirrormind/api/synthetic_job_worker.py#L99) |

## `mirrormind.core.__init__`

Source: [`src/mirrormind/core/__init__.py`](../../../src/mirrormind/core/__init__.py)

No top-level classes or functions.

## `mirrormind.core.binary_types`

Source: [`src/mirrormind/core/binary_types.py`](../../../src/mirrormind/core/binary_types.py)

Static imports (including inside functions): `fractions`

No top-level classes or functions.

## `mirrormind.core.contracts`

Source: [`src/mirrormind/core/contracts.py`](../../../src/mirrormind/core/contracts.py)

Static imports (including inside functions): `pydantic`, `typing`

| Symbol | Kind | Signature | Docstring first line | Source |
| --- | --- | --- | --- | --- |
| `EvidenceRef` | class | `class EvidenceRef` | — | [L7](../../../src/mirrormind/core/contracts.py#L7) |
| `ForecastRef` | class | `class ForecastRef` | — | [L14](../../../src/mirrormind/core/contracts.py#L14) |
| `Intervention` | class | `class Intervention` | — | [L20](../../../src/mirrormind/core/contracts.py#L20) |
| `ExecutionBudget` | class | `class ExecutionBudget` | — | [L25](../../../src/mirrormind/core/contracts.py#L25) |
| `ScenarioSpec` | class | `class ScenarioSpec` | — | [L32](../../../src/mirrormind/core/contracts.py#L32) |
| `ScenarioSpec.check_budget` | method | `def check_budget(self) -> 'ScenarioSpec'` | — | [L47](../../../src/mirrormind/core/contracts.py#L47) |

## `mirrormind.core.decision_trace`

Source: [`src/mirrormind/core/decision_trace.py`](../../../src/mirrormind/core/decision_trace.py)

Static imports (including inside functions): `datetime`, `decimal`, `hashlib`, `json`, `pydantic`, `typing`

| Symbol | Kind | Signature | Docstring first line | Source |
| --- | --- | --- | --- | --- |
| `_TraceModel` | class | `class _TraceModel` | — | [L48](../../../src/mirrormind/core/decision_trace.py#L48) |
| `_require_timezone` | function | `def _require_timezone(value: datetime) -> datetime` | — | [L52](../../../src/mirrormind/core/decision_trace.py#L52) |
| `_require_optional_timezone` | function | `def _require_optional_timezone(value: datetime \| None) -> datetime \| None` | — | [L58](../../../src/mirrormind/core/decision_trace.py#L58) |
| `_canonical_decimal` | function | `def _canonical_decimal(value: Decimal) -> str` | Format a finite Decimal without consulting or rounding through context. | [L62](../../../src/mirrormind/core/decision_trace.py#L62) |
| `EvidenceReference` | class | `class EvidenceReference` | Opaque pointer supplied by a caller; not an authenticated source record. | [L72](../../../src/mirrormind/core/decision_trace.py#L72) |
| `ObservedFact` | class | `class ObservedFact` | One scalar observation, separate from estimates and modeled outcomes. | [L84](../../../src/mirrormind/core/decision_trace.py#L84) |
| `ForecastEstimate` | class | `class ForecastEstimate` | — | [L98](../../../src/mirrormind/core/decision_trace.py#L98) |
| `ModelingAssumption` | class | `class ModelingAssumption` | — | [L109](../../../src/mirrormind/core/decision_trace.py#L109) |
| `OutcomeMetric` | class | `class OutcomeMetric` | — | [L114](../../../src/mirrormind/core/decision_trace.py#L114) |
| `ConditionalOutcome` | class | `class ConditionalOutcome` | A declared conditional result; the reference does not prove execution. | [L120](../../../src/mirrormind/core/decision_trace.py#L120) |
| `MissingEvidence` | class | `class MissingEvidence` | — | [L139](../../../src/mirrormind/core/decision_trace.py#L139) |
| `CostMeasurement` | class | `class CostMeasurement` | — | [L147](../../../src/mirrormind/core/decision_trace.py#L147) |
| `CostMeasurement.check_measurement` | method | `def check_measurement(self) -> 'CostMeasurement'` | — | [L156](../../../src/mirrormind/core/decision_trace.py#L156) |
| `HumanReview` | class | `class HumanReview` | — | [L165](../../../src/mirrormind/core/decision_trace.py#L165) |
| `HumanReview.check_decision_fields` | method | `def check_decision_fields(self) -> 'HumanReview'` | — | [L174](../../../src/mirrormind/core/decision_trace.py#L174) |
| `DecisionTrace` | class | `class DecisionTrace` | Immutable v1 result shape; approval records review but grants no action. | [L189](../../../src/mirrormind/core/decision_trace.py#L189) |
| `DecisionTrace.result_sha256` | method | `def result_sha256(self) -> str` | Hash canonical result fields, excluding review to avoid circularity. | [L225](../../../src/mirrormind/core/decision_trace.py#L225) |
| `DecisionTrace.check_trace_references_and_cutoff` | method | `def check_trace_references_and_cutoff(self) -> 'DecisionTrace'` | — | [L247](../../../src/mirrormind/core/decision_trace.py#L247) |
| `ExecutionEvidence` | class | `class ExecutionEvidence` | Deterministic provenance for one selected or parity execution result. | [L332](../../../src/mirrormind/core/decision_trace.py#L332) |
| `ConditionalOutcomeV2` | class | `class ConditionalOutcomeV2` | A v2 outcome linked to the execution records that support its metrics. | [L345](../../../src/mirrormind/core/decision_trace.py#L345) |
| `DecisionTraceV2` | class | `class DecisionTraceV2` | Decision trace with explicit, linked simulation execution provenance. | [L353](../../../src/mirrormind/core/decision_trace.py#L353) |
| `DecisionTraceV2.check_execution_evidence` | method | `def check_execution_evidence(self) -> 'DecisionTraceV2'` | — | [L369](../../../src/mirrormind/core/decision_trace.py#L369) |

## `mirrormind.domains.__init__`

Source: [`src/mirrormind/domains/__init__.py`](../../../src/mirrormind/domains/__init__.py)

No top-level classes or functions.

## `mirrormind.domains.maintenance.__init__`

Source: [`src/mirrormind/domains/maintenance/__init__.py`](../../../src/mirrormind/domains/maintenance/__init__.py)

No top-level classes or functions.

## `mirrormind.domains.maintenance.contracts`

Source: [`src/mirrormind/domains/maintenance/contracts.py`](../../../src/mirrormind/domains/maintenance/contracts.py)

Static imports (including inside functions): `__future__`, `datetime`, `pydantic`, `typing`

| Symbol | Kind | Signature | Docstring first line | Source |
| --- | --- | --- | --- | --- |
| `DailyRecord` | class | `class DailyRecord` | One complete immutable fictional asset-day, with two distinct clocks. | [L17](../../../src/mirrormind/domains/maintenance/contracts.py#L17) |
| `DailyRecord.validate_record` | method | `def validate_record(self) -> DailyRecord` | — | [L33](../../../src/mirrormind/domains/maintenance/contracts.py#L33) |

## `mirrormind.domains.maintenance.generator`

Source: [`src/mirrormind/domains/maintenance/generator.py`](../../../src/mirrormind/domains/maintenance/generator.py)

Static imports (including inside functions): `__future__`, `datetime`, `mirrormind.domains.maintenance.contracts`, `mirrormind.domains.maintenance.innovations`

| Symbol | Kind | Signature | Docstring first line | Source |
| --- | --- | --- | --- | --- |
| `validate_history` | function | `def validate_history(records: tuple[DailyRecord, ...], *, assets: int, days: int) -> None` | Validate complete canonical asset-major prefixes, separately from as-of fitting. | [L14](../../../src/mirrormind/domains/maintenance/generator.py#L14) |
| `_bounds` | function | `def _bounds(assets: int, days: int) -> None` | — | [L30](../../../src/mirrormind/domains/maintenance/generator.py#L30) |
| `generate_history` | function | `def generate_history(kind: GeneratorKind, *, assets: int=ASSETS, days: int=DAYS) -> tuple[DailyRecord, ...]` | Generate the frozen cohort or a bounded prefix for structural tests. | [L37](../../../src/mirrormind/domains/maintenance/generator.py#L37) |

## `mirrormind.domains.maintenance.innovations`

Source: [`src/mirrormind/domains/maintenance/innovations.py`](../../../src/mirrormind/domains/maintenance/innovations.py)

Static imports (including inside functions): `__future__`, `hashlib`, `json`, `mirrormind.domains.maintenance.contracts`, `typing`

| Symbol | Kind | Signature | Docstring first line | Source |
| --- | --- | --- | --- | --- |
| `history_innovation` | function | `def history_innovation(kind: GeneratorKind, asset_index: int, day_index: int, channel: Channel) -> int` | Return the first unsigned 64 bits of the frozen canonical history hash. | [L14](../../../src/mirrormind/domains/maintenance/innovations.py#L14) |
| `hazard_ppm` | function | `def hazard_ppm(kind: GeneratorKind, asset_index: int, exposure_day: int) -> int` | Frozen fictional hazard on the positive exposure-day number. | [L27](../../../src/mirrormind/domains/maintenance/innovations.py#L27) |
| `failure_from_draw` | function | `def failure_from_draw(draw: int, ppm: int) -> bool` | Exact integer threshold comparison, including both endpoints. | [L40](../../../src/mirrormind/domains/maintenance/innovations.py#L40) |

## `mirrormind.domains.maintenance.metrics`

Source: [`src/mirrormind/domains/maintenance/metrics.py`](../../../src/mirrormind/domains/maintenance/metrics.py)

Static imports (including inside functions): `__future__`, `dataclasses`, `itertools`, `math`, `mirrormind.domains.maintenance.risk`

| Symbol | Kind | Signature | Docstring first line | Source |
| --- | --- | --- | --- | --- |
| `ReliabilityBin` | class | `class ReliabilityBin` | — | [L17](../../../src/mirrormind/domains/maintenance/metrics.py#L17) |
| `Scores` | class | `class Scores` | — | [L26](../../../src/mirrormind/domains/maintenance/metrics.py#L26) |
| `Diagnostics` | class | `class Diagnostics` | — | [L33](../../../src/mirrormind/domains/maintenance/metrics.py#L33) |
| `_probability` | function | `def _probability(value: float) -> None` | — | [L45](../../../src/mirrormind/domains/maintenance/metrics.py#L45) |
| `_scores` | function | `def _scores(pairs: list[tuple[float, int]]) -> Scores` | — | [L50](../../../src/mirrormind/domains/maintenance/metrics.py#L50) |
| `diagnostics` | function | `def diagnostics(pairs: tuple[tuple[RiskEstimate, int \| None], ...]) -> Diagnostics` | Compute both scores on the exact same eligible, known-label denominator. | [L65](../../../src/mirrormind/domains/maintenance/metrics.py#L65) |

## `mirrormind.domains.maintenance.policies`

Source: [`src/mirrormind/domains/maintenance/policies.py`](../../../src/mirrormind/domains/maintenance/policies.py)

Static imports (including inside functions): `__future__`, `dataclasses`, `hashlib`, `json`, `mirrormind.domains.maintenance.contracts`, `mirrormind.domains.maintenance.innovations`, `mirrormind.domains.maintenance.risk`, `mirrormind.domains.maintenance.temporal`, `typing`

| Symbol | Kind | Signature | Docstring first line | Source |
| --- | --- | --- | --- | --- |
| `InitialAsset` | class | `class InitialAsset` | — | [L24](../../../src/mirrormind/domains/maintenance/policies.py#L24) |
| `InitialAsset.__post_init__` | method | `def __post_init__(self) -> None` | — | [L28](../../../src/mirrormind/domains/maintenance/policies.py#L28) |
| `PolicyMetrics` | class | `class PolicyMetrics` | — | [L36](../../../src/mirrormind/domains/maintenance/policies.py#L36) |
| `PolicyMetrics.planned_downtime_hours` | method | `def planned_downtime_hours(self) -> int` | — | [L45](../../../src/mirrormind/domains/maintenance/policies.py#L45) |
| `PolicyMetrics.unplanned_downtime_hours` | method | `def unplanned_downtime_hours(self) -> int` | — | [L49](../../../src/mirrormind/domains/maintenance/policies.py#L49) |
| `PolicyMetrics.downtime_hours` | method | `def downtime_hours(self) -> int` | — | [L53](../../../src/mirrormind/domains/maintenance/policies.py#L53) |
| `PolicyMetrics.cost_units` | method | `def cost_units(self) -> int` | — | [L57](../../../src/mirrormind/domains/maintenance/policies.py#L57) |
| `PolicyMetrics.availability` | method | `def availability(self) -> float` | — | [L61](../../../src/mirrormind/domains/maintenance/policies.py#L61) |
| `PolicyMetrics.maintenance_count` | method | `def maintenance_count(self) -> int` | — | [L65](../../../src/mirrormind/domains/maintenance/policies.py#L65) |
| `PairedRun` | class | `class PairedRun` | — | [L70](../../../src/mirrormind/domains/maintenance/policies.py#L70) |
| `PairedRun.cost_deltas` | method | `def cost_deltas(self) -> tuple[int, int]` | — | [L77](../../../src/mirrormind/domains/maintenance/policies.py#L77) |
| `Comparison` | class | `class Comparison` | — | [L83](../../../src/mirrormind/domains/maintenance/policies.py#L83) |
| `Comparison.abstained` | method | `def abstained(self) -> bool` | — | [L92](../../../src/mirrormind/domains/maintenance/policies.py#L92) |
| `simulation_innovation` | function | `def simulation_innovation(kind: GeneratorKind, replication: int, asset_index: int, day: int) -> int` | A draw keyed by exogenous coordinates only, independent of policy. | [L96](../../../src/mirrormind/domains/maintenance/policies.py#L96) |
| `_simulate` | function | `def _simulate(kind: GeneratorKind, policy: Policy, assets: tuple[InitialAsset, ...], fit: HazardFit, replication: int, days: int) -> PolicyMetrics` | — | [L110](../../../src/mirrormind/domains/maintenance/policies.py#L110) |
| `simulate_pair` | function | `def simulate_pair(kind: GeneratorKind, assets: tuple[InitialAsset, ...], fit: HazardFit, replication: int, *, days: int=HORIZON) -> PairedRun` | Bounded paired run, with independent state per alternative; short prefixes for tests. | [L144](../../../src/mirrormind/domains/maintenance/policies.py#L144) |
| `compare_policies` | function | `def compare_policies(kind: GeneratorKind, records: tuple[DailyRecord, ...]) -> Comparison` | Use only origin-126 available evidence; freeze fit and initial selection across runs. | [L164](../../../src/mirrormind/domains/maintenance/policies.py#L164) |

## `mirrormind.domains.maintenance.report_contract`

Source: [`src/mirrormind/domains/maintenance/report_contract.py`](../../../src/mirrormind/domains/maintenance/report_contract.py)

Static imports (including inside functions): `__future__`, `mirrormind.core.decision_trace`, `mirrormind.domains.maintenance.contracts`, `mirrormind.domains.maintenance.metrics`, `mirrormind.domains.maintenance.risk`, `mirrormind.domains.maintenance.temporal`, `mirrormind.domains.maintenance.trace`, `pydantic`, `typing`

| Symbol | Kind | Signature | Docstring first line | Source |
| --- | --- | --- | --- | --- |
| `_StrictReport` | class | `class _StrictReport` | — | [L20](../../../src/mirrormind/domains/maintenance/report_contract.py#L20) |
| `BinReport` | class | `class BinReport` | — | [L24](../../../src/mirrormind/domains/maintenance/report_contract.py#L24) |
| `ScoreReport` | class | `class ScoreReport` | — | [L32](../../../src/mirrormind/domains/maintenance/report_contract.py#L32) |
| `DiagnosticsReport` | class | `class DiagnosticsReport` | — | [L38](../../../src/mirrormind/domains/maintenance/report_contract.py#L38) |
| `DiagnosticsReport.check_denominators` | method | `def check_denominators(self) -> DiagnosticsReport` | — | [L50](../../../src/mirrormind/domains/maintenance/report_contract.py#L50) |
| `PhaseReport` | class | `class PhaseReport` | — | [L68](../../../src/mirrormind/domains/maintenance/report_contract.py#L68) |
| `PhaseReport.check_phase` | method | `def check_phase(self) -> PhaseReport` | — | [L74](../../../src/mirrormind/domains/maintenance/report_contract.py#L74) |
| `InitialAssetReport` | class | `class InitialAssetReport` | — | [L80](../../../src/mirrormind/domains/maintenance/report_contract.py#L80) |
| `InitialAssetReport.check_age` | method | `def check_age(self) -> InitialAssetReport` | — | [L85](../../../src/mirrormind/domains/maintenance/report_contract.py#L85) |
| `FitReport` | class | `class FitReport` | — | [L91](../../../src/mirrormind/domains/maintenance/report_contract.py#L91) |
| `FitReport.check_counts` | method | `def check_counts(self) -> FitReport` | — | [L96](../../../src/mirrormind/domains/maintenance/report_contract.py#L96) |
| `PolicyMetricReport` | class | `class PolicyMetricReport` | — | [L102](../../../src/mirrormind/domains/maintenance/report_contract.py#L102) |
| `PolicyMetricReport.check_accounting` | method | `def check_accounting(self) -> PolicyMetricReport` | — | [L116](../../../src/mirrormind/domains/maintenance/report_contract.py#L116) |
| `AlternativesReport` | class | `class AlternativesReport` | — | [L127](../../../src/mirrormind/domains/maintenance/report_contract.py#L127) |
| `RunReport` | class | `class RunReport` | — | [L133](../../../src/mirrormind/domains/maintenance/report_contract.py#L133) |
| `RunReport.check_deltas` | method | `def check_deltas(self) -> RunReport` | — | [L139](../../../src/mirrormind/domains/maintenance/report_contract.py#L139) |
| `ComparisonReport` | class | `class ComparisonReport` | — | [L148](../../../src/mirrormind/domains/maintenance/report_contract.py#L148) |
| `ComparisonReport.check_comparison` | method | `def check_comparison(self) -> ComparisonReport` | — | [L158](../../../src/mirrormind/domains/maintenance/report_contract.py#L158) |
| `PolicyStudyReport` | class | `class PolicyStudyReport` | — | [L172](../../../src/mirrormind/domains/maintenance/report_contract.py#L172) |
| `PolicyStudyReport.check_digest` | method | `def check_digest(self) -> PolicyStudyReport` | — | [L183](../../../src/mirrormind/domains/maintenance/report_contract.py#L183) |
| `StudyReport` | class | `class StudyReport` | — | [L189](../../../src/mirrormind/domains/maintenance/report_contract.py#L189) |
| `StudyReport.check_trace` | method | `def check_trace(self) -> StudyReport` | — | [L198](../../../src/mirrormind/domains/maintenance/report_contract.py#L198) |
| `MaintenanceReport` | class | `class MaintenanceReport` | — | [L211](../../../src/mirrormind/domains/maintenance/report_contract.py#L211) |
| `MaintenanceReport.check_report` | method | `def check_report(self) -> MaintenanceReport` | — | [L225](../../../src/mirrormind/domains/maintenance/report_contract.py#L225) |

## `mirrormind.domains.maintenance.risk`

Source: [`src/mirrormind/domains/maintenance/risk.py`](../../../src/mirrormind/domains/maintenance/risk.py)

Static imports (including inside functions): `__future__`, `dataclasses`, `math`, `mirrormind.domains.maintenance.contracts`, `mirrormind.domains.maintenance.temporal`, `typing`

| Symbol | Kind | Signature | Docstring first line | Source |
| --- | --- | --- | --- | --- |
| `age_band` | function | `def age_band(exposure_day: int) -> int` | — | [L14](../../../src/mirrormind/domains/maintenance/risk.py#L14) |
| `HazardFit` | class | `class HazardFit` | — | [L21](../../../src/mirrormind/domains/maintenance/risk.py#L21) |
| `HazardFit.__post_init__` | method | `def __post_init__(self) -> None` | — | [L25](../../../src/mirrormind/domains/maintenance/risk.py#L25) |
| `HazardFit.pooled_hazard` | method | `def pooled_hazard(self) -> float` | — | [L35](../../../src/mirrormind/domains/maintenance/risk.py#L35) |
| `HazardFit.band_hazard` | method | `def band_hazard(self, band: int) -> float` | — | [L38](../../../src/mirrormind/domains/maintenance/risk.py#L38) |
| `RiskEstimate` | class | `class RiskEstimate` | — | [L45](../../../src/mirrormind/domains/maintenance/risk.py#L45) |
| `fit_hazard` | function | `def fit_hazard(records: tuple[DailyRecord, ...], origin_day: int) -> HazardFit` | Re-fit solely from the observed and available prefix at this origin. | [L51](../../../src/mirrormind/domains/maintenance/risk.py#L51) |
| `risk_for_age` | function | `def risk_for_age(fit: HazardFit, age_days: int) -> RiskEstimate` | Seven-day point risk conditional on continuous exposure; no interval claim. | [L63](../../../src/mirrormind/domains/maintenance/risk.py#L63) |
| `forecast_asset` | function | `def forecast_asset(records: tuple[DailyRecord, ...], asset_index: int, origin_day: int) -> RiskEstimate` | Convenience single-asset forecast, with fit and state at the same cutoff. | [L77](../../../src/mirrormind/domains/maintenance/risk.py#L77) |

## `mirrormind.domains.maintenance.temporal`

Source: [`src/mirrormind/domains/maintenance/temporal.py`](../../../src/mirrormind/domains/maintenance/temporal.py)

Static imports (including inside functions): `__future__`, `dataclasses`, `datetime`, `mirrormind.domains.maintenance.contracts`, `typing`

| Symbol | Kind | Signature | Docstring first line | Source |
| --- | --- | --- | --- | --- |
| `OriginState` | class | `class OriginState` | — | [L17](../../../src/mirrormind/domains/maintenance/temporal.py#L17) |
| `_origin_boundary` | function | `def _origin_boundary(origin_day: int) -> datetime` | — | [L24](../../../src/mirrormind/domains/maintenance/temporal.py#L24) |
| `_asset` | function | `def _asset(asset_index: int) -> None` | — | [L30](../../../src/mirrormind/domains/maintenance/temporal.py#L30) |
| `_bounded` | function | `def _bounded(records: tuple[DailyRecord, ...]) -> None` | — | [L35](../../../src/mirrormind/domains/maintenance/temporal.py#L35) |
| `_index_observed_rows` | function | `def _index_observed_rows(records: tuple[DailyRecord, ...], cutoff: datetime) -> dict[tuple[int, int], DailyRecord]` | Validate available individual rows and unique keys without interpreting transitions. | [L40](../../../src/mirrormind/domains/maintenance/temporal.py#L40) |
| `_index_available` | function | `def _index_available(records: tuple[DailyRecord, ...], cutoff: datetime) -> dict[tuple[int, int], DailyRecord]` | Strict forecast prefix: reject any inconsistent available adjacent state. | [L58](../../../src/mirrormind/domains/maintenance/temporal.py#L58) |
| `as_of_records` | function | `def as_of_records(records: tuple[DailyRecord, ...], origin_day: int) -> tuple[DailyRecord, ...]` | Return only published, observed records, in canonical asset/day order. | [L68](../../../src/mirrormind/domains/maintenance/temporal.py#L68) |
| `origin_state` | function | `def origin_state(available: tuple[DailyRecord, ...], asset_index: int, origin_day: int) -> OriginState` | Resolve the immediately preceding available row; never fill gaps from later rows. | [L74](../../../src/mirrormind/domains/maintenance/temporal.py#L74) |
| `_state_from_index` | function | `def _state_from_index(indexed: dict[tuple[int, int], DailyRecord], asset_index: int, origin_day: int) -> OriginState` | — | [L81](../../../src/mirrormind/domains/maintenance/temporal.py#L81) |
| `origin_states` | function | `def origin_states(records: tuple[DailyRecord, ...], origin_day: int) -> tuple[OriginState, ...]` | Resolve the whole cohort from one validated as-of index. | [L91](../../../src/mirrormind/domains/maintenance/temporal.py#L91) |
| `target_label` | function | `def target_label(records: tuple[DailyRecord, ...], asset_index: int, origin_day: int) -> int \| None` | Retrospective label only. Never feed this result or its rows into an as-of fit. | [L97](../../../src/mirrormind/domains/maintenance/temporal.py#L97) |
| `_label_from_index` | function | `def _label_from_index(indexed: dict[tuple[int, int], DailyRecord], state: OriginState) -> int \| None` | — | [L111](../../../src/mirrormind/domains/maintenance/temporal.py#L111) |
| `target_labels` | function | `def target_labels(records: tuple[DailyRecord, ...], origin_day: int) -> tuple[int \| None, ...]` | Batch retrospective labels; never return label rows to the predictor. | [L129](../../../src/mirrormind/domains/maintenance/temporal.py#L129) |

## `mirrormind.domains.maintenance.trace`

Source: [`src/mirrormind/domains/maintenance/trace.py`](../../../src/mirrormind/domains/maintenance/trace.py)

Static imports (including inside functions): `__future__`, `dataclasses`, `datetime`, `hashlib`, `json`, `mirrormind.core.decision_trace`, `mirrormind.domains.maintenance.contracts`, `mirrormind.domains.maintenance.policies`, `mirrormind.domains.maintenance.risk`, `mirrormind.domains.maintenance.temporal`, `typing`

| Symbol | Kind | Signature | Docstring first line | Source |
| --- | --- | --- | --- | --- |
| `canonical_digest` | function | `def canonical_digest(value: Any) -> str` | Canonical local JSON digest, not authenticated provenance. | [L42](../../../src/mirrormind/domains/maintenance/trace.py#L42) |
| `comparison_payload` | function | `def comparison_payload(comparison: Comparison) -> dict[str, Any]` | Preserve integer counts, derived metrics and paired deltas for every replication. | [L48](../../../src/mirrormind/domains/maintenance/trace.py#L48) |
| `trace_policy_study` | function | `def trace_policy_study(kind: GeneratorKind, records: tuple[DailyRecord, ...]) -> tuple[DecisionTraceV2, dict[str, Any]]` | Run the local comparison from eligible evidence and trace only its actual outputs. | [L66](../../../src/mirrormind/domains/maintenance/trace.py#L66) |

## `mirrormind.domains.maintenance.workflow`

Source: [`src/mirrormind/domains/maintenance/workflow.py`](../../../src/mirrormind/domains/maintenance/workflow.py)

Static imports (including inside functions): `__future__`, `dataclasses`, `json`, `mirrormind.domains.maintenance.contracts`, `mirrormind.domains.maintenance.generator`, `mirrormind.domains.maintenance.metrics`, `mirrormind.domains.maintenance.report_contract`, `mirrormind.domains.maintenance.risk`, `mirrormind.domains.maintenance.temporal`, `mirrormind.domains.maintenance.trace`, `typing`

| Symbol | Kind | Signature | Docstring first line | Source |
| --- | --- | --- | --- | --- |
| `evaluate_phase` | function | `def evaluate_phase(records: tuple[DailyRecord, ...], origins: tuple[int, ...]) -> dict[str, Any]` | Prequential prediction; score only after all origin forecasts have been made. | [L24](../../../src/mirrormind/domains/maintenance/workflow.py#L24) |
| `build_report` | function | `def build_report() -> dict[str, Any]` | Generate exactly the two frozen cohorts in memory; output aggregate results only. | [L45](../../../src/mirrormind/domains/maintenance/workflow.py#L45) |
| `report_bytes` | function | `def report_bytes() -> bytes` | Deterministic report bytes; no runtime timings or wall-clock values. | [L66](../../../src/mirrormind/domains/maintenance/workflow.py#L66) |

## `mirrormind.domains.retail.__init__`

Source: [`src/mirrormind/domains/retail/__init__.py`](../../../src/mirrormind/domains/retail/__init__.py)

No top-level classes or functions.

## `mirrormind.domains.retail.calendar_coverage`

Source: [`src/mirrormind/domains/retail/calendar_coverage.py`](../../../src/mirrormind/domains/retail/calendar_coverage.py)

Static imports (including inside functions): `__future__`, `bisect`, `dataclasses`, `datetime`, `mirrormind.domains.retail.coverage`, `mirrormind.domains.retail.uci_transactions`

| Symbol | Kind | Signature | Docstring first line | Source |
| --- | --- | --- | --- | --- |
| `DeclaredCalendarCoverage` | class | `class DeclaredCalendarCoverage` | Aggregate scheduled internal gaps without product identifiers. | [L19](../../../src/mirrormind/domains/retail/calendar_coverage.py#L19) |
| `DeclaredCalendarCoverage.receipt` | method | `def receipt(self) -> dict[str, str \| int]` | Keep the unverified calendar and unknown publisher availability explicit. | [L29](../../../src/mirrormind/domains/retail/calendar_coverage.py#L29) |
| `summarize_declared_calendar_coverage` | function | `def summarize_declared_calendar_coverage(projection: UciRetailProjection, declared_days: tuple[date, ...]) -> DeclaredCalendarCoverage` | Count only absent *declared* dates between observed positive product-days. | [L44](../../../src/mirrormind/domains/retail/calendar_coverage.py#L44) |

## `mirrormind.domains.retail.census_bivariate`

Source: [`src/mirrormind/domains/retail/census_bivariate.py`](../../../src/mirrormind/domains/retail/census_bivariate.py)

Static imports (including inside functions): `__future__`, `collections`, `fractions`, `math`, `mirrormind.domains.retail.census_probability`

| Symbol | Kind | Signature | Docstring first line | Source |
| --- | --- | --- | --- | --- |
| `_validate` | function | `def _validate(pmf: JointPMF, *, canonical: bool=True) -> int` | — | [L19](../../../src/mirrormind/domains/retail/census_bivariate.py#L19) |
| `canonical_joint_pmf` | function | `def canonical_joint_pmf(weights: JointPMF) -> JointPMF` | Reduce sorted, unique, positive weights by their common divisor. | [L47](../../../src/mirrormind/domains/retail/census_bivariate.py#L47) |
| `convolve_joint_increments` | function | `def convolve_joint_increments(laws: tuple[JointPMF, ...]) -> JointPMF` | Sum up to six independent-in-time paired increment laws. | [L54](../../../src/mirrormind/domains/retail/census_bivariate.py#L54) |
| `joint_marginal` | function | `def joint_marginal(pmf: JointPMF, axis: int) -> PMF` | — | [L77](../../../src/mirrormind/domains/retail/census_bivariate.py#L77) |
| `independent_joint_projection` | function | `def independent_joint_projection(pmf: JointPMF) -> JointPMF` | Replace dependence with independence, preserving exact marginals. | [L87](../../../src/mirrormind/domains/retail/census_bivariate.py#L87) |
| `joint_covariance` | function | `def joint_covariance(pmf: JointPMF) -> Fraction` | — | [L97](../../../src/mirrormind/domains/retail/census_bivariate.py#L97) |
| `joint_positive_probability` | function | `def joint_positive_probability(pmf: JointPMF) -> Fraction` | — | [L104](../../../src/mirrormind/domains/retail/census_bivariate.py#L104) |
| `joint_brier_score` | function | `def joint_brier_score(pmf: JointPMF, observed: tuple[int, int]) -> Fraction` | — | [L109](../../../src/mirrormind/domains/retail/census_bivariate.py#L109) |
| `reference_joint_brier_excess` | function | `def reference_joint_brier_excess(pmf: JointPMF, reference: JointPMF) -> Fraction` | Squared probability-vector distance to a supplied, unverified reference. | [L121](../../../src/mirrormind/domains/retail/census_bivariate.py#L121) |

## `mirrormind.domains.retail.census_counterfactual`

Source: [`src/mirrormind/domains/retail/census_counterfactual.py`](../../../src/mirrormind/domains/retail/census_counterfactual.py)

Static imports (including inside functions): `__future__`, `collections`, `dataclasses`, `fractions`, `itertools`, `math`, `mirrormind.domains.retail.census_modular`, `mirrormind.domains.retail.census_modular_interventions`, `typing`

| Symbol | Kind | Signature | Docstring first line | Source |
| --- | --- | --- | --- | --- |
| `_validate` | function | `def _validate(factual: History, graph: Graph, axes: State) -> int` | — | [L23](../../../src/mirrormind/domains/retail/census_counterfactual.py#L23) |
| `_sign` | function | `def _sign(prev: State, parents: State) -> int \| None` | — | [L57](../../../src/mirrormind/domains/retail/census_counterfactual.py#L57) |
| `_positive` | function | `def _positive(factual_sign: int \| None, factual_value: int, alternative_sign: int \| None, theta: F) -> F` | — | [L61](../../../src/mirrormind/domains/retail/census_counterfactual.py#L61) |
| `_likelihood` | function | `def _likelihood(factual: History, graph: Graph) -> F` | — | [L76](../../../src/mirrormind/domains/retail/census_counterfactual.py#L76) |
| `_distribution` | function | `def _distribution(factual: History, graph: Graph, axes: State, force: dict[Key, int], theta: Theta) -> PMF` | — | [L87](../../../src/mirrormind/domains/retail/census_counterfactual.py#L87) |
| `CounterfactualResult` | class | `class CounterfactualResult` | — | [L119](../../../src/mirrormind/domains/retail/census_counterfactual.py#L119) |
| `counterfactual` | function | `def counterfactual(factual: History, graph: Graph, axes: State, interventions: Schedule=(), *, mechanism: Literal['flip', 'threshold']) -> CounterfactualResult` | Abduct response types from natural factual transitions, then replace mechanisms. | [L128](../../../src/mirrormind/domains/retail/census_counterfactual.py#L128) |
| `StructuralBounds` | class | `class StructuralBounds` | — | [L155](../../../src/mirrormind/domains/retail/census_counterfactual.py#L155) |
| `counterfactual_bounds` | function | `def counterfactual_bounds(factual: History, graph: Graph, axes: State, event: State, schedule_a: Schedule, schedule_b: Schedule) -> StructuralBounds` | Sharp contrast bounds over independent occurrence-specific response laws. | [L170](../../../src/mirrormind/domains/retail/census_counterfactual.py#L170) |

## `mirrormind.domains.retail.census_dictionary_pool`

Source: [`src/mirrormind/domains/retail/census_dictionary_pool.py`](../../../src/mirrormind/domains/retail/census_dictionary_pool.py)

Static imports (including inside functions): `dataclasses`, `fractions`, `itertools`, `math`, `mirrormind.domains.retail.census_joint_pool`, `mirrormind.domains.retail.census_modular`, `mirrormind.domains.retail.census_structural_multiscale`, `mirrormind.domains.retail.census_structural_residual`

| Symbol | Kind | Signature | Docstring first line | Source |
| --- | --- | --- | --- | --- |
| `DictionaryIssuance` | class | `class DictionaryIssuance` | — | [L24](../../../src/mirrormind/domains/retail/census_dictionary_pool.py#L24) |
| `DictionarySequence` | class | `class DictionarySequence` | — | [L36](../../../src/mirrormind/domains/retail/census_dictionary_pool.py#L36) |
| `_uniform` | function | `def _uniform(n: int) -> Weights` | — | [L47](../../../src/mirrormind/domains/retail/census_dictionary_pool.py#L47) |
| `_check` | function | `def _check(values: Weights) -> None` | — | [L51](../../../src/mirrormind/domains/retail/census_dictionary_pool.py#L51) |
| `_mix` | function | `def _mix(weights: Weights, laws: tuple[Weights, ...]) -> Weights` | — | [L58](../../../src/mirrormind/domains/retail/census_dictionary_pool.py#L58) |
| `_update` | function | `def _update(weights: Weights, likelihoods: Weights, share: float=0.0) -> Weights` | — | [L72](../../../src/mirrormind/domains/retail/census_dictionary_pool.py#L72) |
| `_generic_laws` | function | `def _generic_laws(history: History) -> tuple[Weights, ...]` | — | [L82](../../../src/mirrormind/domains/retail/census_dictionary_pool.py#L82) |
| `run_dictionary_pool` | function | `def run_dictionary_pool(history: History) -> DictionarySequence` | Recompute a bounded sequence, including a final unscored prediction. | [L99](../../../src/mirrormind/domains/retail/census_dictionary_pool.py#L99) |

## `mirrormind.domains.retail.census_evaluation`

Source: [`src/mirrormind/domains/retail/census_evaluation.py`](../../../src/mirrormind/domains/retail/census_evaluation.py)

Static imports (including inside functions): `__future__`, `dataclasses`, `datetime`, `decimal`, `fractions`, `hashlib`, `json`, `math`, `mirrormind.domains.retail.census_vintages`, `typing`

| Symbol | Kind | Signature | Docstring first line | Source |
| --- | --- | --- | --- | --- |
| `CensusForecastOrigin` | class | `class CensusForecastOrigin` | One predeclared monthly reference period and date-only issue boundary. | [L39](../../../src/mirrormind/domains/retail/census_evaluation.py#L39) |
| `_month_offset` | function | `def _month_offset(month: date, offset: int) -> date` | — | [L46](../../../src/mirrormind/domains/retail/census_evaluation.py#L46) |
| `_record_payload` | function | `def _record_payload(record: CensusVintageRecord) -> dict[str, str]` | — | [L54](../../../src/mirrormind/domains/retail/census_evaluation.py#L54) |
| `_manifest_sha256` | function | `def _manifest_sha256(records: tuple[CensusVintageRecord, ...]) -> str` | — | [L67](../../../src/mirrormind/domains/retail/census_evaluation.py#L67) |
| `_selection_receipt` | function | `def _selection_receipt(view: CensusVintageView, manifest_sha256: str) -> dict[str, object]` | Summarize a selected vintage without repeating every release identifier. | [L86](../../../src/mirrormind/domains/retail/census_evaluation.py#L86) |
| `_validate_metric_input` | function | `def _validate_metric_input(value: Decimal) -> None` | — | [L108](../../../src/mirrormind/domains/retail/census_evaluation.py#L108) |
| `census_evaluation_manifest_sha256` | function | `def census_evaluation_manifest_sha256(records: tuple[CensusVintageRecord, ...], *, series_id: str, cutoff: date) -> str` | Fingerprint validated normalized input, not source bytes or eligibility. | [L123](../../../src/mirrormind/domains/retail/census_evaluation.py#L123) |
| `_metric_float` | function | `def _metric_float(value: Fraction) -> float` | — | [L133](../../../src/mirrormind/domains/retail/census_evaluation.py#L133) |
| `_sqrt_metric_float` | function | `def _sqrt_metric_float(value: Fraction) -> float` | Round a non-negative exact mean square without underflowing its root. | [L147](../../../src/mirrormind/domains/retail/census_evaluation.py#L147) |
| `_metrics` | function | `def _metrics(forecasts: tuple[Fraction, ...], actuals: tuple[Fraction, ...]) -> dict[str, float \| None]` | — | [L183](../../../src/mirrormind/domains/retail/census_evaluation.py#L183) |
| `_evaluate_census_vintage_backtest` | function | `def _evaluate_census_vintage_backtest(records: tuple[CensusVintageRecord, ...], *, series_id: str, origins: tuple[CensusForecastOrigin, ...], split: Literal['validation', 'holdout'], paired_losses: list[dict[str, object]] \| None=None) -> dict[str, object]` | Evaluate fixed monthly baselines using only each origin's visible vintage. | [L204](../../../src/mirrormind/domains/retail/census_evaluation.py#L204) |
| `evaluate_census_vintage_backtest` | function | `def evaluate_census_vintage_backtest(records: tuple[CensusVintageRecord, ...], *, series_id: str, origins: tuple[CensusForecastOrigin, ...], split: Literal['validation', 'holdout']) -> dict[str, object]` | Evaluate fixed monthly baselines using each origin's visible vintage. | [L433](../../../src/mirrormind/domains/retail/census_evaluation.py#L433) |
| `evaluate_census_vintage_descriptive` | function | `def evaluate_census_vintage_descriptive(records: tuple[CensusVintageRecord, ...], *, series_id: str, origins: tuple[CensusForecastOrigin, ...], split: Literal['validation', 'holdout']) -> dict[str, object]` | Opt-in fictional paired losses; never authorize statistical inference. | [L446](../../../src/mirrormind/domains/retail/census_evaluation.py#L446) |

## `mirrormind.domains.retail.census_experiment`

Source: [`src/mirrormind/domains/retail/census_experiment.py`](../../../src/mirrormind/domains/retail/census_experiment.py)

Static imports (including inside functions): `__future__`, `dataclasses`, `hashlib`, `hmac`, `json`, `mirrormind.domains.retail.census_evaluation`, `mirrormind.domains.retail.census_split`, `mirrormind.domains.retail.census_vintages`, `re`, `typing`

| Symbol | Kind | Signature | Docstring first line | Source |
| --- | --- | --- | --- | --- |
| `CensusExperimentSpec` | class | `class CensusExperimentSpec` | Caller-retained commitment; declared revision is not attestation. | [L29](../../../src/mirrormind/domains/retail/census_experiment.py#L29) |
| `_canonical` | function | `def _canonical(payload: dict[str, object]) -> bytes` | — | [L37](../../../src/mirrormind/domains/retail/census_experiment.py#L37) |
| `_digest` | function | `def _digest(payload: dict[str, object]) -> str` | — | [L43](../../../src/mirrormind/domains/retail/census_experiment.py#L43) |
| `census_experiment_sha256` | function | `def census_experiment_sha256(spec: CensusExperimentSpec) -> str` | Bind exact input, schedule and declared revision to the fixed protocol. | [L47](../../../src/mirrormind/domains/retail/census_experiment.py#L47) |
| `prepare_census_experiment` | function | `def prepare_census_experiment(records: tuple[CensusVintageRecord, ...], *, plan: CensusOriginSchedule, declared_code_revision: str) -> CensusExperimentSpec` | Create a local commitment; does not evaluate or register a holdout. | [L70](../../../src/mirrormind/domains/retail/census_experiment.py#L70) |
| `execute_census_experiment` | function | `def execute_census_experiment(records: tuple[CensusVintageRecord, ...], *, plan: CensusOriginSchedule, spec: CensusExperimentSpec, expected_experiment_sha256: str, split: Literal['validation', 'holdout'], declared_code_revision: str) -> dict[str, object]` | Evaluate only after matching the caller-retained commitment. | [L86](../../../src/mirrormind/domains/retail/census_experiment.py#L86) |
| `verify_census_experiment_receipt` | function | `def verify_census_experiment_receipt(records: tuple[CensusVintageRecord, ...], *, plan: CensusOriginSchedule, spec: CensusExperimentSpec, expected_experiment_sha256: str, split: Literal['validation', 'holdout'], declared_code_revision: str, submitted: bytes) -> str` | Compare bounded canonical bytes to local replay, never parse submission. | [L138](../../../src/mirrormind/domains/retail/census_experiment.py#L138) |

## `mirrormind.domains.retail.census_experiment_journal`

Source: [`src/mirrormind/domains/retail/census_experiment_journal.py`](../../../src/mirrormind/domains/retail/census_experiment_journal.py)

Static imports (including inside functions): `__future__`, `collections.abc`, `contextlib`, `hmac`, `mirrormind.domains.retail.census_experiment`, `mirrormind.domains.retail.census_split`, `mirrormind.domains.retail.census_vintages`, `pathlib`, `re`, `sqlite3`, `typing`

| Symbol | Kind | Signature | Docstring first line | Source |
| --- | --- | --- | --- | --- |
| `_checked_sha` | function | `def _checked_sha(value: object) -> str` | — | [L40](../../../src/mirrormind/domains/retail/census_experiment_journal.py#L40) |
| `_objects` | function | `def _objects(db: sqlite3.Connection) -> tuple[tuple[object, ...], ...]` | — | [L46](../../../src/mirrormind/domains/retail/census_experiment_journal.py#L46) |
| `_check_schema` | function | `def _check_schema(db: sqlite3.Connection) -> None` | — | [L53](../../../src/mirrormind/domains/retail/census_experiment_journal.py#L53) |
| `CensusExperimentJournal` | class | `class CensusExperimentJournal` | Metadata-only journal on a caller-controlled local filesystem. | [L64](../../../src/mirrormind/domains/retail/census_experiment_journal.py#L64) |
| `CensusExperimentJournal.__init__` | method | `def __init__(self, path: Path) -> None` | — | [L67](../../../src/mirrormind/domains/retail/census_experiment_journal.py#L67) |
| `CensusExperimentJournal._transaction` | method | `def _transaction(self, *, initialize: bool=False) -> Iterator[sqlite3.Connection]` | — | [L75](../../../src/mirrormind/domains/retail/census_experiment_journal.py#L75) |
| `CensusExperimentJournal._read_spec` | method | `def _read_spec(db: sqlite3.Connection, experiment_id: str) -> CensusExperimentSpec` | — | [L100](../../../src/mirrormind/domains/retail/census_experiment_journal.py#L100) |
| `CensusExperimentJournal.register` | method | `def register(self, records: tuple[CensusVintageRecord, ...], *, plan: CensusOriginSchedule, spec: CensusExperimentSpec, expected_experiment_sha256: str, declared_code_revision: str) -> str` | — | [L111](../../../src/mirrormind/domains/retail/census_experiment_journal.py#L111) |
| `CensusExperimentJournal._replay` | method | `def _replay(self, experiment_id: str, records: tuple[CensusVintageRecord, ...], *, plan: CensusOriginSchedule, split: Literal['validation', 'holdout'], declared_code_revision: str, submitted: bytes) -> tuple[CensusExperimentSpec, str]` | — | [L140](../../../src/mirrormind/domains/retail/census_experiment_journal.py#L140) |
| `CensusExperimentJournal.admit` | method | `def admit(self, experiment_id: str, records: tuple[CensusVintageRecord, ...], *, plan: CensusOriginSchedule, split: Literal['validation', 'holdout'], declared_code_revision: str, submitted: bytes) -> str` | — | [L159](../../../src/mirrormind/domains/retail/census_experiment_journal.py#L159) |
| `CensusExperimentJournal.verify_stored` | method | `def verify_stored(self, experiment_id: str, records: tuple[CensusVintageRecord, ...], *, plan: CensusOriginSchedule, split: Literal['validation', 'holdout'], declared_code_revision: str, submitted: bytes) -> str` | — | [L186](../../../src/mirrormind/domains/retail/census_experiment_journal.py#L186) |
| `CensusExperimentJournal.read` | method | `def read(self, experiment_id: str) -> dict[str, object]` | Read unverified metadata; use verify_stored for explicit local replay. | [L210](../../../src/mirrormind/domains/retail/census_experiment_journal.py#L210) |
| `read_census_journal_snapshot` | function | `def read_census_journal_snapshot(path: Path) -> tuple[dict[str, object], ...]` | Read existing caller-owned metadata in one bounded read-only transaction. | [L237](../../../src/mirrormind/domains/retail/census_experiment_journal.py#L237) |

## `mirrormind.domains.retail.census_frozen_dynamics`

Source: [`src/mirrormind/domains/retail/census_frozen_dynamics.py`](../../../src/mirrormind/domains/retail/census_frozen_dynamics.py)

Static imports (including inside functions): `__future__`, `collections`, `dataclasses`, `fractions`, `itertools`, `mirrormind.domains.retail.census_innovation_partitions`, `mirrormind.domains.retail.census_joint_family`, `mirrormind.domains.retail.census_modular`, `mirrormind.domains.retail.census_structured_marginals`

| Symbol | Kind | Signature | Docstring first line | Source |
| --- | --- | --- | --- | --- |
| `FrozenDynamics` | class | `class FrozenDynamics` | — | [L20](../../../src/mirrormind/domains/retail/census_frozen_dynamics.py#L20) |
| `_kernels` | function | `def _kernels(history: History, modules: Modules, ports: Ports) -> WeightedKernels` | — | [L33](../../../src/mirrormind/domains/retail/census_frozen_dynamics.py#L33) |
| `_mix_kernels` | function | `def _mix_kernels(rows: WeightedKernels) -> Kernel` | — | [L52](../../../src/mirrormind/domains/retail/census_frozen_dynamics.py#L52) |
| `_propagate` | function | `def _propagate(start: State, kernel: Kernel, axes: State, horizon: int) -> tuple[PMF, PMF]` | — | [L63](../../../src/mirrormind/domains/retail/census_frozen_dynamics.py#L63) |
| `predict_frozen_dynamics` | function | `def predict_frozen_dynamics(history: History, modules: Modules, ports: Ports, axes: State, horizon: int, *, persistent: bool=True) -> FrozenDynamics` | Exact conditional future law under frozen evidence and explicit hypothesis semantics. | [L80](../../../src/mirrormind/domains/retail/census_frozen_dynamics.py#L80) |

## `mirrormind.domains.retail.census_innovation_intensity`

Source: [`src/mirrormind/domains/retail/census_innovation_intensity.py`](../../../src/mirrormind/domains/retail/census_innovation_intensity.py)

Static imports (including inside functions): `__future__`, `dataclasses`, `fractions`, `itertools`, `math`, `mirrormind.domains.retail.census_innovation_partitions`, `mirrormind.domains.retail.census_modular`, `mirrormind.domains.retail.census_port_learning`, `mirrormind.domains.retail.census_shared_innovations`

| Symbol | Kind | Signature | Docstring first line | Source |
| --- | --- | --- | --- | --- |
| `IntensityPosterior` | class | `class IntensityPosterior` | — | [L30](../../../src/mirrormind/domains/retail/census_innovation_intensity.py#L30) |
| `_prior` | function | `def _prior(d: int, fixed: bool) -> tuple[tuple[Hypothesis, F], ...]` | — | [L45](../../../src/mirrormind/domains/retail/census_innovation_intensity.py#L45) |
| `fit_predictions` | function | `def fit_predictions(predictions: tuple[Positive, ...], actual: History, positive: Positive, *, fixed: bool=False) -> IntensityPosterior` | Conditional diagnostic on supplied predictions; caller owns temporal provenance. | [L54](../../../src/mirrormind/domains/retail/census_innovation_intensity.py#L54) |
| `learn_partition_intensity` | function | `def learn_partition_intensity(history: History, modules: Modules, ports: Ports) -> IntensityPosterior` | — | [L127](../../../src/mirrormind/domains/retail/census_innovation_intensity.py#L127) |

## `mirrormind.domains.retail.census_innovation_partitions`

Source: [`src/mirrormind/domains/retail/census_innovation_partitions.py`](../../../src/mirrormind/domains/retail/census_innovation_partitions.py)

Static imports (including inside functions): `__future__`, `dataclasses`, `fractions`, `itertools`, `math`, `mirrormind.domains.retail.census_modular`, `mirrormind.domains.retail.census_port_learning`, `mirrormind.domains.retail.census_shared_innovations`

| Symbol | Kind | Signature | Docstring first line | Source |
| --- | --- | --- | --- | --- |
| `partitions` | function | `def partitions(d: int) -> tuple[Partition, ...]` | — | [L22](../../../src/mirrormind/domains/retail/census_innovation_partitions.py#L22) |
| `partition_prior` | function | `def partition_prior(d: int) -> tuple[tuple[Partition, F], ...]` | — | [L33](../../../src/mirrormind/domains/retail/census_innovation_partitions.py#L33) |
| `_block_laws` | function | `def _block_laws(p: Positive) -> dict[State, dict[State, F]]` | — | [L51](../../../src/mirrormind/domains/retail/census_innovation_partitions.py#L51) |
| `_block_probability` | function | `def _block_probability(blocks: dict[State, dict[State, F]], part: Partition, s: State) -> F` | — | [L63](../../../src/mirrormind/domains/retail/census_innovation_partitions.py#L63) |
| `_block_support` | function | `def _block_support(blocks: dict[State, dict[State, F]], part: Partition) -> PMF` | — | [L67](../../../src/mirrormind/domains/retail/census_innovation_partitions.py#L67) |
| `partition_law` | function | `def partition_law(p: Positive, part: Partition) -> PMF` | — | [L78](../../../src/mirrormind/domains/retail/census_innovation_partitions.py#L78) |
| `PartitionPosterior` | class | `class PartitionPosterior` | — | [L88](../../../src/mirrormind/domains/retail/census_innovation_partitions.py#L88) |
| `learn_innovation_partitions` | function | `def learn_innovation_partitions(history: History, modules: Modules, ports: Ports) -> PartitionPosterior` | — | [L101](../../../src/mirrormind/domains/retail/census_innovation_partitions.py#L101) |

## `mirrormind.domains.retail.census_joint_exact`

Source: [`src/mirrormind/domains/retail/census_joint_exact.py`](../../../src/mirrormind/domains/retail/census_joint_exact.py)

Static imports (including inside functions): `fractions`, `math`, `mirrormind.domains.retail.census_innovation_intensity`, `mirrormind.domains.retail.census_innovation_partitions`, `mirrormind.domains.retail.census_modular`, `mirrormind.domains.retail.census_shared_innovations`

| Symbol | Kind | Signature | Docstring first line | Source |
| --- | --- | --- | --- | --- |
| `_scaled` | function | `def _scaled(value: F, scale: int) -> int` | — | [L20](../../../src/mirrormind/domains/retail/census_joint_exact.py#L20) |
| `fit_exact_joint_pmf` | function | `def fit_exact_joint_pmf(predictions: tuple[Positive, ...], actual: History, positive: Positive) -> PMF` | Same adaptive posterior predictive law, without constructing diagnostics. | [L27](../../../src/mirrormind/domains/retail/census_joint_exact.py#L27) |

## `mirrormind.domains.retail.census_joint_experts`

Source: [`src/mirrormind/domains/retail/census_joint_experts.py`](../../../src/mirrormind/domains/retail/census_joint_experts.py)

Static imports (including inside functions): `__future__`, `collections`, `fractions`, `itertools`, `math`, `mirrormind.domains.retail.census_joint_exact`, `mirrormind.domains.retail.census_joint_pool`, `mirrormind.domains.retail.census_modular`, `mirrormind.domains.retail.census_shared_innovations`, `mirrormind.domains.retail.census_structured_marginals`

| Symbol | Kind | Signature | Docstring first line | Source |
| --- | --- | --- | --- | --- |
| `_signed` | function | `def _signed(history: History, child: int, parents: State, query: State) -> tuple[F, F]` | — | [L19](../../../src/mirrormind/domains/retail/census_joint_experts.py#L19) |
| `_context` | function | `def _context(history: History, child: int, parents: State, query: State) -> tuple[F, F]` | — | [L28](../../../src/mirrormind/domains/retail/census_joint_experts.py#L28) |
| `_average` | function | `def _average(rows: tuple[tuple[F, F], ...]) -> F` | — | [L43](../../../src/mirrormind/domains/retail/census_joint_experts.py#L43) |
| `_lag_copy` | function | `def _lag_copy(history: History, query: State) -> Positive` | — | [L47](../../../src/mirrormind/domains/retail/census_joint_experts.py#L47) |
| `_family` | function | `def _family(history: History, query: State) -> Positive` | — | [L52](../../../src/mirrormind/domains/retail/census_joint_experts.py#L52) |
| `expert_marginals` | function | `def expert_marginals(history: History) -> tuple[Positive, ...]` | Fixed expert order and 24-state window; all axes are candidate parents. | [L71](../../../src/mirrormind/domains/retail/census_joint_experts.py#L71) |
| `expert_marginals_at` | function | `def expert_marginals_at(history: History, query: State) -> tuple[Positive, ...]` | Evaluate at a hypothetical state without changing observed training evidence. | [L78](../../../src/mirrormind/domains/retail/census_joint_experts.py#L78) |
| `fit_joint_experts` | function | `def fit_joint_experts(history: History) -> tuple[JointLaw, ...]` | Fit each expert from 48 observed states, with no next-target argument. | [L101](../../../src/mirrormind/domains/retail/census_joint_experts.py#L101) |

## `mirrormind.domains.retail.census_joint_family`

Source: [`src/mirrormind/domains/retail/census_joint_family.py`](../../../src/mirrormind/domains/retail/census_joint_family.py)

Static imports (including inside functions): `__future__`, `dataclasses`, `fractions`, `math`, `mirrormind.domains.retail.census_innovation_partitions`, `mirrormind.domains.retail.census_modular`, `mirrormind.domains.retail.census_port_learning`, `mirrormind.domains.retail.census_shared_innovations`, `mirrormind.domains.retail.census_structured_marginals`

| Symbol | Kind | Signature | Docstring first line | Source |
| --- | --- | --- | --- | --- |
| `FamilyFit` | class | `class FamilyFit` | — | [L29](../../../src/mirrormind/domains/retail/census_joint_family.py#L29) |
| `JointFamilyPosterior` | class | `class JointFamilyPosterior` | — | [L37](../../../src/mirrormind/domains/retail/census_joint_family.py#L37) |
| `fit_family` | function | `def fit_family(predictions: tuple[Positive, ...], actual: History, positive: Positive) -> FamilyFit` | Conditional likelihood for supplied past predictions; caller owns provenance. | [L52](../../../src/mirrormind/domains/retail/census_joint_family.py#L52) |
| `_mix` | function | `def _mix(fits: tuple[FamilyFit, ...], weights: Positive) -> PMF` | — | [L91](../../../src/mirrormind/domains/retail/census_joint_family.py#L91) |
| `combine_families` | function | `def combine_families(predictions: tuple[tuple[Positive, ...], ...], actual: History, positive: tuple[Positive, ...]) -> JointFamilyPosterior` | — | [L98](../../../src/mirrormind/domains/retail/census_joint_family.py#L98) |
| `learn_joint_family` | function | `def learn_joint_family(history: History, modules: Modules, ports: Ports) -> JointFamilyPosterior` | — | [L122](../../../src/mirrormind/domains/retail/census_joint_family.py#L122) |

## `mirrormind.domains.retail.census_joint_markov`

Source: [`src/mirrormind/domains/retail/census_joint_markov.py`](../../../src/mirrormind/domains/retail/census_joint_markov.py)

Static imports (including inside functions): `__future__`, `collections`, `math`, `mirrormind.domains.retail.census_bivariate`

| Symbol | Kind | Signature | Docstring first line | Source |
| --- | --- | --- | --- | --- |
| `_validate` | function | `def _validate(start: State, schedule: tuple[TransitionMatrix, ...]) -> None` | — | [L18](../../../src/mirrormind/domains/retail/census_joint_markov.py#L18) |
| `propagate_joint_markov` | function | `def propagate_joint_markov(start: State, schedule: tuple[TransitionMatrix, ...]) -> JointPMF` | Conditional sum of future paired states, excluding the start state. | [L41](../../../src/mirrormind/domains/retail/census_joint_markov.py#L41) |

## `mirrormind.domains.retail.census_joint_pool`

Source: [`src/mirrormind/domains/retail/census_joint_pool.py`](../../../src/mirrormind/domains/retail/census_joint_pool.py)

Static imports (including inside functions): `__future__`, `dataclasses`, `itertools`, `math`, `mirrormind.domains.retail.census_modular`, `typing`

| Symbol | Kind | Signature | Docstring first line | Source |
| --- | --- | --- | --- | --- |
| `_probability` | function | `def _probability(value: float) -> bool` | — | [L21](../../../src/mirrormind/domains/retail/census_joint_pool.py#L21) |
| `_normalized` | function | `def _normalized(values: Weights) -> bool` | — | [L25](../../../src/mirrormind/domains/retail/census_joint_pool.py#L25) |
| `_state_valid` | function | `def _state_valid(value: State, dimension: int) -> bool` | — | [L29](../../../src/mirrormind/domains/retail/census_joint_pool.py#L29) |
| `JointPoolState` | class | `class JointPoolState` | — | [L38](../../../src/mirrormind/domains/retail/census_joint_pool.py#L38) |
| `JointPoolState.__post_init__` | method | `def __post_init__(self) -> None` | — | [L43](../../../src/mirrormind/domains/retail/census_joint_pool.py#L43) |
| `_validate_state` | function | `def _validate_state(state: JointPoolState) -> None` | — | [L47](../../../src/mirrormind/domains/retail/census_joint_pool.py#L47) |
| `_validate_laws` | function | `def _validate_laws(laws: tuple[JointLaw, ...]) -> int` | — | [L61](../../../src/mirrormind/domains/retail/census_joint_pool.py#L61) |
| `JointIssuance` | class | `class JointIssuance` | — | [L86](../../../src/mirrormind/domains/retail/census_joint_pool.py#L86) |
| `issue_joint_pool` | function | `def issue_joint_pool(state: JointPoolState, laws: tuple[JointLaw, ...]) -> JointIssuance` | Pool complete expert laws before observing the next target. | [L96](../../../src/mirrormind/domains/retail/census_joint_pool.py#L96) |
| `observe_joint_pool` | function | `def observe_joint_pool(issuance: JointIssuance, target: State) -> JointPoolState` | Return the next weights; the caller owns chronology and observation identity. | [L112](../../../src/mirrormind/domains/retail/census_joint_pool.py#L112) |

## `mirrormind.domains.retail.census_joint_sequence`

Source: [`src/mirrormind/domains/retail/census_joint_sequence.py`](../../../src/mirrormind/domains/retail/census_joint_sequence.py)

Static imports (including inside functions): `__future__`, `dataclasses`, `mirrormind.domains.retail.census_joint_experts`, `mirrormind.domains.retail.census_joint_pool`, `mirrormind.domains.retail.census_modular`

| Symbol | Kind | Signature | Docstring first line | Source |
| --- | --- | --- | --- | --- |
| `JointSequenceStep` | class | `class JointSequenceStep` | — | [L23](../../../src/mirrormind/domains/retail/census_joint_sequence.py#L23) |
| `JointSequence` | class | `class JointSequence` | — | [L30](../../../src/mirrormind/domains/retail/census_joint_sequence.py#L30) |
| `run_joint_sequence` | function | `def run_joint_sequence(history: History) -> JointSequence` | Issue once per cutoff, then update on the corresponding observed target. | [L38](../../../src/mirrormind/domains/retail/census_joint_sequence.py#L38) |

## `mirrormind.domains.retail.census_joint_trajectory`

Source: [`src/mirrormind/domains/retail/census_joint_trajectory.py`](../../../src/mirrormind/domains/retail/census_joint_trajectory.py)

Static imports (including inside functions): `__future__`, `collections`, `dataclasses`, `fractions`, `itertools`, `math`, `mirrormind.domains.retail.census_innovation_intensity`, `mirrormind.domains.retail.census_innovation_partitions`, `mirrormind.domains.retail.census_joint_experts`, `mirrormind.domains.retail.census_joint_pool`, `mirrormind.domains.retail.census_joint_sequence`, `mirrormind.domains.retail.census_modular`, `mirrormind.domains.retail.census_shared_innovations`, `typing`

| Symbol | Kind | Signature | Docstring first line | Source |
| --- | --- | --- | --- | --- |
| `FrozenJointTrajectory` | class | `class FrozenJointTrajectory` | — | [L29](../../../src/mirrormind/domains/retail/census_joint_trajectory.py#L29) |
| `_audit` | function | `def _audit(values: tuple[float, ...], *, strict: bool=False) -> None` | — | [L45](../../../src/mirrormind/domains/retail/census_joint_trajectory.py#L45) |
| `_components` | function | `def _components(history: History, states: tuple[State, ...]) -> tuple[WeightedKernels, ...]` | — | [L51](../../../src/mirrormind/domains/retail/census_joint_trajectory.py#L51) |
| `_mix` | function | `def _mix(rows: WeightedKernels, n: int) -> Kernel` | — | [L78](../../../src/mirrormind/domains/retail/census_joint_trajectory.py#L78) |
| `_path_probabilities` | function | `def _path_probabilities(kernel: Kernel, start: int, horizon: int) -> tuple[float, ...]` | — | [L85](../../../src/mirrormind/domains/retail/census_joint_trajectory.py#L85) |
| `predict_frozen_joint` | function | `def predict_frozen_joint(history: History, axes: State, horizon: int, *, strategy: Strategy, semantics: Semantics) -> FrozenJointTrajectory` | Fit only observed evidence; propagate without refitting hypothetical states. | [L93](../../../src/mirrormind/domains/retail/census_joint_trajectory.py#L93) |

## `mirrormind.domains.retail.census_models`

Source: [`src/mirrormind/domains/retail/census_models.py`](../../../src/mirrormind/domains/retail/census_models.py)

Static imports (including inside functions): `__future__`, `datetime`, `fractions`, `hashlib`, `hmac`, `json`, `mirrormind.domains.retail.census_evaluation`, `mirrormind.domains.retail.census_experiment`, `mirrormind.domains.retail.census_split`, `mirrormind.domains.retail.census_vintages`, `re`, `typing`

| Symbol | Kind | Signature | Docstring first line | Source |
| --- | --- | --- | --- | --- |
| `_Pair` | class | `class _Pair` | — | [L36](../../../src/mirrormind/domains/retail/census_models.py#L36) |
| `_canonical` | function | `def _canonical(payload: dict[str, object]) -> bytes` | — | [L48](../../../src/mirrormind/domains/retail/census_models.py#L48) |
| `_digest` | function | `def _digest(payload: dict[str, object]) -> str` | — | [L54](../../../src/mirrormind/domains/retail/census_models.py#L54) |
| `census_model_comparison_sha256` | function | `def census_model_comparison_sha256(spec: CensusExperimentSpec) -> str` | Distinct method identity; the legacy two-model receipt cannot substitute. | [L58](../../../src/mirrormind/domains/retail/census_models.py#L58) |
| `predict_census_models` | function | `def predict_census_models(history: tuple[Fraction, ...], horizon: int) -> dict[str, Fraction]` | Predict from 13 ordered consecutive monthly observations ending at origin. | [L67](../../../src/mirrormind/domains/retail/census_models.py#L67) |
| `_offset` | function | `def _offset(month: date, offset: int) -> date` | — | [L90](../../../src/mirrormind/domains/retail/census_models.py#L90) |
| `_mapping` | function | `def _mapping(value: object) -> dict[str, object]` | — | [L95](../../../src/mirrormind/domains/retail/census_models.py#L95) |
| `_sequence` | function | `def _sequence(value: object) -> tuple[object, ...]` | — | [L101](../../../src/mirrormind/domains/retail/census_models.py#L101) |
| `_string` | function | `def _string(value: object) -> str` | — | [L107](../../../src/mirrormind/domains/retail/census_models.py#L107) |
| `_integer` | function | `def _integer(value: object) -> int` | — | [L113](../../../src/mirrormind/domains/retail/census_models.py#L113) |
| `compare_census_models` | function | `def compare_census_models(records: tuple[CensusVintageRecord, ...], *, plan: CensusOriginSchedule, spec: CensusExperimentSpec, expected_comparison_sha256: str, declared_code_revision: str) -> dict[str, object]` | Compare only the validation partition under a retained model commitment. | [L119](../../../src/mirrormind/domains/retail/census_models.py#L119) |
| `verify_census_model_comparison` | function | `def verify_census_model_comparison(records: tuple[CensusVintageRecord, ...], *, plan: CensusOriginSchedule, spec: CensusExperimentSpec, expected_comparison_sha256: str, declared_code_revision: str, submitted: bytes) -> str` | Verify bounded complete canonical receipt by local replay; no admission. | [L227](../../../src/mirrormind/domains/retail/census_models.py#L227) |

## `mirrormind.domains.retail.census_modular`

Source: [`src/mirrormind/domains/retail/census_modular.py`](../../../src/mirrormind/domains/retail/census_modular.py)

Static imports (including inside functions): `__future__`, `collections`, `fractions`, `itertools`, `math`, `mirrormind.core`

| Symbol | Kind | Signature | Docstring first line | Source |
| --- | --- | --- | --- | --- |
| `_validate` | function | `def _validate(history: History, modules: Modules, ports: Ports, axes: State, horizon: int, balanced: bool) -> tuple[Scope, State]` | — | [L26](../../../src/mirrormind/domains/retail/census_modular.py#L26) |
| `_prepare` | function | `def _prepare(history: History, scope: Scope, children: State, balanced: bool) -> dict[int, LocalRow]` | — | [L96](../../../src/mirrormind/domains/retail/census_modular.py#L96) |
| `_positive` | function | `def _positive(row: LocalRow, prev: State \| dict[int, int], *, observed_prev: State \| None=None, child: int \| None=None) -> Fraction` | — | [L124](../../../src/mirrormind/domains/retail/census_modular.py#L124) |
| `_law` | function | `def _law(positive: tuple[Fraction, ...]) -> PMF` | — | [L150](../../../src/mirrormind/domains/retail/census_modular.py#L150) |
| `predict_modular` | function | `def predict_modular(history: History, modules: Modules, ports: Ports, axes: State, horizon: int, *, balanced: bool=False) -> tuple[PMF, State]` | Return exact cumulative subset PMF and enumerated first-step axes. | [L163](../../../src/mirrormind/domains/retail/census_modular.py#L163) |

## `mirrormind.domains.retail.census_modular_adaptive`

Source: [`src/mirrormind/domains/retail/census_modular_adaptive.py`](../../../src/mirrormind/domains/retail/census_modular_adaptive.py)

Static imports (including inside functions): `__future__`, `dataclasses`, `fractions`, `mirrormind.domains.retail.census_modular`, `mirrormind.domains.retail.census_port_learning`

| Symbol | Kind | Signature | Docstring first line | Source |
| --- | --- | --- | --- | --- |
| `AdaptivePortPosterior` | class | `class AdaptivePortPosterior` | — | [L25](../../../src/mirrormind/domains/retail/census_modular_adaptive.py#L25) |
| `_evidence` | function | `def _evidence(row: LocalRow) -> F` | — | [L40](../../../src/mirrormind/domains/retail/census_modular_adaptive.py#L40) |
| `learn_adaptive_ports` | function | `def learn_adaptive_ports(history: History, modules: Modules, ports: Ports, *, balanced: bool=False) -> AdaptivePortPosterior` | Mix five per-child reset hypotheses over 47 observed transitions. | [L44](../../../src/mirrormind/domains/retail/census_modular_adaptive.py#L44) |

## `mirrormind.domains.retail.census_modular_interventions`

Source: [`src/mirrormind/domains/retail/census_modular_interventions.py`](../../../src/mirrormind/domains/retail/census_modular_interventions.py)

Static imports (including inside functions): `__future__`, `collections`, `dataclasses`, `fractions`, `math`, `mirrormind.domains.retail.census_modular`, `mirrormind.domains.retail.census_modular_sampling`, `random`

| Symbol | Kind | Signature | Docstring first line | Source |
| --- | --- | --- | --- | --- |
| `_schedule` | function | `def _schedule(value: Schedule, d: int, horizon: int) -> dict[tuple[int, int], int]` | — | [L32](../../../src/mirrormind/domains/retail/census_modular_interventions.py#L32) |
| `intervene_modular` | function | `def intervene_modular(history: History, modules: Modules, ports: Ports, axes: State, horizon: int, interventions: Schedule=(), *, balanced: bool=False) -> tuple[PMF, State]` | Exact conditional-model intervention PMF, not identified causal effects. | [L46](../../../src/mirrormind/domains/retail/census_modular_interventions.py#L46) |
| `_draw` | function | `def _draw(rows: Compiled, rng: Random) -> tuple[tuple[State, ...], Urns]` | — | [L90](../../../src/mirrormind/domains/retail/census_modular_interventions.py#L90) |
| `_context` | function | `def _context(prev: State, parents: State) -> int` | — | [L102](../../../src/mirrormind/domains/retail/census_modular_interventions.py#L102) |
| `contrast_radius` | function | `def contrast_radius(n: int, alpha: Fraction) -> tuple[Fraction, int]` | Single fixed-look conservative Hoeffding radius on [-1,1]. | [L109](../../../src/mirrormind/domains/retail/census_modular_interventions.py#L109) |
| `InterventionContrast` | class | `class InterventionContrast` | — | [L130](../../../src/mirrormind/domains/retail/census_modular_interventions.py#L130) |
| `compare_modular_interventions` | function | `def compare_modular_interventions(history: History, modules: Modules, ports: Ports, axes: State, horizon: int, event: State, schedule_a: Schedule, schedule_b: Schedule, *, samples: int, seed: int, coupled: bool=True, balanced: bool=False, alpha: Fraction=Fraction(1, 20)) -> InterventionContrast` | Estimate P(event\|B)-P(event\|A) with optional shared random draws. | [L154](../../../src/mirrormind/domains/retail/census_modular_interventions.py#L154) |

## `mirrormind.domains.retail.census_modular_sampling`

Source: [`src/mirrormind/domains/retail/census_modular_sampling.py`](../../../src/mirrormind/domains/retail/census_modular_sampling.py)

Static imports (including inside functions): `__future__`, `collections`, `collections.abc`, `dataclasses`, `fractions`, `itertools`, `math`, `mirrormind.domains.retail.census_modular`, `random`

| Symbol | Kind | Signature | Docstring first line | Source |
| --- | --- | --- | --- | --- |
| `EventLook` | class | `class EventLook` | — | [L33](../../../src/mirrormind/domains/retail/census_modular_sampling.py#L33) |
| `EventPrecision` | class | `class EventPrecision` | — | [L42](../../../src/mirrormind/domains/retail/census_modular_sampling.py#L42) |
| `_request` | function | `def _request(history: History, modules: Modules, ports: Ports, axes: State, horizon: int, samples: int, seed: int, balanced: bool) -> Scope` | — | [L57](../../../src/mirrormind/domains/retail/census_modular_sampling.py#L57) |
| `_compile` | function | `def _compile(history: History, scope: Scope, balanced: bool) -> Compiled` | — | [L77](../../../src/mirrormind/domains/retail/census_modular_sampling.py#L77) |
| `_trajectories` | function | `def _trajectories(start: State, rows: Compiled, axes: State, horizon: int, samples: int, seed: int) -> Iterator[State]` | — | [L103](../../../src/mirrormind/domains/retail/census_modular_sampling.py#L103) |
| `sample_modular` | function | `def sample_modular(history: History, modules: Modules, ports: Ports, axes: State, horizon: int, *, samples: int, seed: int, balanced: bool=False) -> PMF` | Empirical subset PMF from persistent graph and Beta-Bernoulli paths. | [L135](../../../src/mirrormind/domains/retail/census_modular_sampling.py#L135) |
| `event_radius` | function | `def event_radius(n: int, m: int, alpha: Fraction) -> tuple[Fraction, int]` | Conservative rational Hoeffding/union bound for three fixed looks. | [L160](../../../src/mirrormind/domains/retail/census_modular_sampling.py#L160) |
| `estimate_modular_events` | function | `def estimate_modular_events(history: History, modules: Modules, ports: Ports, axes: State, horizon: int, events: tuple[State, ...], *, tolerance: Fraction, alpha: Fraction, seed: int, balanced: bool=False) -> EventPrecision` | Stream nested samples and stop at a predetermined precision look. | [L182](../../../src/mirrormind/domains/retail/census_modular_sampling.py#L182) |

## `mirrormind.domains.retail.census_network3`

Source: [`src/mirrormind/domains/retail/census_network3.py`](../../../src/mirrormind/domains/retail/census_network3.py)

Static imports (including inside functions): `__future__`, `collections`, `itertools`, `math`, `typing`

| Symbol | Kind | Signature | Docstring first line | Source |
| --- | --- | --- | --- | --- |
| `_start` | function | `def _start(start: State3) -> None` | — | [L23](../../../src/mirrormind/domains/retail/census_network3.py#L23) |
| `_schedule` | function | `def _schedule(schedule: tuple[object, ...]) -> None` | — | [L32](../../../src/mirrormind/domains/retail/census_network3.py#L32) |
| `_row` | function | `def _row(row: tuple[int, ...], size: int, bound: int) -> None` | — | [L37](../../../src/mirrormind/domains/retail/census_network3.py#L37) |
| `_reduce` | function | `def _reduce(mass: dict[_K, int], den: int) -> tuple[dict[_K, int], int]` | — | [L47](../../../src/mirrormind/domains/retail/census_network3.py#L47) |
| `_project` | function | `def _project(mass: dict[State3, int], den: int) -> PMF3` | — | [L54](../../../src/mirrormind/domains/retail/census_network3.py#L54) |
| `propagate_network3` | function | `def propagate_network3(start: State3, schedule: tuple[Matrix3, ...]) -> PMF3` | Joint Markov law of cumulative future states, excluding the start. | [L61](../../../src/mirrormind/domains/retail/census_network3.py#L61) |
| `_factor` | function | `def _factor(step: FactorStep) -> None` | — | [L96](../../../src/mirrormind/domains/retail/census_network3.py#L96) |
| `factor_matrix` | function | `def factor_matrix(step: FactorStep) -> Matrix3` | Expand a validated factor law into an equivalent joint matrix. | [L116](../../../src/mirrormind/domains/retail/census_network3.py#L116) |
| `propagate_lineages3` | function | `def propagate_lineages3(start: State3, schedule: tuple[FactorStep, ...]) -> PMF3` | Exact lineage decomposition for bijective parents at each step. | [L129](../../../src/mirrormind/domains/retail/census_network3.py#L129) |

## `mirrormind.domains.retail.census_network_bayes`

Source: [`src/mirrormind/domains/retail/census_network_bayes.py`](../../../src/mirrormind/domains/retail/census_network_bayes.py)

Static imports (including inside functions): `__future__`, `collections`, `fractions`, `math`, `mirrormind.domains.retail.census_network3`, `mirrormind.domains.retail.census_network_structure`

| Symbol | Kind | Signature | Docstring first line | Source |
| --- | --- | --- | --- | --- |
| `_conditional` | function | `def _conditional(history: tuple[State3, ...], prev: State3) -> tuple[Fraction, ...]` | — | [L21](../../../src/mirrormind/domains/retail/census_network_bayes.py#L21) |
| `predict_persistent_bayes` | function | `def predict_persistent_bayes(history: tuple[State3, ...], horizon: int, *, frozen: bool=False) -> PMF3` | Integrate persistent graph/parameter uncertainty under local priors. | [L44](../../../src/mirrormind/domains/retail/census_network_bayes.py#L44) |

## `mirrormind.domains.retail.census_network_structure`

Source: [`src/mirrormind/domains/retail/census_network_structure.py`](../../../src/mirrormind/domains/retail/census_network_structure.py)

Static imports (including inside functions): `__future__`, `collections`, `fractions`, `itertools`, `math`, `mirrormind.domains.retail.census_network3`

| Symbol | Kind | Signature | Docstring first line | Source |
| --- | --- | --- | --- | --- |
| `_history` | function | `def _history(history: tuple[State3, ...]) -> None` | — | [L19](../../../src/mirrormind/domains/retail/census_network_structure.py#L19) |
| `_context` | function | `def _context(state: State3, parent: Parent) -> int \| None` | — | [L34](../../../src/mirrormind/domains/retail/census_network_structure.py#L34) |
| `_counts` | function | `def _counts(history: tuple[State3, ...], child: int, parent: Parent) -> Counter[tuple[int \| None, int]]` | — | [L38](../../../src/mirrormind/domains/retail/census_network_structure.py#L38) |
| `_evidence` | function | `def _evidence(history: tuple[State3, ...], child: int, parent: Parent) -> Fraction` | — | [L44](../../../src/mirrormind/domains/retail/census_network_structure.py#L44) |
| `parent_posterior` | function | `def parent_posterior(history: tuple[State3, ...]) -> Posterior` | Equal local structure prior; independent Beta(1,1) context priors. | [L59](../../../src/mirrormind/domains/retail/census_network_structure.py#L59) |
| `select_parent_graphs` | function | `def select_parent_graphs(history: tuple[State3, ...]) -> tuple[Graph, Graph]` | Fixed MAP and conservative rules; no empirical calibration. | [L71](../../../src/mirrormind/domains/retail/census_network_structure.py#L71) |
| `fit_parent_matrix` | function | `def fit_parent_matrix(history: tuple[State3, ...], graph: Graph) -> Matrix3` | Smoothed conditional laws for an explicitly supplied local graph. | [L90](../../../src/mirrormind/domains/retail/census_network_structure.py#L90) |
| `predict_parent_average` | function | `def predict_parent_average(history: tuple[State3, ...], *, uniform: bool=False) -> PMF3` | Integrate local parent choices for exactly one future state. | [L111](../../../src/mirrormind/domains/retail/census_network_structure.py#L111) |

## `mirrormind.domains.retail.census_port_learning`

Source: [`src/mirrormind/domains/retail/census_port_learning.py`](../../../src/mirrormind/domains/retail/census_port_learning.py)

Static imports (including inside functions): `__future__`, `dataclasses`, `fractions`, `mirrormind.domains.retail.census_modular`

| Symbol | Kind | Signature | Docstring first line | Source |
| --- | --- | --- | --- | --- |
| `PortPosterior` | class | `class PortPosterior` | — | [L22](../../../src/mirrormind/domains/retail/census_port_learning.py#L22) |
| `learn_modular_ports` | function | `def learn_modular_ports(history: History, modules: Modules, ports: Ports, *, external_penalty: F=F(1), balanced: bool=False) -> PortPosterior` | Infer parent subset and candidate port probabilities. | [L36](../../../src/mirrormind/domains/retail/census_port_learning.py#L36) |

## `mirrormind.domains.retail.census_probability`

Source: [`src/mirrormind/domains/retail/census_probability.py`](../../../src/mirrormind/domains/retail/census_probability.py)

Static imports (including inside functions): `__future__`, `collections`, `dataclasses`, `fractions`, `math`

| Symbol | Kind | Signature | Docstring first line | Source |
| --- | --- | --- | --- | --- |
| `_validate` | function | `def _validate(pmf: PMF) -> int` | — | [L19](../../../src/mirrormind/domains/retail/census_probability.py#L19) |
| `_normalized` | function | `def _normalized(masses: dict[int, int]) -> PMF` | — | [L42](../../../src/mirrormind/domains/retail/census_probability.py#L42) |
| `canonical_pmf` | function | `def canonical_pmf(weights: PMF) -> PMF` | Normalize sorted unique positive weights; reject invalid input before arithmetic. | [L49](../../../src/mirrormind/domains/retail/census_probability.py#L49) |
| `_horizon` | function | `def _horizon(horizon: int) -> None` | — | [L73](../../../src/mirrormind/domains/retail/census_probability.py#L73) |
| `convolve_increments` | function | `def convolve_increments(laws: tuple[PMF, ...]) -> PMF` | Distribution of the sum of up to six independent integer increments. | [L78](../../../src/mirrormind/domains/retail/census_probability.py#L78) |
| `propagate_markov` | function | `def propagate_markov(last: int, transitions: TransitionRows, horizon: int) -> PMF` | Exact cumulative displacement conditional on a finite observed state. | [L96](../../../src/mirrormind/domains/retail/census_probability.py#L96) |
| `_quantile` | function | `def _quantile(pmf: PMF, total: int, q: Fraction) -> int` | — | [L140](../../../src/mirrormind/domains/retail/census_probability.py#L140) |
| `discrete_quantile` | function | `def discrete_quantile(pmf: PMF, q: Fraction) -> int` | Inverse discrete CDF, with q=0 defined as minimum support. | [L149](../../../src/mirrormind/domains/retail/census_probability.py#L149) |
| `DiscreteScores` | class | `class DiscreteScores` | — | [L164](../../../src/mirrormind/domains/retail/census_probability.py#L164) |
| `score_discrete_pmf` | function | `def score_discrete_pmf(pmf: PMF, observed: int) -> DiscreteScores` | Exact CRPS and three fixed quantile scores; no calibration claim. | [L175](../../../src/mirrormind/domains/retail/census_probability.py#L175) |
| `reference_interval_coverage` | function | `def reference_interval_coverage(pmf: PMF, reference: PMF) -> Fraction` | Mass of an explicitly supplied reference law inside inclusive 10/90 bounds. | [L197](../../../src/mirrormind/domains/retail/census_probability.py#L197) |

## `mirrormind.domains.retail.census_shared_innovations`

Source: [`src/mirrormind/domains/retail/census_shared_innovations.py`](../../../src/mirrormind/domains/retail/census_shared_innovations.py)

Static imports (including inside functions): `__future__`, `collections`, `dataclasses`, `fractions`, `itertools`, `math`, `mirrormind.domains.retail.census_modular`, `mirrormind.domains.retail.census_port_learning`

| Symbol | Kind | Signature | Docstring first line | Source |
| --- | --- | --- | --- | --- |
| `_validate_positive` | function | `def _validate_positive(positive: Positive) -> None` | — | [L18](../../../src/mirrormind/domains/retail/census_shared_innovations.py#L18) |
| `independent_law` | function | `def independent_law(positive: Positive) -> PMF` | — | [L27](../../../src/mirrormind/domains/retail/census_shared_innovations.py#L27) |
| `shared_law` | function | `def shared_law(positive: Positive) -> PMF` | Common uniform on modal-error events, preserving each marginal. | [L35](../../../src/mirrormind/domains/retail/census_shared_innovations.py#L35) |
| `mixture_law` | function | `def mixture_law(positive: Positive, weight: F) -> PMF` | — | [L48](../../../src/mirrormind/domains/retail/census_shared_innovations.py#L48) |
| `grid_update` | function | `def grid_update(positive: Positive, actual: State, weights: Positive) -> Positive` | Bayes update on a fixed prequential conditional prediction. | [L60](../../../src/mirrormind/domains/retail/census_shared_innovations.py#L60) |
| `SharedInnovationPosterior` | class | `class SharedInnovationPosterior` | — | [L85](../../../src/mirrormind/domains/retail/census_shared_innovations.py#L85) |
| `learn_shared_innovations` | function | `def learn_shared_innovations(history: History, modules: Modules, ports: Ports) -> SharedInnovationPosterior` | Learn a finite mixing weight from strictly historical one-step predictions. | [L99](../../../src/mirrormind/domains/retail/census_shared_innovations.py#L99) |

## `mirrormind.domains.retail.census_split`

Source: [`src/mirrormind/domains/retail/census_split.py`](../../../src/mirrormind/domains/retail/census_split.py)

Static imports (including inside functions): `__future__`, `dataclasses`, `datetime`, `hashlib`, `hmac`, `itertools`, `json`, `mirrormind.domains.retail.census_evaluation`, `mirrormind.domains.retail.census_vintages`, `re`, `typing`

| Symbol | Kind | Signature | Docstring first line | Source |
| --- | --- | --- | --- | --- |
| `CensusOriginSchedule` | class | `class CensusOriginSchedule` | Caller-declared schedule, not a signed registration. | [L30](../../../src/mirrormind/domains/retail/census_split.py#L30) |
| `_ordinal` | function | `def _ordinal(value: date) -> int` | — | [L37](../../../src/mirrormind/domains/retail/census_split.py#L37) |
| `_partition` | function | `def _partition(plan: CensusOriginSchedule) -> tuple[tuple[CensusForecastOrigin, ...], ...]` | — | [L41](../../../src/mirrormind/domains/retail/census_split.py#L41) |
| `census_schedule_sha256` | function | `def census_schedule_sha256(plan: CensusOriginSchedule) -> str` | Fingerprint validated schedule and fixed partition policy. | [L75](../../../src/mirrormind/domains/retail/census_split.py#L75) |
| `evaluate_frozen_census_split` | function | `def evaluate_frozen_census_split(records: tuple[CensusVintageRecord, ...], *, plan: CensusOriginSchedule, expected_schedule_sha256: str, split: Literal['validation', 'holdout']) -> dict[str, object]` | Compare a caller-retained schedule digest before fictional scoring. | [L93](../../../src/mirrormind/domains/retail/census_split.py#L93) |

## `mirrormind.domains.retail.census_structural_multiscale`

Source: [`src/mirrormind/domains/retail/census_structural_multiscale.py`](../../../src/mirrormind/domains/retail/census_structural_multiscale.py)

Static imports (including inside functions): `dataclasses`, `math`, `mirrormind.domains.retail.census_joint_pool`, `mirrormind.domains.retail.census_modular`, `mirrormind.domains.retail.census_structural_residual`

| Symbol | Kind | Signature | Docstring first line | Source |
| --- | --- | --- | --- | --- |
| `StructuralIssuance` | class | `class StructuralIssuance` | — | [L20](../../../src/mirrormind/domains/retail/census_structural_multiscale.py#L20) |
| `StructuralMultiscale` | class | `class StructuralMultiscale` | — | [L29](../../../src/mirrormind/domains/retail/census_structural_multiscale.py#L29) |
| `_window_fits` | function | `def _window_fits(history: History, dictionary: str) -> tuple[StructuralResidual, ...]` | — | [L39](../../../src/mirrormind/domains/retail/census_structural_multiscale.py#L39) |
| `_check_weights` | function | `def _check_weights(weights: Weights) -> None` | — | [L51](../../../src/mirrormind/domains/retail/census_structural_multiscale.py#L51) |
| `run_structural_multiscale` | function | `def run_structural_multiscale(history: History, *, dictionary: str, strategy: str) -> StructuralMultiscale` | Issue then observe on a bounded prefix, with a final unscored prediction. | [L58](../../../src/mirrormind/domains/retail/census_structural_multiscale.py#L58) |

## `mirrormind.domains.retail.census_structural_residual`

Source: [`src/mirrormind/domains/retail/census_structural_residual.py`](../../../src/mirrormind/domains/retail/census_structural_residual.py)

Static imports (including inside functions): `dataclasses`, `fractions`, `itertools`, `math`, `mirrormind.domains.retail.census_modular`

| Symbol | Kind | Signature | Docstring first line | Source |
| --- | --- | --- | --- | --- |
| `_maps` | function | `def _maps(size: int) -> tuple[tuple[tuple[int, ...], bool], ...]` | — | [L20](../../../src/mirrormind/domains/retail/census_structural_residual.py#L20) |
| `StructuralResidual` | class | `class StructuralResidual` | One-step synthetic posterior predictive; not an authority receipt. | [L33](../../../src/mirrormind/domains/retail/census_structural_residual.py#L33) |
| `_encode` | function | `def _encode(state: State) -> int` | — | [L47](../../../src/mirrormind/domains/retail/census_structural_residual.py#L47) |
| `fit_structural_residual` | function | `def fit_structural_residual(history: History, *, dictionary: str) -> StructuralResidual` | Integrate all map/family/parameter hypotheses on 0..96 observed transitions. | [L51](../../../src/mirrormind/domains/retail/census_structural_residual.py#L51) |

## `mirrormind.domains.retail.census_structured_marginals`

Source: [`src/mirrormind/domains/retail/census_structured_marginals.py`](../../../src/mirrormind/domains/retail/census_structured_marginals.py)

Static imports (including inside functions): `__future__`, `collections`, `dataclasses`, `fractions`, `itertools`, `math`, `mirrormind.domains.retail.census_modular`

| Symbol | Kind | Signature | Docstring first line | Source |
| --- | --- | --- | --- | --- |
| `_beta_evidence` | function | `def _beta_evidence(negative: int, positive: int) -> F` | — | [L16](../../../src/mirrormind/domains/retail/census_structured_marginals.py#L16) |
| `StructuredMarginals` | class | `class StructuredMarginals` | — | [L21](../../../src/mirrormind/domains/retail/census_structured_marginals.py#L21) |
| `learn_structured_marginals` | function | `def learn_structured_marginals(history: History, modules: Modules, ports: Ports) -> StructuredMarginals` | Mix context-table and signed-product likelihoods with equal family prior. | [L31](../../../src/mirrormind/domains/retail/census_structured_marginals.py#L31) |
| `_structured_at` | function | `def _structured_at(history: History, scope: tuple[State, ...], state: State) -> StructuredMarginals` | Evaluate fixed training evidence at a supplied binary input state. | [L39](../../../src/mirrormind/domains/retail/census_structured_marginals.py#L39) |

## `mirrormind.domains.retail.census_temporal_context`

Source: [`src/mirrormind/domains/retail/census_temporal_context.py`](../../../src/mirrormind/domains/retail/census_temporal_context.py)

Static imports (including inside functions): `dataclasses`, `fractions`, `itertools`, `math`, `mirrormind.core.binary_types`, `mirrormind.domains.retail.census_structural_residual`

| Symbol | Kind | Signature | Docstring first line | Source |
| --- | --- | --- | --- | --- |
| `TemporalContext` | class | `class TemporalContext` | Exact predictive law and parent posterior for an observed synthetic prefix. | [L21](../../../src/mirrormind/domains/retail/census_temporal_context.py#L21) |
| `_validate` | function | `def _validate(history: History, dictionary: str) -> None` | — | [L35](../../../src/mirrormind/domains/retail/census_temporal_context.py#L35) |
| `_features` | function | `def _features(history: History, t: int) -> tuple[int, ...]` | — | [L46](../../../src/mirrormind/domains/retail/census_temporal_context.py#L46) |
| `_context` | function | `def _context(features: tuple[int, ...], parents: ParentSet) -> int` | — | [L50](../../../src/mirrormind/domains/retail/census_temporal_context.py#L50) |
| `_feature_masks` | function | `def _feature_masks(rows: tuple[tuple[int, ...], ...]) -> tuple[int, ...]` | — | [L54](../../../src/mirrormind/domains/retail/census_temporal_context.py#L54) |
| `_context_masks` | function | `def _context_masks(masks: tuple[int, ...], n: int, parents: ParentSet) -> tuple[int, ...]` | — | [L58](../../../src/mirrormind/domains/retail/census_temporal_context.py#L58) |
| `_prior_denominator` | function | `def _prior_denominator(k: int, dictionary: str) -> int` | — | [L69](../../../src/mirrormind/domains/retail/census_temporal_context.py#L69) |
| `_fit_axis` | function | `def _fit_axis(contexts: tuple[tuple[int, ...], ...], here: tuple[int, ...], target: int, parents: tuple[ParentSet, ...], dictionary: str) -> tuple[Fraction, Posterior]` | — | [L73](../../../src/mirrormind/domains/retail/census_temporal_context.py#L73) |
| `_Prepared` | class | `class _Prepared` | — | [L102](../../../src/mirrormind/domains/retail/census_temporal_context.py#L102) |
| `_prepare_masks` | function | `def _prepare_masks(rows: tuple[tuple[int, ...], ...], current: tuple[int, ...], target_rows: tuple[State, ...], parents: tuple[ParentSet, ...]) -> _Prepared` | — | [L109](../../../src/mirrormind/domains/retail/census_temporal_context.py#L109) |
| `_prepare_history` | function | `def _prepare_history(history: History, parents: tuple[ParentSet, ...]) -> _Prepared` | — | [L125](../../../src/mirrormind/domains/retail/census_temporal_context.py#L125) |
| `fit_temporal_context` | function | `def fit_temporal_context(history: History, *, dictionary: str) -> TemporalContext` | Fit on targets 5..len(history)-1; issue only the next unobserved law. | [L132](../../../src/mirrormind/domains/retail/census_temporal_context.py#L132) |
| `_fit_prepared_context` | function | `def _fit_prepared_context(prepared: _Prepared, dictionary: str) -> TemporalContext` | — | [L139](../../../src/mirrormind/domains/retail/census_temporal_context.py#L139) |

## `mirrormind.domains.retail.census_temporal_functions`

Source: [`src/mirrormind/domains/retail/census_temporal_functions.py`](../../../src/mirrormind/domains/retail/census_temporal_functions.py)

Static imports (including inside functions): `dataclasses`, `fractions`, `itertools`, `math`, `mirrormind.core.binary_types`, `mirrormind.domains.retail.census_structural_residual`, `mirrormind.domains.retail.census_temporal_context`

| Symbol | Kind | Signature | Docstring first line | Source |
| --- | --- | --- | --- | --- |
| `TemporalFunction` | class | `class TemporalFunction` | — | [L25](../../../src/mirrormind/domains/retail/census_temporal_functions.py#L25) |
| `_functions` | function | `def _functions(k: int) -> tuple[tuple[tuple[int, ...], str], ...]` | — | [L31](../../../src/mirrormind/domains/retail/census_temporal_functions.py#L31) |
| `StructuredTemporal` | class | `class StructuredTemporal` | One-step law and complete function posterior, synthetic only. | [L63](../../../src/mirrormind/domains/retail/census_temporal_functions.py#L63) |
| `_mask` | function | `def _mask(table: tuple[int, ...], contexts: tuple[int, ...]) -> int` | — | [L77](../../../src/mirrormind/domains/retail/census_temporal_functions.py#L77) |
| `fit_temporal_functions` | function | `def fit_temporal_functions(history: History, *, dictionary: str) -> StructuredTemporal` | Fit canonical Boolean hypotheses on observed targets, issue next law. | [L81](../../../src/mirrormind/domains/retail/census_temporal_functions.py#L81) |
| `_fit_prepared_functions` | function | `def _fit_prepared_functions(prepared: _Prepared, dictionary: str) -> StructuredTemporal` | — | [L92](../../../src/mirrormind/domains/retail/census_temporal_functions.py#L92) |
| `_predict_prepared_functions` | function | `def _predict_prepared_functions(prepared: _Prepared, dictionary: str) -> PMF` | Private exact law-only path; no public posterior object is discarded. | [L98](../../../src/mirrormind/domains/retail/census_temporal_functions.py#L98) |
| `_grouped_mean` | function | `def _grouped_mean(ds: list[int], ns: list[int], n: int) -> Fraction` | — | [L104](../../../src/mirrormind/domains/retail/census_temporal_functions.py#L104) |
| `_function_law` | function | `def _function_law(prepared: _Prepared, dictionary: str, *, materialize: bool) -> tuple[PMF, tuple[Posterior, ...]]` | — | [L121](../../../src/mirrormind/domains/retail/census_temporal_functions.py#L121) |

## `mirrormind.domains.retail.census_temporal_models`

Source: [`src/mirrormind/domains/retail/census_temporal_models.py`](../../../src/mirrormind/domains/retail/census_temporal_models.py)

Static imports (including inside functions): `__future__`, `collections`, `itertools`, `math`, `mirrormind.domains.retail.census_bivariate`, `mirrormind.domains.retail.census_joint_markov`

| Symbol | Kind | Signature | Docstring first line | Source |
| --- | --- | --- | --- | --- |
| `_row` | function | `def _row(a: int, b: int, c: int, d: int) -> TransitionRow` | — | [L23](../../../src/mirrormind/domains/retail/census_temporal_models.py#L23) |
| `_matrix` | function | `def _matrix(rows: list[TransitionRow]) -> TransitionMatrix` | — | [L28](../../../src/mirrormind/domains/retail/census_temporal_models.py#L28) |
| `fit_temporal_models` | function | `def fit_temporal_models(history: tuple[State, ...]) -> dict[str, TransitionMatrix]` | Estimate fixed row laws using only the supplied 24 observed states. | [L33](../../../src/mirrormind/domains/retail/census_temporal_models.py#L33) |
| `predict_temporal_models` | function | `def predict_temporal_models(history: tuple[State, ...], horizon: int) -> dict[str, JointPMF]` | Propagate each fixed estimated law, without selecting a model. | [L77](../../../src/mirrormind/domains/retail/census_temporal_models.py#L77) |

## `mirrormind.domains.retail.census_temporal_pool`

Source: [`src/mirrormind/domains/retail/census_temporal_pool.py`](../../../src/mirrormind/domains/retail/census_temporal_pool.py)

Static imports (including inside functions): `dataclasses`, `math`, `mirrormind.core.binary_types`, `mirrormind.domains.retail.census_joint_pool`, `mirrormind.domains.retail.census_structural_residual`, `mirrormind.domains.retail.census_temporal_context`, `mirrormind.domains.retail.census_temporal_functions`

| Symbol | Kind | Signature | Docstring first line | Source |
| --- | --- | --- | --- | --- |
| `TemporalIssuance` | class | `class TemporalIssuance` | — | [L28](../../../src/mirrormind/domains/retail/census_temporal_pool.py#L28) |
| `TemporalSequence` | class | `class TemporalSequence` | — | [L38](../../../src/mirrormind/domains/retail/census_temporal_pool.py#L38) |
| `_check` | function | `def _check(values: Weights) -> None` | — | [L49](../../../src/mirrormind/domains/retail/census_temporal_pool.py#L49) |
| `_mix` | function | `def _mix(weights: Weights, laws: tuple[Weights, ...]) -> Weights` | — | [L56](../../../src/mirrormind/domains/retail/census_temporal_pool.py#L56) |
| `_share` | function | `def _share(weights: Weights, likelihoods: Weights) -> Weights` | — | [L68](../../../src/mirrormind/domains/retail/census_temporal_pool.py#L68) |
| `_RollingRows` | class | `class _RollingRows` | — | [L79](../../../src/mirrormind/domains/retail/census_temporal_pool.py#L79) |
| `_RollingRows.observe` | method | `def observe(self, current: tuple[int, ...], observed: State) -> '_RollingRows'` | — | [L85](../../../src/mirrormind/domains/retail/census_temporal_pool.py#L85) |
| `_prepare_window` | function | `def _prepare_window(rows: _RollingRows, n: int, here: tuple[int, ...]) -> _Prepared` | — | [L98](../../../src/mirrormind/domains/retail/census_temporal_pool.py#L98) |
| `_window_laws` | function | `def _window_laws(rows: _RollingRows, current: tuple[int, ...]) -> tuple[tuple[Weights, ...], ...]` | — | [L111](../../../src/mirrormind/domains/retail/census_temporal_pool.py#L111) |
| `run_temporal_pool` | function | `def run_temporal_pool(history: History) -> TemporalSequence` | Issue from observed prefixes only; include a final unscored law. | [L129](../../../src/mirrormind/domains/retail/census_temporal_pool.py#L129) |

## `mirrormind.domains.retail.census_vintages`

Source: [`src/mirrormind/domains/retail/census_vintages.py`](../../../src/mirrormind/domains/retail/census_vintages.py)

Static imports (including inside functions): `__future__`, `dataclasses`, `datetime`, `decimal`, `re`, `typing`

| Symbol | Kind | Signature | Docstring first line | Source |
| --- | --- | --- | --- | --- |
| `CensusVintageRecord` | class | `class CensusVintageRecord` | One normalized aggregate value from one immutable release artifact. | [L23](../../../src/mirrormind/domains/retail/census_vintages.py#L23) |
| `CensusVintageView` | class | `class CensusVintageView` | Selected values available before a target release date, not source proof. | [L36](../../../src/mirrormind/domains/retail/census_vintages.py#L36) |
| `CensusVintageView.receipt` | method | `def receipt(self) -> dict[str, object]` | Return sanitized selection provenance without value-level observations. | [L43](../../../src/mirrormind/domains/retail/census_vintages.py#L43) |
| `_validate_record` | function | `def _validate_record(record: CensusVintageRecord, *, series_id: str) -> None` | Reject malformed normalized metadata before applying time selection. | [L66](../../../src/mirrormind/domains/retail/census_vintages.py#L66) |
| `select_census_vintage_as_of` | function | `def select_census_vintage_as_of(records: tuple[CensusVintageRecord, ...], *, series_id: str, target_release_on: date) -> CensusVintageView` | Select latest per-month records published strictly before target release. | [L95](../../../src/mirrormind/domains/retail/census_vintages.py#L95) |

## `mirrormind.domains.retail.coverage`

Source: [`src/mirrormind/domains/retail/coverage.py`](../../../src/mirrormind/domains/retail/coverage.py)

Static imports (including inside functions): `__future__`, `dataclasses`, `datetime`, `mirrormind.domains.retail.uci_transactions`

| Symbol | Kind | Signature | Docstring first line | Source |
| --- | --- | --- | --- | --- |
| `RetailCoverageSummary` | class | `class RetailCoverageSummary` | Bounded, identifier-free coverage metadata for observed positive lines. | [L19](../../../src/mirrormind/domains/retail/coverage.py#L19) |
| `RetailCoverageSummary.receipt` | method | `def receipt(self) -> dict[str, str \| int \| None]` | Return aggregate values only, with an explicit source-trust caveat. | [L29](../../../src/mirrormind/domains/retail/coverage.py#L29) |
| `summarize_retail_coverage` | function | `def summarize_retail_coverage(projection: UciRetailProjection) -> RetailCoverageSummary` | Count gaps *between* observed positive product-days, without imputation. | [L47](../../../src/mirrormind/domains/retail/coverage.py#L47) |

## `mirrormind.domains.retail.coverage_gate`

Source: [`src/mirrormind/domains/retail/coverage_gate.py`](../../../src/mirrormind/domains/retail/coverage_gate.py)

Static imports (including inside functions): `__future__`, `dataclasses`, `datetime`, `mirrormind.domains.retail.declared_releases`, `mirrormind.domains.retail.release_backtest`, `mirrormind.domains.retail.uci_transactions`

| Symbol | Kind | Signature | Docstring first line | Source |
| --- | --- | --- | --- | --- |
| `RetailBacktestCoverageGate` | class | `class RetailBacktestCoverageGate` | Identifier-free summary: eligibility is not accuracy or calibration. | [L17](../../../src/mirrormind/domains/retail/coverage_gate.py#L17) |
| `RetailBacktestCoverageGate.receipt` | method | `def receipt(self) -> dict[str, str \| int \| None]` | Expose exact coverage fractions and never invent intervals. | [L29](../../../src/mirrormind/domains/retail/coverage_gate.py#L29) |
| `assess_retail_backtest_coverage` | function | `def assess_retail_backtest_coverage(projection: UciRetailProjection, releases: tuple[DeclaredProductRelease, ...], *, stock_code: str, evaluation_on: date, holdout_days: int=7, minimum_coverage_percent: int=80) -> RetailBacktestCoverageGate` | Gate conditional model ranking by eligible-origin count and fraction. | [L49](../../../src/mirrormind/domains/retail/coverage_gate.py#L49) |

## `mirrormind.domains.retail.declared_releases`

Source: [`src/mirrormind/domains/retail/declared_releases.py`](../../../src/mirrormind/domains/retail/declared_releases.py)

Static imports (including inside functions): `__future__`, `dataclasses`, `datetime`, `mirrormind.domains.retail.coverage`, `mirrormind.domains.retail.uci_transactions`

| Symbol | Kind | Signature | Docstring first line | Source |
| --- | --- | --- | --- | --- |
| `DeclaredProductRelease` | class | `class DeclaredProductRelease` | An explicitly asserted release day for one positive product/event day. | [L19](../../../src/mirrormind/domains/retail/declared_releases.py#L19) |
| `DeclaredRetailAsOfAudit` | class | `class DeclaredRetailAsOfAudit` | Identifier-free counts, not an authenticated historical evidence view. | [L28](../../../src/mirrormind/domains/retail/declared_releases.py#L28) |
| `DeclaredRetailAsOfAudit.receipt` | method | `def receipt(self) -> dict[str, str \| int]` | No identifiers or source data; prominently mark asserted release dates. | [L38](../../../src/mirrormind/domains/retail/declared_releases.py#L38) |
| `audit_declared_releases_as_of` | function | `def audit_declared_releases_as_of(projection: UciRetailProjection, releases: tuple[DeclaredProductRelease, ...], *, origin_on: date) -> DeclaredRetailAsOfAudit` | Account for every positive product-day without inferring availability. | [L52](../../../src/mirrormind/domains/retail/declared_releases.py#L52) |

## `mirrormind.domains.retail.eligibility_drift`

Source: [`src/mirrormind/domains/retail/eligibility_drift.py`](../../../src/mirrormind/domains/retail/eligibility_drift.py)

Static imports (including inside functions): `__future__`, `dataclasses`, `datetime`, `mirrormind.domains.retail.declared_releases`, `mirrormind.domains.retail.residual_envelope`, `mirrormind.domains.retail.uci_transactions`

| Symbol | Kind | Signature | Docstring first line | Source |
| --- | --- | --- | --- | --- |
| `RetailEligibilityDrift` | class | `class RetailEligibilityDrift` | Two disjoint retrospective eligibility windows with honest denominators. | [L19](../../../src/mirrormind/domains/retail/eligibility_drift.py#L19) |
| `RetailEligibilityDrift.receipt` | method | `def receipt(self) -> dict[str, str \| int \| None]` | Expose aggregate eligibility changes only, never performance or identities. | [L35](../../../src/mirrormind/domains/retail/eligibility_drift.py#L35) |
| `audit_retail_eligibility_drift` | function | `def audit_retail_eligibility_drift(projection: UciRetailProjection, releases: tuple[DeclaredProductRelease, ...], *, stock_code: str, evaluation_on: date, window_days: int=7, calibration_days: int=21, min_calibration_residuals: int=5) -> RetailEligibilityDrift` | Compare independent adjacent windows at THEIR OWN evaluation cutoffs. | [L59](../../../src/mirrormind/domains/retail/eligibility_drift.py#L59) |

## `mirrormind.domains.retail.eligible_values`

Source: [`src/mirrormind/domains/retail/eligible_values.py`](../../../src/mirrormind/domains/retail/eligible_values.py)

Static imports (including inside functions): `__future__`, `dataclasses`, `datetime`, `mirrormind.domains.retail.declared_releases`, `mirrormind.domains.retail.residual_envelope`, `mirrormind.domains.retail.uci_transactions`, `statistics`

| Symbol | Kind | Signature | Docstring first line | Source |
| --- | --- | --- | --- | --- |
| `EligibleRetailValueComparison` | class | `class EligibleRetailValueComparison` | Aggregate values conditional on separate retrospective eligibility. | [L19](../../../src/mirrormind/domains/retail/eligible_values.py#L19) |
| `EligibleRetailValueComparison.receipt` | method | `def receipt(self) -> dict[str, str \| int \| float \| None]` | Expose exact eligibility fractions and only conditional statistics. | [L43](../../../src/mirrormind/domains/retail/eligible_values.py#L43) |
| `compare_eligible_retail_values` | function | `def compare_eligible_retail_values(projection: UciRetailProjection, releases: tuple[DeclaredProductRelease, ...], *, stock_code: str, evaluation_on: date, window_days: int=7, calibration_days: int=21, min_calibration_residuals: int=5, minimum_eligible_per_window: int=3, minimum_coverage_percent: int=80) -> EligibleRetailValueComparison` | Compare two disjoint eligible subsets; refuse sparse comparisons. | [L74](../../../src/mirrormind/domains/retail/eligible_values.py#L74) |

## `mirrormind.domains.retail.evaluation_flow`

Source: [`src/mirrormind/domains/retail/evaluation_flow.py`](../../../src/mirrormind/domains/retail/evaluation_flow.py)

Static imports (including inside functions): `__future__`, `datetime`, `mirrormind.domains.retail.evidence_flow`, `mirrormind.domains.retail.release_backtest`

| Symbol | Kind | Signature | Docstring first line | Source |
| --- | --- | --- | --- | --- |
| `evaluate_retail_evidence_flow` | function | `def evaluate_retail_evidence_flow(flow: RetailUciEvidenceFlow, *, stock_code: str, evaluation_on: date, holdout_days: int=7) -> dict[str, object]` | Return an aggregate fixed-split evaluation and one status per target. | [L17](../../../src/mirrormind/domains/retail/evaluation_flow.py#L17) |

## `mirrormind.domains.retail.evidence_flow`

Source: [`src/mirrormind/domains/retail/evidence_flow.py`](../../../src/mirrormind/domains/retail/evidence_flow.py)

Static imports (including inside functions): `__future__`, `collections.abc`, `dataclasses`, `datetime`, `mirrormind.domains.retail.calendar_coverage`, `mirrormind.domains.retail.declared_releases`, `mirrormind.domains.retail.uci_workbook`, `mirrormind.modules.evidence.intake_review`, `mirrormind.modules.evidence.snapshots`, `types`, `typing`

| Symbol | Kind | Signature | Docstring first line | Source |
| --- | --- | --- | --- | --- |
| `RetailCsvEvidenceFlow` | class | `class RetailCsvEvidenceFlow` | Staged CSV components and the rows matching one declared historical origin. | [L45](../../../src/mirrormind/domains/retail/evidence_flow.py#L45) |
| `RetailCsvEvidenceFlow.receipt` | method | `def receipt(self) -> dict[str, object]` | Return status and aggregate counts without series identifiers or values. | [L54](../../../src/mirrormind/domains/retail/evidence_flow.py#L54) |
| `RetailUciEvidenceFlow` | class | `class RetailUciEvidenceFlow` | Workbook projection, declared calendar and release audit for later offline use. | [L78](../../../src/mirrormind/domains/retail/evidence_flow.py#L78) |
| `RetailUciEvidenceFlow.receipt` | method | `def receipt(self) -> dict[str, object]` | Return component summaries only; never product IDs or transaction values. | [L87](../../../src/mirrormind/domains/retail/evidence_flow.py#L87) |
| `prepare_retail_csv_evidence_flow` | function | `def prepare_retail_csv_evidence_flow(stream: BinaryIO, *, expected_sha256: str, declaration: SourceReviewDeclaration, inspected_on: date, series_id: str, origin_on: str) -> RetailCsvEvidenceFlow` | Compose bounded CSV staging, review metadata, quality and declared as-of selection. | [L101](../../../src/mirrormind/domains/retail/evidence_flow.py#L101) |
| `prepare_retail_uci_evidence_flow` | function | `def prepare_retail_uci_evidence_flow(stream: BinaryIO, *, expected_sha256: str, declaration: SourceReviewDeclaration, inspected_on: date, declared_calendar: tuple[date, ...], declared_releases: tuple[DeclaredProductRelease, ...], origin_on: date) -> RetailUciEvidenceFlow` | Compose bounded XLSX projection and explicit, unverified calendar/release checks. | [L134](../../../src/mirrormind/domains/retail/evidence_flow.py#L134) |

## `mirrormind.domains.retail.policy_simulation`

Source: [`src/mirrormind/domains/retail/policy_simulation.py`](../../../src/mirrormind/domains/retail/policy_simulation.py)

Static imports (including inside functions): `__future__`, `hashlib`, `json`, `pydantic`, `random`, `typing`

| Symbol | Kind | Signature | Docstring first line | Source |
| --- | --- | --- | --- | --- |
| `_DemandStream` | class | `class _DemandStream` | — | [L34](../../../src/mirrormind/domains/retail/policy_simulation.py#L34) |
| `RetailPolicySimulationState` | class | `class RetailPolicySimulationState` | JSON-safe inventory state shared by the reference and engine worlds. | [L41](../../../src/mirrormind/domains/retail/policy_simulation.py#L41) |
| `RetailPolicyAssumptions` | class | `class RetailPolicyAssumptions` | Explicit units, inventory controls and abstract synthetic costs. | [L57](../../../src/mirrormind/domains/retail/policy_simulation.py#L57) |
| `RetailPolicyComparisonRequest` | class | `class RetailPolicyComparisonRequest` | Input contract for one paired, 28-day synthetic experiment. | [L77](../../../src/mirrormind/domains/retail/policy_simulation.py#L77) |
| `RetailPolicyComparisonRequest.validate_experiment_bounds` | method | `def validate_experiment_bounds(self) -> RetailPolicyComparisonRequest` | — | [L88](../../../src/mirrormind/domains/retail/policy_simulation.py#L88) |
| `_build_demand_streams` | function | `def _build_demand_streams(request: RetailPolicyComparisonRequest) -> tuple[_DemandStream, ...]` | Generate one reproducible exogenous sequence per replication. | [L106](../../../src/mirrormind/domains/retail/policy_simulation.py#L106) |
| `sample_demand_units` | function | `def sample_demand_units(expected_units: int, multiplier_index: int) -> int` | Apply the fixed 75/100/125 percent synthetic multiplier with integer rounding. | [L137](../../../src/mirrormind/domains/retail/policy_simulation.py#L137) |
| `_order_quantity` | function | `def _order_quantity(*, policy_id: str, day_index: int, inventory_position_units: int, demand_profile_units: tuple[int, ...], lead_time_days: int, assumptions: RetailPolicyAssumptions) -> int` | — | [L150](../../../src/mirrormind/domains/retail/policy_simulation.py#L150) |
| `create_retail_policy_state` | function | `def create_retail_policy_state(assumptions: RetailPolicyAssumptions) -> RetailPolicySimulationState` | Create a fresh, JSON-safe state with the declared starting inventory. | [L181](../../../src/mirrormind/domains/retail/policy_simulation.py#L181) |
| `advance_retail_policy_day` | function | `def advance_retail_policy_day(state: RetailPolicySimulationState, *, policy_id: str, day_index: int, demand_units: int, demand_profile_units: tuple[int, ...], lead_time_days: int, assumptions: RetailPolicyAssumptions) -> RetailPolicySimulationState` | Apply one day boundary: receive, fulfill, cost, then place a new order. | [L202](../../../src/mirrormind/domains/retail/policy_simulation.py#L202) |
| `finalize_retail_policy_metrics` | function | `def finalize_retail_policy_metrics(state: RetailPolicySimulationState, assumptions: RetailPolicyAssumptions) -> dict[str, int]` | Derive the public cost and service metrics from a completed state. | [L279](../../../src/mirrormind/domains/retail/policy_simulation.py#L279) |
| `_simulate_replication` | function | `def _simulate_replication(*, policy_id: str, demand_units: tuple[int, ...], demand_profile_units: tuple[int, ...], lead_time_days: int, assumptions: RetailPolicyAssumptions) -> dict[str, int]` | Run one policy against one fixed demand stream using day-boundary rules. | [L325](../../../src/mirrormind/domains/retail/policy_simulation.py#L325) |
| `_basis_points` | function | `def _basis_points(numerator: int, denominator: int) -> int \| None` | — | [L348](../../../src/mirrormind/domains/retail/policy_simulation.py#L348) |
| `summarize_retail_policy_runs` | function | `def summarize_retail_policy_runs(policy_id: str, replication_results: list[dict[str, object]]) -> dict[str, object]` | Aggregate already computed replication rows without changing their source. | [L354](../../../src/mirrormind/domains/retail/policy_simulation.py#L354) |
| `_aggregate_policy` | function | `def _aggregate_policy(*, policy_id: str, demand_streams: tuple[_DemandStream, ...], demand_profile_units: tuple[int, ...], lead_time_days: int, assumptions: RetailPolicyAssumptions) -> dict[str, object]` | — | [L394](../../../src/mirrormind/domains/retail/policy_simulation.py#L394) |
| `_lead_time_scenarios` | function | `def _lead_time_scenarios(base_lead_time_days: int) -> tuple[int, ...]` | — | [L420](../../../src/mirrormind/domains/retail/policy_simulation.py#L420) |
| `compare_synthetic_retail_policies` | function | `def compare_synthetic_retail_policies(request: RetailPolicyComparisonRequest) -> dict[str, object]` | Compare three replenishment rules using paired caller-declared inputs. | [L432](../../../src/mirrormind/domains/retail/policy_simulation.py#L432) |

## `mirrormind.domains.retail.release_backtest`

Source: [`src/mirrormind/domains/retail/release_backtest.py`](../../../src/mirrormind/domains/retail/release_backtest.py)

Static imports (including inside functions): `__future__`, `datetime`, `mirrormind.domains.retail.declared_releases`, `mirrormind.domains.retail.uci_transactions`, `mirrormind.modules.forecasting.baselines`, `re`

| Symbol | Kind | Signature | Docstring first line | Source |
| --- | --- | --- | --- | --- |
| `backtest_declared_retail_releases` | function | `def backtest_declared_retail_releases(projection: UciRetailProjection, releases: tuple[DeclaredProductRelease, ...], *, stock_code: str, evaluation_on: date, holdout_days: int=7) -> dict[str, object]` | Compare two fixed one-day baselines on matched, eligible fictional days. | [L19](../../../src/mirrormind/domains/retail/release_backtest.py#L19) |

## `mirrormind.domains.retail.residual_envelope`

Source: [`src/mirrormind/domains/retail/residual_envelope.py`](../../../src/mirrormind/domains/retail/residual_envelope.py)

Static imports (including inside functions): `__future__`, `datetime`, `heapq`, `mirrormind.domains.retail.declared_releases`, `mirrormind.domains.retail.uci_transactions`, `mirrormind.modules.forecasting.baselines`, `re`

| Symbol | Kind | Signature | Docstring first line | Source |
| --- | --- | --- | --- | --- |
| `evaluate_retail_residual_envelopes` | function | `def evaluate_retail_residual_envelopes(projection: UciRetailProjection, releases: tuple[DeclaredProductRelease, ...], *, stock_code: str, evaluation_on: date, holdout_days: int=7, calibration_days: int=21, min_calibration_residuals: int=5) -> dict[str, object]` | Audit one-day seasonal-naive envelopes using only past published errors. | [L21](../../../src/mirrormind/domains/retail/residual_envelope.py#L21) |

## `mirrormind.domains.retail.selection_sensitivity`

Source: [`src/mirrormind/domains/retail/selection_sensitivity.py`](../../../src/mirrormind/domains/retail/selection_sensitivity.py)

Static imports (including inside functions): `__future__`, `dataclasses`, `datetime`, `mirrormind.domains.retail.declared_releases`, `mirrormind.domains.retail.residual_envelope`, `mirrormind.domains.retail.uci_transactions`

| Symbol | Kind | Signature | Docstring first line | Source |
| --- | --- | --- | --- | --- |
| `ExcludedTargetSensitivity` | class | `class ExcludedTargetSensitivity` | Two-window counterfactual mean bounds with eligibility denominators. | [L17](../../../src/mirrormind/domains/retail/selection_sensitivity.py#L17) |
| `ExcludedTargetSensitivity.receipt` | method | `def receipt(self) -> dict[str, str \| int \| float \| None]` | Report counterfactual bounds without any excluded target values. | [L33](../../../src/mirrormind/domains/retail/selection_sensitivity.py#L33) |
| `assess_excluded_target_sensitivity` | function | `def assess_excluded_target_sensitivity(projection: UciRetailProjection, releases: tuple[DeclaredProductRelease, ...], *, stock_code: str, evaluation_on: date, excluded_value_ceiling: int, window_days: int=7, calibration_days: int=21, min_calibration_residuals: int=5) -> ExcludedTargetSensitivity` | Vary hypothetical excluded day values, preserving each window cutoff. | [L58](../../../src/mirrormind/domains/retail/selection_sensitivity.py#L58) |
| `_collect_eligible_window_totals` | function | `def _collect_eligible_window_totals(projection: UciRetailProjection, releases: tuple[DeclaredProductRelease, ...], *, stock_code: str, evaluation_on: date, window_days: int, calibration_days: int, min_calibration_residuals: int) -> tuple[tuple[int, int, int], tuple[int, int, int]]` | Collect integer totals once at each declared as-of evaluation cutoff. | [L86](../../../src/mirrormind/domains/retail/selection_sensitivity.py#L86) |
| `_scenario_from_eligible_totals` | function | `def _scenario_from_eligible_totals(earlier: tuple[int, int, int], later: tuple[int, int, int], excluded_value_ceiling: int) -> ExcludedTargetSensitivity` | Apply a caller's assumption to validated eligible totals, without I/O. | [L144](../../../src/mirrormind/domains/retail/selection_sensitivity.py#L144) |

## `mirrormind.domains.retail.sensitivity_sweep`

Source: [`src/mirrormind/domains/retail/sensitivity_sweep.py`](../../../src/mirrormind/domains/retail/sensitivity_sweep.py)

Static imports (including inside functions): `__future__`, `dataclasses`, `datetime`, `itertools`, `mirrormind.domains.retail.declared_releases`, `mirrormind.domains.retail.selection_sensitivity`, `mirrormind.domains.retail.uci_transactions`

| Symbol | Kind | Signature | Docstring first line | Source |
| --- | --- | --- | --- | --- |
| `RetailSensitivitySweep` | class | `class RetailSensitivitySweep` | An ordered, bounded list of hypothetical scenario results. | [L22](../../../src/mirrormind/domains/retail/sensitivity_sweep.py#L22) |
| `RetailSensitivitySweep.receipt` | method | `def receipt(self) -> dict[str, object]` | Show scenario receipts but never selected source identifiers. | [L30](../../../src/mirrormind/domains/retail/sensitivity_sweep.py#L30) |
| `sweep_excluded_target_sensitivity` | function | `def sweep_excluded_target_sensitivity(projection: UciRetailProjection, releases: tuple[DeclaredProductRelease, ...], *, stock_code: str, evaluation_on: date, ceilings: tuple[int, ...], window_days: int=7, calibration_days: int=21, min_calibration_residuals: int=5, minimum_eligible_per_window: int=3, minimum_coverage_percent: int=80) -> RetailSensitivitySweep` | Compare two to eight strictly increasing, hypothetical ceilings. | [L50](../../../src/mirrormind/domains/retail/sensitivity_sweep.py#L50) |

## `mirrormind.domains.retail.synthetic_decision_workflow`

Source: [`src/mirrormind/domains/retail/synthetic_decision_workflow.py`](../../../src/mirrormind/domains/retail/synthetic_decision_workflow.py)

Static imports (including inside functions): `__future__`, `collections.abc`, `datetime`, `hashlib`, `json`, `mirrormind.core.decision_trace`, `mirrormind.domains.retail.evaluation_flow`, `mirrormind.domains.retail.policy_simulation`, `mirrormind.domains.retail.residual_envelope`, `mirrormind.domains.retail.synthetic_fixtures`, `mirrormind.domains.retail.worldkernel_policy_world`, `mirrormind.modules.forecasting.baselines`, `pydantic`, `typing`

| Symbol | Kind | Signature | Docstring first line | Source |
| --- | --- | --- | --- | --- |
| `SyntheticDecisionWorkflowRequest` | class | `class SyntheticDecisionWorkflowRequest` | Strict bounded options for the generated local decision example. | [L82](../../../src/mirrormind/domains/retail/synthetic_decision_workflow.py#L82) |
| `SyntheticDecisionWorkflowRequest.validate_as_of` | method | `def validate_as_of(cls, value: date) -> date` | — | [L95](../../../src/mirrormind/domains/retail/synthetic_decision_workflow.py#L95) |
| `_default_policy_assumptions` | function | `def _default_policy_assumptions() -> RetailPolicyAssumptions` | Return the same explicit fictional controls used by the M1E-03 demo. | [L105](../../../src/mirrormind/domains/retail/synthetic_decision_workflow.py#L105) |
| `_cutoff_timestamp` | function | `def _cutoff_timestamp(value: date) -> datetime` | — | [L121](../../../src/mirrormind/domains/retail/synthetic_decision_workflow.py#L121) |
| `_canonical_json_sha256` | function | `def _canonical_json_sha256(value: object) -> str` | Hash a JSON value using the workflow's sorted-key UTF-8 encoding. | [L125](../../../src/mirrormind/domains/retail/synthetic_decision_workflow.py#L125) |
| `_versioned_artifact_digests` | function | `def _versioned_artifact_digests(result: dict[str, object]) -> dict[str, dict[str, str]]` | Bind each returned evaluation artifact to its declared local schema. | [L137](../../../src/mirrormind/domains/retail/synthetic_decision_workflow.py#L137) |
| `_decision_identity_sha256` | function | `def _decision_identity_sha256(request: SyntheticDecisionWorkflowRequest, artifact_digests: dict[str, dict[str, str]]) -> str` | Create a deterministic identity for this exact request/result pair. | [L155](../../../src/mirrormind/domains/retail/synthetic_decision_workflow.py#L155) |
| `_flow_snapshot_digest` | function | `def _flow_snapshot_digest(flow: Any) -> str` | — | [L170](../../../src/mirrormind/domains/retail/synthetic_decision_workflow.py#L170) |
| `_eligible_observation_rows` | function | `def _eligible_observation_rows(flow: Any, *, as_of: date) -> tuple[tuple[date, int, date], ...]` | — | [L178](../../../src/mirrormind/domains/retail/synthetic_decision_workflow.py#L178) |
| `_requested_history_window` | function | `def _requested_history_window(as_of: date) -> tuple[date, ...]` | — | [L202](../../../src/mirrormind/domains/retail/synthetic_decision_workflow.py#L202) |
| `_execution_evidence_records` | function | `def _execution_evidence_records(comparison: dict[str, object], *, produced_at: datetime) -> tuple[tuple[ExecutionEvidence, ...], tuple[str, ...], str, str, dict[str, object]]` | Validate selected-engine metadata and create replayable trace records. | [L206](../../../src/mirrormind/domains/retail/synthetic_decision_workflow.py#L206) |
| `_policy_outcomes` | function | `def _policy_outcomes(comparison: dict[str, object], *, engine_contract_ref: str, execution_evidence_refs: tuple[str, ...], forecast_refs: tuple[str, ...], assumption_refs: tuple[str, ...], policy_caveat_refs: tuple[str, ...]) -> tuple[ConditionalOutcomeV2, ...]` | — | [L330](../../../src/mirrormind/domains/retail/synthetic_decision_workflow.py#L330) |
| `_build_trace` | function | `def _build_trace(*, as_of: date, identity_sha256: str, snapshot_sha256: str, observations: tuple[tuple[date, int, date], ...], history: tuple[tuple[date, int, date], ...], forecast_profile: tuple[int, ...], comparison: dict[str, object], engine_contract_ref: str, execution_evidence: tuple[ExecutionEvidence, ...], execution_evidence_refs: tuple[str, ...]) -> DecisionTraceV2` | — | [L413](../../../src/mirrormind/domains/retail/synthetic_decision_workflow.py#L413) |
| `run_synthetic_decision_workflow` | function | `def run_synthetic_decision_workflow(request: SyntheticDecisionWorkflowRequest, *, future_units: int=9, all_unpublished: bool=False, policy_comparator: Callable[[RetailPolicyComparisonRequest], dict[str, object]] \| None=None) -> dict[str, object]` | Run one deterministic, non-persisting synthetic decision comparison. | [L631](../../../src/mirrormind/domains/retail/synthetic_decision_workflow.py#L631) |

## `mirrormind.domains.retail.synthetic_fixtures`

Source: [`src/mirrormind/domains/retail/synthetic_fixtures.py`](../../../src/mirrormind/domains/retail/synthetic_fixtures.py)

Static imports (including inside functions): `__future__`, `collections.abc`, `datetime`, `hashlib`, `io`, `mirrormind.domains.retail.declared_releases`, `mirrormind.domains.retail.evaluation_flow`, `mirrormind.domains.retail.evidence_flow`, `mirrormind.domains.retail.uci_workbook`, `mirrormind.modules.evidence.intake_review`, `openpyxl`, `re`, `zipfile`

| Symbol | Kind | Signature | Docstring first line | Source |
| --- | --- | --- | --- | --- |
| `fixture_day` | function | `def fixture_day(index: int) -> date` | Return a one-based calendar day in the generated fixture. | [L35](../../../src/mirrormind/domains/retail/synthetic_fixtures.py#L35) |
| `_canonical_xlsx` | function | `def _canonical_xlsx(data: bytes) -> bytes` | Normalize ZIP order, timestamps and compression for a stable digest. | [L42](../../../src/mirrormind/domains/retail/synthetic_fixtures.py#L42) |
| `_synthetic_workbook` | function | `def _synthetic_workbook(*, future_units: int) -> bytes` | — | [L72](../../../src/mirrormind/domains/retail/synthetic_fixtures.py#L72) |
| `build_synthetic_evidence_flow` | function | `def build_synthetic_evidence_flow(*, future_units: int=9, all_unpublished: bool=False, evaluation_on: date=EVALUATION_ON) -> RetailUciEvidenceFlow` | Build a bounded fictional workbook with explicit fixture release dates. | [L102](../../../src/mirrormind/domains/retail/synthetic_fixtures.py#L102) |
| `_synthetic_evidence_flow_builder` | function | `def _synthetic_evidence_flow_builder(*, future_units: int, all_unpublished: bool) -> Callable[[date], RetailUciEvidenceFlow]` | Reuse generated immutable bytes only inside one local fixture composition. | [L119](../../../src/mirrormind/domains/retail/synthetic_fixtures.py#L119) |
| `run_synthetic_evaluation` | function | `def run_synthetic_evaluation(*, holdout_days: int=7, future_units: int=9, all_unpublished: bool=False, evaluation_on: date=EVALUATION_ON) -> dict[str, object]` | Build the fixture and run the existing local evidence evaluation. | [L179](../../../src/mirrormind/domains/retail/synthetic_fixtures.py#L179) |

## `mirrormind.domains.retail.uci_event_time`

Source: [`src/mirrormind/domains/retail/uci_event_time.py`](../../../src/mirrormind/domains/retail/uci_event_time.py)

Static imports (including inside functions): `__future__`, `collections.abc`, `datetime`, `mirrormind.domains.retail.uci_transactions`, `mirrormind.domains.retail.uci_workbook`, `mirrormind.modules.forecasting.baselines`, `re`, `typing`

| Symbol | Kind | Signature | Docstring first line | Source |
| --- | --- | --- | --- | --- |
| `UciEventTimeEvaluationError` | class | `class UciEventTimeEvaluationError` | A snapshot, coverage contract or fixed split is not representable. | [L39](../../../src/mirrormind/domains/retail/uci_event_time.py#L39) |
| `_date_range` | function | `def _date_range(start: date, end: date) -> tuple[date, ...]` | — | [L43](../../../src/mirrormind/domains/retail/uci_event_time.py#L43) |
| `_snapshot_counts` | function | `def _snapshot_counts(snapshot: UciWorkbookReadResult) -> dict[tuple[str, date], int]` | — | [L47](../../../src/mirrormind/domains/retail/uci_event_time.py#L47) |
| `_coverage_dates` | function | `def _coverage_dates(values: Iterable[date]) -> frozenset[date]` | — | [L78](../../../src/mirrormind/domains/retail/uci_event_time.py#L78) |
| `_metrics` | function | `def _metrics(forecasts: tuple[float, ...], actuals: tuple[int, ...]) -> dict[str, float \| None] \| None` | — | [L98](../../../src/mirrormind/domains/retail/uci_event_time.py#L98) |
| `evaluate_uci_event_time` | function | `def evaluate_uci_event_time(snapshot: UciWorkbookReadResult, *, complete_event_dates: Iterable[date], split: Literal['validation', 'holdout']) -> dict[str, object]` | Compare fixed one-day baselines on one frozen UCI event-time split. | [L107](../../../src/mirrormind/domains/retail/uci_event_time.py#L107) |

## `mirrormind.domains.retail.uci_transactions`

Source: [`src/mirrormind/domains/retail/uci_transactions.py`](../../../src/mirrormind/domains/retail/uci_transactions.py)

Static imports (including inside functions): `__future__`, `collections.abc`, `dataclasses`, `datetime`, `re`, `typing`

| Symbol | Kind | Signature | Docstring first line | Source |
| --- | --- | --- | --- | --- |
| `ProductDayUnits` | class | `class ProductDayUnits` | Positive invoice-line units for a product/event day, not latent demand. | [L31](../../../src/mirrormind/domains/retail/uci_transactions.py#L31) |
| `UciRetailProjection` | class | `class UciRetailProjection` | Immutable local research projection with no authenticated data rights. | [L40](../../../src/mirrormind/domains/retail/uci_transactions.py#L40) |
| `UciRetailProjection.receipt` | method | `def receipt(self) -> dict[str, str \| int]` | Return only aggregate counters and explicit permission/time uncertainty. | [L51](../../../src/mirrormind/domains/retail/uci_transactions.py#L51) |
| `_invoice_number` | function | `def _invoice_number(value: object) -> str` | Normalize an invoice code, preserving explicit C-prefixed cancellations. | [L65](../../../src/mirrormind/domains/retail/uci_transactions.py#L65) |
| `_transaction_day` | function | `def _transaction_day(value: object) -> date` | Accept only timezone-naive Excel-style datetimes as event observations. | [L74](../../../src/mirrormind/domains/retail/uci_transactions.py#L74) |
| `is_valid_uci_stock_code` | function | `def is_valid_uci_stock_code(value: object, *, allow_internal_spaces: bool=False) -> TypeGuard[str]` | Validate a normalized source code without trimming or coercion. | [L81](../../../src/mirrormind/domains/retail/uci_transactions.py#L81) |
| `project_uci_retail_rows` | function | `def project_uci_retail_rows(rows: Iterable[Mapping[str, object]], *, max_rows: int=MAX_ROWS, max_groups: int=MAX_GROUPS) -> UciRetailProjection` | Summarize strictly positive invoice quantities, never source availability. | [L102](../../../src/mirrormind/domains/retail/uci_transactions.py#L102) |
| `_project_uci_retail_rows` | function | `def _project_uci_retail_rows(rows: Iterable[Mapping[str, object]], *, max_rows: int, max_groups: int, max_groups_ceiling: int, allow_internal_stock_code_spaces: bool, allow_unverified_invoice_prefix: bool=False) -> UciRetailProjection` | Internal bounded implementation shared with the UCI workbook adapter. | [L123](../../../src/mirrormind/domains/retail/uci_transactions.py#L123) |

## `mirrormind.domains.retail.uci_workbook`

Source: [`src/mirrormind/domains/retail/uci_workbook.py`](../../../src/mirrormind/domains/retail/uci_workbook.py)

Static imports (including inside functions): `__future__`, `dataclasses`, `hashlib`, `hmac`, `io`, `mirrormind.domains.retail.uci_transactions`, `mirrormind.domains.retail.uci_xlsx_xml`, `openpyxl.utils.datetime`, `re`, `typing`, `zipfile`

| Symbol | Kind | Signature | Docstring first line | Source |
| --- | --- | --- | --- | --- |
| `UciWorkbookReadResult` | class | `class UciWorkbookReadResult` | Local digest-coupled product-day projection without source approval. | [L47](../../../src/mirrormind/domains/retail/uci_workbook.py#L47) |
| `UciWorkbookReadResult.receipt` | method | `def receipt(self) -> dict[str, str \| int]` | Summarize input identity and exclusions, not raw customer or invoice data. | [L53](../../../src/mirrormind/domains/retail/uci_workbook.py#L53) |
| `_bounded_read` | function | `def _bounded_read(stream: BinaryIO) -> bytes` | Consume at most one sentinel byte over the compressed workbook limit. | [L65](../../../src/mirrormind/domains/retail/uci_workbook.py#L65) |
| `_check_zip_members` | function | `def _check_zip_members(raw: bytes, *, max_entry_bytes: int=MAX_ZIP_ENTRY_BYTES, max_total_bytes: int=MAX_ZIP_TOTAL_BYTES) -> None` | Reject excessive/active archive entries before workbook XML processing. | [L90](../../../src/mirrormind/domains/retail/uci_workbook.py#L90) |
| `_normalize_workbook_stock_code` | function | `def _normalize_workbook_stock_code(value: object) -> str` | Normalize only the exact UCI workbook's reviewed cell encodings. | [L128](../../../src/mirrormind/domains/retail/uci_workbook.py#L128) |
| `_normalize_uci_workbook_invoice` | function | `def _normalize_uci_workbook_invoice(value: object) -> object` | Classify scoped invoice IDs; only exact uppercase C marks cancellation. | [L137](../../../src/mirrormind/domains/retail/uci_workbook.py#L137) |
| `read_uci_workbook` | function | `def read_uci_workbook(stream: BinaryIO, *, expected_sha256: str, sheet_name: str='Online Retail', max_rows: int=MAX_ROWS, max_groups: int=MAX_GROUPS, max_zip_entry_bytes: int=MAX_ZIP_ENTRY_BYTES, max_zip_total_bytes: int=MAX_ZIP_TOTAL_BYTES) -> UciWorkbookReadResult` | Project a small, already-authorized local workbook through strict UCI schema. | [L152](../../../src/mirrormind/domains/retail/uci_workbook.py#L152) |

## `mirrormind.domains.retail.uci_xlsx_xml`

Source: [`src/mirrormind/domains/retail/uci_xlsx_xml.py`](../../../src/mirrormind/domains/retail/uci_xlsx_xml.py)

Static imports (including inside functions): `__future__`, `collections`, `collections.abc`, `datetime`, `decimal`, `math`, `openpyxl.styles.numbers`, `openpyxl.utils.datetime`, `re`, `xml.parsers`, `zipfile`

| Symbol | Kind | Signature | Docstring first line | Source |
| --- | --- | --- | --- | --- |
| `_local_name` | function | `def _local_name(name: str) -> str` | — | [L41](../../../src/mirrormind/domains/retail/uci_xlsx_xml.py#L41) |
| `_reject_xml_feature` | function | `def _reject_xml_feature(*_args: object) -> None` | — | [L45](../../../src/mirrormind/domains/retail/uci_xlsx_xml.py#L45) |
| `_new_xml_parser` | function | `def _new_xml_parser() -> expat.XMLParserType` | — | [L49](../../../src/mirrormind/domains/retail/uci_xlsx_xml.py#L49) |
| `_parse_small_xml_member` | function | `def _parse_small_xml_member(archive: ZipFile, name: str, start_handler) -> None` | — | [L58](../../../src/mirrormind/domains/retail/uci_xlsx_xml.py#L58) |
| `_resolve_worksheet` | function | `def _resolve_worksheet(archive: ZipFile, sheet_name: str) -> tuple[str, bool]` | Resolve the one allowed sheet and the workbook's date-system flag. | [L74](../../../src/mirrormind/domains/retail/uci_xlsx_xml.py#L74) |
| `_date_style_ids` | function | `def _date_style_ids(archive: ZipFile) -> frozenset[int]` | Return style indexes whose number formats represent Excel dates. | [L135](../../../src/mirrormind/domains/retail/uci_xlsx_xml.py#L135) |
| `_column_and_row` | function | `def _column_and_row(reference: str) -> tuple[int, int]` | — | [L191](../../../src/mirrormind/domains/retail/uci_xlsx_xml.py#L191) |
| `_iter_worksheet_rows` | function | `def _iter_worksheet_rows(archive: ZipFile, worksheet_path: str, *, max_rows: int, collect_shared_references: bool) -> Iterator[tuple[int, dict[int, dict[str, object]]]]` | Stream selected cells and reject duplicate coordinates or payloads. | [L204](../../../src/mirrormind/domains/retail/uci_xlsx_xml.py#L204) |
| `_selected_shared_string_indices` | function | `def _selected_shared_string_indices(archive: ZipFile, worksheet_path: str, *, max_rows: int) -> frozenset[int]` | — | [L386](../../../src/mirrormind/domains/retail/uci_xlsx_xml.py#L386) |
| `_read_required_shared_strings` | function | `def _read_required_shared_strings(archive: ZipFile, required: frozenset[int]) -> dict[int, str]` | — | [L404](../../../src/mirrormind/domains/retail/uci_xlsx_xml.py#L404) |
| `_decode_cell` | function | `def _decode_cell(cell: dict[str, object] \| None, *, column: int, shared_strings: dict[int, str], date_style_ids: frozenset[int], epoch: datetime, is_header: bool=False) -> object` | Decode one selected cell under the header or field-specific type contract. | [L479](../../../src/mirrormind/domains/retail/uci_xlsx_xml.py#L479) |
| `iter_uci_projection_rows` | function | `def iter_uci_projection_rows(archive: ZipFile, *, sheet_name: str, max_rows: int, expected_header: tuple[str, ...]) -> Iterator[dict[str, object]]` | Yield only approved projection fields; never materialize Description values. | [L548](../../../src/mirrormind/domains/retail/uci_xlsx_xml.py#L548) |

## `mirrormind.domains.retail.worldkernel_policy_world`

Source: [`src/mirrormind/domains/retail/worldkernel_policy_world.py`](../../../src/mirrormind/domains/retail/worldkernel_policy_world.py)

Static imports (including inside functions): `.policy_simulation`, `__future__`, `collections.abc`, `random`, `typing`

| Symbol | Kind | Signature | Docstring first line | Source |
| --- | --- | --- | --- | --- |
| `create_policy_world_initial_state` | function | `def create_policy_world_initial_state(assumptions: RetailPolicyAssumptions, lead_time_days: tuple[int, ...]) -> dict[str, object]` | Create the exact state envelope accepted by the registered handler. | [L40](../../../src/mirrormind/domains/retail/worldkernel_policy_world.py#L40) |
| `_validated_parameters` | function | `def _validated_parameters(parameters: Mapping[str, Any]) -> tuple[tuple[int, ...], tuple[int, ...], RetailPolicyAssumptions]` | — | [L68](../../../src/mirrormind/domains/retail/worldkernel_policy_world.py#L68) |
| `mirrormind_retail_policy_step` | function | `def mirrormind_retail_policy_step(state: dict[str, Any], parameters: Mapping[str, Any], rng: Random) -> dict[str, Any]` | Apply one shared synthetic demand draw to all policy/sensitivity pairs. | [L104](../../../src/mirrormind/domains/retail/worldkernel_policy_world.py#L104) |
| `register_mirrormind_policy_world` | function | `def register_mirrormind_policy_world(registrar: Callable[..., None]) -> None` | Register exactly this versioned handler through trusted worker code. | [L164](../../../src/mirrormind/domains/retail/worldkernel_policy_world.py#L164) |

## `mirrormind.modules.__init__`

Source: [`src/mirrormind/modules/__init__.py`](../../../src/mirrormind/modules/__init__.py)

No top-level classes or functions.

## `mirrormind.modules.agents.__init__`

Source: [`src/mirrormind/modules/agents/__init__.py`](../../../src/mirrormind/modules/agents/__init__.py)

Static imports (including inside functions): `.orchestrator`

No top-level classes or functions.

## `mirrormind.modules.agents.contracts`

Source: [`src/mirrormind/modules/agents/contracts.py`](../../../src/mirrormind/modules/agents/contracts.py)

Static imports (including inside functions): `__future__`, `hashlib`, `math`, `pydantic`, `typing`

| Symbol | Kind | Signature | Docstring first line | Source |
| --- | --- | --- | --- | --- |
| `_AgentModel` | class | `class _AgentModel` | — | [L35](../../../src/mirrormind/modules/agents/contracts.py#L35) |
| `AgentRunRequest` | class | `class AgentRunRequest` | One caller-declared local run; scope is not authenticated identity. | [L39](../../../src/mirrormind/modules/agents/contracts.py#L39) |
| `AgentRunRequest.reject_question_controls` | method | `def reject_question_controls(cls, value: str) -> str` | — | [L57](../../../src/mirrormind/modules/agents/contracts.py#L57) |
| `AgentRunRequest.require_unique_tools` | method | `def require_unique_tools(cls, value: tuple[str, ...]) -> tuple[str, ...]` | — | [L64](../../../src/mirrormind/modules/agents/contracts.py#L64) |
| `ToolCall` | class | `class ToolCall` | Untrusted provider request to invoke one named tool with JSON inputs. | [L70](../../../src/mirrormind/modules/agents/contracts.py#L70) |
| `ToolCall.require_bounded_json_values` | method | `def require_bounded_json_values(cls, value: dict[str, object]) -> dict[str, object]` | — | [L79](../../../src/mirrormind/modules/agents/contracts.py#L79) |
| `AgentDraft` | class | `class AgentDraft` | Provider text remains a draft; citations are checked for membership only. | [L130](../../../src/mirrormind/modules/agents/contracts.py#L130) |
| `AgentDraft.require_unique_citations` | method | `def require_unique_citations(cls, value: tuple[str, ...]) -> tuple[str, ...]` | — | [L142](../../../src/mirrormind/modules/agents/contracts.py#L142) |
| `AgentDraft.match_status_to_citations` | method | `def match_status_to_citations(self) -> AgentDraft` | — | [L148](../../../src/mirrormind/modules/agents/contracts.py#L148) |
| `AgentTurn` | class | `class AgentTurn` | Exactly one provider action: request one tool or return a bounded draft. | [L156](../../../src/mirrormind/modules/agents/contracts.py#L156) |
| `AgentTurn.require_matching_payload` | method | `def require_matching_payload(self) -> AgentTurn` | — | [L164](../../../src/mirrormind/modules/agents/contracts.py#L164) |
| `ToolDescriptor` | class | `class ToolDescriptor` | Safe static tool help sent to the provider; never contains a handler. | [L172](../../../src/mirrormind/modules/agents/contracts.py#L172) |
| `ToolObservation` | class | `class ToolObservation` | Immutable JSON tool bytes, digest and trust boundary for one provider turn. | [L180](../../../src/mirrormind/modules/agents/contracts.py#L180) |
| `ToolObservation.verify_output_digest` | method | `def verify_output_digest(self) -> ToolObservation` | — | [L193](../../../src/mirrormind/modules/agents/contracts.py#L193) |
| `ProviderRequest` | class | `class ProviderRequest` | Bounded provider context; observations remain explicitly untrusted. | [L199](../../../src/mirrormind/modules/agents/contracts.py#L199) |
| `ToolReceipt` | class | `class ToolReceipt` | Minimized successful-call record; raw arguments and outputs are omitted. | [L211](../../../src/mirrormind/modules/agents/contracts.py#L211) |
| `AgentRunReport` | class | `class AgentRunReport` | Query-free, non-persisted receipt; a completed draft is never approval. | [L240](../../../src/mirrormind/modules/agents/contracts.py#L240) |
| `AgentRunReport.require_consistent_run_state` | method | `def require_consistent_run_state(self) -> AgentRunReport` | — | [L259](../../../src/mirrormind/modules/agents/contracts.py#L259) |
| `AgentProvider` | class | `class AgentProvider` | Only deterministic test doubles are admitted by this M2-03 slice. | [L278](../../../src/mirrormind/modules/agents/contracts.py#L278) |
| `AgentProvider.next_turn` | method | `def next_turn(self, request: ProviderRequest, /) -> object` | — | [L283](../../../src/mirrormind/modules/agents/contracts.py#L283) |

## `mirrormind.modules.agents.orchestrator`

Source: [`src/mirrormind/modules/agents/orchestrator.py`](../../../src/mirrormind/modules/agents/orchestrator.py)

Static imports (including inside functions): `.contracts`, `.registry`, `.synthetic_tools`, `__future__`, `typing`

| Symbol | Kind | Signature | Docstring first line | Source |
| --- | --- | --- | --- | --- |
| `run_bounded_tool_orchestration` | function | `def run_bounded_tool_orchestration(request: AgentRunRequest, provider: AgentProvider, *, registry: ToolRegistry \| None=None) -> AgentRunReport` | Run only a test double over fixed tools and return a minimized receipt. | [L21](../../../src/mirrormind/modules/agents/orchestrator.py#L21) |
| `_revalidate_provider_turn` | function | `def _revalidate_provider_turn(value: object) -> AgentTurn \| None` | Rebuild the provider value from plain data before trusting its fields. | [L187](../../../src/mirrormind/modules/agents/orchestrator.py#L187) |
| `_observed_citation_refs` | function | `def _observed_citation_refs(observations: list[ToolObservation]) -> frozenset[str]` | — | [L203](../../../src/mirrormind/modules/agents/orchestrator.py#L203) |
| `_refused` | function | `def _refused(code: RefusalCode, *, provider_mode: Literal['test_double', 'rejected'], provider_turn_count: int=0, tool_call_count: int=0, tool_receipts: tuple[ToolReceipt, ...]=()) -> AgentRunReport` | — | [L218](../../../src/mirrormind/modules/agents/orchestrator.py#L218) |

## `mirrormind.modules.agents.registry`

Source: [`src/mirrormind/modules/agents/registry.py`](../../../src/mirrormind/modules/agents/registry.py)

Static imports (including inside functions): `.contracts`, `__future__`, `collections.abc`, `dataclasses`, `hashlib`, `json`, `pydantic`, `re`, `types`, `typing`

| Symbol | Kind | Signature | Docstring first line | Source |
| --- | --- | --- | --- | --- |
| `ToolInvocationError` | class | `class ToolInvocationError` | Sanitized failure code; never retains input or handler exception text. | [L31](../../../src/mirrormind/modules/agents/registry.py#L31) |
| `ToolInvocationError.__init__` | method | `def __init__(self, code: RefusalCode, *, input_sha256: str \| None=None) -> None` | — | [L34](../../../src/mirrormind/modules/agents/registry.py#L34) |
| `ToolDefinition` | class | `class ToolDefinition` | Trusted local handler plus exact Pydantic input and output classes. | [L41](../../../src/mirrormind/modules/agents/registry.py#L41) |
| `ToolDefinition.__post_init__` | method | `def __post_init__(self) -> None` | — | [L50](../../../src/mirrormind/modules/agents/registry.py#L50) |
| `_ToolExecution` | class | `class _ToolExecution` | — | [L62](../../../src/mirrormind/modules/agents/registry.py#L62) |
| `ToolRegistry` | class | `class ToolRegistry` | Read-only map of reviewed local functions; no run-time registration API. | [L67](../../../src/mirrormind/modules/agents/registry.py#L67) |
| `ToolRegistry.__init__` | method | `def __init__(self, definitions: tuple[ToolDefinition[Any, Any], ...]) -> None` | — | [L74](../../../src/mirrormind/modules/agents/registry.py#L74) |
| `ToolRegistry.__setattr__` | method | `def __setattr__(self, name: str, value: object) -> None` | — | [L89](../../../src/mirrormind/modules/agents/registry.py#L89) |
| `ToolRegistry.__delattr__` | method | `def __delattr__(self, name: str) -> None` | — | [L92](../../../src/mirrormind/modules/agents/registry.py#L92) |
| `ToolRegistry.names` | method | `def names(self) -> tuple[str, ...]` | — | [L96](../../../src/mirrormind/modules/agents/registry.py#L96) |
| `ToolRegistry.contains` | method | `def contains(self, name: str) -> bool` | — | [L99](../../../src/mirrormind/modules/agents/registry.py#L99) |
| `ToolRegistry.describe` | method | `def describe(self, names: tuple[str, ...]) -> tuple[ToolDescriptor, ...]` | — | [L102](../../../src/mirrormind/modules/agents/registry.py#L102) |
| `ToolRegistry.invoke` | method | `def invoke(self, call: ToolCall) -> _ToolExecution` | — | [L114](../../../src/mirrormind/modules/agents/registry.py#L114) |
| `provider_context_size` | function | `def provider_context_size(request: ProviderRequest) -> int` | Measure canonical UTF-8 bytes before the provider receives a context. | [L182](../../../src/mirrormind/modules/agents/registry.py#L182) |
| `_canonical_json` | function | `def _canonical_json(value: object) -> bytes` | — | [L187](../../../src/mirrormind/modules/agents/registry.py#L187) |

## `mirrormind.modules.agents.synthetic_tools`

Source: [`src/mirrormind/modules/agents/synthetic_tools.py`](../../../src/mirrormind/modules/agents/synthetic_tools.py)

Static imports (including inside functions): `.registry`, `__future__`, `collections.abc`, `datetime`, `hashlib`, `json`, `mirrormind.core.decision_trace`, `mirrormind.domains.retail.synthetic_decision_workflow`, `mirrormind.modules.retrieval.contracts`, `mirrormind.modules.retrieval.fictional_fixture`, `mirrormind.modules.retrieval.index`, `pydantic`, `typing`

| Symbol | Kind | Signature | Docstring first line | Source |
| --- | --- | --- | --- | --- |
| `_WorkflowMeanMetrics` | class | `class _WorkflowMeanMetrics` | — | [L41](../../../src/mirrormind/modules/agents/synthetic_tools.py#L41) |
| `_WorkflowReplication` | class | `class _WorkflowReplication` | — | [L50](../../../src/mirrormind/modules/agents/synthetic_tools.py#L50) |
| `_WorkflowPolicy` | class | `class _WorkflowPolicy` | — | [L54](../../../src/mirrormind/modules/agents/synthetic_tools.py#L54) |
| `_WorkflowScenario` | class | `class _WorkflowScenario` | — | [L65](../../../src/mirrormind/modules/agents/synthetic_tools.py#L65) |
| `_WorkflowComparison` | class | `class _WorkflowComparison` | — | [L71](../../../src/mirrormind/modules/agents/synthetic_tools.py#L71) |
| `_WorkflowReferenceParity` | class | `class _WorkflowReferenceParity` | — | [L87](../../../src/mirrormind/modules/agents/synthetic_tools.py#L87) |
| `_WorkflowSimulation` | class | `class _WorkflowSimulation` | — | [L91](../../../src/mirrormind/modules/agents/synthetic_tools.py#L91) |
| `_WorkflowForecast` | class | `class _WorkflowForecast` | — | [L98](../../../src/mirrormind/modules/agents/synthetic_tools.py#L98) |
| `_SyntheticWorkflowResult` | class | `class _SyntheticWorkflowResult` | Static shape consumed from the existing M1F-02 workflow result. | [L110](../../../src/mirrormind/modules/agents/synthetic_tools.py#L110) |
| `_ToolModel` | class | `class _ToolModel` | — | [L130](../../../src/mirrormind/modules/agents/synthetic_tools.py#L130) |
| `EvidenceSearchInput` | class | `class EvidenceSearchInput` | — | [L134](../../../src/mirrormind/modules/agents/synthetic_tools.py#L134) |
| `EvidenceSearchInput.reject_query_controls` | method | `def reject_query_controls(cls, value: str) -> str` | — | [L140](../../../src/mirrormind/modules/agents/synthetic_tools.py#L140) |
| `EvidenceSearchHit` | class | `class EvidenceSearchHit` | — | [L146](../../../src/mirrormind/modules/agents/synthetic_tools.py#L146) |
| `EvidenceSearchHit.match_citation_digest` | method | `def match_citation_digest(self) -> EvidenceSearchHit` | — | [L153](../../../src/mirrormind/modules/agents/synthetic_tools.py#L153) |
| `EvidenceSearchOutput` | class | `class EvidenceSearchOutput` | — | [L159](../../../src/mirrormind/modules/agents/synthetic_tools.py#L159) |
| `EvidenceSearchOutput.match_status` | method | `def match_status(self) -> EvidenceSearchOutput` | — | [L167](../../../src/mirrormind/modules/agents/synthetic_tools.py#L167) |
| `SyntheticDecisionToolInput` | class | `class SyntheticDecisionToolInput` | — | [L173](../../../src/mirrormind/modules/agents/synthetic_tools.py#L173) |
| `SyntheticDecisionToolInput.require_date` | method | `def require_date(cls, value: date) -> date` | — | [L180](../../../src/mirrormind/modules/agents/synthetic_tools.py#L180) |
| `SyntheticForecastSummary` | class | `class SyntheticForecastSummary` | — | [L186](../../../src/mirrormind/modules/agents/synthetic_tools.py#L186) |
| `SyntheticPolicyMeanMetrics` | class | `class SyntheticPolicyMeanMetrics` | — | [L196](../../../src/mirrormind/modules/agents/synthetic_tools.py#L196) |
| `SyntheticPolicyMeanMetrics.require_nonnegative_metric` | method | `def require_nonnegative_metric(cls, value: float) -> float` | — | [L212](../../../src/mirrormind/modules/agents/synthetic_tools.py#L212) |
| `SyntheticPolicySummary` | class | `class SyntheticPolicySummary` | — | [L218](../../../src/mirrormind/modules/agents/synthetic_tools.py#L218) |
| `SyntheticPolicyScenario` | class | `class SyntheticPolicyScenario` | — | [L228](../../../src/mirrormind/modules/agents/synthetic_tools.py#L228) |
| `SyntheticPolicyScenario.validate_pairing_and_policy_set` | method | `def validate_pairing_and_policy_set(self) -> SyntheticPolicyScenario` | — | [L235](../../../src/mirrormind/modules/agents/synthetic_tools.py#L235) |
| `SyntheticSimulationSummary` | class | `class SyntheticSimulationSummary` | — | [L241](../../../src/mirrormind/modules/agents/synthetic_tools.py#L241) |
| `SyntheticDecisionToolOutput` | class | `class SyntheticDecisionToolOutput` | — | [L258](../../../src/mirrormind/modules/agents/synthetic_tools.py#L258) |
| `_citation_ref` | function | `def _citation_ref(citation: EvidenceCitation) -> str` | — | [L276](../../../src/mirrormind/modules/agents/synthetic_tools.py#L276) |
| `_search_synthetic_evidence` | function | `def _search_synthetic_evidence(request: EvidenceSearchInput) -> EvidenceSearchOutput` | — | [L287](../../../src/mirrormind/modules/agents/synthetic_tools.py#L287) |
| `_search_evidence_index` | function | `def _search_evidence_index(request: EvidenceSearchInput, index: InMemoryEvidenceIndex) -> EvidenceSearchOutput` | — | [L291](../../../src/mirrormind/modules/agents/synthetic_tools.py#L291) |
| `_summarize_workflow` | function | `def _summarize_workflow(request: SyntheticDecisionToolInput) -> SyntheticDecisionToolOutput` | — | [L307](../../../src/mirrormind/modules/agents/synthetic_tools.py#L307) |
| `build_synthetic_tool_registry` | function | `def build_synthetic_tool_registry() -> ToolRegistry` | Create only the fixed retrieval and composed M1 decision tools. | [L402](../../../src/mirrormind/modules/agents/synthetic_tools.py#L402) |
| `_compose_fixed_registry` | function | `def _compose_fixed_registry(names: tuple[str, ...], search: Callable[[EvidenceSearchInput], EvidenceSearchOutput]) -> ToolRegistry` | Trusted composition only; select fixed definitions, not provider-supplied handlers. | [L410](../../../src/mirrormind/modules/agents/synthetic_tools.py#L410) |

## `mirrormind.modules.evidence.__init__`

Source: [`src/mirrormind/modules/evidence/__init__.py`](../../../src/mirrormind/modules/evidence/__init__.py)

No top-level classes or functions.

## `mirrormind.modules.evidence.atomic_governed_publisher`

Source: [`src/mirrormind/modules/evidence/atomic_governed_publisher.py`](../../../src/mirrormind/modules/evidence/atomic_governed_publisher.py)

Static imports (including inside functions): `__future__`, `collections.abc`, `dataclasses`, `datetime`, `hashlib`, `hmac`, `json`, `mirrormind.modules.evidence.intake_review`, `mirrormind.modules.evidence.local_checkpoint_publisher`, `mirrormind.modules.evidence.operator_governance`, `pathlib`, `re`, `sqlite3`, `typing`

| Symbol | Kind | Signature | Docstring first line | Source |
| --- | --- | --- | --- | --- |
| `AtomicGovernedRevision` | class | `class AtomicGovernedRevision` | One local snapshot; does not represent source or production authorization. | [L54](../../../src/mirrormind/modules/evidence/atomic_governed_publisher.py#L54) |
| `AtomicGovernedRevision.receipt` | method | `def receipt(self) -> dict[str, str \| int \| bool]` | Only safe local consistency fields; never an access-control token. | [L64](../../../src/mirrormind/modules/evidence/atomic_governed_publisher.py#L64) |
| `_HistoricalSignatureVerifier` | class | `class _HistoricalSignatureVerifier` | Reuse tested signature/history helpers without enabling direct publishing. | [L83](../../../src/mirrormind/modules/evidence/atomic_governed_publisher.py#L83) |
| `_HistoricalSignatureVerifier.__init__` | method | `def __init__(self, checkpoint_keys: Mapping[str, bytes], witness_keys: Mapping[str, bytes], operator_keys: Mapping[str, bytes], bootstrap: str) -> None` | — | [L86](../../../src/mirrormind/modules/evidence/atomic_governed_publisher.py#L86) |
| `_HistoricalSignatureVerifier.publish` | method | `def publish(self, *args: object, **kwargs: object) -> NoReturn` | — | [L99](../../../src/mirrormind/modules/evidence/atomic_governed_publisher.py#L99) |
| `AtomicGovernedPublisher` | class | `class AtomicGovernedPublisher` | Opt-in local shared schema with serial policy updates and publication. | [L103](../../../src/mirrormind/modules/evidence/atomic_governed_publisher.py#L103) |
| `AtomicGovernedPublisher.__init__` | method | `def __init__(self, path: Path, *, administrator_public_keys: Mapping[str, bytes], checkpoint_keys: Mapping[str, bytes], witness_keys: Mapping[str, bytes], initial_witness_key_id: str, create: bool=False) -> None` | — | [L111](../../../src/mirrormind/modules/evidence/atomic_governed_publisher.py#L111) |
| `AtomicGovernedPublisher._connect` | method | `def _connect(self) -> sqlite3.Connection` | — | [L247](../../../src/mirrormind/modules/evidence/atomic_governed_publisher.py#L247) |
| `AtomicGovernedPublisher._schema` | method | `def _schema(self, db: sqlite3.Connection) -> None` | — | [L259](../../../src/mirrormind/modules/evidence/atomic_governed_publisher.py#L259) |
| `AtomicGovernedPublisher._read_policy` | method | `def _read_policy(self, db: sqlite3.Connection, checked_on: date) -> tuple[int, str, dict[str, tuple[str, date, bool]]]` | — | [L275](../../../src/mirrormind/modules/evidence/atomic_governed_publisher.py#L275) |
| `AtomicGovernedPublisher._check_policy_role_separation` | method | `def _check_policy_role_separation(self, records: Mapping[str, tuple[str, date, bool]]) -> None` | — | [L286](../../../src/mirrormind/modules/evidence/atomic_governed_publisher.py#L286) |
| `AtomicGovernedPublisher._verifier` | method | `def _verifier(self, records: Mapping[str, tuple[str, date, bool]]) -> _HistoricalSignatureVerifier` | — | [L299](../../../src/mirrormind/modules/evidence/atomic_governed_publisher.py#L299) |
| `AtomicGovernedPublisher._expected` | method | `def _expected(expected: int, head: str, current: int, current_head: str) -> None` | — | [L311](../../../src/mirrormind/modules/evidence/atomic_governed_publisher.py#L311) |
| `AtomicGovernedPublisher.append_policy` | method | `def append_policy(self, event: SignedOperatorPolicyEvent, *, expected_policy_revision: int, expected_policy_head_sha256: str, checked_on: date) -> OperatorPolicyRevision` | Atomically advance the same-file policy read by future publications. | [L319](../../../src/mirrormind/modules/evidence/atomic_governed_publisher.py#L319) |
| `AtomicGovernedPublisher.snapshot` | method | `def snapshot(self, packet: SourceReviewPacket, *, checked_on: date, externally_expected_policy_head_sha256: str \| None=None, externally_expected_publication_head_sha256: str \| None=None) -> AtomicGovernedRevision` | Reverify *both* local signed histories in the same read snapshot. | [L371](../../../src/mirrormind/modules/evidence/atomic_governed_publisher.py#L371) |
| `AtomicGovernedPublisher.publish` | method | `def publish(self, packet: SourceReviewPacket, command: SignedPublicationCommand, *, expected_policy_revision: int, expected_policy_head_sha256: str, expected_publication_sequence: int, expected_publication_head_sha256: str, checked_on: date) -> AtomicGovernedRevision` | Reject revoked/expired keys and append under ONE SQLite write lock. | [L410](../../../src/mirrormind/modules/evidence/atomic_governed_publisher.py#L410) |
| `_last_governance_date` | function | `def _last_governance_date(db: sqlite3.Connection, revision: int) -> date` | Read only the exact preceding canonical signed event's calendar date. | [L508](../../../src/mirrormind/modules/evidence/atomic_governed_publisher.py#L508) |

## `mirrormind.modules.evidence.authority_transcript`

Source: [`src/mirrormind/modules/evidence/authority_transcript.py`](../../../src/mirrormind/modules/evidence/authority_transcript.py)

Static imports (including inside functions): `__future__`, `collections.abc`, `cryptography.exceptions`, `cryptography.hazmat.primitives.asymmetric.ed25519`, `dataclasses`, `datetime`, `hashlib`, `hmac`, `json`, `mirrormind.modules.evidence.head_checkpoints`, `mirrormind.modules.evidence.intake_review`, `mirrormind.modules.evidence.sqlite_review_registry`, `re`

| Symbol | Kind | Signature | Docstring first line | Source |
| --- | --- | --- | --- | --- |
| `SignedAuthorityReceipt` | class | `class SignedAuthorityReceipt` | Witness attestation of one independently signed review checkpoint. | [L36](../../../src/mirrormind/modules/evidence/authority_transcript.py#L36) |
| `WitnessKeyHandoff` | class | `class WitnessKeyHandoff` | Both old and new witness sign a specific forward key transition. | [L47](../../../src/mirrormind/modules/evidence/authority_transcript.py#L47) |
| `AuthorityTranscriptAssessment` | class | `class AuthorityTranscriptAssessment` | Non-authorizing result of a locally supplied and matched transcript. | [L61](../../../src/mirrormind/modules/evidence/authority_transcript.py#L61) |
| `AuthorityTranscriptAssessment.receipt` | method | `def receipt(self) -> dict[str, str \| int \| bool]` | Output only non-sensitive receipt metadata and blocked permissions. | [L70](../../../src/mirrormind/modules/evidence/authority_transcript.py#L70) |
| `_canonical_authority_receipt_message` | function | `def _canonical_authority_receipt_message(receipt: SignedAuthorityReceipt) -> bytes` | Separate signature domain from both review decisions and checkpoints. | [L86](../../../src/mirrormind/modules/evidence/authority_transcript.py#L86) |
| `_canonical_handoff_message` | function | `def _canonical_handoff_message(handoff: WitnessKeyHandoff) -> bytes` | Bind old/new witness keys to the exact predecessor and next sequence. | [L101](../../../src/mirrormind/modules/evidence/authority_transcript.py#L101) |
| `_verify_signature` | function | `def _verify_signature(public_key: bytes, signature: str, message: bytes) -> None` | Check one signature without leaking keys or caller-supplied text. | [L115](../../../src/mirrormind/modules/evidence/authority_transcript.py#L115) |
| `_keys_valid` | function | `def _keys_valid(keys: Mapping[str, bytes]) -> bool` | — | [L130](../../../src/mirrormind/modules/evidence/authority_transcript.py#L130) |
| `verify_authority_transcript` | function | `def verify_authority_transcript(registry: SQLiteReviewRegistry, packet: SourceReviewPacket, receipts: tuple[SignedAuthorityReceipt, ...], handoffs: tuple[WitnessKeyHandoff, ...], *, trusted_checkpoint_keys: Mapping[str, bytes], trusted_witness_keys: Mapping[str, bytes], previous_sequence: int, previous_receipt_sha256: str, previous_witness_key_id: str, previous_key_epoch: int, expected_current_sequence: int, expected_current_receipt_sha256: str, checked_on: date) -> AuthorityTranscriptAssessment` | Reject non-contiguous or conflicting witnessed history and unsafe rotation. | [L142](../../../src/mirrormind/modules/evidence/authority_transcript.py#L142) |

## `mirrormind.modules.evidence.head_checkpoints`

Source: [`src/mirrormind/modules/evidence/head_checkpoints.py`](../../../src/mirrormind/modules/evidence/head_checkpoints.py)

Static imports (including inside functions): `__future__`, `collections.abc`, `cryptography.exceptions`, `cryptography.hazmat.primitives.asymmetric.ed25519`, `dataclasses`, `datetime`, `hmac`, `json`, `mirrormind.modules.evidence.intake_review`, `mirrormind.modules.evidence.review_decisions`, `mirrormind.modules.evidence.sqlite_review_registry`, `re`

| Symbol | Kind | Signature | Docstring first line | Source |
| --- | --- | --- | --- | --- |
| `SignedReviewHeadCheckpoint` | class | `class SignedReviewHeadCheckpoint` | External signer's attestation of one exact packet's review log head. | [L30](../../../src/mirrormind/modules/evidence/head_checkpoints.py#L30) |
| `CheckpointComparison` | class | `class CheckpointComparison` | Identifier-minimized verification result; never an access-control token. | [L47](../../../src/mirrormind/modules/evidence/head_checkpoints.py#L47) |
| `CheckpointComparison.receipt` | method | `def receipt(self) -> dict[str, str \| int \| bool]` | Avoid leaking private record/key identifiers or implying authorization. | [L56](../../../src/mirrormind/modules/evidence/head_checkpoints.py#L56) |
| `_canonical_checkpoint_message` | function | `def _canonical_checkpoint_message(checkpoint: SignedReviewHeadCheckpoint) -> bytes` | Domain-separated, versioned bytes to be signed by the EXTERNAL authority. | [L72](../../../src/mirrormind/modules/evidence/head_checkpoints.py#L72) |
| `verify_signed_head_checkpoint` | function | `def verify_signed_head_checkpoint(packet: SourceReviewPacket, checkpoint: SignedReviewHeadCheckpoint, *, trusted_anchor_keys: Mapping[str, bytes], minimum_anchor_sequence: int, checked_on: date) -> None` | Verify metadata and signature against caller-supplied trust + high-water. | [L90](../../../src/mirrormind/modules/evidence/head_checkpoints.py#L90) |
| `compare_sqlite_to_signed_checkpoint` | function | `def compare_sqlite_to_signed_checkpoint(registry: SQLiteReviewRegistry, packet: SourceReviewPacket, checkpoint: SignedReviewHeadCheckpoint, *, trusted_anchor_keys: Mapping[str, bytes], minimum_anchor_sequence: int, checked_on: date) -> CheckpointComparison` | Check a verified signed head against the SAME atomic SQLite snapshot. | [L175](../../../src/mirrormind/modules/evidence/head_checkpoints.py#L175) |

## `mirrormind.modules.evidence.intake_review`

Source: [`src/mirrormind/modules/evidence/intake_review.py`](../../../src/mirrormind/modules/evidence/intake_review.py)

Static imports (including inside functions): `__future__`, `dataclasses`, `datetime`, `hashlib`, `hmac`, `json`, `mirrormind.domains.retail.uci_workbook`, `mirrormind.modules.evidence.snapshots`, `re`

| Symbol | Kind | Signature | Docstring first line | Source |
| --- | --- | --- | --- | --- |
| `SourceReviewDeclaration` | class | `class SourceReviewDeclaration` | Human-supplied review references; not authenticated permissions. | [L25](../../../src/mirrormind/modules/evidence/intake_review.py#L25) |
| `SourceReviewPacket` | class | `class SourceReviewPacket` | Identifier-minimized metadata for an external human reviewer. | [L41](../../../src/mirrormind/modules/evidence/intake_review.py#L41) |
| `SourceReviewPacket.receipt` | method | `def receipt(self) -> dict[str, str \| int \| bool]` | Expose a non-authorizing summary, never input rows or references. | [L54](../../../src/mirrormind/modules/evidence/intake_review.py#L54) |
| `prepare_source_review_packet` | function | `def prepare_source_review_packet(staged: StagedSnapshot \| UciWorkbookReadResult, declaration: SourceReviewDeclaration, *, inspected_on: date) -> SourceReviewPacket` | Bind a staged digest to unverified review declarations without approval. | [L77](../../../src/mirrormind/modules/evidence/intake_review.py#L77) |

## `mirrormind.modules.evidence.integrated_fence_transcript`

Source: [`src/mirrormind/modules/evidence/integrated_fence_transcript.py`](../../../src/mirrormind/modules/evidence/integrated_fence_transcript.py)

Static imports (including inside functions): `__future__`, `collections.abc`, `cryptography.exceptions`, `cryptography.hazmat.primitives.asymmetric.ed25519`, `dataclasses`, `datetime`, `hmac`, `json`, `mirrormind.modules.evidence.atomic_governed_publisher`, `mirrormind.modules.evidence.intake_review`, `mirrormind.modules.evidence.integrated_head_fence`, `re`

| Symbol | Kind | Signature | Docstring first line | Source |
| --- | --- | --- | --- | --- |
| `SignedIntegratedFenceTransition` | class | `class SignedIntegratedFenceTransition` | Two witnesses endorse the exact successor of an authority-signed fence. | [L35](../../../src/mirrormind/modules/evidence/integrated_fence_transcript.py#L35) |
| `IntegratedFenceTranscriptAssessment` | class | `class IntegratedFenceTranscriptAssessment` | Caller-pinned chain agrees with local heads; NOT an authorization token. | [L47](../../../src/mirrormind/modules/evidence/integrated_fence_transcript.py#L47) |
| `IntegratedFenceTranscriptAssessment.receipt` | method | `def receipt(self) -> dict[str, int \| str \| bool]` | — | [L56](../../../src/mirrormind/modules/evidence/integrated_fence_transcript.py#L56) |
| `SuppliedFenceForkEvidence` | class | `class SuppliedFenceForkEvidence` | Two verified signed successors conflict; neither is selected as current. | [L73](../../../src/mirrormind/modules/evidence/integrated_fence_transcript.py#L73) |
| `SuppliedFenceForkEvidence.receipt` | method | `def receipt(self) -> dict[str, int \| str \| bool]` | — | [L83](../../../src/mirrormind/modules/evidence/integrated_fence_transcript.py#L83) |
| `_canonical_fence_transition_message` | function | `def _canonical_fence_transition_message(link: SignedIntegratedFenceTransition) -> bytes` | Both witness signatures cover the same immutable canonical message. | [L98](../../../src/mirrormind/modules/evidence/integrated_fence_transcript.py#L98) |
| `_validate_rosters` | function | `def _validate_rosters(trusted_fence_keys: Mapping[str, bytes], trusted_witness_keys: Mapping[str, bytes]) -> None` | — | [L138](../../../src/mirrormind/modules/evidence/integrated_fence_transcript.py#L138) |
| `_verify_one_transition` | function | `def _verify_one_transition(link: SignedIntegratedFenceTransition, packet: SourceReviewPacket, *, trusted_fence_keys: Mapping[str, bytes], trusted_witness_keys: Mapping[str, bytes], checked_on: date) -> str` | — | [L163](../../../src/mirrormind/modules/evidence/integrated_fence_transcript.py#L163) |
| `verify_integrated_fence_transcript` | function | `def verify_integrated_fence_transcript(gate: AtomicGovernedPublisher, packet: SourceReviewPacket, transitions: tuple[SignedIntegratedFenceTransition, ...], *, trusted_fence_keys: Mapping[str, bytes], trusted_witness_keys: Mapping[str, bytes], anchor_authority_sequence: int, anchor_fence_sha256: str, expected_current_authority_sequence: int, expected_current_fence_sha256: str, checked_on: date) -> IntegratedFenceTranscriptAssessment` | Verify caller-pinned consecutive two-witness links and terminal SQLite heads. | [L203](../../../src/mirrormind/modules/evidence/integrated_fence_transcript.py#L203) |
| `classify_supplied_fence_fork` | function | `def classify_supplied_fence_fork(packet: SourceReviewPacket, first: SignedIntegratedFenceTransition, second: SignedIntegratedFenceTransition, *, trusted_fence_keys: Mapping[str, bytes], trusted_witness_keys: Mapping[str, bytes], checked_on: date) -> SuppliedFenceForkEvidence` | Classify only two supplied valid incompatible successors; do not select a head. | [L293](../../../src/mirrormind/modules/evidence/integrated_fence_transcript.py#L293) |

## `mirrormind.modules.evidence.integrated_head_fence`

Source: [`src/mirrormind/modules/evidence/integrated_head_fence.py`](../../../src/mirrormind/modules/evidence/integrated_head_fence.py)

Static imports (including inside functions): `__future__`, `collections.abc`, `cryptography.exceptions`, `cryptography.hazmat.primitives.asymmetric.ed25519`, `dataclasses`, `datetime`, `hashlib`, `hmac`, `json`, `mirrormind.modules.evidence.atomic_governed_publisher`, `mirrormind.modules.evidence.intake_review`, `re`

| Symbol | Kind | Signature | Docstring first line | Source |
| --- | --- | --- | --- | --- |
| `SignedIntegratedHeadFence` | class | `class SignedIntegratedHeadFence` | Signer-supplied exact local policy and per-packet publication state. | [L30](../../../src/mirrormind/modules/evidence/integrated_head_fence.py#L30) |
| `IntegratedHeadFenceAssessment` | class | `class IntegratedHeadFenceAssessment` | Read-only local equality result; NEVER an authorization token. | [L47](../../../src/mirrormind/modules/evidence/integrated_head_fence.py#L47) |
| `IntegratedHeadFenceAssessment.receipt` | method | `def receipt(self) -> dict[str, str \| int \| bool]` | Return only identifier-minimized consistency and permission fields. | [L56](../../../src/mirrormind/modules/evidence/integrated_head_fence.py#L56) |
| `_canonical_fence_message` | function | `def _canonical_fence_message(fence: SignedIntegratedHeadFence) -> bytes` | Canonical message in a domain distinct from review and publish roles. | [L72](../../../src/mirrormind/modules/evidence/integrated_head_fence.py#L72) |
| `_fence_sha256` | function | `def _fence_sha256(fence: SignedIntegratedHeadFence) -> str` | Hash the canonical payload AND actual Ed25519 signature bytes. | [L114](../../../src/mirrormind/modules/evidence/integrated_head_fence.py#L114) |
| `verify_integrated_head_fence` | function | `def verify_integrated_head_fence(gate: AtomicGovernedPublisher, packet: SourceReviewPacket, fence: SignedIntegratedHeadFence, *, trusted_fence_keys: Mapping[str, bytes], expected_current_authority_sequence: int, expected_current_fence_sha256: str, checked_on: date) -> IntegratedHeadFenceAssessment` | Check supplied signed heads against one consistent local SQLite snapshot. | [L122](../../../src/mirrormind/modules/evidence/integrated_head_fence.py#L122) |

## `mirrormind.modules.evidence.local_checkpoint_publisher`

Source: [`src/mirrormind/modules/evidence/local_checkpoint_publisher.py`](../../../src/mirrormind/modules/evidence/local_checkpoint_publisher.py)

Static imports (including inside functions): `__future__`, `collections.abc`, `dataclasses`, `datetime`, `hashlib`, `hmac`, `json`, `mirrormind.modules.evidence.authority_transcript`, `mirrormind.modules.evidence.head_checkpoints`, `mirrormind.modules.evidence.intake_review`, `pathlib`, `re`, `sqlite3`

| Symbol | Kind | Signature | Docstring first line | Source |
| --- | --- | --- | --- | --- |
| `SignedPublicationCommand` | class | `class SignedPublicationCommand` | Operator authorization of a single exact proposed witness receipt. | [L45](../../../src/mirrormind/modules/evidence/local_checkpoint_publisher.py#L45) |
| `LocalPublicationRevision` | class | `class LocalPublicationRevision` | Sanitized local state, NOT an externally witnessed current head. | [L60](../../../src/mirrormind/modules/evidence/local_checkpoint_publisher.py#L60) |
| `LocalPublicationRevision.receipt` | method | `def receipt(self) -> dict[str, str \| int \| bool]` | — | [L69](../../../src/mirrormind/modules/evidence/local_checkpoint_publisher.py#L69) |
| `_receipt_digest` | function | `def _receipt_digest(receipt: SignedAuthorityReceipt) -> str` | Exactly the existing witness-transcript receipt hashing convention. | [L84](../../../src/mirrormind/modules/evidence/local_checkpoint_publisher.py#L84) |
| `_canonical_publication_message` | function | `def _canonical_publication_message(command: SignedPublicationCommand) -> bytes` | Distinct operator signing domain, binding witness and handoff signatures. | [L92](../../../src/mirrormind/modules/evidence/local_checkpoint_publisher.py#L92) |
| `_serialize` | function | `def _serialize(command: SignedPublicationCommand) -> str` | — | [L116](../../../src/mirrormind/modules/evidence/local_checkpoint_publisher.py#L116) |
| `_decode` | function | `def _decode(data: str) -> SignedPublicationCommand` | Decode only exact canonical records; never execute or deserialize objects. | [L164](../../../src/mirrormind/modules/evidence/local_checkpoint_publisher.py#L164) |
| `_packet_json` | function | `def _packet_json(packet: SourceReviewPacket) -> str` | — | [L189](../../../src/mirrormind/modules/evidence/local_checkpoint_publisher.py#L189) |
| `LocalCheckpointPublisher` | class | `class LocalCheckpointPublisher` | Local DB with configured operator-key admission and atomic per-packet CAS. | [L207](../../../src/mirrormind/modules/evidence/local_checkpoint_publisher.py#L207) |
| `LocalCheckpointPublisher.__init__` | method | `def __init__(self, path: Path, *, checkpoint_keys: Mapping[str, bytes], witness_keys: Mapping[str, bytes], operator_keys: Mapping[str, bytes], initial_witness_key_id: str, create: bool=False) -> None` | — | [L214](../../../src/mirrormind/modules/evidence/local_checkpoint_publisher.py#L214) |
| `LocalCheckpointPublisher._connect` | method | `def _connect(self) -> sqlite3.Connection` | — | [L296](../../../src/mirrormind/modules/evidence/local_checkpoint_publisher.py#L296) |
| `LocalCheckpointPublisher._schema` | method | `def _schema(self, db: sqlite3.Connection) -> None` | — | [L308](../../../src/mirrormind/modules/evidence/local_checkpoint_publisher.py#L308) |
| `LocalCheckpointPublisher._verify_event` | method | `def _verify_event(self, packet: SourceReviewPacket, command: SignedPublicationCommand, *, sequence: int, previous_hash: str, previous_witness: str, previous_epoch: int, previous_revision: int, previous_review_head: str \| None, previous_issue: date) -> tuple[str, str, int, int, str, date]` | — | [L329](../../../src/mirrormind/modules/evidence/local_checkpoint_publisher.py#L329) |
| `LocalCheckpointPublisher._load` | method | `def _load(self, db: sqlite3.Connection, packet: SourceReviewPacket) -> tuple[int, str, str, int, int, str \| None, date, date \| None]` | — | [L426](../../../src/mirrormind/modules/evidence/local_checkpoint_publisher.py#L426) |
| `LocalCheckpointPublisher.snapshot` | method | `def snapshot(self, packet: SourceReviewPacket, *, checked_on: date, externally_expected_head_sha256: str \| None=None) -> LocalPublicationRevision` | Recheck full local signed history; external head may detect rollback. | [L483](../../../src/mirrormind/modules/evidence/local_checkpoint_publisher.py#L483) |
| `LocalCheckpointPublisher.publish` | method | `def publish(self, packet: SourceReviewPacket, command: SignedPublicationCommand, *, expected_sequence: int, expected_receipt_sha256: str, checked_on: date) -> LocalPublicationRevision` | Verify exact operator-signed proposal, then atomically commit. | [L514](../../../src/mirrormind/modules/evidence/local_checkpoint_publisher.py#L514) |

## `mirrormind.modules.evidence.local_integrated_fence_registry`

Source: [`src/mirrormind/modules/evidence/local_integrated_fence_registry.py`](../../../src/mirrormind/modules/evidence/local_integrated_fence_registry.py)

Static imports (including inside functions): `__future__`, `collections.abc`, `dataclasses`, `datetime`, `hashlib`, `hmac`, `json`, `mirrormind.modules.evidence.atomic_governed_publisher`, `mirrormind.modules.evidence.intake_review`, `mirrormind.modules.evidence.integrated_fence_transcript`, `mirrormind.modules.evidence.integrated_head_fence`, `pathlib`, `re`, `sqlite3`

| Symbol | Kind | Signature | Docstring first line | Source |
| --- | --- | --- | --- | --- |
| `LocalFenceRegistryHead` | class | `class LocalFenceRegistryHead` | Replayed registry head, NOT a permission or independent timestamp. | [L39](../../../src/mirrormind/modules/evidence/local_integrated_fence_registry.py#L39) |
| `LocalFenceRegistryHead.receipt` | method | `def receipt(self) -> dict[str, int \| str \| bool \| None]` | — | [L48](../../../src/mirrormind/modules/evidence/local_integrated_fence_registry.py#L48) |
| `_dump_link` | function | `def _dump_link(link: SignedIntegratedFenceTransition) -> str` | Deterministic bounded JSON of complete signed payload, not just heads. | [L63](../../../src/mirrormind/modules/evidence/local_integrated_fence_registry.py#L63) |
| `_load_link` | function | `def _load_link(serialized: str) -> SignedIntegratedFenceTransition` | Strictly parse one stored canonical transition; refuse extra/missing fields. | [L78](../../../src/mirrormind/modules/evidence/local_integrated_fence_registry.py#L78) |
| `LocalIntegratedFenceRegistry` | class | `class LocalIntegratedFenceRegistry` | CAS-persist one packet's witnessed fence chain in a distinct SQLite file. | [L123](../../../src/mirrormind/modules/evidence/local_integrated_fence_registry.py#L123) |
| `LocalIntegratedFenceRegistry.__init__` | method | `def __init__(self, path: Path, gate: AtomicGovernedPublisher, packet: SourceReviewPacket, *, trusted_fence_keys: Mapping[str, bytes], trusted_witness_keys: Mapping[str, bytes], create: bool=False) -> None` | — | [L131](../../../src/mirrormind/modules/evidence/local_integrated_fence_registry.py#L131) |
| `LocalIntegratedFenceRegistry._connect` | method | `def _connect(self) -> sqlite3.Connection` | — | [L214](../../../src/mirrormind/modules/evidence/local_integrated_fence_registry.py#L214) |
| `LocalIntegratedFenceRegistry._verify_schema` | method | `def _verify_schema(self, db: sqlite3.Connection) -> None` | — | [L217](../../../src/mirrormind/modules/evidence/local_integrated_fence_registry.py#L217) |
| `LocalIntegratedFenceRegistry._replay` | method | `def _replay(self, db: sqlite3.Connection, checked_on: date) -> tuple[LocalFenceRegistryHead, tuple[SignedIntegratedFenceTransition, ...]]` | — | [L227](../../../src/mirrormind/modules/evidence/local_integrated_fence_registry.py#L227) |
| `LocalIntegratedFenceRegistry.head` | method | `def head(self, *, checked_on: date) -> LocalFenceRegistryHead` | Read and verify all signed stored links, without trusting publisher DB. | [L289](../../../src/mirrormind/modules/evidence/local_integrated_fence_registry.py#L289) |
| `LocalIntegratedFenceRegistry.compare_local` | method | `def compare_local(self, *, checked_on: date) -> LocalFenceRegistryHead` | Fail when governed publisher differs from verified separately stored pin. | [L308](../../../src/mirrormind/modules/evidence/local_integrated_fence_registry.py#L308) |
| `LocalIntegratedFenceRegistry.append` | method | `def append(self, link: SignedIntegratedFenceTransition, *, expected_authority_sequence: int, expected_fence_sha256: str, checked_on: date) -> LocalFenceRegistryHead` | Commit a next doubly witnessed fence with registry-local BEGIN IMMEDIATE. | [L341](../../../src/mirrormind/modules/evidence/local_integrated_fence_registry.py#L341) |
| `_fence_digest` | function | `def _fence_digest(link: SignedIntegratedFenceTransition) -> str` | — | [L404](../../../src/mirrormind/modules/evidence/local_integrated_fence_registry.py#L404) |

## `mirrormind.modules.evidence.local_review_registry`

Source: [`src/mirrormind/modules/evidence/local_review_registry.py`](../../../src/mirrormind/modules/evidence/local_review_registry.py)

Static imports (including inside functions): `__future__`, `collections.abc`, `dataclasses`, `datetime`, `hashlib`, `hmac`, `mirrormind.modules.evidence.intake_review`, `mirrormind.modules.evidence.review_decisions`, `re`, `threading`

| Symbol | Kind | Signature | Docstring first line | Source |
| --- | --- | --- | --- | --- |
| `LocalReviewRevision` | class | `class LocalReviewRevision` | Identifier-minimized snapshot; not a source authorization token. | [L31](../../../src/mirrormind/modules/evidence/local_review_registry.py#L31) |
| `LocalReviewRevision.receipt` | method | `def receipt(self) -> dict[str, str \| int \| bool]` | Return only local revision metadata and explicitly blocked permissions. | [L39](../../../src/mirrormind/modules/evidence/local_review_registry.py#L39) |
| `LocalReviewRegistry` | class | `class LocalReviewRegistry` | Atomic in-process append on a signed chain with expected revision and head. | [L55](../../../src/mirrormind/modules/evidence/local_review_registry.py#L55) |
| `LocalReviewRegistry.__init__` | method | `def __init__(self, trusted_reviewer_keys: Mapping[str, bytes]) -> None` | — | [L63](../../../src/mirrormind/modules/evidence/local_review_registry.py#L63) |
| `LocalReviewRegistry._current` | method | `def _current(self, packet: SourceReviewPacket) -> tuple[tuple[SignedReviewDecision, ...], str]` | — | [L81](../../../src/mirrormind/modules/evidence/local_review_registry.py#L81) |
| `LocalReviewRegistry.snapshot` | method | `def snapshot(self, packet: SourceReviewPacket, *, checked_on: date) -> LocalReviewRevision` | Inspect current in-process history; a snapshot is not a trusted fresh head. | [L98](../../../src/mirrormind/modules/evidence/local_review_registry.py#L98) |
| `LocalReviewRegistry.append` | method | `def append(self, packet: SourceReviewPacket, event: SignedReviewDecision, *, expected_revision: int, expected_head_sha256: str, checked_on: date) -> LocalReviewRevision` | Atomically append one signed event, rejecting stale or revoked writers. | [L114](../../../src/mirrormind/modules/evidence/local_review_registry.py#L114) |

## `mirrormind.modules.evidence.operator_governance`

Source: [`src/mirrormind/modules/evidence/operator_governance.py`](../../../src/mirrormind/modules/evidence/operator_governance.py)

Static imports (including inside functions): `__future__`, `collections.abc`, `cryptography.exceptions`, `cryptography.hazmat.primitives.asymmetric.ed25519`, `dataclasses`, `datetime`, `hashlib`, `hmac`, `json`, `pathlib`, `re`, `sqlite3`

| Symbol | Kind | Signature | Docstring first line | Source |
| --- | --- | --- | --- | --- |
| `SignedOperatorPolicyEvent` | class | `class SignedOperatorPolicyEvent` | Enrollment/revocation attested by two separate configured admins. | [L31](../../../src/mirrormind/modules/evidence/operator_governance.py#L31) |
| `OperatorPolicyRevision` | class | `class OperatorPolicyRevision` | Local policy head; cannot be used to authorize publication. | [L47](../../../src/mirrormind/modules/evidence/operator_governance.py#L47) |
| `OperatorPolicyRevision.receipt` | method | `def receipt(self) -> dict[str, str \| int \| bool]` | — | [L55](../../../src/mirrormind/modules/evidence/operator_governance.py#L55) |
| `OperatorPolicyAssessment` | class | `class OperatorPolicyAssessment` | A record status, NOT a valid permission to publish or ingest. | [L71](../../../src/mirrormind/modules/evidence/operator_governance.py#L71) |
| `OperatorPolicyAssessment.receipt` | method | `def receipt(self) -> dict[str, str \| int \| bool]` | — | [L79](../../../src/mirrormind/modules/evidence/operator_governance.py#L79) |
| `_canonical_event_message` | function | `def _canonical_event_message(event: SignedOperatorPolicyEvent) -> bytes` | Domain-separated signable fields; signatures not included. | [L93](../../../src/mirrormind/modules/evidence/operator_governance.py#L93) |
| `_validate_event` | function | `def _validate_event(event: SignedOperatorPolicyEvent) -> None` | — | [L109](../../../src/mirrormind/modules/evidence/operator_governance.py#L109) |
| `_serialize` | function | `def _serialize(event: SignedOperatorPolicyEvent) -> str` | — | [L144](../../../src/mirrormind/modules/evidence/operator_governance.py#L144) |
| `_decode` | function | `def _decode(raw: str) -> SignedOperatorPolicyEvent` | No dynamic deserialization; reject noncanonical and huge records. | [L152](../../../src/mirrormind/modules/evidence/operator_governance.py#L152) |
| `_verify_admin_signature` | function | `def _verify_admin_signature(public: bytes, signature: str, message: bytes) -> None` | — | [L170](../../../src/mirrormind/modules/evidence/operator_governance.py#L170) |
| `LocalOperatorGovernance` | class | `class LocalOperatorGovernance` | Single-local-database CAS of dual-admin signed key policy events. | [L184](../../../src/mirrormind/modules/evidence/operator_governance.py#L184) |
| `LocalOperatorGovernance.__init__` | method | `def __init__(self, path: Path, *, administrator_public_keys: Mapping[str, bytes], create: bool=False) -> None` | — | [L192](../../../src/mirrormind/modules/evidence/operator_governance.py#L192) |
| `LocalOperatorGovernance._connect` | method | `def _connect(self) -> sqlite3.Connection` | — | [L266](../../../src/mirrormind/modules/evidence/operator_governance.py#L266) |
| `LocalOperatorGovernance._check_schema` | method | `def _check_schema(self, connection: sqlite3.Connection) -> None` | — | [L279](../../../src/mirrormind/modules/evidence/operator_governance.py#L279) |
| `LocalOperatorGovernance._read` | method | `def _read(self, connection: sqlite3.Connection) -> tuple[int, str, dict[str, tuple[str, date, bool]], date \| None]` | — | [L295](../../../src/mirrormind/modules/evidence/operator_governance.py#L295) |
| `LocalOperatorGovernance._evaluate` | method | `def _evaluate(self, event: SignedOperatorPolicyEvent, *, expected_sequence: int, previous_head: str, previous_date: date \| None, history: dict[str, tuple[str, date, bool]], used_material: set[str]) -> tuple[str, date]` | — | [L328](../../../src/mirrormind/modules/evidence/operator_governance.py#L328) |
| `LocalOperatorGovernance._check_external_head` | method | `def _check_external_head(head: str, expected: str \| None) -> None` | — | [L389](../../../src/mirrormind/modules/evidence/operator_governance.py#L389) |
| `LocalOperatorGovernance.snapshot` | method | `def snapshot(self, *, checked_on: date, externally_expected_head_sha256: str \| None=None) -> OperatorPolicyRevision` | — | [L397](../../../src/mirrormind/modules/evidence/operator_governance.py#L397) |
| `LocalOperatorGovernance.assess_operator` | method | `def assess_operator(self, operator_key_id: str, operator_public_key: bytes, *, checked_on: date, externally_expected_head_sha256: str \| None=None) -> OperatorPolicyAssessment` | — | [L423](../../../src/mirrormind/modules/evidence/operator_governance.py#L423) |
| `LocalOperatorGovernance.append` | method | `def append(self, event: SignedOperatorPolicyEvent, *, expected_revision: int, expected_head_sha256: str, checked_on: date) -> OperatorPolicyRevision` | — | [L466](../../../src/mirrormind/modules/evidence/operator_governance.py#L466) |

## `mirrormind.modules.evidence.remote_fence_head_client`

Source: [`src/mirrormind/modules/evidence/remote_fence_head_client.py`](../../../src/mirrormind/modules/evidence/remote_fence_head_client.py)

Static imports (including inside functions): `__future__`, `collections.abc`, `cryptography.exceptions`, `cryptography.hazmat.primitives.asymmetric.ed25519`, `dataclasses`, `datetime`, `hashlib`, `hmac`, `mirrormind.modules.evidence.local_integrated_fence_registry`, `mirrormind.modules.evidence.remote_fence_head_protocol`, `secrets`, `ssl`, `urllib.error`, `urllib.request`

| Symbol | Kind | Signature | Docstring first line | Source |
| --- | --- | --- | --- | --- |
| `RemoteHeadComparison` | class | `class RemoteHeadComparison` | Local equality to an authenticated fresh reply, not source authorization. | [L51](../../../src/mirrormind/modules/evidence/remote_fence_head_client.py#L51) |
| `RemoteHeadComparison.receipt` | method | `def receipt(self) -> dict[str, int \| str \| bool]` | — | [L59](../../../src/mirrormind/modules/evidence/remote_fence_head_client.py#L59) |
| `_validate_remote_keys` | function | `def _validate_remote_keys(registry: LocalIntegratedFenceRegistry, trusted_service_keys: Mapping[str, bytes]) -> None` | — | [L74](../../../src/mirrormind/modules/evidence/remote_fence_head_client.py#L74) |
| `verify_challenged_remote_head` | function | `def verify_challenged_remote_head(registry: LocalIntegratedFenceRegistry, raw_response: bytes, *, requested_nonce_hex: str, service_id: str, endpoint: str, trusted_service_keys: Mapping[str, bytes], checked_at: datetime) -> RemoteHeadComparison` | Verify a supplied online reply and compare against signed local heads. | [L98](../../../src/mirrormind/modules/evidence/remote_fence_head_client.py#L98) |
| `_NoRedirect` | class | `class _NoRedirect` | — | [L164](../../../src/mirrormind/modules/evidence/remote_fence_head_client.py#L164) |
| `_NoRedirect.redirect_request` | method | `def redirect_request(self, request: object, file: object, code: object, message: object, headers: object, new_url: object) -> None` | — | [L165](../../../src/mirrormind/modules/evidence/remote_fence_head_client.py#L165) |
| `_https_read` | function | `def _https_read(endpoint: str, nonce_hex: str, packet_sha256: str) -> bytes` | Strict HTTPS GET, system CA chain, no redirects/proxies, bounded body. | [L172](../../../src/mirrormind/modules/evidence/remote_fence_head_client.py#L172) |
| `_local_utc_now` | function | `def _local_utc_now() -> datetime` | Return local wall-clock UTC; this is not an independent trusted time. | [L199](../../../src/mirrormind/modules/evidence/remote_fence_head_client.py#L199) |
| `fetch_and_compare_remote_head` | function | `def fetch_and_compare_remote_head(registry: LocalIntegratedFenceRegistry, *, endpoint: str, service_id: str, trusted_service_keys: Mapping[str, bytes]) -> RemoteHeadComparison` | Opt-in network query. A response signature does not prove true latest state. | [L204](../../../src/mirrormind/modules/evidence/remote_fence_head_client.py#L204) |

## `mirrormind.modules.evidence.remote_fence_head_protocol`

Source: [`src/mirrormind/modules/evidence/remote_fence_head_protocol.py`](../../../src/mirrormind/modules/evidence/remote_fence_head_protocol.py)

Static imports (including inside functions): `__future__`, `dataclasses`, `datetime`, `ipaddress`, `json`, `re`, `urllib.parse`

| Symbol | Kind | Signature | Docstring first line | Source |
| --- | --- | --- | --- | --- |
| `SignedRemoteFenceHead` | class | `class SignedRemoteFenceHead` | Remote service signature over one challenge-bound claimed current head. | [L31](../../../src/mirrormind/modules/evidence/remote_fence_head_protocol.py#L31) |
| `_utc` | function | `def _utc(raw: str) -> datetime` | — | [L47](../../../src/mirrormind/modules/evidence/remote_fence_head_protocol.py#L47) |
| `_valid_endpoint` | function | `def _valid_endpoint(endpoint: str) -> None` | Avoid arbitrary URLs: an explicit fixed path, canonical public DNS, TLS. | [L56](../../../src/mirrormind/modules/evidence/remote_fence_head_protocol.py#L56) |
| `_canonical_remote_message` | function | `def _canonical_remote_message(head: SignedRemoteFenceHead) -> bytes` | All signed fields in a protocol-specific domain excluding signature. | [L82](../../../src/mirrormind/modules/evidence/remote_fence_head_protocol.py#L82) |
| `_signed_wire` | function | `def _signed_wire(head: SignedRemoteFenceHead) -> bytes` | Canonical complete signed JSON response; no raw source data. | [L123](../../../src/mirrormind/modules/evidence/remote_fence_head_protocol.py#L123) |
| `_parse_signed_response` | function | `def _parse_signed_response(raw: bytes) -> SignedRemoteFenceHead` | — | [L128](../../../src/mirrormind/modules/evidence/remote_fence_head_protocol.py#L128) |

## `mirrormind.modules.evidence.remote_fence_head_service`

Source: [`src/mirrormind/modules/evidence/remote_fence_head_service.py`](../../../src/mirrormind/modules/evidence/remote_fence_head_service.py)

Static imports (including inside functions): `__future__`, `collections.abc`, `cryptography.hazmat.primitives.asymmetric.ed25519`, `cryptography.hazmat.primitives.serialization`, `dataclasses`, `datetime`, `mirrormind.modules.evidence.remote_fence_head_protocol`, `re`, `types`, `typing`

| Symbol | Kind | Signature | Docstring first line | Source |
| --- | --- | --- | --- | --- |
| `CurrentRemoteFenceHead` | class | `class CurrentRemoteFenceHead` | One store-supplied claim; it contains digests, never source payloads. | [L34](../../../src/mirrormind/modules/evidence/remote_fence_head_service.py#L34) |
| `RemoteFenceHeadStoreError` | class | `class RemoteFenceHeadStoreError` | A store adapter cannot safely provide the requested current record. | [L43](../../../src/mirrormind/modules/evidence/remote_fence_head_service.py#L43) |
| `RemoteFenceHeadClockError` | class | `class RemoteFenceHeadClockError` | A clock adapter cannot safely provide the requested UTC instant. | [L47](../../../src/mirrormind/modules/evidence/remote_fence_head_service.py#L47) |
| `RemoteFenceHeadStore` | class | `class RemoteFenceHeadStore` | Read contract for a future separately implemented current-head store. | [L51](../../../src/mirrormind/modules/evidence/remote_fence_head_service.py#L51) |
| `RemoteFenceHeadStore.read_current` | method | `def read_current(self, packet_sha256: str) -> CurrentRemoteFenceHead \| None` | Return the claimed head or raise ``RemoteFenceHeadStoreError``. | [L61](../../../src/mirrormind/modules/evidence/remote_fence_head_service.py#L61) |
| `RemoteFenceHeadRequest` | class | `class RemoteFenceHeadRequest` | Minimal decoded request fields consumed by the responder. | [L66](../../../src/mirrormind/modules/evidence/remote_fence_head_service.py#L66) |
| `RemoteFenceHeadResponse` | class | `class RemoteFenceHeadResponse` | Transport-neutral status, headers and bounded response bytes. | [L76](../../../src/mirrormind/modules/evidence/remote_fence_head_service.py#L76) |
| `RemoteFenceHeadResponse.__post_init__` | method | `def __post_init__(self) -> None` | — | [L83](../../../src/mirrormind/modules/evidence/remote_fence_head_service.py#L83) |
| `RemoteFenceHeadResponder` | class | `class RemoteFenceHeadResponder` | Sign one fixed-path nonce challenge from a typed current-head store. | [L87](../../../src/mirrormind/modules/evidence/remote_fence_head_service.py#L87) |
| `RemoteFenceHeadResponder.__init__` | method | `def __init__(self, *, service_id: str, service_key_id: str, endpoint: str, signing_key: object, non_service_public_keys: Mapping[str, bytes], store: RemoteFenceHeadStore, clock: Callable[[], datetime], ttl_seconds: int=60) -> None` | — | [L106](../../../src/mirrormind/modules/evidence/remote_fence_head_service.py#L106) |
| `RemoteFenceHeadResponder.respond` | method | `def respond(self, request: RemoteFenceHeadRequest) -> RemoteFenceHeadResponse` | Return one canonical signed response, or a bodyless generic failure. | [L169](../../../src/mirrormind/modules/evidence/remote_fence_head_service.py#L169) |
| `_empty_response` | function | `def _empty_response(status_code: int, *, allow_get: bool=False) -> RemoteFenceHeadResponse` | — | [L250](../../../src/mirrormind/modules/evidence/remote_fence_head_service.py#L250) |

## `mirrormind.modules.evidence.review_decisions`

Source: [`src/mirrormind/modules/evidence/review_decisions.py`](../../../src/mirrormind/modules/evidence/review_decisions.py)

Static imports (including inside functions): `__future__`, `collections.abc`, `cryptography.exceptions`, `cryptography.hazmat.primitives.asymmetric.ed25519`, `dataclasses`, `datetime`, `hashlib`, `hmac`, `json`, `mirrormind.modules.evidence.intake_review`, `re`

| Symbol | Kind | Signature | Docstring first line | Source |
| --- | --- | --- | --- | --- |
| `SignedReviewDecision` | class | `class SignedReviewDecision` | Externally signed metadata; must not originate from the intake requester. | [L27](../../../src/mirrormind/modules/evidence/review_decisions.py#L27) |
| `ReviewHistoryAssessment` | class | `class ReviewHistoryAssessment` | Non-authorizing, identifier-minimized result of signature/log verification. | [L45](../../../src/mirrormind/modules/evidence/review_decisions.py#L45) |
| `ReviewHistoryAssessment.receipt` | method | `def receipt(self) -> dict[str, str \| int \| bool]` | Expose a signed-review status, never source or reviewer references. | [L53](../../../src/mirrormind/modules/evidence/review_decisions.py#L53) |
| `_canonical_review_message` | function | `def _canonical_review_message(event: SignedReviewDecision) -> bytes` | Encode the exact v1 review record for external Ed25519 signature verification. | [L73](../../../src/mirrormind/modules/evidence/review_decisions.py#L73) |
| `verify_review_history` | function | `def verify_review_history(packet: SourceReviewPacket, events: tuple[SignedReviewDecision, ...], *, trusted_reviewer_keys: Mapping[str, bytes], expected_head_sha256: str, checked_on: date) -> ReviewHistoryAssessment` | Verify offline Ed25519 review events and fail closed on revoked/expired records. | [L92](../../../src/mirrormind/modules/evidence/review_decisions.py#L92) |

## `mirrormind.modules.evidence.snapshots`

Source: [`src/mirrormind/modules/evidence/snapshots.py`](../../../src/mirrormind/modules/evidence/snapshots.py)

Static imports (including inside functions): `__future__`, `csv`, `dataclasses`, `datetime`, `hashlib`, `hmac`, `io`, `re`, `typing`

| Symbol | Kind | Signature | Docstring first line | Source |
| --- | --- | --- | --- | --- |
| `Observation` | class | `class Observation` | One structurally checked row; its publisher and meaning remain unverified. | [L25](../../../src/mirrormind/modules/evidence/snapshots.py#L25) |
| `StagedSnapshot` | class | `class StagedSnapshot` | In-memory immutable receipt with observations, NOT an authorized dataset. | [L35](../../../src/mirrormind/modules/evidence/snapshots.py#L35) |
| `StagedSnapshot.receipt` | method | `def receipt(self) -> dict[str, str \| int]` | Report structure and digest only, without returning raw observations. | [L41](../../../src/mirrormind/modules/evidence/snapshots.py#L41) |
| `_day` | function | `def _day(text: str) -> date` | Accept only canonical ISO calendar dates, never ambiguous local timestamps. | [L51](../../../src/mirrormind/modules/evidence/snapshots.py#L51) |
| `stage_csv_snapshot` | function | `def stage_csv_snapshot(data: bytes, *, expected_sha256: str, max_rows: int=MAX_ROWS) -> StagedSnapshot` | Verify declared bytes, then reject malformed/ambiguous daily CSV rows. | [L64](../../../src/mirrormind/modules/evidence/snapshots.py#L64) |
| `available_as_of` | function | `def available_as_of(snapshot: StagedSnapshot, *, series_id: str, origin_on: str) -> tuple[Observation, ...]` | Select only dates and values published by this *historical* origin. | [L128](../../../src/mirrormind/modules/evidence/snapshots.py#L128) |
| `read_staged_csv` | function | `def read_staged_csv(stream: BinaryIO, *, expected_sha256: str, max_rows: int=MAX_ROWS) -> StagedSnapshot` | Read a cooperative local binary stream with a strict byte ceiling. | [L153](../../../src/mirrormind/modules/evidence/snapshots.py#L153) |
| `snapshot_quality_summary` | function | `def snapshot_quality_summary(snapshot: StagedSnapshot) -> dict[str, str \| int]` | Summarize observed calendar gaps and delays without imputing or authorizing. | [L188](../../../src/mirrormind/modules/evidence/snapshots.py#L188) |

## `mirrormind.modules.evidence.sqlite_review_registry`

Source: [`src/mirrormind/modules/evidence/sqlite_review_registry.py`](../../../src/mirrormind/modules/evidence/sqlite_review_registry.py)

Static imports (including inside functions): `__future__`, `collections.abc`, `dataclasses`, `datetime`, `hashlib`, `hmac`, `json`, `mirrormind.modules.evidence.intake_review`, `mirrormind.modules.evidence.review_decisions`, `pathlib`, `re`, `sqlite3`

| Symbol | Kind | Signature | Docstring first line | Source |
| --- | --- | --- | --- | --- |
| `_json` | function | `def _json(data: dict[str, object]) -> str` | — | [L35](../../../src/mirrormind/modules/evidence/sqlite_review_registry.py#L35) |
| `_packet_json` | function | `def _packet_json(packet: SourceReviewPacket) -> str` | — | [L39](../../../src/mirrormind/modules/evidence/sqlite_review_registry.py#L39) |
| `_event_json` | function | `def _event_json(event: SignedReviewDecision) -> str` | — | [L57](../../../src/mirrormind/modules/evidence/sqlite_review_registry.py#L57) |
| `_parse_event` | function | `def _parse_event(serialized: str) -> SignedReviewDecision` | Fail closed on unexpected or rewritten persisted event encodings. | [L72](../../../src/mirrormind/modules/evidence/sqlite_review_registry.py#L72) |
| `SQLiteReviewRevision` | class | `class SQLiteReviewRevision` | Non-authorizing local snapshot of the stored signed history. | [L90](../../../src/mirrormind/modules/evidence/sqlite_review_registry.py#L90) |
| `SQLiteReviewRevision.receipt` | method | `def receipt(self) -> dict[str, str \| int \| bool]` | Report integrity status without exposing any source or reviewer IDs. | [L98](../../../src/mirrormind/modules/evidence/sqlite_review_registry.py#L98) |
| `SQLiteReviewRegistry` | class | `class SQLiteReviewRegistry` | Per-packet signed event log using SQLite BEGIN IMMEDIATE transactions. | [L114](../../../src/mirrormind/modules/evidence/sqlite_review_registry.py#L114) |
| `SQLiteReviewRegistry.__init__` | method | `def __init__(self, db_path: Path, trusted_reviewer_keys: Mapping[str, bytes], *, create: bool=False) -> None` | — | [L122](../../../src/mirrormind/modules/evidence/sqlite_review_registry.py#L122) |
| `SQLiteReviewRegistry._connection` | method | `def _connection(self) -> sqlite3.Connection` | — | [L187](../../../src/mirrormind/modules/evidence/sqlite_review_registry.py#L187) |
| `SQLiteReviewRegistry._validate_schema` | method | `def _validate_schema(connection: sqlite3.Connection) -> None` | — | [L200](../../../src/mirrormind/modules/evidence/sqlite_review_registry.py#L200) |
| `SQLiteReviewRegistry._load` | method | `def _load(connection: sqlite3.Connection, packet: SourceReviewPacket) -> tuple[tuple[SignedReviewDecision, ...], str]` | — | [L212](../../../src/mirrormind/modules/evidence/sqlite_review_registry.py#L212) |
| `SQLiteReviewRegistry.snapshot` | method | `def snapshot(self, packet: SourceReviewPacket, *, checked_on: date, externally_expected_head_sha256: str \| None=None) -> SQLiteReviewRevision` | Verify stored signatures, with optional *independent* rollback anchor. | [L243](../../../src/mirrormind/modules/evidence/sqlite_review_registry.py#L243) |
| `SQLiteReviewRegistry.append` | method | `def append(self, packet: SourceReviewPacket, event: SignedReviewDecision, *, expected_revision: int, expected_head_sha256: str, checked_on: date) -> SQLiteReviewRevision` | Atomically compare the current stored head and append a signed event. | [L275](../../../src/mirrormind/modules/evidence/sqlite_review_registry.py#L275) |

## `mirrormind.modules.forecasting.__init__`

Source: [`src/mirrormind/modules/forecasting/__init__.py`](../../../src/mirrormind/modules/forecasting/__init__.py)

No top-level classes or functions.

## `mirrormind.modules.forecasting.baselines`

Source: [`src/mirrormind/modules/forecasting/baselines.py`](../../../src/mirrormind/modules/forecasting/baselines.py)

Static imports (including inside functions): `__future__`, `datetime`, `math`, `mirrormind.modules.evidence.snapshots`, `re`

| Symbol | Kind | Signature | Docstring first line | Source |
| --- | --- | --- | --- | --- |
| `_day` | function | `def _day(value: str) -> date` | Require exact, unambiguous ISO calendar days for evaluation cutoffs. | [L17](../../../src/mirrormind/modules/forecasting/baselines.py#L17) |
| `_predict` | function | `def _predict(seven: tuple[int, ...]) -> dict[str, float]` | Return fixed one-day estimates from exactly seven prior daily values. | [L30](../../../src/mirrormind/modules/forecasting/baselines.py#L30) |
| `project_seasonal_naive_lag7` | function | `def project_seasonal_naive_lag7(last_seven: tuple[int, ...], *, horizon_days: int) -> tuple[int, ...]` | Project the fixed lag-seven baseline over a bounded integer horizon. | [L40](../../../src/mirrormind/modules/forecasting/baselines.py#L40) |
| `_score` | function | `def _score(forecasts: tuple[float, ...], actuals: tuple[int, ...]) -> dict[str, float \| None]` | Return matched MAE/RMSE/signed bias and undefined-zero WAPE as None. | [L65](../../../src/mirrormind/modules/forecasting/baselines.py#L65) |
| `backtest_staged_snapshot` | function | `def backtest_staged_snapshot(snapshot: StagedSnapshot, *, series_id: str, evaluation_on: str, holdout_days: int=7, min_history_days: int=14) -> dict[str, object]` | Evaluate fixed daily origins only with data published before each origin. | [L80](../../../src/mirrormind/modules/forecasting/baselines.py#L80) |

## `mirrormind.modules.retrieval.__init__`

Source: [`src/mirrormind/modules/retrieval/__init__.py`](../../../src/mirrormind/modules/retrieval/__init__.py)

Static imports (including inside functions): `mirrormind.modules.retrieval.contracts`, `mirrormind.modules.retrieval.evaluation`, `mirrormind.modules.retrieval.index`

No top-level classes or functions.

## `mirrormind.modules.retrieval.contracts`

Source: [`src/mirrormind/modules/retrieval/contracts.py`](../../../src/mirrormind/modules/retrieval/contracts.py)

Static imports (including inside functions): `__future__`, `hashlib`, `pydantic`, `typing`

| Symbol | Kind | Signature | Docstring first line | Source |
| --- | --- | --- | --- | --- |
| `_RetrievalModel` | class | `class _RetrievalModel` | Share immutable, non-coercing validation across retrieval contracts. | [L32](../../../src/mirrormind/modules/retrieval/contracts.py#L32) |
| `EvidenceDocument` | class | `class EvidenceDocument` | One bounded fictional document with caller-declared visibility scope. | [L38](../../../src/mirrormind/modules/retrieval/contracts.py#L38) |
| `EvidenceDocument.reject_unsafe_controls` | method | `def reject_unsafe_controls(cls, value: str) -> str` | — | [L51](../../../src/mirrormind/modules/retrieval/contracts.py#L51) |
| `EvidenceDocument.require_unique_principals` | method | `def require_unique_principals(cls, value: tuple[str, ...]) -> tuple[str, ...]` | — | [L58](../../../src/mirrormind/modules/retrieval/contracts.py#L58) |
| `EvidenceAccessContext` | class | `class EvidenceAccessContext` | Trusted-caller scope; not an authenticated identity or permission grant. | [L64](../../../src/mirrormind/modules/retrieval/contracts.py#L64) |
| `EvidenceAccessContext.require_unique_collections` | method | `def require_unique_collections(cls, value: tuple[str, ...]) -> tuple[str, ...]` | — | [L72](../../../src/mirrormind/modules/retrieval/contracts.py#L72) |
| `EvidenceQuery` | class | `class EvidenceQuery` | Bounded lexical query and optional subset of caller-visible collections. | [L78](../../../src/mirrormind/modules/retrieval/contracts.py#L78) |
| `EvidenceQuery.normalize_and_bound_text` | method | `def normalize_and_bound_text(cls, value: str) -> str` | — | [L87](../../../src/mirrormind/modules/retrieval/contracts.py#L87) |
| `EvidenceQuery.require_unique_query_collections` | method | `def require_unique_query_collections(cls, value: tuple[str, ...] \| None) -> tuple[str, ...] \| None` | — | [L97](../../../src/mirrormind/modules/retrieval/contracts.py#L97) |
| `EvidenceCitation` | class | `class EvidenceCitation` | Exact source pointer for one excerpt, using Python Unicode code-point offsets. | [L105](../../../src/mirrormind/modules/retrieval/contracts.py#L105) |
| `EvidenceCitation.require_nonempty_span` | method | `def require_nonempty_span(self) -> EvidenceCitation` | — | [L117](../../../src/mirrormind/modules/retrieval/contracts.py#L117) |
| `RetrievedEvidence` | class | `class RetrievedEvidence` | Retrieved text stays explicitly untrusted and carries a verifiable citation. | [L123](../../../src/mirrormind/modules/retrieval/contracts.py#L123) |
| `RetrievedEvidence.require_excerpt_integrity` | method | `def require_excerpt_integrity(self) -> RetrievedEvidence` | — | [L132](../../../src/mirrormind/modules/retrieval/contracts.py#L132) |
| `EvidenceRetrievalResult` | class | `class EvidenceRetrievalResult` | Versioned result envelope; query text and denied-record metadata are omitted. | [L141](../../../src/mirrormind/modules/retrieval/contracts.py#L141) |
| `EvidenceRetrievalResult.match_status_to_hits` | method | `def match_status_to_hits(self) -> EvidenceRetrievalResult` | — | [L149](../../../src/mirrormind/modules/retrieval/contracts.py#L149) |

## `mirrormind.modules.retrieval.evaluation`

Source: [`src/mirrormind/modules/retrieval/evaluation.py`](../../../src/mirrormind/modules/retrieval/evaluation.py)

Static imports (including inside functions): `__future__`, `hashlib`, `mirrormind.modules.retrieval.contracts`, `mirrormind.modules.retrieval.index`, `pydantic`, `typing`

| Symbol | Kind | Signature | Docstring first line | Source |
| --- | --- | --- | --- | --- |
| `_EvaluationModel` | class | `class _EvaluationModel` | Immutable, non-coercing base for local evaluation contracts. | [L32](../../../src/mirrormind/modules/retrieval/evaluation.py#L32) |
| `RetrievalEvaluationCase` | class | `class RetrievalEvaluationCase` | One declared fictional query, caller scope and relevant-document set. | [L38](../../../src/mirrormind/modules/retrieval/evaluation.py#L38) |
| `RetrievalEvaluationCase.require_unique_relevance_labels` | method | `def require_unique_relevance_labels(cls, value: tuple[str, ...]) -> tuple[str, ...]` | — | [L48](../../../src/mirrormind/modules/retrieval/evaluation.py#L48) |
| `RetrievalCaseOutcome` | class | `class RetrievalCaseOutcome` | Query-free case counts and citation refs verified against visible data. | [L54](../../../src/mirrormind/modules/retrieval/evaluation.py#L54) |
| `RetrievalCaseOutcome.require_consistent_counts` | method | `def require_consistent_counts(self) -> RetrievalCaseOutcome` | — | [L70](../../../src/mirrormind/modules/retrieval/evaluation.py#L70) |
| `RetrievalEvaluationReport` | class | `class RetrievalEvaluationReport` | Aggregate retrieval metrics with explicit counts and no query text. | [L88](../../../src/mirrormind/modules/retrieval/evaluation.py#L88) |
| `RetrievalEvaluationReport.require_consistent_aggregate_counts` | method | `def require_consistent_aggregate_counts(self) -> RetrievalEvaluationReport` | — | [L119](../../../src/mirrormind/modules/retrieval/evaluation.py#L119) |
| `run_retrieval_evaluation` | function | `def run_retrieval_evaluation(documents: tuple[EvidenceDocument, ...] \| list[EvidenceDocument], cases: tuple[RetrievalEvaluationCase, ...] \| list[RetrievalEvaluationCase]) -> RetrievalEvaluationReport` | Evaluate a bounded declared test set against the fictional lexical index. | [L139](../../../src/mirrormind/modules/retrieval/evaluation.py#L139) |
| `_is_visible` | function | `def _is_visible(document: EvidenceDocument, case: RetrievalEvaluationCase) -> bool` | Apply both caller-declared access and requested collection scope. | [L289](../../../src/mirrormind/modules/retrieval/evaluation.py#L289) |
| `_matches_document_lineage` | function | `def _matches_document_lineage(citation: EvidenceCitation, document: EvidenceDocument) -> bool` | Check that a citation names the exact visible fixture and snapshot. | [L301](../../../src/mirrormind/modules/retrieval/evaluation.py#L301) |
| `_citation_is_supported` | function | `def _citation_is_supported(excerpt: str, citation: EvidenceCitation, document: EvidenceDocument) -> bool` | Verify lineage, code-point span, exact excerpt and UTF-8 digest. | [L313](../../../src/mirrormind/modules/retrieval/evaluation.py#L313) |
| `_rate` | function | `def _rate(numerator: int, denominator: int) -> float \| None` | Return a stable six-decimal descriptive rate or null if undefined. | [L327](../../../src/mirrormind/modules/retrieval/evaluation.py#L327) |

## `mirrormind.modules.retrieval.fictional_fixture`

Source: [`src/mirrormind/modules/retrieval/fictional_fixture.py`](../../../src/mirrormind/modules/retrieval/fictional_fixture.py)

Static imports (including inside functions): `mirrormind.modules.retrieval.contracts`, `mirrormind.modules.retrieval.evaluation`, `mirrormind.modules.retrieval.index`

| Symbol | Kind | Signature | Docstring first line | Source |
| --- | --- | --- | --- | --- |
| `fictional_documents` | function | `def fictional_documents() -> tuple[EvidenceDocument, ...]` | Return small, deterministic documents with disjoint fictional scopes. | [L16](../../../src/mirrormind/modules/retrieval/fictional_fixture.py#L16) |
| `build_fictional_index` | function | `def build_fictional_index() -> InMemoryEvidenceIndex` | Build the CLI's fixed fictional scope; this is not an auth mechanism. | [L68](../../../src/mirrormind/modules/retrieval/fictional_fixture.py#L68) |
| `fictional_evaluation_cases` | function | `def fictional_evaluation_cases() -> tuple[RetrievalEvaluationCase, ...]` | Return a fixed query set with relevant, no-match and denied cases. | [L77](../../../src/mirrormind/modules/retrieval/fictional_fixture.py#L77) |

## `mirrormind.modules.retrieval.index`

Source: [`src/mirrormind/modules/retrieval/index.py`](../../../src/mirrormind/modules/retrieval/index.py)

Static imports (including inside functions): `__future__`, `bisect`, `collections.abc`, `dataclasses`, `hashlib`, `math`, `mirrormind.modules.retrieval.contracts`, `re`

| Symbol | Kind | Signature | Docstring first line | Source |
| --- | --- | --- | --- | --- |
| `_IndexedDocument` | class | `class _IndexedDocument` | — | [L29](../../../src/mirrormind/modules/retrieval/index.py#L29) |
| `_token_spans` | function | `def _token_spans(text: str) -> Iterator[tuple[str, int]]` | Stream casefolded words with exact starting code-point offsets. | [L35](../../../src/mirrormind/modules/retrieval/index.py#L35) |
| `InMemoryEvidenceIndex` | class | `class InMemoryEvidenceIndex` | A read-only index containing only records visible to its build context. | [L42](../../../src/mirrormind/modules/retrieval/index.py#L42) |
| `InMemoryEvidenceIndex.build` | method | `def build(cls, documents: tuple[EvidenceDocument, ...] \| list[EvidenceDocument], access: EvidenceAccessContext) -> InMemoryEvidenceIndex` | Filter scope first, then tokenize only documents caller may see. | [L49](../../../src/mirrormind/modules/retrieval/index.py#L49) |
| `InMemoryEvidenceIndex.search` | method | `def search(self, query: EvidenceQuery) -> EvidenceRetrievalResult` | Run deterministic BM25 over pre-filtered documents and return exact citations. | [L104](../../../src/mirrormind/modules/retrieval/index.py#L104) |
| `_frequency` | function | `def _frequency(counts: tuple[tuple[str, int], ...], term: str) -> int` | Find one term in the immutable, sorted frequency table. | [L169](../../../src/mirrormind/modules/retrieval/index.py#L169) |
| `_term_entry` | function | `def _term_entry(counts: tuple[tuple[str, int, int], ...], term: str) -> tuple[str, int, int] \| None` | Return frequency and earliest code-point offset for a term. | [L177](../../../src/mirrormind/modules/retrieval/index.py#L177) |
| `_empty_result` | function | `def _empty_result() -> EvidenceRetrievalResult` | — | [L187](../../../src/mirrormind/modules/retrieval/index.py#L187) |
| `_make_hit` | function | `def _make_hit(score: float, item: _IndexedDocument, query_terms: frozenset[str]) -> RetrievedEvidence` | — | [L195](../../../src/mirrormind/modules/retrieval/index.py#L195) |

## `mirrormind.modules.simulation.__init__`

Source: [`src/mirrormind/modules/simulation/__init__.py`](../../../src/mirrormind/modules/simulation/__init__.py)

No top-level classes or functions.

## `mirrormind.modules.simulation.gateway`

Source: [`src/mirrormind/modules/simulation/gateway.py`](../../../src/mirrormind/modules/simulation/gateway.py)

Static imports (including inside functions): `...core.contracts`, `pydantic`, `typing`

| Symbol | Kind | Signature | Docstring first line | Source |
| --- | --- | --- | --- | --- |
| `SimulationSummary` | class | `class SimulationSummary` | — | [L9](../../../src/mirrormind/modules/simulation/gateway.py#L9) |
| `SimulationGateway` | class | `class SimulationGateway` | — | [L17](../../../src/mirrormind/modules/simulation/gateway.py#L17) |
| `SimulationGateway.execute` | method | `def execute(self, scenario: ScenarioSpec) -> SimulationSummary` | Run an approved scenario using a separately configured engine. | [L18](../../../src/mirrormind/modules/simulation/gateway.py#L18) |

## `mirrormind.modules.simulation.worldkernel_mapping`

Source: [`src/mirrormind/modules/simulation/worldkernel_mapping.py`](../../../src/mirrormind/modules/simulation/worldkernel_mapping.py)

Static imports (including inside functions): `...core.contracts`, `collections.abc`, `dataclasses`, `pydantic`, `types`, `typing`

| Symbol | Kind | Signature | Docstring first line | Source |
| --- | --- | --- | --- | --- |
| `WorldKernelMappingError` | class | `class WorldKernelMappingError` | The MirrorMind scenario cannot be represented by the allowlisted world. | [L24](../../../src/mirrormind/modules/simulation/worldkernel_mapping.py#L24) |
| `WorldKernelWorldMapping` | class | `class WorldKernelWorldMapping` | Exact source and target identifiers reviewed for request translation. | [L29](../../../src/mirrormind/modules/simulation/worldkernel_mapping.py#L29) |
| `WorldKernelOperatorLimits` | class | `class WorldKernelOperatorLimits` | Trusted composition-root ceilings, independent of scenario input. | [L53](../../../src/mirrormind/modules/simulation/worldkernel_mapping.py#L53) |
| `WorldKernelOperatorLimits.__post_init__` | method | `def __post_init__(self) -> None` | — | [L60](../../../src/mirrormind/modules/simulation/worldkernel_mapping.py#L60) |
| `InventoryWorldUnitContext` | class | `class InventoryWorldUnitContext` | Explicit units required by the integer-only inventory demo contract. | [L77](../../../src/mirrormind/modules/simulation/worldkernel_mapping.py#L77) |
| `_nonnegative_integer_object` | function | `def _nonnegative_integer_object(values: object, *, name: str, allowed_fields: frozenset[str], required_fields: frozenset[str]) -> dict[str, int]` | — | [L85](../../../src/mirrormind/modules/simulation/worldkernel_mapping.py#L85) |
| `_validate_units` | function | `def _validate_units(unit_context: InventoryWorldUnitContext) -> None` | — | [L115](../../../src/mirrormind/modules/simulation/worldkernel_mapping.py#L115) |
| `build_worldkernel_exchange_request` | function | `def build_worldkernel_exchange_request(scenario: ScenarioSpec, *, operator_limits: WorldKernelOperatorLimits, unit_context: InventoryWorldUnitContext) -> dict[str, object]` | Build a strict WorldKernel v1 request without executing it. | [L130](../../../src/mirrormind/modules/simulation/worldkernel_mapping.py#L130) |

## `mirrormind.modules.simulation.worldkernel_policy_gateway`

Source: [`src/mirrormind/modules/simulation/worldkernel_policy_gateway.py`](../../../src/mirrormind/modules/simulation/worldkernel_policy_gateway.py)

Static imports (including inside functions): `...domains.retail.policy_simulation`, `...domains.retail.worldkernel_policy_world`, `.worldkernel_mapping`, `.worldkernel_policy_mapping`, `.worldkernel_runner`, `__future__`, `dataclasses`, `hashlib`, `json`, `pydantic`, `typing`

| Symbol | Kind | Signature | Docstring first line | Source |
| --- | --- | --- | --- | --- |
| `LocalWorldKernelRetailPolicyGateway` | class | `class LocalWorldKernelRetailPolicyGateway` | Execute only the code-owned retail policy world in a local worker. | [L45](../../../src/mirrormind/modules/simulation/worldkernel_policy_gateway.py#L45) |
| `LocalWorldKernelRetailPolicyGateway.compare` | method | `def compare(self, request: RetailPolicyComparisonRequest) -> dict[str, object]` | Run engine transitions, then reject any drift from the reviewed model. | [L51](../../../src/mirrormind/modules/simulation/worldkernel_policy_gateway.py#L51) |
| `_canonical_json_sha256` | function | `def _canonical_json_sha256(value: object) -> str` | — | [L125](../../../src/mirrormind/modules/simulation/worldkernel_policy_gateway.py#L125) |
| `_validate_policy_world_state` | function | `def _validate_policy_world_state(state: Any, assumptions: RetailPolicyAssumptions) -> None` | — | [L136](../../../src/mirrormind/modules/simulation/worldkernel_policy_gateway.py#L136) |
| `_summarize_engine_runs` | function | `def _summarize_engine_runs(*, final_states: list[dict[str, Any]], request: RetailPolicyComparisonRequest, expected_streams: tuple[_DemandStream, ...]) -> list[dict[str, object]]` | — | [L178](../../../src/mirrormind/modules/simulation/worldkernel_policy_gateway.py#L178) |

## `mirrormind.modules.simulation.worldkernel_policy_mapping`

Source: [`src/mirrormind/modules/simulation/worldkernel_policy_mapping.py`](../../../src/mirrormind/modules/simulation/worldkernel_policy_mapping.py)

Static imports (including inside functions): `...domains.retail.policy_simulation`, `...domains.retail.worldkernel_policy_world`, `.worldkernel_mapping`, `__future__`, `pydantic`

| Symbol | Kind | Signature | Docstring first line | Source |
| --- | --- | --- | --- | --- |
| `build_worldkernel_policy_exchange_request` | function | `def build_worldkernel_policy_exchange_request(request: RetailPolicyComparisonRequest, *, operator_limits: WorldKernelOperatorLimits) -> dict[str, object]` | Build one fixed 28-step exchange request; reject work over operator limits. | [L25](../../../src/mirrormind/modules/simulation/worldkernel_policy_mapping.py#L25) |

## `mirrormind.modules.simulation.worldkernel_runner`

Source: [`src/mirrormind/modules/simulation/worldkernel_runner.py`](../../../src/mirrormind/modules/simulation/worldkernel_runner.py)

Static imports (including inside functions): `...core.contracts`, `.gateway`, `.worldkernel_mapping`, `__future__`, `dataclasses`, `hashlib`, `json`, `math`, `os`, `pathlib`, `pydantic`, `subprocess`, `sys`, `tempfile`, `threading`, `time`, `typing`

| Symbol | Kind | Signature | Docstring first line | Source |
| --- | --- | --- | --- | --- |
| `WorldKernelRunnerError` | class | `class WorldKernelRunnerError` | A local WorldKernel execution could not produce an accepted result. | [L78](../../../src/mirrormind/modules/simulation/worldkernel_runner.py#L78) |
| `WorldKernelRuntimeUnavailable` | class | `class WorldKernelRuntimeUnavailable` | The optional pinned runtime is absent or does not match its source pin. | [L82](../../../src/mirrormind/modules/simulation/worldkernel_runner.py#L82) |
| `WorldKernelExecutionTimeout` | class | `class WorldKernelExecutionTimeout` | The local worker exceeded its effective wall-clock budget. | [L86](../../../src/mirrormind/modules/simulation/worldkernel_runner.py#L86) |
| `WorldKernelOutputLimitExceeded` | class | `class WorldKernelOutputLimitExceeded` | The local worker exceeded a bounded stdout or stderr size. | [L90](../../../src/mirrormind/modules/simulation/worldkernel_runner.py#L90) |
| `WorldKernelRuntimeConfig` | class | `class WorldKernelRuntimeConfig` | Trusted local-process settings, supplied by the application operator. | [L95](../../../src/mirrormind/modules/simulation/worldkernel_runner.py#L95) |
| `WorldKernelRuntimeConfig.__post_init__` | method | `def __post_init__(self) -> None` | — | [L102](../../../src/mirrormind/modules/simulation/worldkernel_runner.py#L102) |
| `LocalWorldKernelGateway` | class | `class LocalWorldKernelGateway` | Optional local implementation of the engine-neutral simulation gateway. | [L118](../../../src/mirrormind/modules/simulation/worldkernel_runner.py#L118) |
| `LocalWorldKernelGateway.execute` | method | `def execute(self, scenario: ScenarioSpec) -> SimulationSummary` | Execute one preconfigured scenario through the pinned local worker. | [L125](../../../src/mirrormind/modules/simulation/worldkernel_runner.py#L125) |
| `_scenario_snapshot` | function | `def _scenario_snapshot(scenario: ScenarioSpec) -> ScenarioSpec` | — | [L135](../../../src/mirrormind/modules/simulation/worldkernel_runner.py#L135) |
| `_worker_environment` | function | `def _worker_environment() -> dict[str, str]` | Pass OS-required variables only; omit arbitrary secrets and Python path overrides. | [L144](../../../src/mirrormind/modules/simulation/worldkernel_runner.py#L144) |
| `_read_bounded_stream` | function | `def _read_bounded_stream(stream: Any, *, limit: int, output: bytearray, exceeded: threading.Event) -> None` | Drain a child pipe while retaining at most limit + 1 bytes. | [L150](../../../src/mirrormind/modules/simulation/worldkernel_runner.py#L150) |
| `_terminate` | function | `def _terminate(process: subprocess.Popen[bytes]) -> None` | — | [L173](../../../src/mirrormind/modules/simulation/worldkernel_runner.py#L173) |
| `_read_limited` | function | `def _read_limited(handle: Any, limit: int) -> bytes` | — | [L190](../../../src/mirrormind/modules/simulation/worldkernel_runner.py#L190) |
| `_run_worker` | function | `def _run_worker(request_bytes: bytes, *, python_executable: str, timeout_seconds: float, max_output_bytes: int) -> bytes` | — | [L197](../../../src/mirrormind/modules/simulation/worldkernel_runner.py#L197) |
| `_reject_json_constant` | function | `def _reject_json_constant(value: str) -> None` | — | [L313](../../../src/mirrormind/modules/simulation/worldkernel_runner.py#L313) |
| `_parse_result` | function | `def _parse_result(raw: bytes) -> dict[str, object]` | — | [L317](../../../src/mirrormind/modules/simulation/worldkernel_runner.py#L317) |
| `_validate_mapped_exchange_request` | function | `def _validate_mapped_exchange_request(request: dict[str, object]) -> None` | — | [L329](../../../src/mirrormind/modules/simulation/worldkernel_runner.py#L329) |
| `_validate_exchange_result_envelope` | function | `def _validate_exchange_result_envelope(result: dict[str, object], request: dict[str, object]) -> tuple[list[dict[str, object]], list[str]]` | — | [L375](../../../src/mirrormind/modules/simulation/worldkernel_runner.py#L375) |
| `_validate_result` | function | `def _validate_result(result: dict[str, object], request: dict[str, object]) -> tuple[list[dict[str, int]], list[str]]` | — | [L411](../../../src/mirrormind/modules/simulation/worldkernel_runner.py#L411) |
| `execute_mapped_worldkernel_request` | function | `def execute_mapped_worldkernel_request(request: dict[str, object], *, runtime: WorldKernelRuntimeConfig \| None=None, timeout_seconds: float \| None=None) -> tuple[dict[str, object], bytes]` | Run one parent-mapped exchange request through the bounded pinned worker. | [L449](../../../src/mirrormind/modules/simulation/worldkernel_runner.py#L449) |
| `run_worldkernel_scenario` | function | `def run_worldkernel_scenario(scenario: ScenarioSpec, *, operator_limits: WorldKernelOperatorLimits, unit_context: InventoryWorldUnitContext, runtime: WorldKernelRuntimeConfig \| None=None) -> SimulationSummary` | Execute one strictly mapped scenario using the pinned local runtime. | [L484](../../../src/mirrormind/modules/simulation/worldkernel_runner.py#L484) |

## `mirrormind.modules.simulation.worldkernel_worker`

Source: [`src/mirrormind/modules/simulation/worldkernel_worker.py`](../../../src/mirrormind/modules/simulation/worldkernel_worker.py)

Static imports (including inside functions): `__future__`, `argparse`, `importlib`, `json`, `mirrormind.domains.retail.worldkernel_policy_world`, `re`, `sys`, `urllib.parse`, `worldkernel.adapters.exchange`, `worldkernel.core.registry`, `worldkernel.examples.bootstrap`

| Symbol | Kind | Signature | Docstring first line | Source |
| --- | --- | --- | --- | --- |
| `_RuntimeMissing` | class | `class _RuntimeMissing` | — | [L21](../../../src/mirrormind/modules/simulation/worldkernel_worker.py#L21) |
| `_RuntimePinMismatch` | class | `class _RuntimePinMismatch` | — | [L25](../../../src/mirrormind/modules/simulation/worldkernel_worker.py#L25) |
| `_verify_installed_runtime` | function | `def _verify_installed_runtime(expected_commit: str) -> None` | — | [L29](../../../src/mirrormind/modules/simulation/worldkernel_worker.py#L29) |
| `main` | function | `def main() -> int` | — | [L59](../../../src/mirrormind/modules/simulation/worldkernel_worker.py#L59) |
