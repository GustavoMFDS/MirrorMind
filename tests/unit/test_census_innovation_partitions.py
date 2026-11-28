"""Partition enumeration, marginal invariance and independent posterior oracle."""

from fractions import Fraction as F
from itertools import combinations
from math import prod
from random import Random

import pytest

from mirrormind.domains.retail.census_innovation_partitions import (
    learn_innovation_partitions,
    partition_law,
    partition_prior,
    partitions,
)
from mirrormind.domains.retail.census_port_learning import learn_modular_ports
from mirrormind.domains.retail.census_shared_innovations import independent_law, shared_law


@pytest.mark.parametrize("d,count", [(2, 2), (3, 5), (4, 15), (5, 52), (6, 203)])
def test_partition_enumeration(d, count):
    ps = partitions(d)
    assert len(ps) == len(set(ps)) == count
    assert all(sorted(a for block in p for a in block) == list(range(d)) for p in ps)
    assert sum(w for _, w in partition_prior(d)) == 1


def test_partition_marginals_and_support():
    p = (F(1, 4), F(2, 3), F(3, 4), F(1, 5))
    for part in partitions(4):
        law = partition_law(p, part)
        assert sum(v for _, v in law) == 1 and len(law) == 16
        assert all(v > 0 for _, v in law)
        assert tuple(sum(v for s, v in law if s[a] == 1) for a in range(4)) == p
    assert partition_law(p, ((0,), (1,), (2,), (3,))) == independent_law(p)


def test_partition_product_oracle():
    p = (F(1, 4), F(3, 4), F(1, 3), F(2, 3))
    law = dict(partition_law(p, ((0, 2), (1, 3))))
    left = dict(shared_law((p[0], p[2])))
    right = dict(shared_law((p[1], p[3])))
    for s, v in independent_law(p):
        assert law[s] == v / 4 + F(3, 4) * left.get((s[0], s[2]), F()) * right.get(
            (s[1], s[3]), F()
        )


def test_partition_posterior_sequential_oracle():
    rng = Random(370000)
    h = tuple(tuple(rng.choice((-1, 1)) for _ in range(3)) for _ in range(48))
    modules = ((0,), (1,), (2,))
    ports = ((0, 1), (1, 2), (2, 0))
    r = learn_innovation_partitions(h, modules, ports)
    predictions = [
        learn_modular_ports(h[t - 24 : t], modules, ports).positive for t in range(24, 48)
    ]
    unnormalized = []
    for part, w in partition_prior(3):
        unnormalized.append(
            (
                part,
                w
                * prod(
                    (dict(partition_law(p, part))[h[t]] for t, p in enumerate(predictions, 24)),
                    start=F(1),
                ),
            )
        )
    den = sum(w for _, w in unnormalized)
    assert r.posterior == tuple((part, w / den) for part, w in unnormalized)
    assert r.updates == 24 and not r.forecast_eligible and not r.action_authorized
    assert all(
        v == sum(w for part, w in r.posterior if any(a in b and c in b for b in part))
        for a, c, v in r.pair_mass
    )
    expected = {
        s: sum(w * dict(partition_law(r.positive, part))[s] for part, w in r.posterior)
        for s, _ in r.pmf
    }
    assert dict(r.pmf) == expected
    assert tuple((a, b) for a, b, _ in r.pair_mass) == tuple(combinations(range(3), 2))


@pytest.mark.parametrize("d", [True, 1, 7])
def test_partition_invalid_dimension(d):
    with pytest.raises(ValueError):
        partitions(d)
