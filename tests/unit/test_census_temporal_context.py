"""Independent sequential reference and frozen P6-C context fixtures."""

from dataclasses import FrozenInstanceError
from fractions import Fraction as F
from itertools import combinations, product
from math import comb, prod

import pytest

from mirrormind.domains.retail import census_temporal_context as tc

STATES = tuple(product((-1, 1), repeat=3))
CODES = (
    1, 7, 4, 7, 5, 7, 6, 7, 3, 7, 5, 1, 4, 7, 2, 6, 0, 7, 1, 2,
    0, 7, 0, 1, 0, 7, 0, 4, 2, 7, 1, 3, 0, 7, 0, 7, 4, 7, 2, 7,
    1, 7, 4, 7, 2, 3, 1, 7, 4, 5, 0, 7, 1, 7, 4, 7, 3, 7, 5, 7,
    6, 7, 3, 6, 5, 3, 6, 5, 3, 4, 7, 0, 5, 6, 7, 3, 7, 5, 7, 2,
    6, 0, 7, 0, 1, 0, 7, 0, 4, 0, 3, 6, 0, 0, 5, 6, 7, 3, 7, 5, 6,
)
HISTORY = tuple(STATES[x] for x in CODES)


def _reference(history, dictionary):
    coords = tuple(product(range(1, 5), range(3)))
    subsets = tuple(h for k in range(3 if dictionary == "pair" else 4)
                    for h in combinations(coords, k))
    priors = (F(1, 2), F(1, 4), F(1, 4)) if dictionary == "pair" else (
        F(1, 2), F(1, 4), F(1, 8), F(1, 8))
    means = []
    posts = []
    for axis in range(3):
        masses = []
        predictions = []
        for h in subsets:
            counts = {x: [1, 1] for x in product((-1, 1), repeat=len(h))}
            mass = priors[len(h)] / comb(12, len(h))
            for t in range(5, len(history)):
                x = tuple(history[t-lag][a] for lag, a in h)
                b = int(history[t][axis] == 1)
                mass *= F(counts[x][b], sum(counts[x]))
                counts[x][b] += 1
            x = tuple(history[len(history)-lag][a] for lag, a in h)
            masses.append(mass)
            predictions.append(F(counts[x][1], sum(counts[x])))
        total = sum(masses)
        post = tuple(m / total for m in masses)
        posts.append(post)
        means.append(sum(w * p for w, p in zip(post, predictions, strict=True)))
    pmf = tuple((s, prod(p if x == 1 else 1-p
                        for x, p in zip(s, means, strict=True))) for s in STATES)
    return pmf, tuple(posts)


@pytest.mark.parametrize("dictionary", ["pair", "triple"])
def test_exact_sequential_reference(dictionary):
    result = tc.fit_temporal_context(HISTORY[:13], dictionary=dictionary)
    pmf, posterior = _reference(HISTORY[:13], dictionary)
    assert result.pmf == pmf
    assert result.posterior == posterior
    assert result.targets == 8


@pytest.mark.parametrize(("dictionary", "count"), [("pair", 79), ("triple", 299)])
def test_prior_and_warmup(dictionary, count):
    result = tc.fit_temporal_context(HISTORY[:5], dictionary=dictionary)
    assert result.targets == 0
    assert result.pmf == tuple((s, F(1, 8)) for s in STATES)
    assert len(result.parents) == count == len(set(result.parents))
    for p in result.posterior:
        assert sum(p) == 1
        masses = tuple(sum(w for h, w in zip(result.parents, p, strict=True)
                           if len(h) == k) for k in range(3 if count == 79 else 4))
        assert masses == ((F(1, 2), F(1, 4), F(1, 4)) if count == 79 else
                          (F(1, 2), F(1, 4), F(1, 8), F(1, 8)))
    assert not (result.forecast_eligible or result.causal_identification
                or result.action_authorized)
    with pytest.raises(FrozenInstanceError):
        result.targets = 1


@pytest.mark.parametrize(("t", "dictionary", "pmf", "null"), [
    (29, "pair", (.025805990233554104, .08740304060206643, .07077776331485401,
                  .23971921498629686, .03509942455187554, .11887923700861744,
                  .09626674818275635, .32604858111997925), .17466707070483353),
    (29, "triple", (.026714969153792047, .08859051226425016, .06812203617751006,
                    .22590204191168856, .0385502151782461, .12783781597790567,
                    .09830141064005361, .32598099869655384), .1369654785427848),
    (101, "pair", (.005355401367793021, .010836560882487266, .047627966530376244,
                   .09637435620034286, .028075262956019927, .056809802929883364,
                   .24968580178554955, .5052348473475478), 4.6136933641531014e-7),
    (101, "triple", (.0027151714995678083, .02442249147624095, .014938841063729653,
                     .13437225552858462, .012672703746557342, .11398874777541253,
                     .06972506419859152, .6271647247113157), 9.72880572453984e-10),
])
def test_frozen_p6c_context_fixtures(t, dictionary, pmf, null):
    # P6-C selector, seed 630701, window96; frozen before native fitting.
    result = tc.fit_temporal_context(HISTORY[:t], dictionary=dictionary)
    assert tuple(float(p) for _, p in result.pmf) == pytest.approx(pmf, abs=1e-12, rel=0)
    assert float(result.posterior[0][0]) == pytest.approx(null, abs=1e-12, rel=0)
    assert result.targets == t-5
    assert sum(p for _, p in result.pmf) == 1
    assert min(p for _, p in result.pmf) > 0
    assert result == tc.fit_temporal_context(HISTORY[:t], dictionary=dictionary)


@pytest.mark.parametrize("dictionary", ["pair", "triple"])
def test_suffix_and_unused_first_warmup_state(dictionary):
    # At target 5, maximum lag4 uses state index1, never index0.
    h = HISTORY[-29:]
    result = tc.fit_temporal_context(h, dictionary=dictionary)
    assert result == tc.fit_temporal_context((STATES[7], *h[1:]), dictionary=dictionary)
    assert result.targets == 24
    assert (result.pmf, result.posterior) == _reference(h, dictionary)


@pytest.mark.parametrize("history", [
    (), HISTORY[:4], HISTORY + (STATES[0],), list(HISTORY[:5]),
    (*HISTORY[:4], [1, 1, 1]), (*HISTORY[:4], (True, 1, -1)),
    (*HISTORY[:4], (1., 1, -1)), (*HISTORY[:4], (0, 1, -1)),
    (*HISTORY[:4], (1, -1)), (*HISTORY[:4], (1, 1, 1, 1)),
])
def test_invalid_history_rejected_before_fit(history, monkeypatch):
    def fail(*args, **kwargs):
        raise AssertionError("fit called")
    monkeypatch.setattr(tc, "_fit_axis", fail)
    with pytest.raises(ValueError):
        tc.fit_temporal_context(history, dictionary="triple")


@pytest.mark.parametrize("dictionary", ["", "single", None, True])
def test_invalid_dictionary(dictionary):
    with pytest.raises(ValueError):
        tc.fit_temporal_context(HISTORY[:5], dictionary=dictionary)


def test_shared_binary_alias_identity():
    from mirrormind.core import binary_types as b
    from mirrormind.domains.retail import census_modular as m
    from mirrormind.domains.retail import census_temporal_context as c
    from mirrormind.domains.retail import census_temporal_functions as f
    from mirrormind.domains.retail import census_temporal_pool as p

    assert m.State is c.State is p.State is b.State
    assert m.History is c.History is f.History is p.History is b.History
    assert m.PMF is c.PMF is f.PMF is b.PMF
