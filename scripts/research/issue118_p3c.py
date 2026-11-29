"""Frozen, synthetic-only P3-C experiment for Issue #118.

This module is deliberately outside ``src/``. It is not used by the API or
production decision workflow. Run it from the repository root with
``python scripts/research/issue118_p3c.py --output <new-path>``.
"""

from __future__ import annotations

import argparse
import json
import math
from collections import Counter
from collections.abc import Iterable
from dataclasses import dataclass
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations, pairwise, product
from pathlib import Path

from mirrormind.domains.retail.census_innovation_intensity import learn_partition_intensity
from mirrormind.domains.retail.census_innovation_partitions import learn_innovation_partitions
from mirrormind.domains.retail.census_modular import PMF, History
from mirrormind.domains.retail.census_port_learning import learn_modular_ports
from mirrormind.domains.retail.census_shared_innovations import independent_law

State = tuple[int, ...]
Transition = tuple[State, State]
SCENARIOS = (
    "biased_intercepts",
    "self_copy",
    "positive_ring",
    "negative_ring",
    "parity_2",
    "parity_3",
    "heterogeneous_graph",
    "shared_parity_2",
    "structure_and_intensity_shift",
)
ORIGINS = (55, 63, 71, 79)
DIMENSION = 6
STATE_SPACE = tuple(product((-1, 1), repeat=DIMENSION))
MODULES = ((0, 1, 2, 3, 4, 5),)
PORTS: tuple[tuple[int, int], ...] = ()
RATES = (F(1, 5), F(3, 10), F(2, 5), F(3, 5), F(7, 10), F(4, 5))
HETEROGENEOUS = (
    ((1,), 1, F(5, 8)),
    ((0, 2), -1, F(3, 4)),
    ((1, 3, 5), 1, F(7, 8)),
    ((4,), -1, F(5, 8)),
    ((3, 5), 1, F(3, 4)),
    ((0, 2, 4), -1, F(7, 8)),
)


@dataclass(frozen=True, slots=True)
class ModelCandidate:
    """One parent-set, conditional-family and polarity hypothesis."""

    parents: tuple[int, ...]
    family: str
    polarity: int | None
    prior: F


@dataclass(frozen=True, slots=True)
class NodePosterior:
    """Exact posterior for one next-axis conditional model."""

    positive: F
    weights: tuple[tuple[ModelCandidate, F], ...]
    family_mass: tuple[tuple[str, F], ...]
    parent_mass: tuple[tuple[tuple[int, ...], F], ...]
    relation_mass: F
    child: int
    _transitions: tuple[Transition, ...]

    def mass_for_parent_set(self, parents: tuple[int, ...]) -> F:
        return sum((mass for candidate, mass in self.weights if candidate.parents == parents), F())

    def mass_for_hypothesis(
        self, parents: tuple[int, ...], family: str, polarity: int | None
    ) -> F:
        return sum(
            (
                mass
                for candidate, mass in self.weights
                if (candidate.parents, candidate.family, candidate.polarity)
                == (parents, family, polarity)
            ),
            F(),
        )

    def match_mean_for_hypothesis(
        self, parents: tuple[int, ...], family: str, polarity: int | None
    ) -> F | None:
        matching = tuple(
            (candidate, mass)
            for candidate, mass in self.weights
            if (candidate.parents, candidate.family, candidate.polarity)
            == (parents, family, polarity)
        )
        if not matching or family not in ("signed_copy", "signed_parity"):
            return None
        candidate, _ = matching[0]
        return _relation_predictive_match(candidate, self._transitions, self.child)


@dataclass(frozen=True, slots=True)
class JointFit:
    """Factorized six-axis next-state prediction and fitted node posteriors."""

    positive: tuple[F, ...]
    pmf: PMF
    nodes: tuple[NodePosterior, ...]


def beta_bernoulli_evidence(positive: int, negative: int) -> F:
    """Return exact integrated evidence under a Beta(1,1) prior."""
    if type(positive) is not int or type(negative) is not int or min(positive, negative) < 0:
        raise ValueError("non-negative integer counts required")
    return F(math.factorial(positive) * math.factorial(negative), math.factorial(positive + negative + 1))


def candidate_models(child: int, dimension: int = DIMENSION) -> tuple[ModelCandidate, ...]:
    """Enumerate the normalized parent/family/polarity prior for one axis."""
    if type(dimension) is not int or not 2 <= dimension <= 6:
        raise ValueError("two to six axes required")
    if type(child) is not int or not 0 <= child < dimension:
        raise ValueError("child axis outside dimension")
    axes = tuple(range(dimension))
    candidates = [ModelCandidate((), "intercept", None, F(1, 4))]
    for size in range(1, min(3, dimension) + 1):
        parent_sets = tuple(combinations(axes, size))
        for parents in parent_sets:
            context_prior = F(1, 8 * len(parent_sets))
            relation_prior = F(1, 16 * len(parent_sets))
            candidates.append(ModelCandidate(parents, "context", None, context_prior))
            family = "signed_copy" if size == 1 else "signed_parity"
            for polarity in (-1, 1):
                candidates.append(ModelCandidate(parents, family, polarity, relation_prior))
    result = tuple(candidates)
    if len({(m.parents, m.family, m.polarity) for m in result}) != len(result):
        raise ArithmeticError("duplicate candidate hypothesis")
    if sum((m.prior for m in result), F()) != 1:
        raise ArithmeticError("candidate prior must sum to one")
    return result


def _context_counts(transitions: tuple[Transition, ...], child: int, parents: tuple[int, ...]):
    counts: Counter[tuple[tuple[int, ...], int]] = Counter()
    for previous, actual in transitions:
        context = tuple(previous[axis] for axis in parents)
        counts[(context, actual[child])] += 1
    return counts


def _candidate_evidence(
    candidate: ModelCandidate, transitions: tuple[Transition, ...], child: int
) -> F:
    if candidate.family in ("intercept", "context"):
        counts = _context_counts(transitions, child, candidate.parents)
        contexts = product((-1, 1), repeat=len(candidate.parents))
        return math.prod(
            (
                beta_bernoulli_evidence(
                    counts[(context, 1)], counts[(context, -1)]
                )
                for context in contexts
            ),
            start=F(1),
        )
    matches = sum(
        actual[child]
        == candidate.polarity * math.prod(previous[axis] for axis in candidate.parents)
        for previous, actual in transitions
    )
    return beta_bernoulli_evidence(matches, len(transitions) - matches)


def _candidate_positive(
    candidate: ModelCandidate,
    transitions: tuple[Transition, ...],
    child: int,
    previous: State,
) -> F:
    if candidate.family in ("intercept", "context"):
        counts = _context_counts(transitions, child, candidate.parents)
        context = tuple(previous[axis] for axis in candidate.parents)
        positive = counts[(context, 1)]
        negative = counts[(context, -1)]
        return F(positive + 1, positive + negative + 2)
    matches = sum(
        actual[child]
        == candidate.polarity * math.prod(old[axis] for axis in candidate.parents)
        for old, actual in transitions
    )
    theta = F(matches + 1, len(transitions) + 2)
    relation = candidate.polarity * math.prod(previous[axis] for axis in candidate.parents)
    return theta if relation == 1 else 1 - theta


def _relation_predictive_match(
    candidate: ModelCandidate, transitions: tuple[Transition, ...], child: int
) -> F:
    matches = sum(
        actual[next_axis]
        == candidate.polarity * math.prod(previous[axis] for axis in candidate.parents)
        for previous, actual in transitions
        for next_axis in (child,)
    )
    return F(matches + 1, len(transitions) + 2)


def fit_node(
    transitions: tuple[Transition, ...], child: int, previous: State
) -> NodePosterior:
    """Fit one node's exact Bayesian mixture on already observed transitions."""
    if type(transitions) is not tuple or len(transitions) not in (12, 24):
        raise ValueError("exactly twelve or twenty-four transitions required")
    if type(previous) is not tuple or len(previous) != DIMENSION:
        raise ValueError("six-axis preceding state required")
    if any(
        type(row) is not tuple
        or len(row) != DIMENSION
        or any(type(value) is not int or value not in (-1, 1) for value in row)
        for pair in transitions
        for row in pair
    ) or any(type(value) is not int or value not in (-1, 1) for value in previous):
        raise ValueError("binary six-axis transitions required")
    if type(child) is not int or not 0 <= child < DIMENSION:
        raise ValueError("child axis outside dimension")

    candidates = candidate_models(child)
    unnormalized = tuple(
        (candidate, candidate.prior * _candidate_evidence(candidate, transitions, child))
        for candidate in candidates
    )
    evidence = sum((weight for _, weight in unnormalized), F())
    if evidence <= 0:
        raise ArithmeticError("positive model prior must preserve evidence")
    weights = tuple((candidate, weight / evidence) for candidate, weight in unnormalized)
    positive = sum(
        (
            weight * _candidate_positive(candidate, transitions, child, previous)
            for candidate, weight in weights
        ),
        F(),
    )
    family_mass = tuple(
        (
            family,
            sum((weight for candidate, weight in weights if candidate.family == family), F()),
        )
        for family in ("intercept", "context", "signed_copy", "signed_parity")
    )
    parent_mass = tuple(
        (
            parents,
            sum((weight for candidate, weight in weights if candidate.parents == parents), F()),
        )
        for parents in sorted({candidate.parents for candidate in candidates})
    )
    relation_weights = tuple(
        (candidate, weight)
        for candidate, weight in weights
        if candidate.family in ("signed_copy", "signed_parity")
    )
    relation_mass = sum((weight for _, weight in relation_weights), F())
    return NodePosterior(
        positive,
        weights,
        family_mass,
        parent_mass,
        relation_mass,
        child,
        transitions,
    )


def _joint_law(positive: tuple[F, ...]) -> PMF:
    return tuple(
        (
            state,
            math.prod(
                (p if sign == 1 else 1 - p for p, sign in zip(positive, state, strict=True)),
                start=F(1),
            ),
        )
        for state in STATE_SPACE
    )


def fit_joint_family(history: History, *, window: int = 24) -> JointFit:
    """Fit six node posteriors and factorize their next-state residuals."""
    if type(window) is not int or window not in (12, 24):
        raise ValueError("window must be twelve or twenty-four transitions")
    if type(history) is not tuple or len(history) < window + 1:
        raise ValueError("history must include the selected transitions and preceding state")
    if any(
        type(row) is not tuple
        or len(row) != DIMENSION
        or any(type(value) is not int or value not in (-1, 1) for value in row)
        for row in history
    ):
        raise ValueError("binary six-axis history required")
    rows = history[-(window + 1) :]
    transitions = tuple(pairwise(rows))
    previous = rows[-1]
    nodes = tuple(fit_node(transitions, axis, previous) for axis in range(DIMENSION))
    positive = tuple(node.positive for node in nodes)
    return JointFit(positive, _joint_law(positive), nodes)


def forecast_at_origin(path: History, origin: int, *, window: int = 24) -> JointFit:
    """Issue a forecast using states strictly before the target index."""
    if type(origin) is not int or origin < window + 1 or origin > len(path):
        raise ValueError("origin must have a complete observed context")
    return fit_joint_family(path[:origin], window=window)


def beta_match_probability(draw: int, probability: F) -> bool:
    """Compare a uint64 draw with an exact rational threshold."""
    if type(draw) is not int or not 0 <= draw < 2**64:
        raise ValueError("uint64 draw required")
    if type(probability) is not F or not 0 <= probability <= 1:
        raise ValueError("rational probability in [0, 1] required")
    return draw * probability.denominator < probability.numerator * 2**64


def _draw_u64(seed: int, target: int | str, axis: int) -> int:
    label = f"p3c-v1:{seed}:{target}:{axis}".encode("ascii")
    return int.from_bytes(sha256(label).digest()[:8], "big")


def _relation_spec(scenario: str, target: int, axis: int):
    if scenario == "self_copy":
        return (axis,), 1, F(3, 4)
    if scenario == "positive_ring":
        return ((axis - 1) % DIMENSION,), 1, F(3, 4)
    if scenario == "negative_ring":
        return ((axis - 1) % DIMENSION,), -1, F(3, 4)
    if scenario == "parity_2" or scenario == "shared_parity_2":
        parents = tuple(sorted(((axis - 1) % DIMENSION, (axis - 2) % DIMENSION)))
        return parents, 1, F(3, 4)
    if scenario == "parity_3":
        parents = tuple(sorted((axis - offset) % DIMENSION for offset in (1, 2, 3)))
        return parents, 1, F(3, 4)
    if scenario == "heterogeneous_graph":
        return HETEROGENEOUS[axis]
    if scenario == "structure_and_intensity_shift":
        if target < 64:
            return (axis,), 1, F(7, 8)
        parents = tuple(sorted(((axis - 1) % DIMENSION, (axis - 2) % DIMENSION)))
        return parents, 1, F(5, 8)
    raise ValueError("scenario has no relational transition rule")


def _validate_scenario(scenario: str) -> None:
    if scenario not in SCENARIOS:
        raise ValueError("unknown frozen scenario")


def _positive_vector(scenario: str, target: int, previous: State) -> tuple[F, ...]:
    if scenario == "biased_intercepts":
        return RATES
    values = []
    for axis in range(DIMENSION):
        parents, polarity, match = _relation_spec(scenario, target, axis)
        relation = polarity * math.prod(previous[parent] for parent in parents)
        values.append(match if relation == 1 else 1 - match)
    return tuple(values)


def oracle_joint_law(scenario: str, target: int, previous: State) -> PMF:
    """Enumerate the exact conditional law, including common residuals."""
    _validate_scenario(scenario)
    if type(target) is not int or target < 1:
        raise ValueError("positive target index required")
    if type(previous) is not tuple or len(previous) != DIMENSION or any(
        type(value) is not int or value not in (-1, 1) for value in previous
    ):
        raise ValueError("binary six-axis preceding state required")
    if scenario == "shared_parity_2":
        matched = tuple(
            _relation_spec(scenario, target, axis)[1]
            * math.prod(
                previous[parent]
                for parent in _relation_spec(scenario, target, axis)[0]
            )
            for axis in range(DIMENSION)
        )
        mismatched = tuple(-value for value in matched)
        return tuple(sorted(((matched, F(3, 4)), (mismatched, F(1, 4)))))
    return _joint_law(_positive_vector(scenario, target, previous))


def generate_path(scenario: str, seed: int, *, length: int = 80) -> History:
    """Generate one deterministic path under the frozen transition law."""
    _validate_scenario(scenario)
    if type(seed) is not int or seed < 0:
        raise ValueError("non-negative integer seed required")
    if type(length) is not int or not 2 <= length <= 256:
        raise ValueError("path length must be between two and 256 states")
    initial = tuple(
        1 if sha256(f"p3c-v1:{seed}:initial:{axis}".encode("ascii")).digest()[0] < 128 else -1
        for axis in range(DIMENSION)
    )
    states = [initial]
    for target in range(1, length):
        previous = states[-1]
        if scenario == "biased_intercepts":
            current = tuple(
                1
                if beta_match_probability(_draw_u64(seed, target, axis), RATES[axis])
                else -1
                for axis in range(DIMENSION)
            )
        elif scenario == "shared_parity_2":
            matched = beta_match_probability(_draw_u64(seed, target, 0), F(3, 4))
            current = tuple(
                _relation_spec(scenario, target, axis)[1]
                * math.prod(
                    previous[parent]
                    for parent in _relation_spec(scenario, target, axis)[0]
                )
                * (1 if matched else -1)
                for axis in range(DIMENSION)
            )
        else:
            current_values = []
            for axis in range(DIMENSION):
                parents, polarity, probability = _relation_spec(scenario, target, axis)
                matched = beta_match_probability(_draw_u64(seed, target, axis), probability)
                relation = polarity * math.prod(previous[parent] for parent in parents)
                current_values.append(relation if matched else -relation)
            current = tuple(current_values)
        states.append(current)
    return tuple(states)


def _brier_excess(candidate: PMF, truth: PMF) -> F:
    q, t = dict(candidate), dict(truth)
    if set(q) != set(STATE_SPACE):
        raise ValueError("candidate PMF must cover the complete state space")
    return sum(((q[state] - t.get(state, F())) ** 2 for state in STATE_SPACE), F())


def _marginal_excess(candidate: PMF, truth: PMF) -> F:
    q, t = dict(candidate), dict(truth)
    total = F()
    for axis in range(DIMENSION):
        q_positive = sum((p for state, p in q.items() if state[axis] == 1), F())
        t_positive = sum((p for state, p in t.items() if state[axis] == 1), F())
        total += (q_positive - t_positive) ** 2
    return total


def _log_loss_excess(candidate: PMF, truth: PMF) -> float:
    q, t = dict(candidate), dict(truth)
    return sum(
        float(probability) * math.log(float(probability / q[state]))
        for state, probability in t.items()
        if probability > 0
    )


def _metric_row(candidate: PMF, truth: PMF) -> dict[str, F | float]:
    return {
        "joint_brier_excess": _brier_excess(candidate, truth),
        "marginal_brier_excess": _marginal_excess(candidate, truth),
        "log_loss_excess": _log_loss_excess(candidate, truth),
    }


def _rounded(value: F | float) -> float:
    return round(float(value), 12)


def _mean(values: Iterable[F | float]) -> float:
    rows = tuple(values)
    if not rows:
        raise ValueError("non-empty values required")
    return _rounded(sum((float(value) for value in rows), 0.0) / len(rows))


def _paired(left: list[F], right: list[F]) -> dict[str, object]:
    differences = tuple(a - b for a, b in zip(left, right, strict=True))
    return {
        "mean_difference_left_minus_right": _mean(differences),
        "wins_ties_losses": [
            sum(a < b for a, b in zip(left, right, strict=True)),
            sum(a == b for a, b in zip(left, right, strict=True)),
            sum(a > b for a, b in zip(left, right, strict=True)),
        ],
    }


def _truth_hypothesis(scenario: str, target: int, axis: int):
    if scenario == "biased_intercepts":
        return (), "intercept", None, None
    parents, polarity, intensity = _relation_spec(scenario, target, axis)
    family = "signed_copy" if len(parents) == 1 else "signed_parity"
    return parents, family, polarity, intensity


def _learning_diagnostics(fit: JointFit, scenario: str, target: int) -> dict[str, F | None]:
    parent_mass = F()
    hypothesis_mass = F()
    true_intensities = []
    fitted_intensities = []
    for axis, node in enumerate(fit.nodes):
        parents, family, polarity, truth_intensity = _truth_hypothesis(scenario, target, axis)
        parent_mass += node.mass_for_parent_set(parents)
        hypothesis_mass += node.mass_for_hypothesis(parents, family, polarity)
        if truth_intensity is not None:
            true_intensities.append(truth_intensity)
            fitted = node.match_mean_for_hypothesis(parents, family, polarity)
            if fitted is not None:
                fitted_intensities.append(fitted)
    return {
        "mean_true_parent_set_posterior_mass": parent_mass / DIMENSION,
        "mean_true_family_polarity_posterior_mass": hypothesis_mass / DIMENSION,
        "mean_true_relation_match_probability": (
            sum(true_intensities, F()) / len(true_intensities)
            if true_intensities
            else None
        ),
        "mean_fitted_match_probability_under_true_hypothesis": (
            sum(fitted_intensities, F()) / len(fitted_intensities)
            if fitted_intensities
            else None
        ),
        "relation_family_posterior_mass": sum(
            (node.relation_mass for node in fit.nodes), F()
        ) / DIMENSION,
    }


def _scenario_result(scenario_index: int, scenario: str) -> dict[str, object]:
    candidate_names = (
        "independent_product",
        "fixed_partition_3_4",
        "adaptive_partition_intensity",
        "family_full_24",
        "family_recent_12",
    )
    path_scores = {name: [] for name in candidate_names}
    diagnostic_rows = []
    for replicate in range(4):
        seed = 430001 + 10 * scenario_index + replicate
        path = generate_path(scenario, seed)
        per_path = {name: [] for name in candidate_names}
        for origin in ORIGINS:
            history = path[origin - 48 : origin]
            modular = learn_modular_ports(history, MODULES, PORTS).positive
            independent = independent_law(modular)
            fixed = learn_innovation_partitions(history, MODULES, PORTS).pmf
            adaptive = learn_partition_intensity(history, MODULES, PORTS).pmf
            full_fit = forecast_at_origin(path, origin, window=24)
            recent_fit = forecast_at_origin(path, origin, window=12)
            truth = oracle_joint_law(scenario, origin, path[origin - 1])
            rows = (
                independent,
                fixed,
                adaptive,
                full_fit.pmf,
                recent_fit.pmf,
            )
            for name, candidate in zip(candidate_names, rows, strict=True):
                per_path[name].append(_metric_row(candidate, truth))
            diagnostic_rows.append(_learning_diagnostics(full_fit, scenario, origin))
        for name in candidate_names:
            path_scores[name].append(
                {
                    key: sum((row[key] for row in per_path[name]), F() if key != "log_loss_excess" else 0.0)
                    / len(per_path[name])
                    for key in ("joint_brier_excess", "marginal_brier_excess", "log_loss_excess")
                }
            )

    summaries = {}
    for name in candidate_names:
        summaries[name] = {
            metric: _mean(row[metric] for row in path_scores[name])
            for metric in ("joint_brier_excess", "marginal_brier_excess", "log_loss_excess")
        }
    paired = {}
    for left, right, key in (
        ("family_recent_12", "family_full_24", "recent_12_vs_full_24"),
        ("family_full_24", "adaptive_partition_intensity", "family_full_24_vs_adaptive_partition"),
        ("family_recent_12", "adaptive_partition_intensity", "family_recent_12_vs_adaptive_partition"),
    ):
        paired[key] = _paired(
            [row["joint_brier_excess"] for row in path_scores[left]],
            [row["joint_brier_excess"] for row in path_scores[right]],
        )
    diagnostics = {
        key: (
            None
            if all(row[key] is None for row in diagnostic_rows)
            else _mean(row[key] for row in diagnostic_rows if row[key] is not None)
        )
        for key in (
            "mean_true_parent_set_posterior_mass",
            "mean_true_family_polarity_posterior_mass",
            "mean_true_relation_match_probability",
            "mean_fitted_match_probability_under_true_hypothesis",
            "relation_family_posterior_mass",
        )
    }
    return {
        "scenario": scenario,
        "path_count": 4,
        "origin_count": 16,
        "target_origins": list(ORIGINS),
        "candidate_means": summaries,
        "paired_path_joint_brier": paired,
        "family_full_24_learning_diagnostics": diagnostics,
    }


def run_experiment() -> dict[str, object]:
    """Run all frozen paths, origins and candidate models; emit aggregates only."""
    return {
        "protocol": "issue118-p3c-v1",
        "data_scope": "deterministic_synthetic_only",
        "path_states": 80,
        "scenario_count": len(SCENARIOS),
        "paths_per_scenario": 4,
        "origins_per_path": len(ORIGINS),
        "total_paths": len(SCENARIOS) * 4,
        "total_origins": len(SCENARIOS) * 4 * len(ORIGINS),
        "candidates_per_axis": len(candidate_models(0)),
        "scenarios": [
            _scenario_result(index, scenario) for index, scenario in enumerate(SCENARIOS)
        ],
    }


def canonical_json(value: object) -> str:
    """Serialize deterministic aggregate output without generated paths."""
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True, type=Path, help="new path for aggregate JSON")
    args = parser.parse_args()
    report = canonical_json(run_experiment())
    digest = sha256(report.encode("utf-8")).hexdigest()
    source_digest = sha256(Path(__file__).read_bytes()).hexdigest()
    with args.output.open("x", encoding="utf-8", newline="\n") as handle:
        handle.write(report)
    print("protocol=issue118-p3c-v1 paths=36 origins=144")
    print(f"report_sha256={digest}")
    print(f"script_sha256={source_digest}")
    print(f"aggregate_output={args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
