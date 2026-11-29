"""Bounded experimental frozen-evidence joint trajectory predictions."""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from fractions import Fraction as F
from itertools import product
from math import fsum, isfinite
from typing import Literal

from mirrormind.domains.retail.census_innovation_intensity import fit_predictions
from mirrormind.domains.retail.census_innovation_partitions import _block_laws, _block_support
from mirrormind.domains.retail.census_joint_experts import expert_marginals, expert_marginals_at
from mirrormind.domains.retail.census_joint_pool import Strategy
from mirrormind.domains.retail.census_joint_sequence import STRATEGIES, run_joint_sequence
from mirrormind.domains.retail.census_modular import History, State
from mirrormind.domains.retail.census_shared_innovations import independent_law

Semantics = Literal["redrawn", "expert_persistent", "full_persistent"]
SEMANTICS = ("redrawn", "expert_persistent", "full_persistent")
Kernel = tuple[tuple[float, ...], ...]
WeightedKernels = tuple[tuple[float, Kernel], ...]
TrajectoryLaw = tuple[tuple[History, float], ...]
ProjectedLaw = tuple[tuple[State, float], ...]


@dataclass(frozen=True, slots=True)
class FrozenJointTrajectory:
    paths: TrajectoryLaw
    terminal: ProjectedLaw
    cumulative: ProjectedLaw
    horizon: int
    axes: State
    strategy: Strategy
    semantics: Semantics
    weights: tuple[float, ...]
    updates: int
    scope: str = "experimental_frozen_joint_trajectory_only"
    forecast_eligible: bool = False
    causal_identification: bool = False
    action_authorized: bool = False


def _audit(values: tuple[float, ...], *, strict: bool = False) -> None:
    if any(not isfinite(v) or v < 0 or v > 1 + 1e-12 or (strict and v == 0)
           for v in values) or abs(fsum(values) - 1) > 1e-12:
        raise ArithmeticError("invalid frozen probability mass or support")


def _components(history: History, states: tuple[State, ...]) -> tuple[WeightedKernels, ...]:
    windows = tuple(expert_marginals(history[t - 24:t]) for t in range(24, 49))
    fits = tuple(fit_predictions(col[:-1], history[24:], col[-1]) for col in zip(*windows, strict=True))
    queries = tuple(expert_marginals_at(history[-24:], s) for s in states)
    experts = []
    for i, fit in enumerate(fits):
        hypotheses = tuple((part, g, w) for (part, g), w in fit.posterior if w)
        rows: list[list[tuple[float, ...]]] = [[] for _ in hypotheses]
        for marginals in queries:
            p = marginals[i]
            independent = dict(independent_law(p))
            blocks = _block_laws(p)
            supports = {part: dict(_block_support(blocks, part)) for part, _, _ in hypotheses}
            for row, (part, g, _) in zip(rows, hypotheses, strict=True):
                law = tuple((1 - g) * independent[s] + g * supports[part].get(s, F()) for s in states)
                if sum(law) != 1 or min(law) < 0 or any(
                    sum(v for s, v in zip(states, law, strict=True) if s[a] == 1) != p[a]
                    for a in range(len(p))
                ):
                    raise ArithmeticError("exact component law violates marginal contract")
                row.append(tuple(float(v) for v in law))
        components = tuple((float(w), tuple(row)) for row, (_, _, w) in zip(rows, hypotheses, strict=True))
        _audit(tuple(w for w, _ in components), strict=True)
        experts.append(components)
    return tuple(experts)


def _mix(rows: WeightedKernels, n: int) -> Kernel:
    result = tuple(tuple(fsum(w * k[s][t] for w, k in rows) for t in range(n)) for s in range(n))
    for row in result:
        _audit(row, strict=True)
    return result


def _path_probabilities(kernel: Kernel, start: int, horizon: int) -> tuple[float, ...]:
    n = len(kernel)
    mass = kernel[start]
    for _ in range(1, horizon):
        mass = tuple(p * q for i, p in enumerate(mass) for q in kernel[i % n])
    return mass


def predict_frozen_joint(
    history: History, axes: State, horizon: int, *, strategy: Strategy, semantics: Semantics
) -> FrozenJointTrajectory:
    """Fit only observed evidence; propagate without refitting hypothetical states.

    Full persistence freezes expert and partition/intensity identity, not the
    internally averaged marginal model. Complete path support is bounded.
    """
    if (
        type(history) is not tuple or not 48 <= len(history) <= 96
        or type(history[0]) is not tuple or not 2 <= len(history[0]) <= 3
        or type(horizon) is not int or not 1 <= horizon <= 5
        or type(axes) is not tuple or not 1 <= len(axes) <= 2
        or any(type(a) is not int or not 0 <= a < len(history[0]) for a in axes)
        or len(set(axes)) != len(axes)
        or strategy not in STRATEGIES or semantics not in SEMANTICS
    ):
        raise ValueError("bounded history, axes, horizon and explicit strategy/semantics required")
    # The chronological runner validates all observations before fitting.
    issuance = run_joint_sequence(history).steps[-1].pools[STRATEGIES.index(strategy)]
    states = tuple(product((-1, 1), repeat=len(history[0])))
    n = len(states)
    components = _components(history[-48:], states)
    experts = tuple(_mix(rows, n) for rows in components)
    weights = issuance.state.weights
    mixed = _mix(tuple(zip(weights, experts, strict=True)), n)
    start = states.index(history[-1])
    for kernel, law in zip(experts, issuance.laws, strict=True):
        if any(abs(p - q) > 1e-12 for p, (_, q) in zip(kernel[start], law, strict=True)):
            raise ArithmeticError("frozen expert differs from P3 issuance")
    if any(abs(p - q) > 1e-12 for p, (_, q) in zip(mixed[start], issuance.pmf, strict=True)):
        raise ArithmeticError("frozen pool differs from P3 issuance")
    rows: WeightedKernels
    if semantics == "redrawn":
        rows = ((1.0, mixed),)
    elif semantics == "expert_persistent":
        rows = tuple(zip(weights, experts, strict=True))
    else:
        rows = tuple((outer * inner, kernel)
                     for outer, expert in zip(weights, components, strict=True)
                     for inner, kernel in expert)
    _audit(tuple(w for w, _ in rows), strict=True)
    # Accumulate bounded complete path law without retaining each component law.
    mass = [0.0] * (n ** horizon)
    for w, kernel in rows:
        for i, p in enumerate(_path_probabilities(kernel, start, horizon)):
            mass[i] += w * p
    _audit(tuple(mass), strict=True)
    paths = tuple(zip(product(states, repeat=horizon), mass, strict=True))
    terminal: dict[State, list[float]] = defaultdict(list)
    cumulative: dict[State, list[float]] = defaultdict(list)
    for path, p in paths:
        terminal[path[-1]].append(p)
        cumulative[tuple(sum(s[a] for s in path) for a in axes)].append(p)
    t = tuple((s, fsum(v)) for s, v in sorted(terminal.items()))
    c = tuple((s, fsum(v)) for s, v in sorted(cumulative.items()))
    _audit(tuple(v for _, v in t), strict=True)
    _audit(tuple(v for _, v in c), strict=True)
    return FrozenJointTrajectory(paths, t, c, horizon, axes, strategy, semantics, weights, issuance.state.updates)
