"""Regression checks for the isolated Issue #118 P3-C research estimator."""

from fractions import Fraction as F
from itertools import product

import pytest

from scripts.research.issue118_p3c import (
    _brier_excess,
    _learning_diagnostics,
    _relation_spec,
    beta_bernoulli_evidence,
    candidate_models,
    fit_joint_family,
    fit_node,
    forecast_at_origin,
    generate_path,
    oracle_joint_law,
)


def _fixture_history(length: int = 60) -> tuple[tuple[int, ...], ...]:
    return tuple(
        tuple(1 if (t + axis) % (axis + 2) else -1 for axis in range(6))
        for t in range(length)
    )


def test_candidate_prior_covers_unique_parent_family_hypotheses():
    models = candidate_models(0)
    keys = {(m.parents, m.family, m.polarity) for m in models}

    assert len(models) == 124
    assert len(keys) == len(models)
    assert sum((m.prior for m in models), F()) == 1
    assert all(
        len(m.parents) <= 3 and len(set(m.parents)) == len(m.parents)
        and all(0 <= axis < 6 for axis in m.parents)
        for m in models
    )
    assert sum(m.prior for m in models if m.family == "intercept") == F(1, 4)
    assert sum(m.prior for m in models if m.family == "context") == F(3, 8)
    assert sum(m.prior for m in models if m.family.startswith("signed_")) == F(3, 8)


def test_beta_bernoulli_evidence_uses_integrated_uniform_prior():
    assert beta_bernoulli_evidence(2, 1) == F(1, 12)
    assert beta_bernoulli_evidence(0, 0) == 1
    with pytest.raises(ValueError):
        beta_bernoulli_evidence(-1, 0)


def test_signed_family_intensity_is_beta_posterior_mean_for_the_hypothesis():
    transitions = tuple(
        (
            tuple(1 if (t + axis) % 3 else -1 for axis in range(6)),
            tuple(1 if (t + axis) % 4 else -1 for axis in range(6)),
        )
        for t in range(12)
    )
    matches = sum(actual[0] == previous[1] for previous, actual in transitions)
    posterior = fit_node(transitions, 0, transitions[-1][1])

    assert posterior.mass_for_hypothesis((1,), "signed_copy", 1) > 0
    assert posterior.match_mean_for_hypothesis((1,), "signed_copy", 1) == F(
        matches + 1, len(transitions) + 2
    )


def test_joint_family_forecast_is_normalized_positive_and_conserves_marginals():
    fitted = fit_joint_family(_fixture_history(25), window=24)

    assert len(fitted.pmf) == 64
    assert sum((p for _, p in fitted.pmf), F()) == 1
    assert all(p > 0 for _, p in fitted.pmf)
    assert tuple(
        sum((p for state, p in fitted.pmf if state[axis] == 1), F())
        for axis in range(6)
    ) == fitted.positive
    assert all(sum((w for _, w in node.weights), F()) == 1 for node in fitted.nodes)


def test_shared_residual_oracle_retains_joint_dependence():
    previous = (1, -1, 1, -1, 1, -1)
    law = oracle_joint_law("shared_parity_2", 71, previous)

    assert len(law) == 2
    assert sum((p for _, p in law), F()) == 1
    assert sorted(p for _, p in law) == [F(1, 4), F(3, 4)]


def test_brier_scoring_treats_omitted_oracle_states_as_zero_probability():
    previous = (1, -1, 1, -1, 1, -1)
    truth = oracle_joint_law("shared_parity_2", 71, previous)
    uniform = tuple((state, F(1, 64)) for state in product((-1, 1), repeat=6))

    assert _brier_excess(uniform, truth) == F(39, 64)


def test_synthetic_generation_and_regime_boundary_are_deterministic():
    first = generate_path("structure_and_intensity_shift", 430081, length=80)
    second = generate_path("structure_and_intensity_shift", 430081, length=80)

    assert first == second
    assert len(first) == 80
    # The regime attached to the target state changes exactly at index 64.
    assert oracle_joint_law("structure_and_intensity_shift", 63, first[62]) != oracle_joint_law(
        "structure_and_intensity_shift", 64, first[63]
    )


@pytest.mark.parametrize(
    "scenario", ["parity_2", "parity_3", "structure_and_intensity_shift"]
)
def test_cyclic_true_parent_sets_use_canonical_axis_order(scenario: str):
    for target in (55, 63, 64, 79):
        for axis in range(6):
            parents, _, _ = _relation_spec(scenario, target, axis)
            assert parents == tuple(sorted(parents))


def test_parity_three_diagnostics_assign_mass_to_the_true_structure():
    path = generate_path("parity_3", 430051, length=80)
    fitted = forecast_at_origin(path, 55, window=24)
    diagnostics = _learning_diagnostics(fitted, "parity_3", 55)

    assert diagnostics["mean_true_parent_set_posterior_mass"] > 0
    assert diagnostics["mean_true_family_polarity_posterior_mass"] > 0
    assert diagnostics["mean_fitted_match_probability_under_true_hypothesis"] is not None


def test_forecast_is_invariant_to_states_after_the_issuance_origin():
    path = generate_path("heterogeneous_graph", 430061, length=80)
    changed_future = path[:55] + tuple(tuple(-x for x in row) for row in path[55:])

    assert forecast_at_origin(path, 55, window=24) == forecast_at_origin(
        changed_future, 55, window=24
    )


@pytest.mark.parametrize("window", [0, 11, 13, 25])
def test_fit_rejects_unfrozen_window_sizes(window: int):
    with pytest.raises(ValueError):
        fit_joint_family(_fixture_history(30), window=window)


def test_forecast_rejects_origins_without_full_context():
    with pytest.raises(ValueError):
        forecast_at_origin(_fixture_history(30), 20, window=24)
