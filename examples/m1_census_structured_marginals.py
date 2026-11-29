"""Protocol-locked exploratory structured marginal comparison."""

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
    canonical,
    fixture,
    mean,
    oracle,
    rounded,
    scores,
)
from examples.m1_census_shared_innovations import (
    SCENARIOS as BASE_SCENARIOS,
)
from mirrormind.domains.retail.census_innovation_intensity import fit_predictions
from mirrormind.domains.retail.census_modular import History, State
from mirrormind.domains.retail.census_port_learning import learn_modular_ports
from mirrormind.domains.retail.census_shared_innovations import Positive, independent_law
from mirrormind.domains.retail.census_structured_marginals import learn_structured_marginals

PROTOCOL = "2ce535e87bc7a6591b890e749589f355683fff02"
SCENARIOS = (*BASE_SCENARIOS, "and", "asymmetric")
MODELS = ("open", "structured", "privileged_marginal")
ORIGINS = (47, 55)
MAX_BYTES = 512 * 1024


def true_marginal(scenario: str, previous: State) -> Positive:
    if scenario == "and":
        return tuple(
            F(3, 4) if previous[a] == previous[(a - 2) % 6] == 1 else F(1, 4) for a in range(6)
        )
    if scenario == "asymmetric":
        return tuple(
            F(1, 4) if previous[(a - 2) % 6] == -1 else F(1, 2) if previous[a] == -1 else F(7, 8)
            for a in range(6)
        )
    law = oracle(scenario, previous)
    return tuple(sum((v for state, v in law if state[a] == 1), F()) for a in range(6))


def generate(scenario: str, seed: int, path: int) -> History:
    if scenario in BASE_SCENARIOS:
        return fixture(scenario, seed, path)

    def draw(t: int, a: int) -> int:
        return sha256(f"structured-v1:{seed}:{path}:{t}:{a}".encode("ascii")).digest()[0] % 8

    rows = [tuple(1 if draw(0, a) < 4 else -1 for a in range(6))]
    for t in range(1, 64):
        rows.append(
            tuple(
                1 if draw(t, a) < 8 * p else -1
                for a, p in enumerate(true_marginal(scenario, rows[-1]))
            )
        )
    return tuple(rows)


def pair_diagnostic(window: History, target: State) -> dict[str, Any]:
    models = {}
    for name in ("open", "structured"):

        def predict(h: History, name: str = name) -> Positive:
            if name == "open":
                return learn_modular_ports(h, MODULES, PORTS).positive
            return learn_structured_marginals(h, MODULES, PORTS).positive

        predictions = tuple(predict(window[t - 24 : t]) for t in range(24, 48))
        r = fit_predictions(predictions, window[24:], predict(window[-24:]), fixed=True)
        models[name] = {
            "loss": scores(r.pmf, target),
            "true_mass": dict(r.partition_mass)[truth("two_groups")],
        }
    return models


def build_report() -> dict[str, Any]:
    groups = []
    paired_rows = []
    diagnostic_scores: dict[str, list[tuple[F, F]]] = {m: [] for m in MODELS[:2]}
    diagnostic_mass: dict[str, list[F]] = {m: [] for m in MODELS[:2]}
    for i, scenario in enumerate(SCENARIOS):
        rows = []
        exact: dict[str, list[tuple[F, F]]] = {m: [] for m in MODELS}
        compact = []
        path_diffs = []
        for seed in (390001 + 10 * i, 390002 + 10 * i):
            for path in range(2):
                h = generate(scenario, seed, path)
                differences = []
                for t in ORIGINS:
                    window = h[t - 23 : t + 1]
                    r = learn_structured_marginals(window, MODULES, PORTS)
                    baseline = learn_modular_ports(window, MODULES, PORTS).positive
                    assert r.flexible_positive == baseline
                    target = h[t + 1]
                    laws = {
                        "open": baseline,
                        "structured": r.positive,
                        "privileged_marginal": true_marginal(scenario, window[-1]),
                    }
                    values = {m: scores(independent_law(p), target) for m, p in laws.items()}
                    for m, v in values.items():
                        exact[m].append(v)
                    differences.append(values["structured"][1] - values["open"][1])
                    compact.append(sum(r.compact_mass, F()) / 6)
                    rows.append(
                        {
                            "seed": seed,
                            "path": path,
                            "origin": t,
                            "target": target,
                            "history_sha256": sha256(canonical(window)).hexdigest(),
                            "compact_mass": rounded(compact[-1]),
                            "scores": {
                                m: {
                                    "factorized_joint": rounded(v[0]),
                                    "local": rounded(v[1]),
                                    "exact_hex_score_sha256": score_digest(v),
                                }
                                for m, v in values.items()
                            },
                        }
                    )
                    if scenario == "two_groups" and t == 55:
                        diagnostic = pair_diagnostic(h[t - 47 : t + 1], target)
                        for m, v in diagnostic.items():
                            diagnostic_scores[m].append(v["loss"])
                            diagnostic_mass[m].append(v["true_mass"])
                        paired_rows.append(
                            {
                                "seed": seed,
                                "path": path,
                                "origin": t,
                                "models": {
                                    m: {
                                        "joint": rounded(v["loss"][0]),
                                        "local": rounded(v["loss"][1]),
                                        "true_mass": rounded(v["true_mass"]),
                                        "exact_hex_score_sha256": score_digest(v["loss"]),
                                    }
                                    for m, v in diagnostic.items()
                                },
                            }
                        )
                path_diffs.append(mean(differences))
        groups.append(
            {
                "scenario": scenario,
                "rows": rows,
                "mean_compact_mass": rounded(mean(compact)),
                "summary": {
                    m: {
                        "factorized_joint": rounded(mean([v[0] for v in values])),
                        "local": rounded(mean([v[1] for v in values])),
                    }
                    for m, values in exact.items()
                },
                "paired_local": {
                    "difference": rounded(mean(path_diffs)),
                    "wins": sum(v < 0 for v in path_diffs),
                    "ties": sum(v == 0 for v in path_diffs),
                    "losses": sum(v > 0 for v in path_diffs),
                },
            }
        )
        print("COMPLETED", scenario, flush=True)
    diagnostic_summary = {
        m: {
            "joint": rounded(mean([v[0] for v in values])),
            "local": rounded(mean([v[1] for v in values])),
            "true_mass": rounded(mean(diagnostic_mass[m])),
        }
        for m, values in diagnostic_scores.items()
    }
    report: dict[str, Any] = json.loads(
        canonical(
            {
                "protocol_commit": PROTOCOL,
                "groups": groups,
                "origin_count": 56,
                "score_count": 168,
                "diagnostic": {
                    "rows": paired_rows,
                    "summary": diagnostic_summary,
                    "score_count": 8,
                },
                "synthetic_only": True,
                "model_promoted": False,
                "forecast_eligible": False,
                "causal_identification": False,
                "action_authorized": False,
                "external_holdout": False,
                "scope": "conditional_response_family_mixture_only",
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
        print(
            g["scenario"],
            *(
                f"{m}={float(F(v['local'])):.6f}/{float(F(v['factorized_joint'])):.6f}"
                for m, v in g["summary"].items()
            ),
            "compact",
            float(F(g["mean_compact_mass"])),
            "paired",
            g["paired_local"],
        )
    print("DIAGNOSTIC", r["diagnostic"]["summary"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
