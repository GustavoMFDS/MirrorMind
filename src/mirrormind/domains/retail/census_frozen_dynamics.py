"""Exact bounded frozen predictive transition mixtures, not structural causal dynamics."""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from fractions import Fraction as F
from itertools import product

from mirrormind.domains.retail.census_innovation_partitions import partition_law
from mirrormind.domains.retail.census_joint_family import learn_joint_family
from mirrormind.domains.retail.census_modular import PMF, History, Modules, Ports, State, _validate
from mirrormind.domains.retail.census_structured_marginals import _structured_at

Kernel = dict[State, PMF]
WeightedKernels = tuple[tuple[F, Kernel], ...]


@dataclass(frozen=True, slots=True)
class FrozenDynamics:
    terminal: PMF
    cumulative: PMF
    horizon: int
    axes: State
    persistent: bool
    hypothesis_count: int
    scope: str = "conditional_frozen_predictive_dynamics_only"
    forecast_eligible: bool = False
    causal_identification: bool = False
    action_authorized: bool = False


def _kernels(history: History, modules: Modules, ports: Ports) -> WeightedKernels:
    scope, _ = _validate(history, modules, ports, (0,), 1, False)
    d = len(history[0])
    if len(history) != 48 or not 2 <= d <= 3:
        raise ValueError("48 observations and two or three axes required")
    fitted = learn_joint_family(history, modules, ports)
    states = tuple(product((-1, 1), repeat=d))
    predictions = {s: _structured_at(history[-24:], scope, s) for s in states}
    rows = []
    for family, fit in enumerate(fitted.fits):
        for part, p in fit.partition_mass:
            kernel = {}
            for s, pred in predictions.items():
                positive = pred.flexible_positive if family == 0 else pred.positive
                kernel[s] = partition_law(positive, part)
            rows.append((fitted.joint_weights[family] * p, kernel))
    return tuple(rows)


def _mix_kernels(rows: WeightedKernels) -> Kernel:
    result = {}
    for s in rows[0][1]:
        mass: dict[State, F] = defaultdict(F)
        for w, k in rows:
            for nxt, p in k[s]:
                mass[nxt] += w * p
        result[s] = tuple(sorted(mass.items()))
    return result


def _propagate(start: State, kernel: Kernel, axes: State, horizon: int) -> tuple[PMF, PMF]:
    current: dict[tuple[State, State], F] = {(start, (0,) * len(axes)): F(1)}
    for _ in range(horizon):
        nxt_mass: dict[tuple[State, State], F] = defaultdict(F)
        for (prev, cum), w in current.items():
            for nxt, p in kernel[prev]:
                updated = tuple(v + nxt[a] for v, a in zip(cum, axes, strict=True))
                nxt_mass[nxt, updated] += w * p
        current = nxt_mass
    terminal: dict[State, F] = defaultdict(F)
    cumulative: dict[State, F] = defaultdict(F)
    for (state, cum), p in current.items():
        terminal[state] += p
        cumulative[cum] += p
    return tuple(sorted(terminal.items())), tuple(sorted(cumulative.items()))


def predict_frozen_dynamics(
    history: History,
    modules: Modules,
    ports: Ports,
    axes: State,
    horizon: int,
    *,
    persistent: bool = True,
) -> FrozenDynamics:
    """Exact conditional future law under frozen evidence and explicit hypothesis semantics."""
    _validate(history, modules, ports, axes, 1, False)
    if (
        type(horizon) is not int
        or not 1 <= horizon <= 3
        or len(axes) > 2
        or type(persistent) is not bool
    ):
        raise ValueError("horizon one to three, at most two axes, explicit boolean semantics")
    rows = _kernels(history, modules, ports)
    terminal: dict[State, F] = defaultdict(F)
    cumulative: dict[State, F] = defaultdict(F)
    if persistent:
        for w, kernel in rows:
            t, c = _propagate(history[-1], kernel, axes, horizon)
            for s, p in t:
                terminal[s] += w * p
            for s, p in c:
                cumulative[s] += w * p
    else:
        t, c = _propagate(history[-1], _mix_kernels(rows), axes, horizon)
        terminal.update(t)
        cumulative.update(c)
    if sum(terminal.values()) != 1 or sum(cumulative.values()) != 1:
        raise ArithmeticError("probability mass not conserved")
    return FrozenDynamics(
        tuple(sorted(terminal.items())),
        tuple(sorted(cumulative.items())),
        horizon,
        axes,
        persistent,
        len(rows),
    )
