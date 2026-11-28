"""Exact bounded predictive mixtures over disjoint innovation partitions."""

from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction as F
from itertools import combinations, product
from math import prod

from mirrormind.domains.retail.census_modular import PMF, History, Modules, Ports, State, _validate
from mirrormind.domains.retail.census_port_learning import learn_modular_ports
from mirrormind.domains.retail.census_shared_innovations import (
    Positive,
    _validate_positive,
    independent_law,
    shared_law,
)

Partition = tuple[State, ...]


def partitions(d: int) -> tuple[Partition, ...]:
    if type(d) is not int or not 2 <= d <= 6:
        raise ValueError("two to six axes required")
    rows: tuple[Partition, ...] = (((0,),),)
    for a in range(1, d):
        rows = tuple(p + ((a,),) for p in rows) + tuple(
            p[:i] + (block + (a,),) + p[i + 1 :] for p in rows for i, block in enumerate(p)
        )
    return tuple(sorted(rows))


def partition_prior(d: int) -> tuple[tuple[Partition, F], ...]:
    candidates = partitions(d)
    n = len(candidates) - 2
    return tuple(
        (
            p,
            F(1, 2)
            if len(p) == d
            else F(1, 4)
            if len(p) == 1 and n
            else F(1, 2)
            if len(p) == 1
            else F(1, 4 * n),
        )
        for p in candidates
    )


def _block_laws(p: Positive) -> dict[State, dict[State, F]]:
    return {
        block: (
            dict(shared_law(tuple(p[a] for a in block)))
            if size > 1
            else {(-1,): 1 - p[block[0]], (1,): p[block[0]]}
        )
        for size in range(1, len(p) + 1)
        for block in combinations(range(len(p)), size)
    }


def _block_probability(blocks: dict[State, dict[State, F]], part: Partition, s: State) -> F:
    return prod((blocks[b].get(tuple(s[a] for a in b), F(0)) for b in part), start=F(1))


def _block_support(blocks: dict[State, dict[State, F]], part: Partition) -> PMF:
    rows = []
    for outcomes in product(*(tuple(blocks[b].items()) for b in part)):
        state = [0] * sum(map(len, part))
        for block, (values, _) in zip(part, outcomes, strict=True):
            for a, x in zip(block, values, strict=True):
                state[a] = x
        rows.append((tuple(state), prod((v for _, v in outcomes), start=F(1))))
    return tuple(sorted(rows))


def partition_law(p: Positive, part: Partition) -> PMF:
    _validate_positive(p)
    if part not in partitions(len(p)):
        raise ValueError("canonical complete partition required")
    independent = dict(independent_law(p))
    shared = dict(_block_support(_block_laws(p), part))
    return tuple((s, v / 4 + F(3, 4) * shared.get(s, F(0))) for s, v in independent.items())


@dataclass(frozen=True, slots=True)
class PartitionPosterior:
    positive: Positive
    pmf: PMF
    posterior: tuple[tuple[Partition, F], ...]
    map_partition: Partition
    pair_mass: tuple[tuple[int, int, F], ...]
    updates: int
    scope: str = "conditional_predictive_disjoint_partition_only"
    forecast_eligible: bool = False
    causal_identification: bool = False
    action_authorized: bool = False


def learn_innovation_partitions(
    history: History, modules: Modules, ports: Ports
) -> PartitionPosterior:
    _validate(history, modules, ports, (0,), 1, False)
    if len(history) != 48 or len(history[0]) > 6:
        raise ValueError("48 observed states and at most six axes required")
    d = len(history[0])
    weights = partition_prior(d)
    for t in range(24, 48):
        p = learn_modular_ports(history[t - 24 : t], modules, ports).positive
        s = history[t]
        baseline = prod((v if x == 1 else 1 - v for v, x in zip(p, s, strict=True)), start=F(1)) / 4
        blocks = _block_laws(p)
        weights = tuple(
            (part, w * (baseline + F(3, 4) * _block_probability(blocks, part, s)))
            for part, w in weights
        )
    den = sum((w for _, w in weights), F(0))
    posterior = tuple((part, w / den) for part, w in weights)
    p = learn_modular_ports(history[-24:], modules, ports).positive
    independent = independent_law(p)
    blocks = _block_laws(p)
    mass = {s: v / 4 for s, v in independent}
    for part, w in posterior:
        for s, v in _block_support(blocks, part):
            mass[s] += F(3, 4) * w * v
    pairs = tuple(
        (
            a,
            b,
            sum(
                (w for part, w in posterior if any(a in block and b in block for block in part)),
                F(0),
            ),
        )
        for a, b in combinations(range(d), 2)
    )
    return PartitionPosterior(
        p,
        tuple(sorted(mass.items())),
        posterior,
        max(posterior, key=lambda item: item[1])[0],
        pairs,
        24,
    )
