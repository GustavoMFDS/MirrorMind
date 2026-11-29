"""Protocol-locked joint predictive family diagnostic."""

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
    mean,
    oracle,
    rounded,
    scores,
)
from examples.m1_census_structured_marginals import (
    BASE_SCENARIOS,
    SCENARIOS,
    generate,
    true_marginal,
)
from mirrormind.domains.retail.census_joint_family import learn_joint_family
from mirrormind.domains.retail.census_shared_innovations import independent_law

PROTOCOL = "5b01a8bc306853f835dfd81d8450c080178bbaf7"
MODELS = ("open", "structured", "equal", "marginal_weighted", "joint", "oracle")
ORIGIN = 55
MAX_BYTES = 512 * 1024


def build_report() -> dict[str, Any]:
    groups = []
    for i, scenario in enumerate(SCENARIOS):
        rows = []
        exact: dict[str, list[tuple[F, F]]] = {m: [] for m in MODELS}
        deltas = []
        family_weights: dict[str, list[F]] = {"marginal": [], "joint": []}
        recovery = []
        for seed in (400001 + 10 * i, 400002 + 10 * i):
            for path in range(2):
                h = generate(scenario, seed, path)
                window = h[ORIGIN - 47 : ORIGIN + 1]
                r = learn_joint_family(window, MODULES, PORTS)
                target = h[ORIGIN + 1]
                privileged = (
                    oracle(scenario, window[-1])
                    if scenario in BASE_SCENARIOS
                    else independent_law(true_marginal(scenario, window[-1]))
                )
                laws = {
                    "open": r.fits[0].pmf,
                    "structured": r.fits[1].pmf,
                    "equal": r.equal_pmf,
                    "marginal_weighted": r.marginal_weighted_pmf,
                    "joint": r.joint_pmf,
                    "oracle": privileged,
                }
                values = {m: scores(law, target) for m, law in laws.items()}
                for m, v in values.items():
                    exact[m].append(v)
                deltas.append(values["joint"][0] - values["marginal_weighted"][0])
                family_weights["marginal"].append(r.marginal_weights[1])
                family_weights["joint"].append(r.joint_weights[1])
                true_mass = (
                    dict(r.partition_mass)[truth(scenario)] if scenario in BASE_SCENARIOS else None
                )
                if true_mass is not None:
                    recovery.append(true_mass)
                rows.append(
                    {
                        "seed": seed,
                        "path": path,
                        "origin": ORIGIN,
                        "target": target,
                        "history_sha256": sha256(canonical(window)).hexdigest(),
                        "structured_marginal_weight": rounded(r.marginal_weights[1]),
                        "structured_joint_weight": rounded(r.joint_weights[1]),
                        "true_partition_mass": rounded(true_mass)
                        if true_mass is not None
                        else None,
                        "scores": {
                            m: {
                                "joint": rounded(v[0]),
                                "local": rounded(v[1]),
                                "exact_hex_score_sha256": score_digest(v),
                            }
                            for m, v in values.items()
                        },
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
                "mean_structured_weight": {m: rounded(mean(v)) for m, v in family_weights.items()},
                "mean_true_partition_mass": rounded(mean(recovery)) if recovery else None,
                "paired_joint_minus_marginal": {
                    "difference": rounded(mean(deltas)),
                    "wins": sum(x < 0 for x in deltas),
                    "ties": sum(x == 0 for x in deltas),
                    "losses": sum(x > 0 for x in deltas),
                },
            }
        )
        print("COMPLETED", scenario, flush=True)
    report: dict[str, Any] = json.loads(
        canonical(
            {
                "protocol_commit": PROTOCOL,
                "groups": groups,
                "origin_count": 28,
                "score_count": 168,
                "synthetic_only": True,
                "model_promoted": False,
                "forecast_eligible": False,
                "causal_identification": False,
                "action_authorized": False,
                "external_holdout": False,
                "scope": "conditional_prequential_family_partition_mixture_only",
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
                f"{m}={float(F(v['joint'])):.6f}/{float(F(v['local'])):.6f}"
                for m, v in g["summary"].items()
            ),
        )
        print(
            "WEIGHTS",
            *(f"{m}={float(F(v)):.6f}" for m, v in g["mean_structured_weight"].items()),
            "RECOVERY",
            float(F(g["mean_true_partition_mass"]))
            if g["mean_true_partition_mass"] is not None
            else None,
            "PAIRED",
            g["paired_joint_minus_marginal"],
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
