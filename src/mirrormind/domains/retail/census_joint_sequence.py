"""Bounded chronological composition of the experimental P3 experts and pool."""

from __future__ import annotations

from dataclasses import dataclass

from mirrormind.domains.retail.census_joint_experts import fit_joint_experts
from mirrormind.domains.retail.census_joint_pool import (
    MAX_UPDATES,
    JointIssuance,
    JointPoolState,
    Strategy,
    issue_joint_pool,
    observe_joint_pool,
)
from mirrormind.domains.retail.census_modular import History, State

STRATEGIES: tuple[Strategy, ...] = ("equal", "cumulative", "fixed_share")
WARMUP = 48


@dataclass(frozen=True, slots=True)
class JointSequenceStep:
    target_index: int
    pools: tuple[JointIssuance, ...]
    observed: State | None


@dataclass(frozen=True, slots=True)
class JointSequence:
    steps: tuple[JointSequenceStep, ...]
    scope: str = "experimental_prequential_joint_sequence_only"
    forecast_eligible: bool = False
    causal_identification: bool = False
    action_authorized: bool = False


def run_joint_sequence(history: History) -> JointSequence:
    """Issue once per cutoff, then update on the corresponding observed target.

    History is a caller-supplied ordered binary sequence, not authenticated
    temporal evidence. The final step is an unscored next-state issuance.
    The expert laws are computed once per cutoff for all three strategies.
    """
    if (
        type(history) is not tuple
        or not WARMUP <= len(history) <= WARMUP + MAX_UPDATES
        or type(history[0]) is not tuple
    ):
        raise ValueError("48 to 96 observed states required")
    dimension = len(history[0])
    if not 2 <= dimension <= 6 or any(
        type(row) is not tuple
        or len(row) != dimension
        or any(type(x) is not int or x not in (-1, 1) for x in row)
        for row in history
    ):
        raise ValueError("matching two to six axis binary states required")
    states = tuple(JointPoolState(strategy) for strategy in STRATEGIES)
    steps = []
    for t in range(WARMUP, len(history) + 1):
        laws = fit_joint_experts(history[t - WARMUP : t])
        pools = tuple(issue_joint_pool(state, laws) for state in states)
        observed = history[t] if t < len(history) else None
        steps.append(JointSequenceStep(t, pools, observed))
        if observed is not None:
            states = tuple(observe_joint_pool(pool, observed) for pool in pools)
    return JointSequence(tuple(steps))
