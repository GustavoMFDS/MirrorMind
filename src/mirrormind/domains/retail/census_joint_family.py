"""Exact conditional predictive mixture over marginal predictors and partitions."""

from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction as F
from math import prod

from mirrormind.domains.retail.census_innovation_partitions import (
    Partition,
    _block_laws,
    _block_probability,
    _block_support,
    partition_prior,
)
from mirrormind.domains.retail.census_modular import PMF, History, Modules, Ports, _validate
from mirrormind.domains.retail.census_port_learning import learn_modular_ports
from mirrormind.domains.retail.census_shared_innovations import (
    Positive,
    _validate_positive,
    independent_law,
)
from mirrormind.domains.retail.census_structured_marginals import learn_structured_marginals

FAMILIES = ("open", "structured")


@dataclass(frozen=True, slots=True)
class FamilyFit:
    pmf: PMF
    partition_mass: tuple[tuple[Partition, F], ...]
    independent_evidence: F
    joint_evidence: F


@dataclass(frozen=True, slots=True)
class JointFamilyPosterior:
    fits: tuple[FamilyFit, ...]
    marginal_weights: Positive
    joint_weights: Positive
    equal_pmf: PMF
    marginal_weighted_pmf: PMF
    joint_pmf: PMF
    partition_mass: tuple[tuple[Partition, F], ...]
    updates: int = 24
    scope: str = "conditional_prequential_family_partition_mixture_only"
    forecast_eligible: bool = False
    causal_identification: bool = False
    action_authorized: bool = False


def fit_family(predictions: tuple[Positive, ...], actual: History, positive: Positive) -> FamilyFit:
    """Conditional likelihood for supplied past predictions; caller owns provenance."""
    _validate_positive(positive)
    d = len(positive)
    if (
        type(predictions) is not tuple
        or len(predictions) != 24
        or type(actual) is not tuple
        or len(actual) != 24
    ):
        raise ValueError("24 historical predictive updates required")
    weights = partition_prior(d)
    independent_evidence = F(1)
    for p, s in zip(predictions, actual, strict=True):
        _validate_positive(p)
        if (
            len(p) != d
            or type(s) is not tuple
            or len(s) != d
            or any(type(x) is not int or x not in (-1, 1) for x in s)
        ):
            raise ValueError("matching binary targets required")
        independent = prod((v if x == 1 else 1 - v for v, x in zip(p, s, strict=True)), start=F(1))
        independent_evidence *= independent
        blocks = _block_laws(p)
        weights = tuple(
            (part, w * (independent / 4 + F(3, 4) * _block_probability(blocks, part, s)))
            for part, w in weights
        )
    evidence = sum((w for _, w in weights), F())
    posterior = tuple((part, w / evidence) for part, w in weights)
    mass = {s: v / 4 for s, v in independent_law(positive)}
    blocks = _block_laws(positive)
    for part, w in posterior:
        for s, v in _block_support(blocks, part):
            mass[s] += F(3, 4) * w * v
    return FamilyFit(tuple(sorted(mass.items())), posterior, independent_evidence, evidence)


def _mix(fits: tuple[FamilyFit, ...], weights: Positive) -> PMF:
    return tuple(
        (s, sum((w * dict(fit.pmf)[s] for fit, w in zip(fits, weights, strict=True)), F()))
        for s, _ in fits[0].pmf
    )


def combine_families(
    predictions: tuple[tuple[Positive, ...], ...], actual: History, positive: tuple[Positive, ...]
) -> JointFamilyPosterior:
    if (
        type(predictions) is not tuple
        or type(positive) is not tuple
        or len(predictions) != 2
        or len(positive) != 2
    ):
        raise ValueError("two predictive families required")
    fits = tuple(fit_family(p, actual, q) for p, q in zip(predictions, positive, strict=True))
    marginal_total = sum((f.independent_evidence for f in fits), F())
    joint_total = sum((f.joint_evidence for f in fits), F())
    mw = tuple(f.independent_evidence / marginal_total for f in fits)
    jw = tuple(f.joint_evidence / joint_total for f in fits)
    masses = tuple(
        (part, sum((w * dict(f.partition_mass)[part] for f, w in zip(fits, jw, strict=True)), F()))
        for part, _ in fits[0].partition_mass
    )
    return JointFamilyPosterior(
        fits, mw, jw, _mix(fits, (F(1, 2), F(1, 2))), _mix(fits, mw), _mix(fits, jw), masses
    )


def learn_joint_family(history: History, modules: Modules, ports: Ports) -> JointFamilyPosterior:
    _validate(history, modules, ports, (0,), 1, False)
    if len(history) != 48 or len(history[0]) > 6:
        raise ValueError("48 observations and at most six axes required")
    predictions = tuple(
        tuple(predict(history[t - 24 : t], modules, ports).positive for t in range(24, 48))
        for predict in (learn_modular_ports, learn_structured_marginals)
    )
    positive = tuple(
        predict(history[-24:], modules, ports).positive
        for predict in (learn_modular_ports, learn_structured_marginals)
    )
    return combine_families(predictions, history[24:], positive)
