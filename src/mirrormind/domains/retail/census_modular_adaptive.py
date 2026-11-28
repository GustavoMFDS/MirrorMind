"""Experimental finite Bayesian reset mixture for supplied candidate scopes."""

from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction as F

from mirrormind.domains.retail.census_modular import (
    History,
    LocalRow,
    Modules,
    Ports,
    State,
    _positive,
    _prepare,
    _validate,
)
from mirrormind.domains.retail.census_port_learning import ParentPosterior

RESET_LENGTHS = (0, 4, 8, 12, 16)
RESET_PRIORS = (F(1, 2), F(1, 8), F(1, 8), F(1, 8), F(1, 8))


@dataclass(frozen=True, slots=True)
class AdaptivePortPosterior:
    positive: tuple[F, ...]
    parent_posteriors: tuple[ParentPosterior, ...]
    map_parents: tuple[State, ...]
    port_mass: tuple[tuple[int, int, F], ...]
    reset_lengths: tuple[int, ...]
    reset_posteriors: tuple[tuple[F, ...], ...]
    balanced: bool
    scope: str = "experimental_local_reset_mixture_only"
    causal_identification: bool = False
    port_admission_authorized: bool = False
    forecast_eligible: bool = False
    action_authorized: bool = False


def _evidence(row: LocalRow) -> F:
    return sum((w for _, _, w in row), F(0))


def learn_adaptive_ports(
    history: History, modules: Modules, ports: Ports, *, balanced: bool = False
) -> AdaptivePortPosterior:
    """Mix five per-child reset hypotheses over 47 observed transitions.

    The prefix and suffix share one boundary state but no transition.
    Graph/parameter priors reset independently, with no future reset
    hazard. Fixed prior and candidate times; no fitted detector or
    calibrated change probability. This is an experimental alternative,
    not the default modular predictor.
    """
    scope, _ = _validate(history, modules, ports, (0,), 1, balanced)
    if len(history) != 48:
        raise ValueError("adaptive model requires 48 observations")
    children = tuple(range(len(scope)))
    full = _prepare(history, scope, children, balanced)
    segments = tuple(
        (
            _prepare(history[:-k], scope, children, balanced),
            _prepare(history[-k - 1 :], scope, children, balanced),
        )
        for k in RESET_LENGTHS[1:]
    )
    positives = []
    posteriors: list[ParentPosterior] = []
    graphs = []
    resets = []
    for a in children:
        row = full[a]
        entries = [(RESET_PRIORS[0], row)]
        for prior, (prefix, suffix) in zip(RESET_PRIORS[1:], segments, strict=True):
            entries.append((prior * _evidence(prefix[a]), suffix[a]))
        weights = tuple(factor * _evidence(local) for factor, local in entries)
        denominator = sum(weights, F(0))
        reset = tuple(w / denominator for w in weights)
        resets.append(reset)
        parents = tuple(ps for ps, _, _ in row)
        mixed = tuple(
            (
                ps,
                sum((factor * local[j][2] for factor, local in entries), F(0)) / denominator,
            )
            for j, ps in enumerate(parents)
        )
        posteriors.append(mixed)
        graphs.append(max(mixed, key=lambda item: item[1])[0])
        positives.append(
            sum(
                (
                    w * _positive(local, history[-1])
                    for w, (_, local) in zip(reset, entries, strict=True)
                ),
                F(0),
            )
        )
    mass = tuple(
        (src, dst, sum((w for ps, w in posteriors[dst] if src in ps), F(0)))
        for src, dst in sorted(ports)
    )
    return AdaptivePortPosterior(
        tuple(positives),
        tuple(posteriors),
        tuple(graphs),
        mass,
        RESET_LENGTHS,
        tuple(resets),
        balanced,
    )
