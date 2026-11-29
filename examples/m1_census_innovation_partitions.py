"""Fixed exploratory comparison of disjoint predictive innovation partitions."""

from __future__ import annotations

import argparse
import json
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations
from pathlib import Path
from typing import Any

from examples.m1_census_shared_innovations import (
    MODULES,
    ORIGINS,
    PORTS,
    SCENARIOS,
    canonical,
    fixture,
    mean,
    oracle,
    rounded,
    scores,
)
from mirrormind.domains.retail.census_innovation_partitions import (
    Partition,
    learn_innovation_partitions,
)
from mirrormind.domains.retail.census_shared_innovations import learn_shared_innovations

PROTOCOL = "83725522bb69753555486aa0b05edae5523a4996"
MODELS = ("independent", "single", "partition", "oracle")


def truth(scenario: str) -> Partition:
    if scenario in ("independent", "cross"):
        return tuple((a,) for a in range(6))
    if scenario == "two_groups":
        return ((0, 1, 2), (3, 4, 5))
    if scenario in ("shared", "opposite"):
        return (tuple(range(6)),)
    raise ValueError("unknown generator")


def score_digest(values: tuple[F, F]) -> str:
    # Hexadecimal integers avoid decimal digit conversion limits without
    # changing exact rational values or interpreter security settings.
    return sha256(
        canonical(tuple((hex(v.numerator), hex(v.denominator)) for v in values))
    ).hexdigest()


def build_report() -> dict[str, Any]:
    groups = []
    for i, scenario in enumerate(SCENARIOS):
        actual_partition = truth(scenario)
        pairs = {(a, b) for block in actual_partition for a, b in combinations(block, 2)}
        rows = []
        diffs = []
        recovery = []
        pair_losses = []
        exact: dict[str, list[tuple[F, F]]] = {m: [] for m in MODELS}
        for seed in (370001 + 10 * i, 370002 + 10 * i):
            for path in range(2):
                h = fixture(scenario, seed, path)
                path_diffs = []
                for t in ORIGINS:
                    window = h[t - 47 : t + 1]
                    r = learn_innovation_partitions(window, MODULES, PORTS)
                    single = learn_shared_innovations(window, MODULES, PORTS)
                    assert r.positive == single.positive
                    laws = {
                        "independent": single.independent_pmf,
                        "single": single.mixture_pmf,
                        "partition": r.pmf,
                        "oracle": oracle(scenario, window[-1]),
                    }
                    values = {m: scores(law, h[t + 1]) for m, law in laws.items()}
                    assert values["independent"][1] == values["single"][1] == values["partition"][1]
                    for m, v in values.items():
                        exact[m].append(v)
                    path_diffs.append(values["partition"][0] - values["single"][0])
                    true_mass = dict(r.posterior)[actual_partition]
                    pair_loss = (
                        sum(((p - int((a, b) in pairs)) ** 2 for a, b, p in r.pair_mass), F()) / 15
                    )
                    recovery.append(true_mass)
                    pair_losses.append(pair_loss)
                    rows.append(
                        {
                            "seed": seed,
                            "path": path,
                            "origin": t,
                            "target": h[t + 1],
                            "history_sha256": sha256(canonical(window)).hexdigest(),
                            "map_partition": r.map_partition,
                            "true_partition_mass": rounded(true_mass),
                            "pair_brier": rounded(pair_loss),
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
                diffs.append(mean(path_diffs))
        groups.append(
            {
                "scenario": scenario,
                "rows": rows,
                "true_partition": actual_partition,
                "summary": {
                    m: {
                        "joint": rounded(mean([v[0] for v in values])),
                        "local": rounded(mean([v[1] for v in values])),
                    }
                    for m, values in exact.items()
                },
                "mean_true_partition_mass": rounded(mean(recovery)),
                "mean_pair_brier": rounded(mean(pair_losses)),
                "mean_difference_partition_minus_single": rounded(mean(diffs)),
                "path_wins": sum(v < 0 for v in diffs),
                "path_ties": sum(v == 0 for v in diffs),
                "path_losses": sum(v > 0 for v in diffs),
            }
        )
        print("COMPLETED", scenario, flush=True)
    report: dict[str, Any] = json.loads(
        canonical(
            {
                "protocol_commit": PROTOCOL,
                "groups": groups,
                "origin_count": 60,
                "score_count": 240,
                "synthetic_only": True,
                "model_promoted": False,
                "forecast_eligible": False,
                "causal_identification": False,
                "action_authorized": False,
                "external_holdout": False,
                "scope": "conditional_predictive_disjoint_partition_only",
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
    if args.verify:
        with args.verify.open("rb") as stream:
            old = stream.read(512 * 1024 + 1)
        print("REPLAY MATCH" if old == raw else "REPLAY MISMATCH")
        return 0 if old == raw else 1
    with args.output.open("xb") as stream:
        stream.write(raw)
    print("REPORT", r["report_sha256"])
    for g in r["groups"]:
        print(
            g["scenario"],
            *(f"{m}={float(F(v['joint'])):.6f}" for m, v in g["summary"].items()),
            "true_mass",
            float(F(g["mean_true_partition_mass"])),
            "pair_brier",
            float(F(g["mean_pair_brier"])),
            "paired",
            g["path_wins"],
            g["path_ties"],
            g["path_losses"],
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
