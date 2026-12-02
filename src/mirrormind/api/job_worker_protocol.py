"""Versioned local worker wire contracts for the fixed synthetic job process."""
from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, StrictInt, StrictStr, model_validator

from .durable_jobs import (
    MAX_INPUT_BYTES,
    MAX_RESULT_BYTES,
    JobInput,
    _canonical,
    _digest,
    _json_bytes,
)

REQUEST_SCHEMA: Literal["mirrormind.synthetic_job_worker_request.v1"] = "mirrormind.synthetic_job_worker_request.v1"
RESPONSE_SCHEMA: Literal["mirrormind.synthetic_job_worker_response.v1"] = "mirrormind.synthetic_job_worker_response.v1"
MAX_WORKER_REQUEST_BYTES = MAX_INPUT_BYTES + 512
MAX_WORKER_RESPONSE_BYTES = MAX_RESULT_BYTES + 512
MAX_WORKER_STDERR_BYTES = 16_384


class SyntheticWorkerRequest(BaseModel):
    """Only a fenced job input and fixed code-owned workload cross stdin."""

    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    schema_version: Literal["mirrormind.synthetic_job_worker_request.v1"] = REQUEST_SCHEMA
    job_id: StrictStr = Field(pattern=r"^[0-9a-f]{32}$")
    generation: StrictInt = Field(ge=1, le=2)
    input_sha256: StrictStr = Field(pattern=r"^[0-9a-f]{64}$")
    job_input: JobInput

    @model_validator(mode="after")
    def _bind_input(self) -> SyntheticWorkerRequest:
        canonical = _canonical(self.job_input)
        if len(canonical.encode("utf-8")) > MAX_INPUT_BYTES or _digest(canonical) != self.input_sha256:
            raise ValueError("worker request input binding mismatch")
        return self


class SyntheticWorkerResponse(BaseModel):
    """The parent revalidates workflow semantics before persisting this output."""

    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    schema_version: Literal["mirrormind.synthetic_job_worker_response.v1"] = RESPONSE_SCHEMA
    job_id: StrictStr = Field(pattern=r"^[0-9a-f]{32}$")
    generation: StrictInt = Field(ge=1, le=2)
    input_sha256: StrictStr = Field(pattern=r"^[0-9a-f]{64}$")
    workflow: dict[str, object]


def encode_worker_request(request: SyntheticWorkerRequest) -> bytes:
    """Return the one-line canonical request, including its newline terminator."""
    payload = _json_bytes(request.model_dump(mode="json")) + b"\n"
    if len(payload) > MAX_WORKER_REQUEST_BYTES:
        raise ValueError("worker request exceeds limit")
    return payload


def decode_worker_response(payload: bytes) -> SyntheticWorkerResponse:
    """Reject framing ambiguity and noncanonical responses before contract binding."""
    if (type(payload) is not bytes or not payload.endswith(b"\n")
            or payload.count(b"\n") != 1 or len(payload) > MAX_WORKER_RESPONSE_BYTES):
        raise ValueError("invalid worker response framing")
    body = payload[:-1]
    response = SyntheticWorkerResponse.model_validate_json(body)
    if _json_bytes(response.model_dump(mode="json")) != body:
        raise ValueError("noncanonical worker response")
    return response