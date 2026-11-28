"""Finite independent likelihood reference for partition intensity."""

from fractions import Fraction as F
from random import Random

import pytest

from mirrormind.domains.retail.census_innovation_intensity import (
    _prior,
    fit_predictions,
    learn_partition_intensity,
)
from mirrormind.domains.retail.census_innovation_partitions import (
    learn_innovation_partitions,
)
from mirrormind.domains.retail.census_port_learning import learn_modular_ports
from mirrormind.domains.retail.census_shared_innovations import independent_law, shared_law


@pytest.mark.parametrize("d,count", [(2, 5), (3, 17), (4, 57), (5, 205), (6, 809)])
def test_intensity_prior(d, count):
    prior = _prior(d, False)
    assert len(prior) == len({h for h, _ in prior}) == count
    assert sum(w for _, w in prior) == 1


def test_intensity_oracle():
    p = (F(1, 4), F(3, 4))
    actual = ((-1, 1), (1, -1), (-1, -1)) * 8
    r = fit_predictions((p,) * 24, actual, p)
    independent = dict(independent_law(p))
    shared = dict(shared_law(p))
    laws = []
    weights = []
    for (part, g), w in _prior(2, False):
        law = {s: (1 - g) * v + g * shared.get(s, F()) for s, v in independent.items()}
        for s in actual:
            w *= law[s]
        laws.append(law)
        weights.append(w)
    den = sum(weights)
    assert tuple(w for _, w in r.posterior) == tuple(w / den for w in weights)
    assert dict(r.pmf) == {
        s: sum(w * law[s] for w, law in zip(weights, laws, strict=True)) / den for s in independent
    }
    assert sum(v for _, v in r.pmf) == 1
    assert tuple(sum(v for s, v in r.pmf if s[a] == 1) for a in range(2)) == p
    assert not r.forecast_eligible and not r.action_authorized


def test_intensity_fixed_reference():
    rng = Random(380000)
    history = tuple(tuple(rng.choice((-1, 1)) for _ in range(3)) for _ in range(48))
    modules = ((0,), (1,), (2,))
    ports = ((0, 1), (1, 2), (2, 0))
    predictions = tuple(
        learn_modular_ports(history[t - 24 : t], modules, ports).positive for t in range(24, 48)
    )
    positive = learn_modular_ports(history[-24:], modules, ports).positive
    fixed = fit_predictions(predictions, history[24:], positive, fixed=True)
    reference = learn_innovation_partitions(history, modules, ports)
    assert fixed.pmf == reference.pmf and fixed.partition_mass == reference.posterior
    assert fixed.pair_mass == reference.pair_mass
    variable = learn_partition_intensity(history, modules, ports)
    assert variable == fit_predictions(predictions, history[24:], positive)
    assert tuple(sum(v for s, v in variable.pmf if s[a] == 1) for a in range(3)) == positive


def test_intensity_shared_vs_independent():
    p = (F(3, 4),) * 3
    r = fit_predictions((p,) * 24, ((1, 1, 1), (-1, -1, -1)) * 12, p)
    assert r.mean_intensity > F(3, 4)
    assert r.map_partition == ((0, 1, 2),)


@pytest.mark.parametrize("n", [0, 23, 25])
def test_intensity_reject_bad_updates(n):
    p = (F(1, 2),) * 2
    with pytest.raises(ValueError):
        fit_predictions((p,) * n, ((1, 1),) * n, p)
