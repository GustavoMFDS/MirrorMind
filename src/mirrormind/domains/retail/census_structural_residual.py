"""Exact bounded synthetic Boolean-map and residual-family prediction."""

from dataclasses import dataclass
from fractions import Fraction as F
from itertools import combinations, pairwise, product
from math import factorial, prod

from mirrormind.domains.retail.census_modular import PMF, History, State

STATES = tuple(product((-1, 1), repeat=3))
_BITS = tuple(tuple((x >> a) & 1 for a in (2, 1, 0)) for x in range(8))
_FUNCTIONS = (
    tuple(tuple((m & x).bit_count() % 2 for x in range(8)) for m in range(8))
    + tuple(tuple(int(bool(x & a) and bool(x & b)) for x in range(8))
            for a, b in combinations((4, 2, 1), 2))
    + (tuple(int(x.bit_count() >= 2) for x in range(8)),)
)


def _maps(size: int) -> tuple[tuple[tuple[int, ...], bool], ...]:
    return tuple(
        (tuple(sum(_FUNCTIONS[m][x] << (2 - a) for a, m in enumerate(ms))
               for x in range(8)), max(ms) >= 8)
        for ms in product(range(size), repeat=3)
    )


_PARITY = _maps(8)
_EXPANDED = _maps(12)


@dataclass(frozen=True, slots=True)
class StructuralResidual:
    """One-step synthetic posterior predictive; not an authority receipt."""

    pmf: PMF
    joint_residual_mass: F
    nonlinear_map_mass: F
    transitions: int
    dictionary: str
    scope: str = "synthetic_structural_residual_only"
    causal_identification: bool = False
    forecast_eligible: bool = False
    action_authorized: bool = False


def _encode(state: State) -> int:
    return sum(int(v == 1) << (2 - a) for a, v in enumerate(state))


def fit_structural_residual(history: History, *, dictionary: str) -> StructuralResidual:
    """Integrate all map/family/parameter hypotheses on 0..96 observed transitions.

    The caller is responsible for chronological and source-valid evidence.
    No historical observation is synthesized and no target is accepted.
    """
    if type(dictionary) is not str or dictionary not in ("parity", "expanded"):
        raise ValueError("explicit parity or expanded dictionary required")
    if type(history) is not tuple or not 1 <= len(history) <= 97 or any(
        type(s) is not tuple or len(s) != 3
        or any(type(v) is not int or v not in (-1, 1) for v in s)
        for s in history
    ):
        raise ValueError("one to 97 observed three-axis binary states required")
    seq = tuple(_encode(s) for s in history)
    pairs = tuple(pairwise(seq))
    n = len(pairs)
    # A histogram of observed transitions is sufficient for every map.
    transitions: dict[tuple[int, int], int] = {}
    for pair in pairs:
        transitions[pair] = transitions.get(pair, 0) + 1
    facts = tuple(factorial(k) for k in range(n + 2))
    rising = [1]
    for k in range(n):
        rising.append(rising[-1] * (8 * k + 1))
    jd = 8 ** n * facts[n]
    fd = facts[n + 1] ** 3
    jp = 8 * (n + 1)
    fp = (n + 2) ** 3
    mass = [0] * 8
    total = joint_total = nonlinear_total = 0
    for mapping, nonlinear in _PARITY if dictionary == "parity" else _EXPANDED:
        counts = [0] * 8
        for (x, y), count in transitions.items():
            counts[mapping[x] ^ y] += count
        ones = tuple(sum(c * bits[a] for c, bits in zip(counts, _BITS, strict=True))
                     for a in range(3))
        prior = 1 if dictionary == "parity" else (512 if nonlinear else 1216)
        jw = prior * fd * prod(rising[c] for c in counts)
        fw = prior * jd * prod(facts[k] * facts[n - k] for k in ones)
        total += jw + fw
        joint_total += jw
        if nonlinear:
            nonlinear_total += jw + fw
        for y in range(8):
            e = mapping[seq[-1]] ^ y
            fn = prod(k + 1 if bit else n - k + 1
                      for k, bit in zip(ones, _BITS[e], strict=True))
            mass[y] += jw * (8 * counts[e] + 1) * fp + fw * fn * jp
    den = total * jp * fp
    if min(mass) <= 0 or sum(mass) != den:
        raise ArithmeticError("exact posterior predictive mass mismatch")
    return StructuralResidual(
        tuple((s, F(m, den)) for s, m in zip(STATES, mass, strict=True)),
        F(joint_total, total), F(nonlinear_total, total), n, dictionary,
    )
