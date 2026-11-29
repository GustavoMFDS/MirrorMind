"""Independent compact references for the P3 expert composition."""

from fractions import Fraction as F
from itertools import product

import pytest

from mirrormind.domains.retail.census_joint_experts import expert_marginals, fit_joint_experts
from mirrormind.domains.retail.census_joint_pool import JointPoolState, issue_joint_pool
from mirrormind.domains.retail.census_port_learning import learn_modular_ports

HISTORY = tuple(product((-1, 1), repeat=2)) * 12


def test_expert_marginals_exact_original_and_lag_copy():
    history = ((1, 1),) * 24
    original, lag, family, recent = expert_marginals(history)
    assert original == learn_modular_ports(history, ((0, 1),), ()).positive
    assert lag == (F(24, 25),) * 2
    assert family == (F(24, 25),) * 2
    assert recent == ((F(24, 25) + F(12, 13)) / 2,) * 2


def test_joint_expert_composition_and_marginal_identity():
    laws = fit_joint_experts(HISTORY)
    issued = issue_joint_pool(JointPoolState("fixed_share"), laws)
    expected = expert_marginals(HISTORY[-24:])
    assert len(laws) == 4
    for law, positive in zip(laws, expected, strict=True):
        for a, p in enumerate(positive):
            assert sum(v for s, v in law if s[a] == 1) == pytest.approx(float(p), abs=1e-12)
    assert issued == issue_joint_pool(JointPoolState("fixed_share"), fit_joint_experts(HISTORY))
    assert not issued.forecast_eligible


@pytest.mark.parametrize("history", [(), HISTORY[:-1], ((1,) * 7,) * 48, ((True, 1),) * 48])
def test_joint_expert_rejects_invalid_history(history):
    with pytest.raises(ValueError):
        fit_joint_experts(history)


def test_joint_expert_no_future_input():
    a = HISTORY + ((1, 1),)
    b = HISTORY + ((-1, -1),)
    assert fit_joint_experts(a[:48]) == fit_joint_experts(b[:48])
    with pytest.raises(ValueError):
        fit_joint_experts(a)


def test_joint_experts_locked_six_axis_p3f_reference():
    from hashlib import sha256

    def draw(t, a):
        return sha256(f"p3b-v1:450111:{t}:{a}".encode()).digest()[0] % 4

    states = [tuple(1 if draw(0, a) < 2 else -1 for a in range(6))]
    for t in range(1, 48):
        prev = states[-1]
        flip = 1 if draw(t, 0) < 3 else -1
        states.append(tuple(prev[a] * prev[(a + 2) % 6] * flip for a in range(6)))
    laws = fit_joint_experts(tuple(states))
    expected = (
        "6373084108d30ba5f0283613ec0ecfca95f57145ecc8fc50e3f4dbf438b8c690",
        "d8a9dc669e9bb62e5d6b7c455e22c4366da62df7d006628a5b0385e3977c843d",
        "6634ea42aed25449e17984f5f860c25e9e1de00220dd674f038ea717c442ddf9",
        "d48db51b2ce76632bd8769023fe0d90f264d0836c11ab58be8cb23bf78569c19",
    )
    # Frozen isolated P3-F first issuance; compare all 256 masses at 9 decimals.
    digests = tuple(
        sha256(",".join(f"{v:.9f}" for _, v in law).encode()).hexdigest() for law in laws
    )
    assert digests == expected


@pytest.mark.parametrize("history", [1, 3.0, {0: (1, 1)}, None, "x", [(1, 1)] * 24, ()])
def test_expert_marginals_invalid_history_preserves_value_error(history):
    with pytest.raises(ValueError):
        expert_marginals(history)
