"""Independent sequential evidence and modular candidate port checks."""

from dataclasses import FrozenInstanceError
from fractions import Fraction as F
from itertools import combinations, pairwise
from random import Random

import pytest

from mirrormind.domains.retail.census_modular import predict_modular
from mirrormind.domains.retail.census_port_learning import learn_modular_ports


def fixture(d, length=48):
    rng = Random(310400 + d + length)
    return tuple(tuple(rng.choice((-1, 1)) for _ in range(d)) for _ in range(length))


@pytest.mark.parametrize("penalty", (F(1), F(1, 4)))
@pytest.mark.parametrize("balanced", (False, True))
@pytest.mark.parametrize("length", (24, 48))
def test_port_learning_sequential_oracle(penalty, balanced, length):
    history = fixture(4, length)
    modules = ((0, 1), (2, 3))
    ports = ((0, 2), (1, 2), (3, 0))
    r = learn_modular_ports(history, modules, ports, external_penalty=penalty, balanced=balanced)
    options = tuple(ps for size in range(3) for ps in combinations(range(4), size))
    evidence = []
    predictions = []
    for ps in options:
        counts = {}
        nsize = sum(len(p) == len(ps) for p in options)
        w = (F(1, 3 * nsize) if balanced else F(1, len(options))) * penalty ** sum(
            p < 2 for p in ps
        )
        for prev, nxt in pairwise(history):
            ctx = tuple(prev[p] for p in ps)
            neg, pos = counts.get(ctx, (1, 1))
            w *= F(pos if nxt[2] == 1 else neg, neg + pos)
            counts[ctx] = (neg + int(nxt[2] == -1), pos + int(nxt[2] == 1))
        neg, pos = counts.get(tuple(history[-1][p] for p in ps), (1, 1))
        evidence.append(w)
        predictions.append(F(pos, neg + pos))
    weights = tuple(v / sum(evidence) for v in evidence)
    assert r.parent_posteriors[2] == tuple(zip(options, weights, strict=True))
    assert r.positive[2] == sum(p * w for p, w in zip(predictions, weights, strict=True))
    assert r.map_parents[2] == options[max(range(len(weights)), key=weights.__getitem__)]
    assert all(sum(w for _, w in row) == 1 for row in r.parent_posteriors)
    for src, dst, mass in r.port_mass:
        assert mass == sum(w for ps, w in r.parent_posteriors[dst] if src in ps)
    assert not r.causal_identification and not r.port_admission_authorized
    assert not r.forecast_eligible and not r.action_authorized


@pytest.mark.parametrize("balanced", (False, True))
def test_port_learning_predictive_parity(balanced):
    h = fixture(6)
    modules = ((0, 1), (2, 3), (4, 5))
    ports = ((0, 2), (3, 4))
    r = learn_modular_ports(h, modules, ports, balanced=balanced)
    for a, p in enumerate(r.positive):
        exact, _ = predict_modular(h, modules, ports, (a,), 1, balanced=balanced)
        assert dict(exact)[(1,)] == p


def test_port_learning_scope_and_penalty():
    h = ((-1,) * 6,) * 24
    modules = ((0, 1), (2, 3), (4, 5))
    ports = ((0, 2), (3, 4))
    a = learn_modular_ports(h, modules, ports)
    b = learn_modular_ports(h, modules, tuple(reversed(ports)), external_penalty=F(1, 4))
    assert tuple((p, c) for p, c, _ in a.port_mass) == tuple(sorted(ports))
    assert all(y < x for (_, _, x), (_, _, y) in zip(a.port_mass, b.port_mass, strict=True))
    assert not learn_modular_ports(h, modules, ()).port_mass
    with pytest.raises(FrozenInstanceError):
        a.action_authorized = True


def test_port_learning_twelve_axes():
    modules = tuple(tuple(range(a, a + 3)) for a in range(0, 12, 3))
    r = learn_modular_ports(fixture(12), modules, ((0, 10), (3, 10), (6, 10)))
    assert len(r.positive) == 12 and len(r.port_mass) == 3
    assert all(0 < p < 1 for p in r.positive)


@pytest.mark.parametrize("penalty", (1, True, F(0), F(1, 32), F(2)))
def test_port_learning_invalid_penalty(penalty):
    with pytest.raises(ValueError):
        learn_modular_ports(fixture(2), ((0,), (1,)), ((0, 1),), external_penalty=penalty)
