"""Exact equality with the existing full diagnostic reference."""

from fractions import Fraction as F
from hashlib import sha256

import pytest

from mirrormind.domains.retail.census_innovation_intensity import fit_predictions
from mirrormind.domains.retail.census_joint_exact import fit_exact_joint_pmf


def _fixture(d, seed):
    def draw(t, a):
        return sha256(f"joint-exact:{seed}:{t}:{a}".encode()).digest()[0]

    predictions = tuple(
        tuple(F(1 + draw(t, a) % 18, 19 + a) for a in range(d)) for t in range(24)
    )
    actual = tuple(
        tuple(1 if draw(t, a) % 2 else -1 for a in range(d)) for t in range(24)
    )
    return predictions, actual, tuple(F(1 + a, 2 + 2 * a) for a in range(d))


@pytest.mark.parametrize("d,seed", [(2, 1), (3, 2), (4, 3), (5, 4), (6, 5)])
def test_exact_joint_pmf_matches_full_rational_posterior(d, seed):
    args = _fixture(d, seed)
    assert fit_exact_joint_pmf(*args) == fit_predictions(*args).pmf


def test_exact_joint_pmf_handles_zero_likelihood_and_unequal_denominators():
    p = (F(1, 2), F(1, 2), F(2, 3))
    args = ((p,) * 24, ((1, -1, 1),) * 24, (F(1, 7), F(3, 11), F(1, 13)))
    assert fit_exact_joint_pmf(*args) == fit_predictions(*args).pmf


def test_exact_joint_pmf_rejects_invalid_input():
    p, actual, q = _fixture(3, 1)
    for args in ((p[:-1], actual, q), (p, actual[:-1], q), (p, ((True, 1, 1),) * 24, q)):
        with pytest.raises(ValueError):
            fit_exact_joint_pmf(*args)
