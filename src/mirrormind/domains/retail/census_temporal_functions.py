"""Exact bounded synthetic Boolean temporal functions (P6-C)."""

from dataclasses import dataclass
from fractions import Fraction
from itertools import product
from math import comb, lcm, prod

from mirrormind.domains.retail.census_modular import PMF, History
from mirrormind.domains.retail.census_structural_residual import STATES
from mirrormind.domains.retail.census_temporal_context import (
    PAIR,
    TRIPLE,
    WARMUP,
    ParentSet,
    Posterior,
    _context,
    _features,
    _prior_denominator,
    _validate,
)


@dataclass(frozen=True, slots=True)
class TemporalFunction:
    parents: ParentSet
    table: tuple[int, ...]
    family: str


def _functions(k: int) -> tuple[tuple[tuple[int, ...], str], ...]:
    xs = tuple(product((0, 1), repeat=k))
    raw: list[tuple[tuple[int, ...], str]] = []
    if k == 0:
        raw.append(((0,), "constant"))
    if k == 1:
        raw.append(((0, 1), "identity"))
    if k >= 2:
        raw.append((tuple(sum(x) % 2 for x in xs), "parity"))
        for signs in xs:
            raw.append((tuple(int(x == signs) for x in xs), "and"))
    if k == 3:
        for signs in ((0, 0, 0), (0, 0, 1), (0, 1, 0), (0, 1, 1)):
            raw.append((tuple(int(sum(a ^ b for a, b in zip(x, signs, strict=True)) >= 2)
                              for x in xs), "majority"))
        for g in range(3):
            a, b = [j for j in range(3) if j != g]
            for u, v in ((a, b), (b, a)):
                raw.append((tuple(x[u] if x[g] else x[v] for x in xs), "selector"))
    result = tuple((tuple(v ^ table[0] for v in table), name) for table, name in raw)
    if len({table for table, _ in result}) != len(result):
        raise ArithmeticError("duplicate canonical temporal function")
    return result


FUNCTIONS = tuple(_functions(k) for k in range(4))
HYPOTHESES = tuple(TemporalFunction(h, table, name)
                   for h in TRIPLE for table, name in FUNCTIONS[len(h)])
PAIR_HYPOTHESES = HYPOTHESES[:sum(len(FUNCTIONS[len(h)]) for h in PAIR)]


@dataclass(frozen=True, slots=True)
class StructuredTemporal:
    """One-step law and complete function posterior, synthetic only."""

    pmf: PMF
    hypotheses: tuple[TemporalFunction, ...]
    posterior: tuple[Posterior, ...]
    targets: int
    dictionary: str
    scope: str = "synthetic_temporal_functions_only"
    forecast_eligible: bool = False
    causal_identification: bool = False
    action_authorized: bool = False


def _mask(table: tuple[int, ...], contexts: tuple[int, ...]) -> int:
    return sum(m for v, m in zip(table, contexts, strict=True) if v)


def fit_temporal_functions(history: History, *, dictionary: str) -> StructuredTemporal:
    """Fit canonical Boolean hypotheses on observed targets, issue next law."""
    _validate(history, dictionary)
    parents = PAIR if dictionary == "pair" else TRIPLE
    hypotheses = PAIR_HYPOTHESES if dictionary == "pair" else HYPOTHESES
    n = len(history) - WARMUP
    rows = tuple(_features(history, t) for t in range(WARMUP, len(history)))
    current = _features(history, len(history))
    target_masks = tuple(sum(int(s[a] == 1) << j
                             for j, s in enumerate(history[WARMUP:])) for a in range(3))
    evidence = tuple((n + 1) * comb(n, m) for m in range(n + 1))
    denominators: list[list[int]] = [[], [], []]
    numerators: list[list[int]] = [[], [], []]
    for h in parents:
        k = len(h)
        context_masks = [0] * (1 << k)
        for j, row in enumerate(rows):
            context_masks[_context(row, h)] |= 1 << j
        contexts = tuple(context_masks)
        here = _context(current, h)
        prior_den = _prior_denominator(k, dictionary) * len(FUNCTIONS[k])
        for table, _ in FUNCTIONS[k]:
            prediction = _mask(table, contexts)
            for a, target in enumerate(target_masks):
                matches = n - (prediction ^ target).bit_count()
                denominators[a].append(prior_den * evidence[matches])
                numerators[a].append(matches + 1 if table[here] else n - matches + 1)
    means: list[Fraction] = []
    posterior: list[Posterior] = []
    for ds, ns in zip(denominators, numerators, strict=True):
        common = lcm(*ds)
        weights = tuple(common // d for d in ds)
        total = sum(weights)
        post = tuple(Fraction(w, total) for w in weights)
        p = Fraction(sum(w * m for w, m in zip(weights, ns, strict=True)), total * (n + 2))
        if not 0 < p < 1 or sum(post) != 1 or len(post) != len(hypotheses):
            raise ArithmeticError("invalid exact temporal function posterior")
        means.append(p)
        posterior.append(post)
    pmf = tuple((s, prod((p if v == 1 else 1 - p
                         for v, p in zip(s, means, strict=True)), start=Fraction(1))) for s in STATES)
    if sum(p for _, p in pmf) != 1 or min(p for _, p in pmf) <= 0:
        raise ArithmeticError("invalid exact temporal function predictive law")
    return StructuredTemporal(pmf, hypotheses, tuple(posterior), n, dictionary)
