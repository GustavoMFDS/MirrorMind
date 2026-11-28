"""Explicit path enumeration and frozen evidence checks."""

from collections import defaultdict
from fractions import Fraction as F
from itertools import product
from random import Random

import pytest

from mirrormind.domains.retail.census_frozen_dynamics import (
    _kernels,
    _mix_kernels,
    predict_frozen_dynamics,
)
from mirrormind.domains.retail.census_joint_family import learn_joint_family
from mirrormind.domains.retail.census_modular import _validate
from mirrormind.domains.retail.census_structured_marginals import (
    _structured_at,
    learn_structured_marginals,
)


def history(d=2):
    rng = Random(410000 + d)
    return tuple(tuple(rng.choice((-1, 1)) for _ in range(d)) for _ in range(48))


@pytest.mark.parametrize("d", [2, 3])
def test_frozen_one_step_parity(d):
    h = history(d)
    modules = (tuple(range(d)),)
    old = learn_joint_family(h, modules, ())
    for persistent in (True, False):
        r = predict_frozen_dynamics(h, modules, (), (0, 1), 1, persistent=persistent)
        assert r.terminal == old.joint_pmf
        expected = defaultdict(F)
        for s, p in old.joint_pmf:
            expected[s[:2]] += p
        assert dict(r.cumulative) == expected
        assert not r.forecast_eligible and not r.causal_identification and not r.action_authorized


@pytest.mark.parametrize("persistent", [True, False])
@pytest.mark.parametrize("horizon", [2, 3])
def test_frozen_path_oracle(persistent, horizon):
    h = history()
    modules = ((0, 1),)
    rows = _kernels(h, modules, ())
    if not persistent:
        rows = ((F(1), _mix_kernels(rows)),)
    terminal = defaultdict(F)
    cumulative = defaultdict(F)
    states = tuple(product((-1, 1), repeat=2))
    for weight, k in rows:
        for path in product(states, repeat=horizon):
            mass = weight
            prev = h[-1]
            for s in path:
                mass *= dict(k[prev])[s]
                prev = s
            terminal[path[-1]] += mass
            cumulative[(sum(s[1] for s in path),)] += mass
    r = predict_frozen_dynamics(h, modules, (), (1,), horizon, persistent=persistent)
    assert dict(r.terminal) == terminal and dict(r.cumulative) == cumulative


def test_frozen_evidence_and_semantics():
    h = history()
    modules = ((0, 1),)
    scope, _ = _validate(h[-24:], modules, (), (0,), 1, False)
    assert _structured_at(h[-24:], scope, h[-1]) == learn_structured_marginals(h[-24:], modules, ())
    a = predict_frozen_dynamics(h, modules, (), (0,), 2)
    b = predict_frozen_dynamics(h, modules, (), (0,), 2, persistent=False)
    assert a.terminal != b.terminal
    assert sum(v for _, v in a.cumulative) == sum(v for _, v in b.cumulative) == 1


@pytest.mark.parametrize("horizon", [0, 4, True])
def test_frozen_reject_horizon(horizon):
    with pytest.raises(ValueError):
        predict_frozen_dynamics(history(), ((0, 1),), (), (0,), horizon)
