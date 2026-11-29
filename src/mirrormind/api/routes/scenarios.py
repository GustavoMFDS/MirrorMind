"""Validate a scenario without executing a simulation."""
from typing import Annotated

from fastapi import APIRouter, Depends

from ...core.contracts import ScenarioSpec
from ..auth import AuthenticatedPrincipal, require_tenant_scope

router = APIRouter()


@router.post("/v1/scenarios/validate")
def validate_scenario(
    spec: ScenarioSpec,
    _principal: Annotated[
        AuthenticatedPrincipal,
        Depends(require_tenant_scope("scenarios:validate")),
    ],
) -> dict[str, object]:
    return {
        "valid": True,
        "status": "validated_not_executed",
        "schema_version": spec.schema_version,
        "world_type": spec.world_type,
        "runs": spec.runs,
    }
