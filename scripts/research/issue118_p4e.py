"""Frozen synthetic recovery study for joint partition/intensity learning."""

from __future__ import annotations

import argparse
import hashlib
import json
import math
from collections.abc import Mapping
from dataclasses import dataclass
from fractions import Fraction as F
from itertools import product
from pathlib import Path

from mirrormind.domains.retail.census_innovation_intensity import (
    IntensityPosterior,
    fit_predictions,
)
from mirrormind.domains.retail.census_innovation_partitions import Partition, partitions
from mirrormind.domains.retail.census_modular import State
from mirrormind.domains.retail.census_shared_innovations import Positive, independent_law

DRAW_SCALE = 1 << 16
AXES = 3
TRAINING_SIZE = 24
HELD_OUT_SIZE = 24
DEFAULT_REPLICATES = 96
STATES: tuple[State, ...] = tuple(product((-1, 1), repeat=AXES))


@dataclass(frozen=True, slots=True)
class Scenario:
    scenario_id: str
    description: str
    components: tuple[tuple[F, Partition, F], ...]
    true_hypothesis: tuple[Partition, F] | None


def scenarios() -> tuple[Scenario, ...]:
    candidates = partitions(AXES)
    singleton = next(part for part in candidates if len(part) == AXES)
    pair_01 = next(part for part in candidates if part == ((0, 1), (2,)))
    pair_02 = next(part for part in candidates if part == ((0, 2), (1,)))
    global_block = next(part for part in candidates if len(part) == 1)
    return (
        Scenario("independent", "Independent axes; zero dependence intensity.",
                 ((F(1), singleton, F(0)),), (singleton, F(0))),
        Scenario("pair_mid", "Axes 0 and 1 share half-intensity innovations.",
                 ((F(1), pair_01, F(1, 2)),), (pair_01, F(1, 2))),
        Scenario("pair_full", "Axes 0 and 1 share every partition innovation.",
                 ((F(1), pair_01, F(1)),), (pair_01, F(1))),
        Scenario("global_075", "All axes share three-quarter-intensity innovations.",
                 ((F(1), global_block, F(3, 4)),), (global_block, F(3, 4))),
        Scenario("pair_oob_0125", "Pair intensity 1/8 is outside the fitted grid.",
                 ((F(1), pair_01, F(1, 8)),), None),
        Scenario("switching_pairs", "Pair structure is redrawn each transition.",
                 ((F(1, 2), pair_01, F(3, 4)), (F(1, 2), pair_02, F(3, 4))), None),
    )


def _partition_law(partition: Partition) -> dict[State, F]:
    """Draw one independent Bernoulli(1/2) value per block and share within it."""
    mass: dict[State, F] = {}
    for state in STATES:
        compatible = all(all(state[axis] == state[block[0]] for axis in block) for block in partition)
        mass[state] = F(1, 2 ** len(partition)) if compatible else F(0)
    return mass


def _hypothesis_law(partition: Partition, intensity: F) -> dict[State, F]:
    independent = dict(independent_law((F(1, 2),) * AXES))
    dependent = _partition_law(partition)
    return {
        state: (1 - intensity) * independent[state] + intensity * dependent[state]
        for state in STATES
    }


def scenario_law(scenario: Scenario) -> dict[State, F]:
    """Return the exact one-transition law, including regime mixtures."""
    result = {state: F(0) for state in STATES}
    for weight, partition, intensity in scenario.components:
        component = _hypothesis_law(partition, intensity)
        for state in STATES:
            result[state] += weight * component[state]
    if sum(result.values(), F(0)) != 1:
        raise ArithmeticError("synthetic generator law does not normalize")
    return result


def _draw(law: Mapping[State, F], label: str) -> State:
    """Sample exact dyadic probabilities from a frozen SHA-256 draw label."""
    draw = int.from_bytes(hashlib.sha256(label.encode("ascii")).digest()[:2], "big")
    boundary = 0
    for state in STATES:
        scaled = law[state] * DRAW_SCALE
        if scaled.denominator != 1:
            raise ValueError("scenario probability must align to the frozen 16-bit draw grid")
        boundary += scaled.numerator
        if draw < boundary:
            return state
    if boundary != DRAW_SCALE:
        raise ArithmeticError("categorical sampler did not cover its draw grid")
    raise ArithmeticError("categorical sampler exhausted normalized support")


def _sample(law: Mapping[State, F], scenario_id: str, seed: int, split: str, size: int) -> tuple[State, ...]:
    return tuple(
        _draw(law, f"issue118-p4e-v1:{scenario_id}:{seed}:{split}:{t}") for t in range(size)
    )


def _brier(law: Mapping[State, F], actual: State) -> float:
    return math.fsum((float(law[state]) - (state == actual)) ** 2 for state in STATES)


def _score(law: Mapping[State, F], truth: Mapping[State, F], held_out: tuple[State, ...]) -> dict[str, float]:
    expected_brier = math.fsum(float(truth[state]) * _brier(law, state) for state in STATES)
    expected_log_loss = math.fsum(
        float(truth[state]) * -math.log(float(law[state])) for state in STATES if truth[state]
    )
    held_brier = math.fsum(_brier(law, state) for state in held_out) / len(held_out)
    held_log_loss = math.fsum(-math.log(float(law[state])) for state in held_out) / len(held_out)
    return {
        "expected_brier": round(expected_brier, 12),
        "expected_log_loss": round(expected_log_loss, 12),
        "held_out_brier": round(held_brier, 12),
        "held_out_log_loss": round(held_log_loss, 12),
    }


def _posterior_recovery(fit: IntensityPosterior, target: tuple[Partition, F] | None) -> dict[str, object]:
    posterior = dict(fit.posterior)
    map_hypothesis = max(posterior, key=posterior.__getitem__)
    if target is None:
        return {
            "applicable": False,
            "true_partition_mass": None,
            "true_intensity_mass": None,
            "true_joint_mass": None,
            "map_joint_correct": None,
            "posterior_mean_intensity": round(float(fit.mean_intensity), 12),
        }
    part, intensity = target
    return {
        "applicable": True,
        "true_partition_mass": round(float(dict(fit.partition_mass)[part]), 12),
        "true_intensity_mass": round(float(sum(
            weight for (_, candidate_intensity), weight in posterior.items()
            if candidate_intensity == intensity
        )), 12),
        "true_joint_mass": round(float(posterior.get(target, F(0))), 12),
        "map_joint_correct": map_hypothesis == target,
        "posterior_mean_intensity": round(float(fit.mean_intensity), 12),
    }


def run_study(replicates: int = DEFAULT_REPLICATES) -> dict[str, object]:
    """Run the fixed synthetic protocol; no outcome triggers model selection."""
    if type(replicates) is not int or not 1 <= replicates <= 4096:
        raise ValueError("replicates must be an integer from 1 through 4096")
    positive: Positive = (F(1, 2),) * AXES
    predictions = (positive,) * TRAINING_SIZE
    independent = dict(independent_law(positive))
    rows: list[dict[str, object]] = []
    scenario_rows = scenarios()
    for scenario_index, scenario in enumerate(scenario_rows):
        truth = scenario_law(scenario)
        for replicate_index in range(replicates):
            seed = 480001 + 1000 * scenario_index + replicate_index
            training = _sample(truth, scenario.scenario_id, seed, "train", TRAINING_SIZE)
            held_out = _sample(truth, scenario.scenario_id, seed, "score", HELD_OUT_SIZE)
            joint_fit = fit_predictions(predictions, training, positive)
            fixed_fit = fit_predictions(predictions, training, positive, fixed=True)
            laws = {
                "joint_partition_intensity": dict(joint_fit.pmf),
                "fixed_intensity_3_4": dict(fixed_fit.pmf),
                "independent": independent,
                "known_generator": truth,
            }
            rows.append({
                "scenario_id": scenario.scenario_id,
                "replicate": replicate_index,
                "seed": seed,
                "scores": {name: _score(law, truth, held_out) for name, law in laws.items()},
                "posterior": _posterior_recovery(joint_fit, scenario.true_hypothesis),
            })
    summaries = []
    for scenario in scenario_rows:
        selected = [row for row in rows if row["scenario_id"] == scenario.scenario_id]
        method_scores = {
            method: {
                metric: round(math.fsum(
                    row["scores"][method][metric] for row in selected  # type: ignore[index]
                ) / len(selected), 12)
                for metric in ("expected_brier", "expected_log_loss", "held_out_brier", "held_out_log_loss")
            }
            for method in ("joint_partition_intensity", "fixed_intensity_3_4", "independent", "known_generator")
        }
        joint_wins = sum(
            row["scores"]["joint_partition_intensity"]["expected_brier"]  # type: ignore[index]
            < row["scores"]["fixed_intensity_3_4"]["expected_brier"]  # type: ignore[index]
            for row in selected
        )
        posterior_rows = [row["posterior"] for row in selected]
        posterior_summary: dict[str, object] = {
            "recovery_applicable": scenario.true_hypothesis is not None,
            "joint_map_recovery_rate": None,
            "mean_true_partition_mass": None,
            "mean_true_intensity_mass": None,
            "mean_true_joint_mass": None,
            "mean_posterior_intensity": round(math.fsum(
                row["posterior_mean_intensity"] for row in posterior_rows  # type: ignore[index]
            ) / len(posterior_rows), 12),
        }
        if scenario.true_hypothesis is not None:
            posterior_summary.update({
                "joint_map_recovery_rate": round(math.fsum(
                    bool(row["map_joint_correct"]) for row in posterior_rows  # type: ignore[index]
                ) / len(posterior_rows), 12),
                "mean_true_partition_mass": round(math.fsum(
                    row["true_partition_mass"] for row in posterior_rows  # type: ignore[index]
                ) / len(posterior_rows), 12),
                "mean_true_intensity_mass": round(math.fsum(
                    row["true_intensity_mass"] for row in posterior_rows  # type: ignore[index]
                ) / len(posterior_rows), 12),
                "mean_true_joint_mass": round(math.fsum(
                    row["true_joint_mass"] for row in posterior_rows  # type: ignore[index]
                ) / len(posterior_rows), 12),
            })
        summaries.append({
            "scenario_id": scenario.scenario_id,
            "description": scenario.description,
            "true_parameter_recovery_claim": scenario.true_hypothesis is not None,
            "mean_scores": method_scores,
            "joint_expected_brier_win_rate_vs_fixed": round(joint_wins / len(selected), 12),
            "posterior_summary": posterior_summary,
        })
    return {
        "protocol": "issue118-p4e-v1",
        "axis_count": AXES,
        "training_transitions": TRAINING_SIZE,
        "scored_transitions_per_replicate": HELD_OUT_SIZE,
        "replicates_per_scenario": replicates,
        "scenario_count": len(scenario_rows),
        "methods": ["joint_partition_intensity", "fixed_intensity_3_4", "independent", "known_generator"],
        "model_promotion": "none",
        "scenarios": summaries,
        "replicate_results": rows,
    }


def render_report(study: dict[str, object]) -> tuple[dict[str, object], str]:
    """Separate compact scenario summary from auditable per-replicate JSONL."""
    rows = study["replicate_results"]
    if not isinstance(rows, list):
        raise TypeError("replicate result rows required")
    replicate_payload = "".join(
        json.dumps(row, sort_keys=True, separators=(",", ":"), ensure_ascii=True) + "\n"
        for row in rows
    )
    report = {key: value for key, value in study.items() if key != "replicate_results"}
    report["replicate_results_file"] = "issue118_p4e_synthetic_recovery.replicates.jsonl"
    report["replicate_results_sha256"] = hashlib.sha256(
        replicate_payload.encode("utf-8")
    ).hexdigest()
    return report, replicate_payload


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--replicates", type=int, default=DEFAULT_REPLICATES)
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("docs/engineering/evidence/issue118_p4e_synthetic_recovery.json"),
        help="write canonical JSON report and sibling replicate JSONL",
    )
    args = parser.parse_args()
    report, replicate_payload = render_report(run_study(args.replicates))
    replicate_path = args.output.with_suffix(".replicates.jsonl")
    report["replicate_results_file"] = replicate_path.name
    payload = json.dumps(report, sort_keys=True, indent=2, ensure_ascii=True) + "\n"
    args.output.parent.mkdir(parents=True, exist_ok=True)
    replicate_path.write_text(replicate_payload, encoding="utf-8", newline="\n")
    args.output.write_text(payload, encoding="utf-8", newline="\n")
    print(f"report_sha256={hashlib.sha256(payload.encode('utf-8')).hexdigest()}")
    print(f"replicate_results_sha256={report['replicate_results_sha256']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
