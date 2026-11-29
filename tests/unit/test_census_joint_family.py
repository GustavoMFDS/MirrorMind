"""Exact joint family evidence and within-family parity."""

from fractions import Fraction as F
from math import prod
from random import Random

import pytest

from mirrormind.domains.retail.census_innovation_intensity import fit_predictions
from mirrormind.domains.retail.census_innovation_partitions import partition_law, partition_prior
from mirrormind.domains.retail.census_joint_family import (
    combine_families,
    fit_family,
    learn_joint_family,
)
from mirrormind.domains.retail.census_shared_innovations import independent_law


def test_joint_family_direct_oracle():
    p = (F(1, 4), F(3, 4))
    q = (F(2, 3), F(2, 3))
    actual = ((1, 1), (-1, -1), (-1, 1)) * 8
    r = combine_families(((p,) * 24, (q,) * 24), actual, (p, q))
    terms = []
    for i, x in enumerate((p, q)):
        for part, prior in partition_prior(2):
            law = dict(partition_law(x, part))
            evidence = prior * prod((law[s] for s in actual), start=F(1)) / 2
            terms.append((i, part, evidence, law))
    total = sum(v for _, _, v, _ in terms)
    assert r.joint_weights == tuple(
        sum(v for i, _, v, _ in terms if i == j) / total for j in range(2)
    )
    assert dict(r.joint_pmf) == {
        s: sum(v * law[s] for _, _, v, law in terms) / total for s, _ in independent_law(p)
    }
    assert r.partition_mass == tuple(
        (part, sum(v for _, a, v, _ in terms if a == part) / total)
        for part, _ in partition_prior(2)
    )
    assert sum(v for _, v in r.joint_pmf) == 1
    assert not r.forecast_eligible and not r.action_authorized
    marginal = tuple(
        prod((dict(independent_law(x))[s] for s in actual), start=F(1)) for x in (p, q)
    )
    assert r.marginal_weights == tuple(v / sum(marginal) for v in marginal)


def test_joint_family_fixed_parity():
    p = (F(1, 4), F(3, 4), F(2, 3))
    actual = ((1, 1, 1), (-1, -1, 1)) * 12
    old = fit_predictions((p,) * 24, actual, p, fixed=True)
    new = fit_family((p,) * 24, actual, p)
    assert new.pmf == old.pmf and new.partition_mass == old.partition_mass
    r = combine_families(((p,) * 24, (p,) * 24), actual, (p, p))
    assert r.joint_weights == r.marginal_weights == (F(1, 2),) * 2
    assert r.joint_pmf == r.equal_pmf == r.marginal_weighted_pmf == old.pmf


def test_joint_family_history_contract():
    rng = Random(400000)
    h = tuple(tuple(rng.choice((-1, 1)) for _ in range(2)) for _ in range(48))
    r = learn_joint_family(h, ((0, 1),), ())
    assert r.updates == 24
    assert sum(r.joint_weights) == sum(r.marginal_weights) == 1
    for law in (r.joint_pmf, r.equal_pmf, r.marginal_weighted_pmf):
        assert sum(v for _, v in law) == 1 and all(v > 0 for _, v in law)
    with pytest.raises(ValueError):
        learn_joint_family(h[:24], ((0, 1),), ())


@pytest.mark.parametrize("n", [0, 23, 25])
def test_joint_family_reject_updates(n):
    p = (F(1, 2),) * 2
    with pytest.raises(ValueError):
        fit_family((p,) * n, ((1, 1),) * n, p)
