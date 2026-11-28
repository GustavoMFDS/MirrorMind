"""Fixed exploratory frozen predictive dynamics pilot."""

from __future__ import annotations

import argparse
import json
from collections import defaultdict
from fractions import Fraction as F
from hashlib import sha256
from itertools import product
from math import prod
from pathlib import Path
from typing import Any

from examples.m1_census_innovation_partitions import score_digest
from examples.m1_census_shared_innovations import canonical, mean, rounded
from mirrormind.domains.retail.census_frozen_dynamics import predict_frozen_dynamics
from mirrormind.domains.retail.census_modular import PMF, History, State

PROTOCOL = "67539c1b07b64e74a1457da1715530355fcf8aee"
SCENARIOS = ("independent", "ring", "shared_ring", "shared_parity")
MODELS = ("persistent", "redrawn", "oracle")
MODULES = ((0,), (1,), (2,))
PORTS = tuple((a, b) for a in range(3) for b in range(3) if a != b)
STATES = tuple(product((-1, 1), repeat=3))
AXES = (0, 2)
ORIGIN = 55
MAX_BYTES = 512 * 1024


def mode(scenario: str, prev: State) -> State:
    return tuple(
        prev[(a - 1) % 3] * (prev[a] if scenario == "shared_parity" else 1) for a in range(3)
    )


def fixture(scenario: str, seed: int) -> History:
    def draw(t: int, a: int) -> int:
        return sha256(f"frozen-v1:{seed}:{t}:{a}".encode("ascii")).digest()[0] % 4

    h = [tuple(1 if draw(0, a) < 2 else -1 for a in range(3))]
    for t in range(1, 64):
        if scenario == "independent":
            h.append(tuple(1 if draw(t, a) < 2 else -1 for a in range(3)))
        else:
            m = mode(scenario, h[-1])
            h.append(
                tuple(
                    v * (1 if draw(t, 0 if scenario.startswith("shared") else a) < 3 else -1)
                    for a, v in enumerate(m)
                )
            )
    return tuple(h)


def oracle_kernel(scenario: str, prev: State) -> dict[State, F]:
    if scenario == "independent":
        return dict.fromkeys(STATES, F(1, 8))
    m = mode(scenario, prev)
    if scenario.startswith("shared"):
        return {m: F(3, 4), tuple(-x for x in m): F(1, 4)}
    return {
        s: prod((F(3, 4) if x == y else F(1, 4) for x, y in zip(s, m, strict=True)), start=F(1))
        for s in STATES
    }


def oracle_path(scenario: str, start: State, horizon: int) -> tuple[PMF, PMF]:
    kernels = {s: oracle_kernel(scenario, s) for s in STATES}
    terminal: dict[State, F] = defaultdict(F)
    cumulative: dict[State, F] = defaultdict(F)
    for path in product(STATES, repeat=horizon):
        mass = F(1)
        prev = start
        for s in path:
            mass *= kernels[prev].get(s, F())
            prev = s
        if mass:
            terminal[path[-1]] += mass
            cumulative[tuple(sum(s[a] for s in path) for a in AXES)] += mass
    assert sum(terminal.values()) == sum(cumulative.values()) == 1
    return tuple(sorted(terminal.items())), tuple(sorted(cumulative.items()))


def brier(law: PMF, target: State) -> F:
    return 1 + sum((v * v for _, v in law), F()) - 2 * dict(law).get(target, F())


def tv(a: PMF, b: PMF) -> F:
    left, right = dict(a), dict(b)
    return (
        sum((abs(left.get(s, F()) - right.get(s, F())) for s in left.keys() | right.keys()), F())
        / 2
    )


def build_report() -> dict[str, Any]:
    groups = []
    for i, scenario in enumerate(SCENARIOS):
        paths = {seed: fixture(scenario, seed) for seed in range(410001 + 10 * i, 410005 + 10 * i)}
        for horizon in (2, 3):
            rows = []
            exact: dict[str, list[tuple[F, F]]] = {m: [] for m in MODELS}
            distances = []
            for seed, h in paths.items():
                window = h[ORIGIN - 47 : ORIGIN + 1]
                target = h[ORIGIN + 1 : ORIGIN + 1 + horizon]
                a = predict_frozen_dynamics(window, MODULES, PORTS, AXES, horizon)
                b = predict_frozen_dynamics(window, MODULES, PORTS, AXES, horizon, persistent=False)
                laws = {
                    "persistent": (a.terminal, a.cumulative),
                    "redrawn": (b.terminal, b.cumulative),
                    "oracle": oracle_path(scenario, window[-1], horizon),
                }
                cumulative = tuple(sum(s[axis] for s in target) for axis in AXES)
                values = {
                    m: (brier(t, target[-1]), brier(c, cumulative)) for m, (t, c) in laws.items()
                }
                for m, v in values.items():
                    exact[m].append(v)
                distances.append(tv(a.cumulative, b.cumulative))
                rows.append(
                    {
                        "seed": seed,
                        "origin": ORIGIN,
                        "horizon": horizon,
                        "history_sha256": sha256(canonical(window)).hexdigest(),
                        "terminal_target": target[-1],
                        "cumulative_target": cumulative,
                        "cumulative_tv": rounded(distances[-1]),
                        "scores": {
                            m: {
                                "terminal": rounded(v[0]),
                                "cumulative": rounded(v[1]),
                                "exact_hex_score_sha256": score_digest(v),
                            }
                            for m, v in values.items()
                        },
                    }
                )
            differences = [
                a[1] - b[1] for a, b in zip(exact["persistent"], exact["redrawn"], strict=True)
            ]
            groups.append(
                {
                    "scenario": scenario,
                    "horizon": horizon,
                    "rows": rows,
                    "summary": {
                        m: {
                            "terminal": rounded(mean([v[0] for v in values])),
                            "cumulative": rounded(mean([v[1] for v in values])),
                        }
                        for m, values in exact.items()
                    },
                    "mean_cumulative_tv": rounded(mean(distances)),
                    "paired": {
                        "difference": rounded(mean(differences)),
                        "wins": sum(v < 0 for v in differences),
                        "ties": sum(v == 0 for v in differences),
                        "losses": sum(v > 0 for v in differences),
                    },
                }
            )
            print("COMPLETED", scenario, horizon, flush=True)
    r: dict[str, Any] = json.loads(
        canonical(
            {
                "protocol_commit": PROTOCOL,
                "groups": groups,
                "origin_count": 16,
                "query_count": 32,
                "score_count": 96,
                "synthetic_only": True,
                "external_holdout": False,
                "forecast_eligible": False,
                "action_authorized": False,
                "causal_identification": False,
                "model_promoted": False,
                "scope": "conditional_frozen_predictive_dynamics_only",
            }
        )
    )
    r["report_sha256"] = sha256(canonical(r)).hexdigest()
    return r


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument("--output", type=Path)
    g.add_argument("--verify", type=Path)
    args = p.parse_args()
    r = build_report()
    raw = canonical(r)
    if len(raw) > MAX_BYTES:
        raise ValueError("report too large")
    if args.verify:
        with args.verify.open("rb") as stream:
            old = stream.read(MAX_BYTES + 1)
        print("REPLAY MATCH" if old == raw else "REPLAY MISMATCH")
        return 0 if old == raw else 1
    with args.output.open("xb") as stream:
        stream.write(raw)
    print("REPORT", r["report_sha256"])
    for group in r["groups"]:
        print(
            group["scenario"],
            group["horizon"],
            *(
                f"{m}={float(F(v['terminal'])):.6f}/{float(F(v['cumulative'])):.6f}"
                for m, v in group["summary"].items()
            ),
            "TV",
            float(F(group["mean_cumulative_tv"])),
            "PAIRED",
            group["paired"],
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
