"""Chronological pooling reference and frozen P6-C complete laws."""

from dataclasses import FrozenInstanceError
from fractions import Fraction as F

import pytest
from test_census_temporal_context import HISTORY, STATES

from mirrormind.domains.retail import census_temporal_pool as tp
from mirrormind.domains.retail.census_temporal_context import fit_temporal_context
from mirrormind.domains.retail.census_temporal_functions import fit_temporal_functions

# Selector seed 630701, P6-C frozen before native validation.
FIXTURES = {29: ((0.025805990233554104, 0.08740304060206643, 0.07077776331485401, 0.23971921498629684, 0.03509942455187554, 0.11887923700861744, 0.09626674818275634, 0.32604858111997925), (0.014776140606843357, 0.06890989536359661, 0.0333475443102872, 0.1555193504310942, 0.03943769803452729, 0.18392134436523677, 0.0890049991872054, 0.41508302770120936), (0.026714969153792054, 0.08859051226425016, 0.06812203617751007, 0.22590204191168858, 0.038550215178246104, 0.1278378159779057, 0.09830141064005363, 0.3259809986965539), (0.019213436041937107, 0.07628233601491949, 0.04725730975683008, 0.18524057381446224, 0.038454270996040936, 0.16061945768241892, 0.09221370814103222, 0.38071890755235926)), 49: ((0.03696015507754301, 0.053891617695186037, 0.07135201437617188, 0.10014627669931464, 0.10415538656579179, 0.14942882380390804, 0.20417459467244703, 0.27989113110963765), (0.00536389846570812, 0.06132157666658449, 0.005734948874887533, 0.02409087252858376, 0.05021066365968879, 0.6190940164172848, 0.028436076584791373, 0.20574794680247113), (0.026242660472348876, 0.0692101690236088, 0.04333053032744148, 0.10654504023493738, 0.08103837757883003, 0.2119220867477817, 0.13476853921594356, 0.326942596399108), (0.008019329961774886, 0.06142464500807161, 0.01092192628562896, 0.032312951967670395, 0.05447039564856106, 0.5741186592566978, 0.04264879791063459, 0.21608329396096074)), 97: ((0.08041362338039247, 0.14223847315834964, 0.12399391554817274, 0.29165602738697977, 0.05777503481014687, 0.08873011488975134, 0.07864456277114308, 0.13654824805506416), (0.02842998756141179, 0.08405691840589159, 0.09133085285942621, 0.5991165116999998, 0.019417093851681822, 0.03183124262641956, 0.03450877734054764, 0.11130861565462162), (0.02006311203264291, 0.12689335176845762, 0.06133596238054006, 0.5415441224374025, 0.009871278467013935, 0.043924958042596524, 0.023802800730106807, 0.17256441414123952), (0.030981588438413133, 0.10239428534542389, 0.0855974931552943, 0.5522738044137105, 0.020299819218385327, 0.04092685954704743, 0.03560683308812709, 0.13191931679359822))}

def _mix(weights, laws):
    return tuple(sum(w*p for w, p in zip(weights, row, strict=True))
                 for row in zip(*laws, strict=True))


def _update(weights, likelihoods):
    v = tuple(w*p for w, p in zip(weights, likelihoods, strict=True))
    return tuple(F(15, 16)*x/sum(v)+F(1, 48) for x in v)


def _values(law):
    return tuple(p for _, p in law)


def test_rational_pool_recurrence_and_suffixes():
    h = HISTORY[:14]
    result = tp.run_temporal_pool(h)
    weights = [(F(1, 3),)*3 for _ in range(3)]
    pool = (F(1, 3),)*3
    assert len(result.steps) == len(h)-4
    for step in result.steps:
        t = step.target_index
        assert step.pool_weights == pytest.approx(tuple(map(float, pool)), abs=1e-12)
        fits = []
        for w in tp.WINDOWS:
            suffix = h[max(0,t-w-5):t]
            fits.append(tuple(_values(x.pmf) for x in (
                fit_temporal_context(suffix, dictionary="pair"),
                fit_temporal_functions(suffix, dictionary="triple"),
                fit_temporal_context(suffix, dictionary="triple"),
            )))
        groups = tuple(zip(*fits, strict=True))
        for a, group in enumerate(groups):
            assert step.window_weights[a] == pytest.approx(tuple(map(float, weights[a])), abs=1e-12)
            for actual, exact in zip(step.window_laws[a], group, strict=True):
                assert _values(actual) == pytest.approx(tuple(map(float, exact)), abs=1e-12, rel=0)
        experts = tuple(_mix(w, g) for w, g in zip(weights, groups, strict=True))
        for actual, expected in zip(step.laws, experts+(_mix(pool, experts),), strict=True):
            assert tuple(s for s, _ in actual) == STATES
            assert _values(actual) == pytest.approx(tuple(map(float, expected)), abs=1e-12, rel=0)
        if t < len(h):
            assert step.observed == h[t]
            y = STATES.index(h[t])
            weights = [_update(w, tuple(l[y] for l in g))
                       for w, g in zip(weights, groups, strict=True)]
            pool = _update(pool, tuple(l[y] for l in experts))
        else:
            assert step.observed is None


def test_frozen_p6c_pool_issuances():
    result = tp.run_temporal_pool(HISTORY[:97])
    for t, expected in FIXTURES.items():
        step = result.steps[t-5]
        for law, reference in zip(step.laws, expected, strict=True):
            assert _values(law) == pytest.approx(reference, abs=1e-12, rel=0)
    assert result.steps[-1].observed is None
    for step in result.steps:
        for law in step.laws:
            assert min(_values(law)) > 0
            assert sum(_values(law)) == pytest.approx(1, abs=1e-12, rel=0)
    # At t97 there are three distinct suffixes, no future target.
    step = result.steps[-1]
    for j,w in enumerate(tp.WINDOWS):
        suffix = HISTORY[:97][-w-5:]
        assert _values(step.window_laws[0][j]) == pytest.approx(
            tuple(map(float,_values(fit_temporal_context(suffix,dictionary="pair").pmf))), abs=1e-12,rel=0)


def test_future_mutation_and_final_issuance():
    h = HISTORY[:13]
    changed = h[:9]+tuple(STATES[(STATES.index(s)+1)%8] for s in h[9:])
    a,b = tp.run_temporal_pool(h),tp.run_temporal_pool(changed)
    assert a.steps[:4] == b.steps[:4]
    x,y = a.steps[4],b.steps[4]
    assert x.observed != y.observed
    assert (x.laws,x.window_laws,x.window_weights,x.pool_weights) == (
        y.laws,y.window_laws,y.window_weights,y.pool_weights)
    final = tp.run_temporal_pool(h[:9]).steps[-1]
    assert final.observed is None
    assert final.laws == x.laws and final.pool_weights == x.pool_weights


def test_warmup_and_immutable_scope():
    r = tp.run_temporal_pool(HISTORY[:5])
    assert len(r.steps) == 1
    assert r.steps[0].target_index == 5 and r.steps[0].observed is None
    assert all(_values(law) == pytest.approx((.125,)*8) for law in r.steps[0].laws)
    assert not (r.forecast_eligible or r.causal_identification or r.action_authorized)
    with pytest.raises(FrozenInstanceError):
        r.steps[0].target_index = 7


@pytest.mark.parametrize("history", [
    (), HISTORY[:4], HISTORY + (STATES[0],)*44, list(HISTORY[:5]),
    (*HISTORY[:4], [1, 1, 1]), (*HISTORY[:4], (True, 1, -1)),
    (*HISTORY[:4], (1., 1, -1)), (*HISTORY[:4], (0, 1, -1)),
    (*HISTORY[:4], (1, -1)), (*HISTORY[:4], (1, 1, 1, 1)),
])
def test_invalid_history_before_pool_fit(history, monkeypatch):
    def fail(*args, **kwargs):
        raise AssertionError("fit called")
    monkeypatch.setattr(tp, "_window_laws", fail)
    with pytest.raises(ValueError):
        tp.run_temporal_pool(history)


def test_window_cap_and_suffix_deduplication(monkeypatch):
    class Fit:
        pmf = tuple((s,F(1,8)) for s in STATES)

    calls = []
    preparations = []
    original = tp._prepare_window

    def prepare(rows, n, here):
        value = original(rows, n, here)
        preparations.append((n + 5, value))
        return value

    def fit(prepared, *, dictionary):
        assert prepared is preparations[-1][1]
        calls.append((prepared.n + 5, dictionary))
        return Fit()

    monkeypatch.setattr(tp, "_prepare_window", prepare)
    monkeypatch.setattr(tp, "_fit_prepared_context", fit)
    monkeypatch.setattr(tp, "_predict_prepared_functions",
                        lambda prepared, *, dictionary: fit(prepared, dictionary=dictionary).pmf)
    h = HISTORY+(STATES[0],)*43
    r = tp.run_temporal_pool(h)
    assert len(r.steps)==140 and r.steps[-1].target_index==144
    assert r.steps[-1].observed is None
    assert len(calls) == sum(3*len({min(t,w+5) for w in tp.WINDOWS})
                             for t in range(5,145))
    assert max(n for n,_ in calls)==101
    assert len(preparations) == 346


@pytest.mark.parametrize("kind", ("mixed", "constant", "alternating"))
def test_rolling_preparation_matches_every_batch_window(kind):
    from mirrormind.domains.retail.census_temporal_context import (
        TRIPLE,
        _context,
        _features,
        _prepare_history,
    )

    if kind == "mixed":
        h = (HISTORY * 2)[:144]
    elif kind == "constant":
        h = (STATES[7],) * 144
    else:
        h = (STATES[0], STATES[7]) * 72
    rows = tp._RollingRows()
    for t in range(tp.WARMUP, len(h) + 1):
        current = _features(h, t)
        here = tuple(_context(current, p) for p in TRIPLE)
        assert rows.n == min(t - tp.WARMUP, 96)
        assert all(0 <= m < (1 << rows.n) for m in rows.masks + rows.targets)
        for window in tp.WINDOWS:
            n = min(rows.n, window)
            suffix = h[t - n - tp.WARMUP:t]
            assert tp._prepare_window(rows, n, here) == _prepare_history(suffix, TRIPLE)
        if t < len(h):
            rows = rows.observe(current, h[t])
