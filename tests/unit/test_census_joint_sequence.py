"""Chronological composition tests with real and independent reference laws."""

from itertools import product

import pytest

from mirrormind.domains.retail.census_joint_experts import fit_joint_experts
from mirrormind.domains.retail.census_joint_pool import (
    JointPoolState,
    issue_joint_pool,
    observe_joint_pool,
)
from mirrormind.domains.retail.census_joint_sequence import STRATEGIES, run_joint_sequence

HISTORY = tuple(product((-1, 1), repeat=2)) * 12


def test_joint_sequence_matches_explicit_prequential_composition():
    history = HISTORY + ((1, -1), (-1, 1))
    result = run_joint_sequence(history)
    assert tuple(step.target_index for step in result.steps) == (48, 49, 50)
    assert tuple(step.observed for step in result.steps) == ((1, -1), (-1, 1), None)
    for i, strategy in enumerate(STRATEGIES):
        state = JointPoolState(strategy)
        for step in result.steps:
            t = step.target_index
            reference = issue_joint_pool(state, fit_joint_experts(history[t - 48 : t]))
            assert step.pools[i] == reference
            if t < len(history):
                state = observe_joint_pool(reference, history[t])
    assert not result.forecast_eligible
    assert not result.causal_identification
    assert not result.action_authorized


def test_joint_sequence_future_mutation_and_prefix():
    a = run_joint_sequence(HISTORY + ((1, 1), (-1, 1)))
    b = run_joint_sequence(HISTORY + ((-1, -1), (1, 1)))
    prefix = run_joint_sequence(HISTORY)
    assert a.steps[0].pools == b.steps[0].pools == prefix.steps[0].pools
    assert a.steps[0].observed != b.steps[0].observed
    assert prefix.steps[0].observed is None
    assert a.steps[1].pools[1].state != b.steps[1].pools[1].state
    assert run_joint_sequence(HISTORY + ((1, 1), (-1, 1))) == a


def test_joint_sequence_maximum_updates_and_shared_fitting(monkeypatch):
    law = tuple((s, 0.25) for s in product((-1, 1), repeat=2))
    calls = []

    def fit(window):
        calls.append(window)
        return (law,) * 4

    monkeypatch.setattr(
        "mirrormind.domains.retail.census_joint_sequence.fit_joint_experts", fit
    )
    history = HISTORY * 2
    result = run_joint_sequence(history)
    assert len(calls) == len(result.steps) == 49
    assert calls == [history[t - 48 : t] for t in range(48, 97)]
    assert result.steps[-1].observed is None
    assert all(pool.state.updates == 48 for pool in result.steps[-1].pools)


@pytest.mark.parametrize(
    "history",
    [(), HISTORY[:-1], HISTORY * 2 + ((1, 1),), ((1,) * 7,) * 48,
     HISTORY + ((True, 1),), HISTORY + ((1,),)],
)
def test_joint_sequence_rejects_invalid_history_before_fitting(history, monkeypatch):
    def forbidden(_):
        pytest.fail("invalid history must not trigger fitting")

    monkeypatch.setattr(
        "mirrormind.domains.retail.census_joint_sequence.fit_joint_experts", forbidden
    )
    with pytest.raises(ValueError):
        run_joint_sequence(history)
