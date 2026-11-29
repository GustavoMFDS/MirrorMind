"""Exact one-step predictive dependence mixture with preserved marginals."""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from fractions import Fraction as F
from itertools import pairwise, product
from math import prod

from mirrormind.domains.retail.census_modular import PMF, History, Modules, Ports, State, _validate
from mirrormind.domains.retail.census_port_learning import learn_modular_ports

GRID = (F(0), F(1, 4), F(1, 2), F(3, 4), F(1))
Positive = tuple[F, ...]


def _validate_positive(positive: Positive) -> None:
    if (
        type(positive) is not tuple
        or not 2 <= len(positive) <= 6
        or any(type(p) is not F or not 0 < p < 1 for p in positive)
    ):
        raise ValueError("two to six strict rational marginal probabilities required")


def independent_law(positive: Positive) -> PMF:
    _validate_positive(positive)
    return tuple(
        (s, prod((p if x == 1 else 1 - p for x, p in zip(s, positive, strict=True)), start=F(1)))
        for s in product((-1, 1), repeat=len(positive))
    )


def shared_law(positive: Positive) -> PMF:
    """Common uniform on modal-error events, preserving each marginal."""
    _validate_positive(positive)
    modes = tuple(1 if p >= F(1, 2) else -1 for p in positive)
    errors = tuple(min(p, 1 - p) for p in positive)
    cuts = sorted({F(0), F(1), *errors})
    mass: dict[State, F] = defaultdict(F)
    for low, high in pairwise(cuts):
        s = tuple(-m if low < e else m for m, e in zip(modes, errors, strict=True))
        mass[s] += high - low
    return tuple(sorted(mass.items()))


def mixture_law(positive: Positive, weight: F) -> PMF:
    if type(weight) is not F or not 0 <= weight <= 1:
        raise ValueError("weight must be a rational probability")
    independent = dict(independent_law(positive))
    shared = dict(shared_law(positive))
    return tuple(
        (s, v)
        for s, p in independent.items()
        if (v := (1 - weight) * p + weight * shared.get(s, F(0))) > 0
    )


def grid_update(positive: Positive, actual: State, weights: Positive) -> Positive:
    """Bayes update on a fixed prequential conditional prediction."""
    if (
        type(actual) is not tuple
        or len(actual) != len(positive)
        or any(type(x) is not int or x not in (-1, 1) for x in actual)
    ):
        raise ValueError("complete binary target required")
    if (
        type(weights) is not tuple
        or len(weights) != len(GRID)
        or any(type(w) is not F or w < 0 for w in weights)
        or sum(weights) != 1
    ):
        raise ValueError("normalized grid weights required")
    i = dict(independent_law(positive))[actual]
    s = dict(shared_law(positive)).get(actual, F(0))
    posterior = tuple(w * ((1 - g) * i + g * s) for w, g in zip(weights, GRID, strict=True))
    den = sum(posterior, F(0))
    if not den:
        raise ValueError("zero mixture evidence")
    return tuple(w / den for w in posterior)


@dataclass(frozen=True, slots=True)
class SharedInnovationPosterior:
    positive: Positive
    independent_pmf: PMF
    mixture_pmf: PMF
    grid: Positive
    grid_posterior: Positive
    shared_weight: F
    updates: int
    scope: str = "conditional_prequential_dependence_mixture_only"
    forecast_eligible: bool = False
    causal_identification: bool = False
    action_authorized: bool = False


def learn_shared_innovations(
    history: History, modules: Modules, ports: Ports
) -> SharedInnovationPosterior:
    """Learn a finite mixing weight from strictly historical one-step predictions.

    Every update uses 24 preceding states. The same window length is
    used at issuance. No causal identification, multi-step extrapolation
    or intervention semantics for this dependence model.
    """
    _validate(history, modules, ports, (0,), 1, False)
    if len(history) != 48 or len(history[0]) > 6:
        raise ValueError("48 observed states and at most six axes required")
    weights: Positive = (F(1, 5),) * 5
    for t in range(24, 48):
        p = learn_modular_ports(history[t - 24 : t], modules, ports).positive
        weights = grid_update(p, history[t], weights)
    p = learn_modular_ports(history[-24:], modules, ports).positive
    weight = sum((w * g for w, g in zip(weights, GRID, strict=True)), F(0))
    return SharedInnovationPosterior(
        p, independent_law(p), mixture_law(p, weight), GRID, weights, weight, 24
    )
