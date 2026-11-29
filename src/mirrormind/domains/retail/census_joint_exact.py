"""Exact integer-scaled PMF-only path for the experimental joint experts."""

from fractions import Fraction as F
from math import lcm, prod

from mirrormind.domains.retail.census_innovation_intensity import _prior
from mirrormind.domains.retail.census_innovation_partitions import (
    _block_laws,
    _block_probability,
    _block_support,
)
from mirrormind.domains.retail.census_modular import PMF, History
from mirrormind.domains.retail.census_shared_innovations import (
    Positive,
    _validate_positive,
    independent_law,
)


def _scaled(value: F, scale: int) -> int:
    numerator, remainder = divmod(value.numerator * scale, value.denominator)
    if remainder:
        raise ArithmeticError("non-integral probability scale")
    return numerator


def fit_exact_joint_pmf(predictions: tuple[Positive, ...], actual: History, positive: Positive) -> PMF:
    """Same adaptive posterior predictive law, without constructing diagnostics.

    Each step removes a common positive likelihood denominator from all
    hypotheses. Integer weights retain exact posterior ratios, even for
    zero-likelihood hypotheses. No approximation or pruning.
    """
    _validate_positive(positive)
    d = len(positive)
    if type(predictions) is not tuple or type(actual) is not tuple or (
        len(predictions) != 24 or len(actual) != 24
    ):
        raise ValueError("exactly 24 predictive updates required")
    prior = _prior(d, False)
    scale = lcm(*(w.denominator for _, w in prior))
    hypotheses = tuple((part, int(g * 4)) for (part, g), _ in prior)
    partitions = tuple(dict.fromkeys(part for part, _ in hypotheses))
    weights = [_scaled(w, scale) for _, w in prior]
    for p, s in zip(predictions, actual, strict=True):
        _validate_positive(p)
        if len(p) != d or type(s) is not tuple or len(s) != d or any(
            type(x) is not int or x not in (-1, 1) for x in s
        ):
            raise ValueError("matching binary targets required")
        scale = prod(v.denominator for v in p)
        baseline = prod(v.numerator if x == 1 else v.denominator - v.numerator
                        for v, x in zip(p, s, strict=True))
        blocks = _block_laws(p)
        values = {
            part: _scaled(_block_probability(blocks, part, s), scale) for part in partitions
        }
        weights = [
            w * ((4 - g) * baseline + g * values[part])
            for (part, g), w in zip(hypotheses, weights, strict=True)
        ]
    total = sum(weights)
    if total <= 0:
        raise ArithmeticError("positive independent prior must preserve evidence")
    strengths = dict.fromkeys(partitions, 0)
    for (part, g), w in zip(hypotheses, weights, strict=True):
        strengths[part] += g * w
    scale = prod(v.denominator for v in positive)
    independent_weight = 4 * total - sum(strengths.values())
    mass = {s: independent_weight * _scaled(v, scale) for s, v in independent_law(positive)}
    blocks = _block_laws(positive)
    for part, strength in strengths.items():
        if strength:
            for s, v in _block_support(blocks, part):
                mass[s] += strength * _scaled(v, scale)
    denominator = 4 * total * scale
    if sum(mass.values()) != denominator or min(mass.values()) <= 0:
        raise ArithmeticError("exact joint mass or support mismatch")
    return tuple((s, F(v, denominator)) for s, v in sorted(mass.items()))
