import hashlib
import json
from fractions import Fraction as F

from mirrormind.domains.retail.census_modular import State
from scripts.research.issue118_p4e import (
    DRAW_SCALE,
    STATES,
    _brier,
    _sample,
    render_report,
    run_study,
    scenario_law,
    scenarios,
)


def test_p4e_generator_laws_normalize_and_preserve_oracle_marginals():
    for scenario in scenarios():
        law = scenario_law(scenario)
        assert tuple(law) == STATES
        assert sum(law.values(), F(0)) == 1
        for axis in range(3):
            assert sum((p for state, p in law.items() if state[axis] == 1), F(0)) == F(1, 2)
        assert all((p * DRAW_SCALE).denominator == 1 for p in law.values())


def test_p4e_sha_sampler_replays_split_and_seed():
    law = scenario_law(scenarios()[1])
    first = _sample(law, "pair_mid", 480001, "train", 24)
    assert _sample(law, "pair_mid", 480001, "train", 24) == first
    assert _sample(law, "pair_mid", 480001, "score", 24) != first


def test_multiclass_brier_uses_all_eight_state_probabilities():
    uniform = {state: F(1, 8) for state in STATES}
    observed: State = (-1, -1, -1)
    assert _brier(uniform, observed) == 0.875


def test_joint_partition_intensity_study_replays_without_model_promotion():
    first = run_study(replicates=2)
    assert run_study(replicates=2) == first
    assert first["protocol"] == "issue118-p4e-v1"
    assert first["replicates_per_scenario"] == 2
    assert first["scenario_count"] == 6
    assert first["model_promotion"] == "none"
    assert len(first["replicate_results"]) == 12
    assert {scenario["scenario_id"] for scenario in first["scenarios"]} == {
        scenario.scenario_id for scenario in scenarios()
    }
    for scenario in first["scenarios"]:
        assert set(scenario["mean_scores"]) == {
            "joint_partition_intensity", "fixed_intensity_3_4", "independent", "known_generator"
        }
    recovery = {item["scenario_id"]: item["true_parameter_recovery_claim"] for item in first["scenarios"]}
    assert recovery == {
        "independent": True,
        "pair_mid": True,
        "pair_full": True,
        "global_075": True,
        "pair_oob_0125": False,
        "switching_pairs": False,
    }


def test_default_p4e_report_matches_frozen_protocol_digest():
    report, replicate_payload = render_report(run_study())
    payload = json.dumps(report, sort_keys=True, indent=2, ensure_ascii=True) + "\n"
    assert report["replicate_results_sha256"] == hashlib.sha256(
        replicate_payload.encode("utf-8")
    ).hexdigest()
    assert hashlib.sha256(payload.encode("utf-8")).hexdigest() == (
        "87f86c74c4a5aedcde1b06e0c180fd08e7d7ec3e84b9420d3a5b1c0bf7287fe9"
    )

def test_p4e_custom_output_links_actual_replicate_file(tmp_path, monkeypatch):
    import sys

    from scripts.research.issue118_p4e import main

    output = tmp_path / "custom.report.json"
    monkeypatch.setattr(
        sys, "argv", ["issue118_p4e.py", "--replicates", "1", "--output", str(output)]
    )
    assert main() == 0
    report = json.loads(output.read_bytes())
    sibling = output.with_suffix(".replicates.jsonl")
    assert report["replicate_results_file"] == sibling.name
    assert report["replicate_results_sha256"] == hashlib.sha256(sibling.read_bytes()).hexdigest()
    assert len(sibling.read_bytes().splitlines()) == 6
