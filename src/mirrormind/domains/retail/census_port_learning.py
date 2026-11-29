"""Posterior evidence for explicitly declared modular candidate ports."""

from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction as F

from mirrormind.domains.retail.census_modular import (
    History,
    Modules,
    Ports,
    State,
    _positive,
    _prepare,
    _validate,
)

ParentPosterior = tuple[tuple[State, F], ...]


@dataclass(frozen=True, slots=True)
class PortPosterior:
    positive: tuple[F, ...]
    parent_posteriors: tuple[ParentPosterior, ...]
    map_parents: tuple[State, ...]
    port_mass: tuple[tuple[int, int, F], ...]
    external_penalty: F
    balanced: bool
    scope: str = "conditional_model_dependency_evidence_only"
    causal_identification: bool = False
    port_admission_authorized: bool = False
    forecast_eligible: bool = False
    action_authorized: bool = False


def learn_modular_ports(
    history: History,
    modules: Modules,
    ports: Ports,
    *,
    external_penalty: F = F(1),
    balanced: bool = False,
) -> PortPosterior:
    """Infer parent subset and candidate port probabilities.

    Candidate ports are supplied, never automatically admitted. The
    local graph prior is tilted by penalty**external_parent_count;
    normalization is implicit in each child's posterior. MAP ties
    retain canonical size-then-lexicographic enumeration order.
    """
    scope, _ = _validate(history, modules, ports, (0,), 1, balanced)
    if type(external_penalty) is not F or not F(1, 16) <= external_penalty <= 1:
        raise ValueError("bounded rational external penalty required")
    owner = {a: i for i, module in enumerate(modules) for a in module}
    rows = _prepare(history, scope, tuple(range(len(scope))), balanced)
    positives = []
    posteriors = []
    graphs = []
    for a in range(len(scope)):
        row = tuple(
            (ps, counts, w * external_penalty ** sum(owner[p] != owner[a] for p in ps))
            for ps, counts, w in rows[a]
        )
        total = sum((w for _, _, w in row), F())
        weights = tuple((ps, w / total) for ps, _, w in row)
        positives.append(_positive(row, history[-1]))
        posteriors.append(weights)
        graphs.append(max(weights, key=lambda item: item[1])[0])
    mass = tuple(
        (src, dst, sum((w for ps, w in posteriors[dst] if src in ps), F()))
        for src, dst in sorted(ports)
    )
    return PortPosterior(
        tuple(positives),
        tuple(posteriors),
        tuple(graphs),
        mass,
        external_penalty,
        balanced,
    )
