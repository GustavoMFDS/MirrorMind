"""Independent sequential evidence for local reset mixtures."""

from fractions import Fraction as F
from itertools import combinations, pairwise
from random import Random

import pytest

from mirrormind.domains.retail.census_modular_adaptive import learn_adaptive_ports


def fixture(d=4, length=48):
    rng = Random(310500 + d + length)
    return tuple(tuple(rng.choice((-1, 1)) for _ in range(d)) for _ in range(length))


def sequential(history, child, options, balanced):
    evidence = []
    predictive = []
    for ps in options:
        counts = {}
        sizes = len({len(p) for p in options})
        count = sum(len(p) == len(ps) for p in options)
        w = F(1, sizes * count) if balanced else F(1, len(options))
        for prev, nxt in pairwise(history):
            ctx = tuple(prev[p] for p in ps)
            neg, pos = counts.get(ctx, (1, 1))
            w *= F(pos if nxt[child] == 1 else neg, neg + pos)
            counts[ctx] = (neg + int(nxt[child] == -1), pos + int(nxt[child] == 1))
        neg, pos = counts.get(tuple(history[-1][p] for p in ps), (1, 1))
        evidence.append(w)
        predictive.append(F(pos, neg + pos))
    return evidence, predictive


@pytest.mark.parametrize("balanced", (False, True))
@pytest.mark.parametrize("child", (0, 2))
def test_adaptive_sequential_oracle(balanced, child):
    h = fixture()
    modules = ((0, 1), (2, 3))
    ports = ((0, 2), (3, 0))
    r = learn_adaptive_ports(h, modules, ports, balanced=balanced)
    allowed = (0, 1, 3) if child == 0 else (0, 2, 3)
    options = tuple(p for size in range(3) for p in combinations(allowed, size))
    values = []
    predicted = []
    weights = []
    for k, prior in zip((0, 4, 8, 12, 16), (F(1, 2),) + (F(1, 8),) * 4, strict=True):
        suffix = h if k == 0 else h[-k - 1 :]
        prefix = F(1) if k == 0 else sum(sequential(h[:-k], child, options, balanced)[0])
        if k:
            assert len(h[:-k]) - 1 + len(suffix) - 1 == 47
        es, ps = sequential(suffix, child, options, balanced)
        values.append(prior * prefix * sum(es))
        weights.append(tuple(prior * prefix * e for e in es))
        predicted.append(prior * prefix * sum(e * p for e, p in zip(es, ps, strict=True)))
    den = sum(values)
    posterior = tuple((ps, sum(row[j] for row in weights) / den) for j, ps in enumerate(options))
    assert r.reset_posteriors[child] == tuple(v / den for v in values)
    assert r.parent_posteriors[child] == posterior
    assert r.positive[child] == sum(predicted) / den
    assert r.map_parents[child] == max(posterior, key=lambda x: x[1])[0]
    assert all(sum(row) == 1 for row in r.reset_posteriors)
    assert all(sum(v for _, v in row) == 1 for row in r.parent_posteriors)
    for src, dst, p in r.port_mass:
        assert p == sum(w for ps, w in r.parent_posteriors[dst] if src in ps)
    assert not r.forecast_eligible and not r.action_authorized
    assert not r.port_admission_authorized and not r.causal_identification


def test_adaptive_replay_and_large_scope():
    h = fixture(12)
    modules = tuple(tuple(range(a, a + 3)) for a in range(0, 12, 3))
    ports = ((0, 10), (3, 10), (6, 10))
    r = learn_adaptive_ports(h, modules, ports)
    assert r == learn_adaptive_ports(h, modules, tuple(reversed(ports)))
    assert len(r.positive) == 12 and len(r.port_mass) == 3
    assert all(0 < v < 1 for v in r.positive)


@pytest.mark.parametrize("length", (8, 24, 47, 49))
def test_adaptive_invalid_history(length):
    with pytest.raises(ValueError):
        learn_adaptive_ports(fixture(length=length), ((0, 1), (2, 3)), ())


def test_adaptive_invalid_scope():
    with pytest.raises(ValueError):
        learn_adaptive_ports(fixture(), ((0, 1), (2, 3)), ((0, 1),))
