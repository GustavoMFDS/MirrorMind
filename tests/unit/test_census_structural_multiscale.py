"""Chronological P5 multiscale regression."""

from dataclasses import FrozenInstanceError
from fractions import Fraction
from math import fsum

import pytest

from mirrormind.domains.retail.census_structural_multiscale import run_structural_multiscale
from mirrormind.domains.retail.census_structural_residual import STATES, fit_structural_residual
from tests.unit.test_census_structural_residual import CODES


@pytest.fixture(scope="module")
def frozen_run():
    return run_structural_multiscale(
        tuple(STATES[x] for x in CODES), dictionary="expanded", strategy="fixed_share"
    )


def test_frozen_p5e_issuances(frozen_run):
    fixtures = (
        (49, (.045705363178088, .054660607492833, .449817014664540, .449817014664540),
         (.076978428349225, .014060089558270, .462673905938203, .081276891134356,
          .044271796289635, .008391580519859, .263782949687836, .048564358522616)),
        (97, (.247849779827068, .278337689015867, .341008029528707, .132804501628359),
         (.123183586114417, .031064098641420, .028649209758641, .075009316602489,
          .030181131810111, .087811519774562, .060293403157071, .563807734141288)),
    )
    for t, weights, pmf in fixtures:
        row = frozen_run.steps[t-1]
        assert row.target_index == t
        assert row.weights == pytest.approx(weights, abs=1e-12, rel=0)
        assert tuple(p for _, p in row.pmf) == pytest.approx(pmf, abs=1e-12, rel=0)


def test_chronological_reference_and_suffixes(frozen_run):
    history = tuple(STATES[x] for x in CODES)
    weights = [Fraction(1, 4)] * 4
    for t, row in enumerate(frozen_run.steps, 1):
        assert row.weights == pytest.approx(tuple(map(float, weights)), abs=1e-12, rel=0)
        assert tuple(f.transitions for f in row.windows) == tuple(
            min(t-1, w) for w in (12, 24, 48, 96)
        )
        for i, (s, p) in enumerate(row.pmf):
            assert s == STATES[i]
            assert p == pytest.approx(float(sum(w*f.pmf[i][1] for w, f in
                                                zip(weights, row.windows, strict=True))), abs=1e-12)
        assert abs(fsum(p for _, p in row.pmf)-1) < 1e-12
        if t in (1, 13, 49, 97):
            for w, f in zip((12, 24, 48, 96), row.windows, strict=True):
                assert f == fit_structural_residual(
                    history[max(0, t-w-1):t], dictionary="expanded"
                )
        if t < len(history):
            assert row.observed == history[t]
            i = STATES.index(history[t])
            post = [w*f.pmf[i][1] for w, f in zip(weights, row.windows, strict=True)]
            total = sum(post)
            # Bound the independent rational recurrence's denominator between iterations.
            weights = [Fraction(float(Fraction(15, 16)*p/total+Fraction(1, 64))) for p in post]
        else:
            assert row.observed is None
    assert not (frozen_run.forecast_eligible or frozen_run.causal_identification
                or frozen_run.action_authorized)
    with pytest.raises(FrozenInstanceError):
        frozen_run.steps = ()


def test_prefix_mutation_and_equal_strategy():
    h = tuple(STATES[x] for x in CODES[:17])
    changed = h[:14] + (STATES[0], STATES[7], STATES[0])
    a = run_structural_multiscale(h, dictionary="parity", strategy="fixed_share")
    b = run_structural_multiscale(changed, dictionary="parity", strategy="fixed_share")
    for p, q in zip(a.steps[:14], b.steps[:14], strict=True):
        assert (p.pmf, p.windows, p.weights) == (q.pmf, q.windows, q.weights)
    e = run_structural_multiscale(h, dictionary="parity", strategy="equal")
    for row in e.steps:
        assert row.weights == (0.25,)*4
        assert all(p == pytest.approx(fsum(float(f.pmf[i][1])/4 for f in row.windows))
                   for i, (_, p) in enumerate(row.pmf))


def test_single_state_is_unscored_uniform():
    result = run_structural_multiscale((STATES[0],), dictionary="expanded", strategy="fixed_share")
    assert len(result.steps) == 1 and result.steps[0].observed is None
    assert result.steps[0].pmf == tuple((s, .125) for s in STATES)


@pytest.mark.parametrize("history", [(), (STATES[0],)*145, [STATES[0]],
                                     (STATES[0], (1, 1, True)), (STATES[0], (1, 1)),
                                     (STATES[0], [1, 1, 1])])
def test_invalid_history_rejected_before_fitting(history, monkeypatch):
    def fail(*args, **kwargs):
        pytest.fail("invalid full prefix reached fitter")
    monkeypatch.setattr(
        "mirrormind.domains.retail.census_structural_multiscale.fit_structural_residual", fail
    )
    with pytest.raises(ValueError):
        run_structural_multiscale(history, dictionary="expanded", strategy="fixed_share")


@pytest.mark.parametrize("dictionary,strategy", [("unknown", "equal"), ("expanded", "adaptive"),
                                               (True, "equal"), ("parity", None)])
def test_invalid_mode_rejected(dictionary, strategy):
    with pytest.raises(ValueError):
        run_structural_multiscale((STATES[0],), dictionary=dictionary, strategy=strategy)
