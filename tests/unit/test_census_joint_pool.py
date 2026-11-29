"""Independent small-law oracles and rejection tests for experimental pooling."""

from dataclasses import replace
from itertools import product

import pytest

from mirrormind.domains.retail.census_joint_pool import (
    JointPoolState,
    issue_joint_pool,
    observe_joint_pool,
)


def _law(values):
    return tuple(zip(product((-1, 1), repeat=2), values, strict=True))


LAWS = tuple(
    _law(v)
    for v in (
        (0.5, 0.25, 0.125, 0.125),
        (0.25, 0.5, 0.125, 0.125),
        (0.125, 0.125, 0.25, 0.5),
        (0.125, 0.125, 0.5, 0.25),
    )
)


def test_joint_pool_convex_law_and_marginals():
    state = JointPoolState("fixed_share")
    issue = issue_joint_pool(state, LAWS)
    assert tuple(v for _, v in issue.pmf) == (0.25,) * 4
    next_state = observe_joint_pool(issue, (-1, -1))
    assert next_state.weights == (0.46875, 0.25, 0.140625, 0.140625)
    q = issue_joint_pool(next_state, LAWS)
    for a in range(2):
        expected = sum(
            w * sum(v for s, v in law if s[a] == 1)
            for w, law in zip(next_state.weights, LAWS, strict=True)
        )
        assert sum(v for s, v in q.pmf if s[a] == 1) == pytest.approx(expected, abs=1e-12)
    assert not q.forecast_eligible and not q.causal_identification and not q.action_authorized


def test_joint_pool_prequential_modes_and_immutability():
    for strategy, expected in (
        ("equal", (0.25,) * 4),
        ("cumulative", (0.5, 0.25, 0.125, 0.125)),
        ("fixed_share", (0.46875, 0.25, 0.140625, 0.140625)),
    ):
        state = JointPoolState(strategy)
        issue = issue_joint_pool(state, LAWS)
        next_state = observe_joint_pool(issue, (-1, -1))
        assert next_state.weights == expected
        assert next_state.updates == 1
        assert state.weights == (0.25,) * 4 and state.updates == 0
        assert issue_joint_pool(state, LAWS) == issue
        assert observe_joint_pool(issue, (-1, -1)) == next_state


@pytest.mark.parametrize("value", [0.0, -0.1, float("nan"), float("inf"), True, 1])
def test_joint_pool_rejects_invalid_probabilities(value):
    bad = _law((value, 0.25, 0.125, 0.125))
    with pytest.raises(ValueError):
        issue_joint_pool(JointPoolState("equal"), (bad, *LAWS[1:]))


def test_joint_pool_rejects_malformed_laws_and_receipts():
    state = JointPoolState("equal")
    for bad in (LAWS[:3], (LAWS[0][::-1], *LAWS[1:]), (_law((0.5,) * 4), *LAWS[1:])):
        with pytest.raises(ValueError):
            issue_joint_pool(state, bad)
    issue = issue_joint_pool(state, LAWS)
    with pytest.raises(ValueError):
        observe_joint_pool(replace(issue, pmf=LAWS[0]), (-1, -1))
    with pytest.raises(ValueError):
        observe_joint_pool(replace(issue, action_authorized=True), (-1, -1))
    with pytest.raises(ValueError):
        observe_joint_pool(issue, (True, -1))


def test_joint_pool_update_bound_and_underflow():
    state = JointPoolState("equal", updates=48)
    with pytest.raises(ValueError, match="budget"):
        observe_joint_pool(issue_joint_pool(state, LAWS), (-1, -1))
    tiny = _law((5e-324, 0.25, 0.25, 0.5))
    with pytest.raises(ValueError, match="lost support"):
        observe_joint_pool(issue_joint_pool(JointPoolState("cumulative"), (tiny, *LAWS[1:])), (-1, -1))
    with pytest.raises(ValueError):
        JointPoolState("equal", updates=49)


def test_joint_pool_six_axis_bound():
    law = tuple((s, 1.0 / 64) for s in product((-1, 1), repeat=6))
    assert issue_joint_pool(JointPoolState("equal"), (law,) * 4).pmf == law
    too_wide = tuple((s, 1.0 / 128) for s in product((-1, 1), repeat=7))
    with pytest.raises(ValueError):
        issue_joint_pool(JointPoolState("equal"), (too_wide,) * 4)

def test_joint_pool_matches_exact_existing_family_laws():
    from fractions import Fraction as F

    from mirrormind.domains.retail.census_joint_family import combine_families

    history = ((-1, -1), (1, 1)) * 12
    p = (F(1, 4), F(3, 4))
    q = (F(3, 4), F(1, 4))
    fitted = combine_families(((p,) * 24, (q,) * 24), history, (p, q))
    a, b = fitted.fits
    laws = tuple(tuple((s, float(v)) for s, v in fit.pmf) for fit in (a, b, a, b))
    result = issue_joint_pool(JointPoolState("equal"), laws)
    assert tuple(s for s, _ in result.pmf) == tuple(s for s, _ in fitted.equal_pmf)
    assert tuple(v for _, v in result.pmf) == pytest.approx(
        tuple(float(v) for _, v in fitted.equal_pmf), rel=0, abs=1e-12
    )


def test_joint_pool_48_updates_and_fixed_share_floor():
    state = JointPoolState("fixed_share")
    for step in range(48):
        issue = issue_joint_pool(state, LAWS)
        state = observe_joint_pool(issue, (-1, -1))
        assert state.updates == step + 1
        assert min(state.weights) >= 0.125 / 4
        assert sum(state.weights) == pytest.approx(1.0, abs=1e-12)
    with pytest.raises(ValueError, match="budget"):
        observe_joint_pool(issue_joint_pool(state, LAWS), (-1, -1))
