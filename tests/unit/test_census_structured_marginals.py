"""Independent sequential likelihood and unchanged flexible-family reference."""

from fractions import Fraction as F
from itertools import combinations, pairwise
from math import prod
from random import Random

import pytest

from mirrormind.domains.retail.census_port_learning import learn_modular_ports
from mirrormind.domains.retail.census_structured_marginals import learn_structured_marginals


def history(n, d):
    rng = Random(390000 + n + d)
    return tuple(tuple(rng.choice((-1, 1)) for _ in range(d)) for _ in range(n))


@pytest.mark.parametrize("n", [24, 48])
def test_structured_flexible_parity(n):
    h = history(n, 4)
    modules = ((0, 1), (2, 3))
    ports = ((0, 2), (3, 0))
    r = learn_structured_marginals(h, modules, ports)
    assert r.flexible_positive == learn_modular_ports(h, modules, ports).positive
    assert all(0 < v < 1 for v in (*r.positive, *r.compact_mass))
    assert not r.forecast_eligible and not r.action_authorized


@pytest.mark.parametrize("child", [0, 1])
def test_structured_sequential_oracle(child):
    h = history(24, 2)
    r = learn_structured_marginals(h, ((0, 1),), ())
    terms = []
    for k in range(3):
        for parents in combinations(range(2), k):
            for compact in (False, True):
                urns = {}
                weight = F(1)
                for prev, nxt in pairwise(h):
                    context = tuple(prev[p] for p in parents)
                    key = () if compact else context
                    value = nxt[child] * prod(context) if compact else nxt[child]
                    neg, pos = urns.get(key, (1, 1))
                    weight *= F(pos if value == 1 else neg, neg + pos)
                    urns[key] = (neg + int(value == -1), pos + int(value == 1))
                context = tuple(h[-1][p] for p in parents)
                neg, pos = urns.get(() if compact else context, (1, 1))
                predictive = F(neg if compact and prod(context) == -1 else pos, neg + pos)
                terms.append((compact, weight, predictive))
    den = sum(w for _, w, _ in terms)
    assert r.positive[child] == sum(w * p for _, w, p in terms) / den
    assert r.compact_mass[child] == sum(w for c, w, _ in terms if c) / den


def test_structured_empty_subset_consistency():
    h = history(24, 2)
    r = learn_structured_marginals(h, ((0,), (1,)), ())
    assert r.flexible_positive == learn_modular_ports(h, ((0,), (1,)), ()).positive


@pytest.mark.parametrize("n", [8, 23, 49])
def test_structured_invalid_history(n):
    with pytest.raises(ValueError):
        learn_structured_marginals(history(n, 2), ((0, 1),), ())
