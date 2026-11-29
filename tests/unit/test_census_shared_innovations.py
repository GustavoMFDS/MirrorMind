"""Independent finite checks for shared innovation law and grid updates."""

from fractions import Fraction as F
from random import Random

import pytest

from mirrormind.domains.retail.census_shared_innovations import (
    GRID,
    grid_update,
    independent_law,
    learn_shared_innovations,
    mixture_law,
    shared_law,
)


@pytest.mark.parametrize(
    "p",
    [
        (F(1, 4), F(3, 4)),
        (F(1, 2), F(1, 5), F(4, 5)),
        (F(1, 3), F(2, 3), F(1, 6), F(5, 6), F(1, 2), F(1, 4)),
    ],
)
def test_shared_marginals(p):
    for weight in GRID:
        law = mixture_law(p, weight)
        assert sum(v for _, v in law) == 1
        assert tuple(sum(v for s, v in law if s[a] == 1) for a in range(len(p))) == p
    assert mixture_law(p, F(0)) == independent_law(p)
    assert mixture_law(p, F(1)) == shared_law(p)
    assert len(shared_law(p)) <= len(p) + 1


def test_shared_uniform_oracle():
    p = (F(1, 4), F(2, 3), F(1, 2))
    counts = {}
    for u in range(12):
        modes = tuple(1 if x >= F(1, 2) else -1 for x in p)
        state = tuple(-m if F(u, 12) < min(x, 1 - x) else m for m, x in zip(modes, p, strict=True))
        counts[state] = counts.get(state, 0) + 1
    assert dict(shared_law(p)) == {k: F(v, 12) for k, v in counts.items()}


def test_shared_grid_sequential_oracle():
    p = (F(3, 4),) * 3
    observed = ((1, 1, 1), (-1, -1, -1), (1, 1, -1), (1, 1, 1))
    weights = (F(1, 5),) * 5
    for s in observed:
        weights = grid_update(p, s, weights)
    laws = [dict(mixture_law(p, g)) for g in GRID]
    exact = []
    for law in laws:
        value = F(1, 5)
        for s in observed:
            value *= law.get(s, F(0))
        exact.append(value)
    assert weights == tuple(v / sum(exact) for v in exact)
    assert weights[-1] == 0


def test_shared_grid_prefers_shared_when_coherent():
    p = (F(3, 4),) * 3
    weights = (F(1, 5),) * 5
    for s in ((1, 1, 1), (-1, -1, -1)) * 4:
        weights = grid_update(p, s, weights)
    assert weights[-1] > weights[0]


def test_shared_fit_prequential_reference():
    from mirrormind.domains.retail.census_port_learning import learn_modular_ports

    rng = Random(360000)
    h = tuple(tuple(rng.choice((-1, 1)) for _ in range(2)) for _ in range(48))
    modules = ((0,), (1,))
    ports = ((0, 1), (1, 0))
    r = learn_shared_innovations(h, modules, ports)
    weights = (F(1, 5),) * 5
    for t in range(24, 48):
        p = learn_modular_ports(h[t - 24 : t], modules, ports).positive
        weights = grid_update(p, h[t], weights)
    assert r.grid_posterior == weights and r.updates == 24
    assert r.positive == learn_modular_ports(h[-24:], modules, ports).positive
    assert r.mixture_pmf == mixture_law(r.positive, r.shared_weight)
    assert not r.action_authorized and not r.forecast_eligible


@pytest.mark.parametrize("p", [(F(0), F(1, 2)), (F(1), F(1, 2)), (0.5, F(1, 2)), (F(1, 2),) * 7])
def test_shared_invalid_marginals(p):
    with pytest.raises(ValueError):
        shared_law(p)
