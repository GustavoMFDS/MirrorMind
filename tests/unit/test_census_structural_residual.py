"""P5-INT-01 independent exact reference and frozen-prototype regression."""

from fractions import Fraction as F
from itertools import combinations, pairwise, product

import pytest

from mirrormind.domains.retail.census_structural_residual import fit_structural_residual

STATES = tuple(product((-1, 1), repeat=3))


def _reference(codes, dictionary):
    # Direct sequential conjugate updating, not integer-scaled batch evidence.
    functions = [lambda x, m=m: (x & m).bit_count() % 2 for m in range(8)]
    functions += [lambda x, a=a, b=b: int(bool(x & a) and bool(x & b))
                  for a, b in combinations((4, 2, 1), 2)]
    functions += [lambda x: int(x.bit_count() >= 2)]
    masses = [F(0)] * 8
    joint = nonlinear = total = F(0)
    for ms in product(range(8 if dictionary == "parity" else 12), repeat=3):
        def mapping(x, ms=ms):
            return sum(functions[m](x) << (2-a) for a, m in enumerate(ms))

        ext = max(ms) >= 8
        prior = F(1, 512) if dictionary == "parity" else F(1, 2432 if ext else 1024)
        c = [0] * 8
        ones = [0] * 3
        j = f = prior / 2
        n = 0
        for x, y in pairwise(codes):
            e = mapping(x) ^ y
            j *= F(8*c[e]+1, 8*(n+1))
            for a in range(3):
                bit = (e >> (2-a)) & 1
                f *= F((ones[a] if bit else n-ones[a])+1, n+2)
                ones[a] += bit
            c[e] += 1
            n += 1
        total += j + f
        joint += j
        if ext:
            nonlinear += j + f
        for y in range(8):
            e = mapping(codes[-1]) ^ y
            q = f
            for a in range(3):
                q *= F((ones[a] if e & (4 >> a) else n-ones[a])+1, n+2)
            masses[y] += j*F(8*c[e]+1, 8*(n+1)) + q
    return tuple(m/total for m in masses), joint/total, nonlinear/total


@pytest.mark.parametrize("dictionary", ["parity", "expanded"])
def test_exact_sequential_reference(dictionary):
    codes = (0, 7, 3, 2, 5, 1)
    fit = fit_structural_residual(tuple(STATES[x] for x in codes), dictionary=dictionary)
    p, j, nonlinear = _reference(codes, dictionary)
    assert fit.pmf == tuple(zip(STATES, p, strict=True))
    assert fit.joint_residual_mass == j and fit.nonlinear_map_mass == nonlinear
    assert fit.transitions == 5
    assert not (fit.forecast_eligible or fit.causal_identification or fit.action_authorized)


@pytest.mark.parametrize("dictionary,nonlinear", [("parity", F(0)), ("expanded", F(1, 2))])
def test_prior_without_transitions(dictionary, nonlinear):
    fit = fit_structural_residual((STATES[7],), dictionary=dictionary)
    assert fit.pmf == tuple((s, F(1, 8)) for s in STATES)
    assert fit.joint_residual_mass == F(1, 2)
    assert fit.nonlinear_map_mass == nonlinear


CODES = (
    2, 3, 7, 3, 5, 4, 2, 3, 3, 7, 5, 2, 3, 3, 2, 7, 5, 6, 1, 0, 0, 0, 4, 2, 2,
    7, 5, 6, 1, 2, 3, 3, 7, 6, 5, 7, 5, 3, 7, 5, 4, 2, 3, 3, 3, 6, 1, 0, 4,
    3, 3, 7, 5, 6, 0, 0, 7, 0, 7, 7, 7, 3, 6, 2, 5, 4, 0, 0, 0, 2, 7, 0, 0,
    0, 0, 0, 7, 7, 7, 7, 7, 7, 7, 7, 7, 7, 0, 0, 0, 0, 0, 4, 0, 0, 1, 7, 7,
)


@pytest.mark.parametrize("dictionary,length,expected", [
    ("parity", 25, (.010062090778326, .075622812679817, .058986235979459,
                    .435484147926439, .007318950690926, .061760402748829,
                    .038014718960075, .312750640236128)),
    ("expanded", 49, (.077124393639956, .012602850849085, .474458311605660,
                      .077197817390013, .043253947325932, .007031398861262,
                      .265192855943187, .043138424384905)),
    ("expanded", 97, (.036951629069418, .150653849669359, .020294525627238,
                      .084844109230837, .087534584157041, .364472153061070,
                      .049066054619114, .206183094565923)),
])
def test_frozen_p5e_fixture(dictionary, length, expected):
    history = tuple(STATES[x] for x in CODES[:length])
    fit = fit_structural_residual(history, dictionary=dictionary)
    assert fit.transitions == length - 1
    assert sum(p for _, p in fit.pmf) == 1
    assert all(p > 0 for _, p in fit.pmf)
    assert tuple(float(p) for _, p in fit.pmf) == pytest.approx(expected, abs=1e-12, rel=0)
    assert fit == fit_structural_residual(history, dictionary=dictionary)


@pytest.mark.parametrize("history", [
    (), (STATES[0],)*98, [STATES[0]], ([1, 1, 1],), ((1, 1),),
    ((1, 1, True),), ((1, 1, 0),), ((1, 1, 1.0),), (None,),
])
def test_invalid_history_rejected(history):
    with pytest.raises(ValueError):
        fit_structural_residual(history, dictionary="expanded")


@pytest.mark.parametrize("dictionary", [None, True, "unknown", "Expanded"])
def test_invalid_dictionary_rejected(dictionary):
    with pytest.raises(ValueError):
        fit_structural_residual((STATES[0],), dictionary=dictionary)
