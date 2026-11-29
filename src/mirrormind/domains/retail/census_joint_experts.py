"""Opt-in P3 expert construction using existing exact dependence fitting."""

from __future__ import annotations

from collections import Counter
from fractions import Fraction as F
from itertools import combinations, pairwise, product
from math import prod

from mirrormind.domains.retail.census_joint_exact import fit_exact_joint_pmf
from mirrormind.domains.retail.census_joint_pool import JointLaw
from mirrormind.domains.retail.census_modular import History, State, _positive, _prepare, _validate
from mirrormind.domains.retail.census_shared_innovations import Positive
from mirrormind.domains.retail.census_structured_marginals import _beta_evidence

EXPERT_NAMES = ("original", "lag_copy", "family24", "family_recency")


def _signed(history: History, child: int, parents: State, query: State) -> tuple[F, F]:
    n = len(history) - 1
    matches = sum(prod(prev[p] for p in parents) == nxt[child] for prev, nxt in pairwise(history))
    probability = F(matches + 1, n + 2)
    if prod(query[p] for p in parents) == -1:
        probability = 1 - probability
    return _beta_evidence(n - matches, matches), probability


def _context(history: History, child: int, parents: State, query: State) -> tuple[F, F]:
    counts = Counter(
        (tuple(prev[p] for p in parents), nxt[child]) for prev, nxt in pairwise(history)
    )
    weight = prod(
        (
            _beta_evidence(counts[c, -1], counts[c, 1])
            for c in product((-1, 1), repeat=len(parents))
        ),
        start=F(1),
    )
    current = tuple(query[p] for p in parents)
    return weight, F(counts[current, 1] + 1, counts[current, -1] + counts[current, 1] + 2)


def _average(rows: tuple[tuple[F, F], ...]) -> F:
    return sum((w * q for w, q in rows), F()) / sum((w for w, _ in rows), F())


def _lag_copy(history: History, query: State) -> Positive:
    axes = range(len(history[0]))
    return tuple(_average(tuple(_signed(history, a, (p,), query) for p in axes)) for a in axes)


def _family(history: History, query: State) -> Positive:
    axes = range(len(history[0]))
    contexts = tuple(ps for n in (1, 2) for ps in combinations(axes, n))
    parity = tuple(ps for n in (1, 2, 3) for ps in combinations(axes, n))
    positives = []
    for a in axes:
        # Intercept, context and signed parity each receive one third prior mass.
        # A common factor of 1/3 cancels in the posterior ratio.
        rows = [_context(history, a, (), query)]
        for ps in contexts:
            w, q = _context(history, a, ps, query)
            rows.append((w / len(contexts), q))
        for ps in parity:
            w, q = _signed(history, a, ps, query)
            rows.append((w / len(parity), q))
        positives.append(_average(tuple(rows)))
    return tuple(positives)


def expert_marginals(history: History) -> tuple[Positive, ...]:
    """Fixed expert order and 24-state window; all axes are candidate parents."""
    if type(history) is not tuple or len(history) != 24:
        raise ValueError("24 observed states required")
    return expert_marginals_at(history, history[-1])


def expert_marginals_at(history: History, query: State) -> tuple[Positive, ...]:
    """Evaluate at a hypothetical state without changing observed training evidence."""
    if type(history) is not tuple or len(history) != 24 or type(history[0]) is not tuple:
        raise ValueError("24 observed states required")
    d = len(history[0])
    if not 2 <= d <= 6:
        raise ValueError("two to six axes required")
    modules = (tuple(range(d)),)
    _validate(history, modules, (), (0,), 1, False)
    if type(query) is not tuple or len(query) != d or any(
        type(x) is not int or x not in (-1, 1) for x in query
    ):
        raise ValueError("matching binary query state required")
    scope = (tuple(range(d)),) * d
    rows = _prepare(history, scope, tuple(range(d)), False)
    original = tuple(_positive(rows[a], query) for a in range(d))
    family = _family(history, query)
    recent = _family(history[-12:], query)
    return original, _lag_copy(history, query), family, tuple(
        (a + b) / 2 for a, b in zip(family, recent, strict=True)
    )


def fit_joint_experts(history: History) -> tuple[JointLaw, ...]:
    """Fit each expert from 48 observed states, with no next-target argument.

    Uses the existing exact partition-intensity learner, then converts the
    issued PMFs to float explicitly for the bounded joint pool.
    """
    if type(history) is not tuple or len(history) != 48 or type(history[0]) is not tuple:
        raise ValueError("48 observed states required")
    d = len(history[0])
    if not 2 <= d <= 6:
        raise ValueError("two to six axes required")
    _validate(history, (tuple(range(d)),), (), (0,), 1, False)
    windows = tuple(expert_marginals(history[t - 24 : t]) for t in range(24, 49))
    laws = []
    for column in zip(*windows, strict=True):
        pmf = fit_exact_joint_pmf(column[:-1], history[24:], column[-1])
        laws.append(tuple((s, float(v)) for s, v in pmf))
    return tuple(laws)
