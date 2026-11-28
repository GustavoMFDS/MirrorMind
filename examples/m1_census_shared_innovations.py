"""Locked exploratory shared innovation study."""

from __future__ import annotations

import argparse
import json
from fractions import Fraction as F
from hashlib import sha256
from itertools import product
from math import prod
from pathlib import Path
from typing import Any

from mirrormind.domains.retail.census_modular import PMF, History, State
from mirrormind.domains.retail.census_shared_innovations import learn_shared_innovations

SCENARIOS = ("independent", "cross", "shared", "two_groups", "opposite")
MODULES = ((0, 1), (2, 3), (4, 5))
PORTS = tuple((p, a) for a in range(6) for p in range(6) if p // 2 != a // 2)
STATES = tuple(product((-1, 1), repeat=6))
ORIGINS = (47, 55, 59)
PROTOCOL = "707cc3728d2b652c8bbbcce287dc602f1a370218"


def fixture(scenario: str, seed: int, path: int) -> History:
    def draw(t: int, a: int) -> int:
        return sha256(f"shock-v1:{seed}:{path}:{t}:{a}".encode("ascii")).digest()[0] % 4

    states = [tuple(1 if draw(0, a) < 2 else -1 for a in range(6))]
    for t in range(1, 64):
        prev = states[-1]
        if scenario == "independent":
            nxt = tuple(1 if draw(t, a) < 2 else -1 for a in range(6))
        else:
            flips = tuple(
                1
                if draw(t, a if scenario == "cross" else a // 3 if scenario == "two_groups" else 0)
                < 3
                else -1
                for a in range(6)
            )
            if scenario == "opposite":
                flips = tuple(v if a < 3 else -v for a, v in enumerate(flips))
            nxt = tuple(prev[(a - 2) % 6] * v for a, v in enumerate(flips))
        states.append(nxt)
    return tuple(states)


def oracle(scenario: str, prev: State) -> PMF:
    if scenario == "independent":
        return tuple((s, F(1, 64)) for s in STATES)
    modes = tuple(
        prev[(a - 2) % 6] * (-1 if scenario == "opposite" and a >= 3 else 1) for a in range(6)
    )
    if scenario in ("shared", "opposite"):
        return tuple(sorted(((modes, F(3, 4)), (tuple(-v for v in modes), F(1, 4)))))
    if scenario == "two_groups":
        return tuple(
            sorted(
                (
                    tuple(v * signs[a // 3] for a, v in enumerate(modes)),
                    prod((F(3, 4) if x == 1 else F(1, 4) for x in signs), start=F(1)),
                )
                for signs in product((-1, 1), repeat=2)
            )
        )
    return tuple(
        (
            s,
            prod(
                (F(3, 4) if x == m else F(1, 4) for x, m in zip(s, modes, strict=True)), start=F(1)
            ),
        )
        for s in STATES
    )


def scores(law: PMF, target: State) -> tuple[F, F]:
    joint = 1 + sum((v * v for _, v in law), F()) - 2 * dict(law).get(target, F())
    p = tuple(sum((v for s, v in law if s[a] == 1), F()) for a in range(6))
    local = sum(((v - int(y == 1)) ** 2 for v, y in zip(p, target, strict=True)), F()) / 6
    return joint, local


def mean(values: list[F]) -> F:
    return sum(values, F()) / len(values)


def rounded(v: F) -> F:
    return F(round(v * 10**8), 10**8)


def canonical(value: Any) -> bytes:
    def encode(x: Any) -> str:
        if isinstance(x, F):
            return str(x)
        raise TypeError("unsupported value")

    return json.dumps(
        value, sort_keys=True, separators=(",", ":"), default=encode, allow_nan=False
    ).encode("ascii")


def build_report() -> dict[str, Any]:
    groups = []
    for i, scenario in enumerate(SCENARIOS):
        rows = []
        diffs = []
        weights = []
        exact: dict[str, list[tuple[F, F]]] = {m: [] for m in ("independent", "mixture", "oracle")}
        for seed in (360001 + 10 * i, 360002 + 10 * i):
            for path in range(2):
                h = fixture(scenario, seed, path)
                path_diffs = []
                for t in ORIGINS:
                    window = h[t - 47 : t + 1]
                    r = learn_shared_innovations(window, MODULES, PORTS)
                    target = h[t + 1]
                    laws = {
                        "independent": r.independent_pmf,
                        "mixture": r.mixture_pmf,
                        "oracle": oracle(scenario, window[-1]),
                    }
                    values = {m: scores(law, target) for m, law in laws.items()}
                    assert values["independent"][1] == values["mixture"][1]
                    for m, v in values.items():
                        exact[m].append(v)
                    path_diffs.append(values["mixture"][0] - values["independent"][0])
                    weights.append(r.shared_weight)
                    rows.append(
                        {
                            "seed": seed,
                            "path": path,
                            "origin": t,
                            "target": target,
                            "history_sha256": sha256(canonical(window)).hexdigest(),
                            "shared_weight": rounded(r.shared_weight),
                            "scores": {
                                m: {
                                    "joint": rounded(v[0]),
                                    "local": rounded(v[1]),
                                    "exact_sha256": sha256(canonical(v)).hexdigest(),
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
                "summary": {
                    m: {
                        "joint": rounded(mean([v[0] for v in values])),
                        "local": rounded(mean([v[1] for v in values])),
                    }
                    for m, values in exact.items()
                },
                "mean_shared_weight": rounded(mean(weights)),
                "mean_difference": rounded(mean(diffs)),
                "path_wins": sum(v < 0 for v in diffs),
                "path_ties": sum(v == 0 for v in diffs),
                "path_losses": sum(v > 0 for v in diffs),
            }
        )
    report: dict[str, Any] = json.loads(
        canonical(
            {
                "protocol_commit": PROTOCOL,
                "groups": groups,
                "origin_count": 60,
                "score_count": 180,
                "synthetic_only": True,
                "model_promoted": False,
                "forecast_eligible": False,
                "causal_identification": False,
                "action_authorized": False,
                "external_holdout": False,
                "scope": "one_step_mode_aligned_predictive_mixture_only",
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
            "weight",
            float(F(g["mean_shared_weight"])),
            "paired",
            g["path_wins"],
            g["path_ties"],
            g["path_losses"],
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
