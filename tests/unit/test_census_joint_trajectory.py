"""Bounded frozen trajectory contracts and independent projection oracles."""

from itertools import product
from math import fsum

import pytest

from mirrormind.domains.retail.census_joint_experts import expert_marginals, expert_marginals_at
from mirrormind.domains.retail.census_joint_sequence import run_joint_sequence
from mirrormind.domains.retail.census_joint_trajectory import SEMANTICS, predict_frozen_joint

H = tuple(product((-1, 1), repeat=2)) * 12


def test_hypothetical_query_keeps_training_counts():
    h = ((1, 1),) * 24
    assert expert_marginals_at(h, h[-1]) == expert_marginals(h)
    assert expert_marginals_at(h, (-1, -1))[1] == tuple(1 - p for p in expert_marginals(h)[1])
    assert expert_marginals(h) == expert_marginals_at(h, h[-1])
    with pytest.raises(ValueError):
        expert_marginals_at(h, (True, 1))


@pytest.mark.parametrize("semantics", SEMANTICS)
def test_trajectory_h1_matches_p3(semantics):
    history = H + ((1, -1),)
    result = predict_frozen_joint(history, (1, 0), 1, strategy="fixed_share", semantics=semantics)
    issued = run_joint_sequence(history).steps[-1].pools[2]
    assert result.updates == 1 and result.weights == issued.state.weights
    assert tuple(s for s, _ in result.terminal) == tuple(s for s, _ in issued.pmf)
    assert tuple(p for _, p in result.terminal) == pytest.approx(
        tuple(p for _, p in issued.pmf), abs=1e-12, rel=0
    )
    assert not result.forecast_eligible and not result.action_authorized and not result.causal_identification


def test_frozen_trajectory_projections_and_distinct_semantics():
    results = [predict_frozen_joint(H, (1, 0), 3, strategy="equal", semantics=s) for s in SEMANTICS]
    for r in results:
        assert len(r.paths) == 64
        assert len(r.cumulative) == 16
        assert fsum(p for _, p in r.paths) == pytest.approx(1, abs=1e-12)
        for s, q in r.terminal:
            assert q == pytest.approx(fsum(p for path, p in r.paths if path[-1] == s), abs=1e-12)
        for s, q in r.cumulative:
            assert q == pytest.approx(fsum(p for path, p in r.paths if
                tuple(sum(x[a] for x in path) for a in (1, 0)) == s), abs=1e-12)
    assert results[0].paths != results[1].paths != results[2].paths
    assert results[2] == predict_frozen_joint(H, (1, 0), 3, strategy="equal", semantics="full_persistent")


@pytest.mark.parametrize("h,axes,horizon,strategy,semantics", [
    (H[:-1], (0,), 1, "equal", "redrawn"),
    (H, (0, 0), 1, "equal", "redrawn"),
    (H, (True,), 1, "equal", "redrawn"),
    (H, (0,), 6, "equal", "redrawn"),
    (H, (0,), True, "equal", "redrawn"),
    (H, (0,), 1, "auto", "redrawn"),
    (H, (0,), 1, "equal", "auto"),
    (((1, 1, 1, 1),) * 48, (0,), 1, "equal", "redrawn"),
])
def test_trajectory_rejects_before_fitting(h, axes, horizon, strategy, semantics, monkeypatch):
    def forbidden(_):
        pytest.fail("invalid configuration must not fit")
    monkeypatch.setattr("mirrormind.domains.retail.census_joint_trajectory.run_joint_sequence", forbidden)
    with pytest.raises(ValueError):
        predict_frozen_joint(h, axes, horizon, strategy=strategy, semantics=semantics)


def test_frozen_trajectory_locked_p4b_h5_reference():
    from collections import defaultdict
    from hashlib import sha256
    from math import log, prod

    seed = 470021
    states = [tuple(1 if sha256(f"p4a-v1:{seed}:0:{a}".encode()).digest()[0] % 4 < 2
                    else -1 for a in range(3))]
    for t in range(1, 69):
        prev = states[-1]
        flip = 1 if sha256(f"p4a-v1:{seed}:{t}:0".encode()).digest()[0] % 4 < 3 else -1
        states.append(tuple(prev[(a - 1) % 3] * flip for a in range(3)))
    history = tuple(states[:64])
    observed = tuple(states[64:69])
    true_path = {}
    true_terminal = defaultdict(float)
    true_cumulative = defaultdict(float)
    for signs in product((-1, 1), repeat=5):
        prev = history[-1]
        path = []
        for flip in signs:
            prev = tuple(prev[(a - 1) % 3] * flip for a in range(3))
            path.append(prev)
        probability = prod(0.75 if flip == 1 else 0.25 for flip in signs)
        true_path[tuple(path)] = probability
        true_terminal[path[-1]] += probability
        true_cumulative[tuple(sum(s[a] for s in path) for a in (0, 2))] += probability
    expected = (
        (0.06665021120628, 0.32032360906074, 0.12419559100812, 7.12415196982707),
        (0.06725921298087, 0.32354186685090, 0.12809132896945, 7.98627332469391),
        (0.06725046896643, 0.32354881142139, 0.12818068545907, 8.00476316037474),
    )
    for semantics, reference in zip(SEMANTICS, expected, strict=True):
        result = predict_frozen_joint(history, (0, 2), 5, strategy="fixed_share", semantics=semantics)
        assert result.updates == 16 and len(result.paths) == 32768
        scores = tuple(
            fsum((v - truth.get(s, 0)) ** 2 for s, v in law)
            for law, truth in zip(
                (result.paths, result.terminal, result.cumulative),
                (true_path, true_terminal, true_cumulative), strict=True
            )
        )
        scores += (-log(dict(result.paths)[observed]),)
        assert scores == pytest.approx(reference, abs=1e-12, rel=0)
