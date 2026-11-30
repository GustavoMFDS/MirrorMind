"""Independent sequential reference and frozen P6-C Boolean dictionaries."""

from dataclasses import FrozenInstanceError
from fractions import Fraction as F
from itertools import combinations, product
from math import comb, prod

import pytest
from test_census_temporal_context import HISTORY, STATES

from mirrormind.domains.retail import census_temporal_functions as tf

# Canonical truth tables in frozen pilot order, encoded least-significant bit first.
TABLE_CODES = (((0, 'constant'),), ((2, 'identity'),), ((6, 'parity'), (14, 'and'), (2, 'and'), (4, 'and'), (8, 'and')), ((150, 'parity'), (254, 'and'), (2, 'and'), (4, 'and'), (8, 'and'), (16, 'and'), (32, 'and'), (64, 'and'), (128, 'and'), (232, 'majority'), (212, 'majority'), (178, 'majority'), (142, 'majority'), (202, 'selector'), (172, 'selector'), (226, 'selector'), (184, 'selector'), (228, 'selector'), (216, 'selector')))

def _reference(history, dictionary):
    coords = tuple(product(range(1, 5), range(3)))
    priors = ((F(1, 2), F(1, 4), F(1, 4)) if dictionary == "pair"
              else (F(1, 2), F(1, 4), F(1, 8), F(1, 8)))
    hypotheses = [(h, code, family) for k in range(len(priors))
                  for h in combinations(coords, k) for code, family in TABLE_CODES[k]]
    means, posts = [], []
    for a in range(3):
        masses, predictions = [], []
        for h, code, _ in hypotheses:
            def bit(t, h=h, code=code):
                x = 0
                for lag, axis in h:
                    x = 2*x + int(history[t-lag][axis] == 1)
                return (code >> x) & 1

            mass = priors[len(h)] / (comb(12, len(h))*len(TABLE_CODES[len(h)]))
            yes = no = 1
            for t in range(5, len(history)):
                match = bit(t) == int(history[t][a] == 1)
                mass *= F(yes if match else no, yes+no)
                yes += int(match)
                no += int(not match)
            masses.append(mass)
            predictions.append(F(yes if bit(len(history)) else no, yes+no))
        total = sum(masses)
        post = tuple(m/total for m in masses)
        posts.append(post)
        means.append(sum(p*w for p, w in zip(predictions, post, strict=True)))
    return (tuple((s, prod(p if x == 1 else 1-p
                          for x, p in zip(s, means, strict=True))) for s in STATES),
            tuple(posts))


def test_frozen_dictionary_order_and_essential_inputs():
    actual = tuple(tuple((sum(v << i for i, v in enumerate(tab)), name)
                         for tab, name in group) for group in tf.FUNCTIONS)
    assert actual == TABLE_CODES
    assert tuple(map(len, actual)) == (1, 1, 5, 19)
    assert len(tf.PAIR_HYPOTHESES) == 343
    assert len(tf.HYPOTHESES) == len(set(tf.HYPOTHESES)) == 4523
    for k, group in enumerate(tf.FUNCTIONS):
        for table, _ in group:
            assert table[0] == 0
            assert all(any(table[i] != table[i ^ (1 << a)]
                           for i in range(2**k)) for a in range(k))


@pytest.mark.parametrize("dictionary", ["pair", "triple"])
def test_exact_sequential_function_reference(dictionary):
    h = HISTORY[:12]
    result = tf.fit_temporal_functions(h, dictionary=dictionary)
    assert (result.pmf, result.posterior) == _reference(h, dictionary)
    assert result.targets == 7


@pytest.mark.parametrize("dictionary", ["pair", "triple"])
def test_function_prior_and_immutability(dictionary):
    result = tf.fit_temporal_functions(HISTORY[:5], dictionary=dictionary)
    assert result.pmf == tuple((s, F(1, 8)) for s in STATES)
    assert result.targets == 0
    expected = ((F(1, 2), F(1, 4), F(1, 4)) if dictionary == "pair"
                else (F(1, 2), F(1, 4), F(1, 8), F(1, 8)))
    for post in result.posterior:
        assert tuple(sum(w for h, w in zip(result.hypotheses, post, strict=True)
                         if len(h.parents) == k) for k in range(len(expected))) == expected
    assert not (result.forecast_eligible or result.causal_identification
                or result.action_authorized)
    with pytest.raises(FrozenInstanceError):
        result.targets = 1


@pytest.mark.parametrize(("t", "dictionary", "pmf", "null", "last"), [
    (29, "pair", (.025772526474790922, .12154765544658114, .053824701966087,
                  .2538465266681595, .030871458173882933, .14559509192562017,
                  .06447357953412479, .30406845981075353),
     .1727206912264075, .0008652616465643805),
    (29, "triple", (.014776140606843355, .0689098953635966, .0333475443102872,
                    .15551935043109416, .03943769803452729, .18392134436523677,
                    .08900499918720539, .4150830277012093),
     .0697206473496925, 3.108222014321004e-05),
    (101, "pair", (.008815734617815105, .027529906115795078, .038714048511401,
                   .12089680180791927, .036172489913281744, .11295998512418882,
                   .15885046340335776, .49606057050624114),
     3.989057583188813e-07, 2.3262454520488535e-06),
    (101, "triple", (.0007651378331820748, .00756629983181285, .00860779631146377,
                     .08512083046899765, .006731798773113967, .066569454176617,
                     .07573269826135721, .7489059843434555),
     1.267611723211222e-11, 1.1167011765482401e-16),
])
def test_frozen_p6c_function_fixtures(t, dictionary, pmf, null, last):
    result = tf.fit_temporal_functions(HISTORY[:t], dictionary=dictionary)
    assert tuple(float(p) for _, p in result.pmf) == pytest.approx(pmf, abs=1e-12, rel=0)
    assert float(result.posterior[0][0]) == pytest.approx(null, rel=1e-10, abs=0)
    assert float(result.posterior[1][-1]) == pytest.approx(last, rel=1e-10, abs=0)
    assert result.targets == t-5
    assert min(p for _, p in result.pmf) > 0
    assert sum(p for _, p in result.pmf) == 1
    assert all(min(p) > 0 and sum(p) == 1 for p in result.posterior)


@pytest.mark.parametrize("dictionary", ["pair", "triple"])
def test_function_suffix_and_warmup(dictionary):
    h = HISTORY[-29:]
    result = tf.fit_temporal_functions(h, dictionary=dictionary)
    assert result == tf.fit_temporal_functions((STATES[7], *h[1:]), dictionary=dictionary)
    assert result.targets == 24


@pytest.mark.parametrize("history", [
    (), HISTORY[:4], HISTORY + (STATES[0],), list(HISTORY[:5]),
    (*HISTORY[:4], [1, 1, 1]), (*HISTORY[:4], (True, 1, -1)),
    (*HISTORY[:4], (1., 1, -1)), (*HISTORY[:4], (0, 1, -1)),
    (*HISTORY[:4], (1, -1)), (*HISTORY[:4], (1, 1, 1, 1)),
])
def test_invalid_function_history_before_fit(history, monkeypatch):
    def fail(*args, **kwargs):
        raise AssertionError("fit called")
    monkeypatch.setattr(tf, "_features", fail)
    with pytest.raises(ValueError):
        tf.fit_temporal_functions(history, dictionary="triple")


@pytest.mark.parametrize("dictionary", ["", "single", None, True])
def test_invalid_function_dictionary(dictionary):
    with pytest.raises(ValueError):
        tf.fit_temporal_functions(HISTORY[:5], dictionary=dictionary)


@pytest.mark.parametrize("dictionary", ("pair", "triple"))
@pytest.mark.parametrize("n", (5, 6, 29, 53, 101))
def test_grouped_law_matches_full_exact_posterior(dictionary, n):
    from test_census_temporal_context import HISTORY

    from mirrormind.domains.retail.census_temporal_context import (
        PAIR,
        TRIPLE,
        _prepare_history,
    )

    h = HISTORY[:n]
    prepared = _prepare_history(h, PAIR if dictionary == "pair" else TRIPLE)
    full = tf.fit_temporal_functions(h, dictionary=dictionary)
    assert tf._predict_prepared_functions(prepared, dictionary) == full.pmf
    assert all(sum(p) == 1 for p in full.posterior)


def test_grouped_mean_exact_and_invalid_inputs():
    from fractions import Fraction

    ds = [2, 3, 2, 7, 3]
    ns = [1, 2, 3, 4, 5]
    reference = sum(Fraction(m, d) for d, m in zip(ds, ns, strict=True))
    reference /= 7 * sum(Fraction(1, d) for d in ds)
    assert tf._grouped_mean(ds, ns, 5) == reference
    for den, num in (([], []), ([0], [1]), ([1], [0]), ([1], [7])):
        with pytest.raises(ArithmeticError):
            tf._grouped_mean(den, num, 5)
    with pytest.raises(ValueError):
        tf._grouped_mean([1, 2], [1], 5)
