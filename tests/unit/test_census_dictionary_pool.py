"""Independent chronology and frozen P5-F dictionary pool regression."""

from fractions import Fraction as F
from itertools import pairwise
from math import fsum, prod

import pytest

from mirrormind.domains.retail.census_dictionary_pool import (
    _generic_laws,
    run_dictionary_pool,
)
from mirrormind.domains.retail.census_structural_residual import STATES

CODES = (
    7, 1, 4, 6, 3, 7, 5, 3, 6, 0, 0, 0, 5, 2, 2, 7, 5, 6, 1, 4, 2, 5, 6, 1, 4,
    2, 7, 5, 6, 1, 4, 2, 3, 7, 5, 7, 1, 4, 2, 3, 6, 1, 0, 6, 4, 6, 0, 0, 4,
    6, 1, 4, 0, 4, 2, 7, 1, 4, 2, 3, 7, 4, 2, 3, 6, 5, 3, 6, 5, 3, 7, 7, 7,
    7, 0, 0, 7, 7, 7, 7, 7, 7, 7, 6, 5, 3, 6, 5, 3, 6, 5, 4, 2, 1, 4, 2, 1, 3,
)


@pytest.fixture(scope="module")
def result():
    return run_dictionary_pool(tuple(STATES[x] for x in CODES))


def test_frozen_p5f_issuances(result):
    # Frozen pilot seed 561101: all seven complete laws at target 97.
    expected = (
        (.179842700076360,.072471047912763,.054264936225118,.017840713729986,
         .403978293886677,.128685924130803,.097955093961503,.044961290076792),
        (.184722291714159,.066937503315328,.052700822386686,.030504313571604,
         .399443842297303,.122290777819126,.096258441564186,.047142007331610),
        (.072510539588962,.052173626485333,.052173626485333,.048011594178791,
         .594220893310302,.064621476563558,.064621476563558,.051666766824163),
        (.145691843793160,.063860725904474,.053046461699045,.032118873826794,
         .465881009831427,.105199392837829,.086278337363082,.047923354744188),
        (.180027958161608,.070457034226117,.053741967103465,.022243017263180,
         .404955739933950,.125842514079958,.096993206722797,.045738562508926),
        (.100779307598567,.056697545418560,.052513199121296,.041852101016199,
         .544639270665395,.080309598468872,.072991841975080,.050217135736030),
        (.109488136134924,.058138231301707,.052629888202217,.039852377954780,
         .529334592523024,.085210420788282,.075593899482186,.049752453612881),
    )
    row = result.steps[96]
    for law, fixture in zip(row.laws, expected, strict=True):
        assert tuple(v for _, v in law) == pytest.approx(fixture, abs=1e-12, rel=0)
    assert row.hazard_weights == pytest.approx(
        (.035745200523983,.134078146263312,.253705213563975,.576471439648731),
        abs=1e-12, rel=0,
    )
    assert tuple(v for _, v in result.steps[48].laws[-1]) == pytest.approx(
        (.047546438112145,.013584970908966,.448450833334767,.117630309570888,
         .031482892042346,.009685146566958,.259406728496510,.072212680967427),
        abs=1e-12, rel=0,
    )


def _generic_reference(history):
    j, f = [], []
    for w in (12, 24, 48, 96):
        targets = [y for x, y in list(pairwise(history))[-w:] if x == history[-1]]
        n = len(targets)
        j.append(tuple(F(targets.count(s)*8+1, 8*(n+1)) for s in STATES))
        f.append(tuple(prod(F(1+sum(y[a] == s[a] for y in targets), n+2)
                            for a in range(3)) for s in STATES))
    return j + f


def test_independent_rational_pool(result):
    h = tuple(STATES[x] for x in CODES)
    c = [F(1,3)]*3
    fixed = c.copy()
    hp = [c.copy() for _ in range(4)]
    hw = [F(1,4)]*4
    gw = [F(1,8)]*8
    def mix(w, laws):
        return tuple(sum(x*y for x,y in zip(w, row, strict=True)) for row in zip(*laws))
    def update(w, lik, share=F(0)):
        z = [a*b for a,b in zip(w,lik,strict=True)]
        total = sum(z)
        return [F(float((1-share)*v/total+share/len(w))) for v in z]
    for t,row in enumerate(result.steps,1):
        g = _generic_reference(h[:t])
        experts = [tuple(F(v) for _,v in law) for law in row.laws[:2]] + [mix(gw,g)]
        pri = [[(1-hz)*v+hz/3 for v in w] for hz,w in
               zip((F(0),F(1,64),F(1,16),F(1,4)),hp,strict=True)]
        q = [mix(w,experts) for w in pri]
        expected = experts+[mix([F(1,3)]*3,experts),mix(c,experts),
                            mix(fixed,experts),mix(hw,q)]
        for law,ref in zip(row.laws,expected,strict=True):
            assert tuple(s for s,_ in law) == STATES
            assert all(v>0 for _,v in law)
            assert abs(fsum(v for _,v in law)-1)<1e-12
            assert tuple(v for _,v in law)==pytest.approx(tuple(map(float,ref)),abs=1e-12,rel=0)
        for actual,ref in ((row.generic_weights,gw),(row.cumulative_weights,c),
                           (row.fixed_share_weights,fixed),(row.hazard_weights,hw)):
            assert actual==pytest.approx(tuple(map(float,ref)),abs=1e-12,rel=0)
        for actual,ref in zip(row.hazard_family_priors,pri,strict=True):
            assert actual==pytest.approx(tuple(map(float,ref)),abs=1e-12,rel=0)
        assert row.target_index==t
        if t<len(h):
            assert row.observed==h[t]
            i=STATES.index(h[t]);lik=[v[i] for v in experts]
            c=update(c,lik);fixed=update(fixed,lik,F(1,16))
            hp=[update(w,lik) for w in pri];hw=update(hw,[v[i] for v in q])
            gw=update(gw,[v[i] for v in g],F(1,16))
        else:
            assert row.observed is None
    assert not (result.forecast_eligible or result.causal_identification or result.action_authorized)


def test_generic_suffix_cap():
    h=tuple(STATES[(i*i+3*i+1)%8] for i in range(144))
    for t in (1,13,25,49,97,144):
        for a,b in zip(_generic_laws(h[:t]),_generic_reference(h[:t]),strict=True):
            assert a==pytest.approx(tuple(map(float,b)),abs=1e-12,rel=0)


def test_future_mutation():
    h=tuple(STATES[x] for x in CODES[:16])
    a=run_dictionary_pool(h)
    b=run_dictionary_pool(h[:12]+tuple(STATES[(x+1)%8] for x in CODES[12:16]))
    assert a.steps[:11]==b.steps[:11]
    assert a.steps[11].laws==b.steps[11].laws
    assert a.steps[11].hazard_weights==b.steps[11].hazard_weights


def test_single_state_uniform():
    r=run_dictionary_pool((STATES[0],))
    assert r.steps[0].observed is None
    for law in r.steps[0].laws:
        assert tuple(v for _,v in law)==pytest.approx((.125,)*8)


@pytest.mark.parametrize("history",[(),(STATES[0],)*145,[STATES[0]],
                                    (STATES[0],(1,1,True)),(STATES[0],(1,1)),
                                    (STATES[0],[1,1,1])])
def test_rejects_full_invalid_prefix_before_fit(history,monkeypatch):
    def fail(*args,**kwargs):
        pytest.fail("invalid history reached structural learner")
    monkeypatch.setattr("mirrormind.domains.retail.census_dictionary_pool.run_structural_multiscale",fail)
    with pytest.raises(ValueError):
        run_dictionary_pool(history)
