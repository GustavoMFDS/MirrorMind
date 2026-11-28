"""Independent score oracle and locked stress fixture checks."""

from fractions import Fraction as F
from itertools import product

from examples.m1_census_world_validation import (
    MODELS,
    SCENARIOS,
    canonical,
    evaluate,
    fitted,
    fixture,
    law_scores,
    oracle_law,
)


def test_world_validation_oracle_enumeration():
    prev = (-1, 1, 1, -1, 1, -1)
    actual = (1, -1, 1, -1, -1, 1)
    for scenario in SCENARIOS:
        for t in (48, 52, 56):
            law = oracle_law(scenario, t, prev)
            assert sum(v for _, v in law) == 1
            probabilities = dict(law)
            joint, local = law_scores(law, actual)
            assert joint == sum(
                (probabilities.get(s, F()) - int(s == actual)) ** 2
                for s in product((-1, 1), repeat=6)
            )
            assert 0 <= local <= 1
    shock = dict(oracle_law("common_shock", 48, prev))
    expected = tuple(prev[(a - 2) % 6] for a in range(6))
    assert shock == {expected: F(3, 4), tuple(-x for x in expected): F(1, 4)}


def test_world_validation_future_isolation():
    path = fixture("double_shift", 350021, 0)
    changed = path[:48] + tuple(tuple(-x for x in s) for s in path[48:])
    assert fitted(path[:48]) == fitted(changed[:48])
    assert path[48] != changed[48]
    assert tuple(fitted(path[:48])) == MODELS[:-1]


def test_world_validation_path_contract():
    rows, exact = evaluate("common_shock", 350031, 0)
    assert len(rows) == 4 and set(exact) == set(MODELS)
    for row in rows:
        assert row["target_time"] == row["observed_end"] + 1
        assert row["observed_end"] - row["observed_start"] == 47
        assert len(row["scores"]) == 8
        for value in row["scores"].values():
            assert 0 <= F(value["joint_brier"]) <= 2
            assert len(value["exact_score_sha256"]) == 64
    replayed, replayed_exact = evaluate("common_shock", 350031, 0)
    assert canonical(rows) == canonical(replayed) and exact == replayed_exact
