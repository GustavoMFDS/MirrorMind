"""Bounded exact mixture of flexible and compact conditional response families."""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from fractions import Fraction as F
from itertools import combinations, pairwise
from math import factorial, prod

from mirrormind.domains.retail.census_modular import History, Modules, Ports, State, _validate

Positive = tuple[F, ...]


def _beta_evidence(negative: int, positive: int) -> F:
    return F(factorial(negative) * factorial(positive), factorial(negative + positive + 1))


@dataclass(frozen=True, slots=True)
class StructuredMarginals:
    positive: Positive
    flexible_positive: Positive
    compact_mass: Positive
    scope: str = "conditional_response_family_mixture_only"
    causal_identification: bool = False
    forecast_eligible: bool = False
    action_authorized: bool = False


def learn_structured_marginals(
    history: History, modules: Modules, ports: Ports
) -> StructuredMarginals:
    """Mix context-table and signed-product likelihoods with equal family prior."""
    scope, _ = _validate(history, modules, ports, (0,), 1, False)
    return _structured_at(history, scope, history[-1])


def _structured_at(history: History, scope: tuple[State, ...], state: State) -> StructuredMarginals:
    """Evaluate fixed training evidence at a supplied binary input state."""
    positive = []
    flexible = []
    compact = []
    for a, allowed in enumerate(scope):
        rows = []
        for size in range(3):
            for parents in combinations(allowed, size):
                counts: Counter[tuple[State, int]] = Counter()
                agreements = 0
                for prev, nxt in pairwise(history):
                    ctx = tuple(prev[p] for p in parents)
                    counts[ctx, nxt[a]] += 1
                    agreements += int(prod(ctx) == nxt[a])
                contexts = {ctx for ctx, _ in counts}
                table = prod(
                    (_beta_evidence(counts[ctx, -1], counts[ctx, 1]) for ctx in contexts),
                    start=F(1),
                )
                current = tuple(state[p] for p in parents)
                q = F(counts[current, 1] + 1, counts[current, 1] + counts[current, -1] + 2)
                n = len(history) - 1
                pooled = _beta_evidence(n - agreements, agreements)
                r = F(agreements + 1, n + 2)
                if prod(current) == -1:
                    r = 1 - r
                rows.append((table, q, pooled, r))
        total_table = sum((w for w, _, _, _ in rows), F())
        total_compact = sum((v for _, _, v, _ in rows), F())
        table_numerator = sum((w * q for w, q, _, _ in rows), F())
        compact_numerator = sum((v * r for _, _, v, r in rows), F())
        positive.append((table_numerator + compact_numerator) / (total_table + total_compact))
        flexible.append(table_numerator / total_table)
        compact.append(total_compact / (total_table + total_compact))
    return StructuredMarginals(tuple(positive), tuple(flexible), tuple(compact))
