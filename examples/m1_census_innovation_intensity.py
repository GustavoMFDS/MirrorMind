"""Protocol-locked diagnostic of predictive partition intensity."""

from __future__ import annotations

import argparse
import json
from fractions import Fraction as F
from hashlib import sha256
from pathlib import Path
from typing import Any

from examples.m1_census_innovation_partitions import score_digest, truth
from examples.m1_census_shared_innovations import (
    MODULES,
    PORTS,
    SCENARIOS,
    canonical,
    fixture,
    mean,
    oracle,
    rounded,
    scores,
)
from mirrormind.domains.retail.census_innovation_intensity import fit_predictions
from mirrormind.domains.retail.census_modular import PMF, History
from mirrormind.domains.retail.census_port_learning import learn_modular_ports
from mirrormind.domains.retail.census_shared_innovations import (
    GRID,
    Positive,
    grid_update,
    independent_law,
    mixture_law,
)

PROTOCOL = "4ecf48d9478cf868750060d18b04530bdf6d41f3"
MODELS = ("independent", "single", "fixed", "variable", "oracle", "known_fixed", "known_variable")
ORIGIN = 55
MAX_BYTES = 512 * 1024


def marginals(law: PMF) -> Positive:
    return tuple(sum((v for s, v in law if s[a] == 1), F()) for a in range(6))


def diagnostic(window: History, scenario: str) -> dict[str, Any]:
    if len(window) != 48:
        raise ValueError("48 observed states required")
    predictions = tuple(
        learn_modular_ports(window[t - 24 : t], MODULES, PORTS).positive for t in range(24, 48)
    )
    positive = learn_modular_ports(window[-24:], MODULES, PORTS).positive
    weights: Positive = (F(1, 5),) * 5
    for p, s in zip(predictions, window[24:], strict=True):
        weights = grid_update(p, s, weights)
    intensity = sum((g * w for g, w in zip(GRID, weights, strict=True)), F())
    fixed = fit_predictions(predictions, window[24:], positive, fixed=True)
    variable = fit_predictions(predictions, window[24:], positive)
    # Privileged diagnostic: generator law, conditioned on observed previous state only.
    known_predictions = tuple(marginals(oracle(scenario, window[t - 1])) for t in range(24, 48))
    known_positive = marginals(oracle(scenario, window[-1]))
    known_fixed = fit_predictions(known_predictions, window[24:], known_positive, fixed=True)
    known_variable = fit_predictions(known_predictions, window[24:], known_positive)
    laws = {
        "independent": independent_law(positive),
        "single": mixture_law(positive, intensity),
        "fixed": fixed.pmf,
        "variable": variable.pmf,
        "oracle": oracle(scenario, window[-1]),
        "known_fixed": known_fixed.pmf,
        "known_variable": known_variable.pmf,
    }
    assert all(marginals(laws[m]) == positive for m in MODELS[:4])
    assert all(marginals(laws[m]) == known_positive for m in MODELS[4:])
    grouping = truth(scenario)
    posteriors = {
        "fixed": fixed,
        "variable": variable,
        "known_fixed": known_fixed,
        "known_variable": known_variable,
    }
    return {
        "laws": laws,
        "true_mass": {m: dict(r.partition_mass)[grouping] for m, r in posteriors.items()},
        "intensity": {"single": intensity, **{m: r.mean_intensity for m, r in posteriors.items()}},
        "map": {m: r.map_partition for m, r in posteriors.items()},
    }


def build_report() -> dict[str, Any]:
    groups = []
    for i, scenario in enumerate(SCENARIOS):
        rows = []
        exact: dict[str, list[tuple[F, F]]] = {m: [] for m in MODELS}
        mass: dict[str, list[F]] = {
            m: [] for m in ("fixed", "variable", "known_fixed", "known_variable")
        }
        intensities: dict[str, list[F]] = {m: [] for m in ("single", *mass)}
        differences: dict[str, list[F]] = {m: [] for m in ("fixed", "single", "known_fixed")}
        for seed in (380001 + 10 * i, 380002 + 10 * i):
            for path in range(2):
                h = fixture(scenario, seed, path)
                window = h[ORIGIN - 47 : ORIGIN + 1]
                r = diagnostic(window, scenario)
                target = h[ORIGIN + 1]
                values = {m: scores(law, target) for m, law in r["laws"].items()}
                assert len({values[m][1] for m in MODELS[:4]}) == 1
                assert len({values[m][1] for m in MODELS[4:]}) == 1
                for m, v in values.items():
                    exact[m].append(v)
                for m, items in mass.items():
                    items.append(r["true_mass"][m])
                for m, items in intensities.items():
                    items.append(r["intensity"][m])
                for m, items in differences.items():
                    items.append(
                        values["known_variable" if m == "known_fixed" else "variable"][0]
                        - values[m][0]
                    )
                rows.append(
                    {
                        "seed": seed,
                        "path": path,
                        "origin": ORIGIN,
                        "target": target,
                        "history_sha256": sha256(canonical(window)).hexdigest(),
                        "scores": {
                            m: {
                                "joint": rounded(v[0]),
                                "local": rounded(v[1]),
                                "exact_hex_score_sha256": score_digest(v),
                            }
                            for m, v in values.items()
                        },
                        "true_mass": {m: rounded(v) for m, v in r["true_mass"].items()},
                        "intensity": {m: rounded(v) for m, v in r["intensity"].items()},
                        "map": r["map"],
                    }
                )
        groups.append(
            {
                "scenario": scenario,
                "rows": rows,
                "summary": {
                    m: {
                        "joint": rounded(mean([v[0] for v in vals])),
                        "local": rounded(mean([v[1] for v in vals])),
                    }
                    for m, vals in exact.items()
                },
                "mean_true_mass": {m: rounded(mean(v)) for m, v in mass.items()},
                "mean_intensity": {m: rounded(mean(v)) for m, v in intensities.items()},
                "paired": {
                    m: {
                        "mean_difference": rounded(mean(v)),
                        "wins": sum(x < 0 for x in v),
                        "ties": sum(x == 0 for x in v),
                        "losses": sum(x > 0 for x in v),
                    }
                    for m, v in differences.items()
                },
            }
        )
        print("COMPLETED", scenario, flush=True)
    report: dict[str, Any] = json.loads(
        canonical(
            {
                "protocol_commit": PROTOCOL,
                "groups": groups,
                "origin_count": 20,
                "score_count": 140,
                "synthetic_only": True,
                "model_promoted": False,
                "forecast_eligible": False,
                "causal_identification": False,
                "action_authorized": False,
                "external_holdout": False,
                "known_marginals_privileged": True,
                "scope": "conditional_predictive_partition_intensity_only",
            }
        )
    )
    report["report_sha256"] = sha256(canonical(report)).hexdigest()
    return report


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--output", type=Path)
    group.add_argument("--verify", type=Path)
    args = parser.parse_args()
    r = build_report()
    raw = canonical(r)
    if len(raw) > MAX_BYTES:
        raise ValueError("bounded report exceeded")
    if args.verify:
        with args.verify.open("rb") as stream:
            old = stream.read(MAX_BYTES + 1)
        print("REPLAY MATCH" if old == raw else "REPLAY MISMATCH")
        return 0 if old == raw else 1
    with args.output.open("xb") as stream:
        stream.write(raw)
    print("REPORT", r["report_sha256"])
    for g in r["groups"]:
        print(g["scenario"], *(f"{m}={float(F(v['joint'])):.6f}" for m, v in g["summary"].items()))
        print("RECOVERY", *(f"{m}={float(F(v)):.6f}" for m, v in g["mean_true_mass"].items()))
        print("INTENSITY", *(f"{m}={float(F(v)):.6f}" for m, v in g["mean_intensity"].items()))
        print(
            "PAIRED",
            *(f"{m}={v['wins']}/{v['ties']}/{v['losses']}" for m, v in g["paired"].items()),
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
