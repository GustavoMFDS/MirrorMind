"""Bounded exact posterior over predictive partitions and common intensity."""

from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction as F
from itertools import combinations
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

Hypothesis = tuple[Partition, F]
INTENSITIES = (F(1, 4), F(1, 2), F(3, 4), F(1))


@dataclass(frozen=True, slots=True)
class IntensityPosterior:
    positive: Positive
    pmf: PMF
    posterior: tuple[tuple[Hypothesis, F], ...]
    partition_mass: tuple[tuple[Partition, F], ...]
    map_partition: Partition
    mean_intensity: F
    pair_mass: tuple[tuple[int, int, F], ...]
    updates: int
    scope: str = "conditional_predictive_partition_intensity_only"
    forecast_eligible: bool = False
    causal_identification: bool = False
    action_authorized: bool = False


def _prior(d: int, fixed: bool) -> tuple[tuple[Hypothesis, F], ...]:
    return tuple(
        ((part, g), w / len(gs))
        for part, w in partition_prior(d)
        for gs in ((F(0),) if len(part) == d else (F(3, 4),) if fixed else INTENSITIES,)
        for g in gs
    )


def fit_predictions(
    predictions: tuple[Positive, ...], actual: History, positive: Positive, *, fixed: bool = False
) -> IntensityPosterior:
    """Conditional diagnostic on supplied predictions; caller owns temporal provenance."""
    _validate_positive(positive)
    d = len(positive)
    if (
        type(fixed) is not bool
        or type(predictions) is not tuple
        or len(predictions) != 24
        or type(actual) is not tuple
        or len(actual) != 24
    ):
        raise ValueError("exactly 24 predictive updates required")
    weights = _prior(d, fixed)
    for p, s in zip(predictions, actual, strict=True):
        _validate_positive(p)
        if (
            len(p) != d
            or type(s) is not tuple
            or len(s) != d
            or any(type(x) is not int or x not in (-1, 1) for x in s)
        ):
            raise ValueError("matching binary targets required")
        baseline = prod((v if x == 1 else 1 - v for v, x in zip(p, s, strict=True)), start=F(1))
        blocks = _block_laws(p)
        values = {part: _block_probability(blocks, part, s) for part, _ in partition_prior(d)}
        weights = tuple(
            ((part, g), w * ((1 - g) * baseline + g * values[part])) for (part, g), w in weights
        )
    den = sum((w for _, w in weights), F(0))
    if den <= 0:
        raise ArithmeticError("positive independent prior must preserve evidence")
    posterior = tuple((h, w / den) for h, w in weights)
    masses = {part: F(0) for part, _ in partition_prior(d)}
    strengths = dict(masses)
    for (part, g), w in posterior:
        masses[part] += w
        strengths[part] += w * g
    intensity = sum(strengths.values(), F(0))
    mass = {s: (1 - intensity) * v for s, v in independent_law(positive)}
    blocks = _block_laws(positive)
    for part, g in strengths.items():
        if g:
            for s, v in _block_support(blocks, part):
                mass[s] += g * v
    pairs = tuple(
        (
            a,
            b,
            sum(
                (
                    w
                    for part, w in masses.items()
                    if any(a in block and b in block for block in part)
                ),
                F(0),
            ),
        )
        for a, b in combinations(range(d), 2)
    )
    return IntensityPosterior(
        positive,
        tuple(sorted(mass.items())),
        posterior,
        tuple(masses.items()),
        max(masses, key=masses.__getitem__),
        intensity,
        pairs,
        24,
    )


def learn_partition_intensity(
    history: History, modules: Modules, ports: Ports
) -> IntensityPosterior:
    _validate(history, modules, ports, (0,), 1, False)
    if len(history) != 48 or len(history[0]) > 6:
        raise ValueError("48 observed states and at most six axes required")
    predictions = tuple(
        learn_modular_ports(history[t - 24 : t], modules, ports).positive for t in range(24, 48)
    )
    positive = learn_modular_ports(history[-24:], modules, ports).positive
    return fit_predictions(predictions, history[24:], positive)
