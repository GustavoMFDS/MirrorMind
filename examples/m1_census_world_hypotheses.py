"""Fixed matched synthetic hypothesis comparison; no automatic model selection."""

from __future__ import annotations

import argparse
import json
from fractions import Fraction as F
from hashlib import sha256
from html import escape
from math import prod
from pathlib import Path
from typing import Any

from mirrormind.domains.retail.census_modular import History, State
from mirrormind.domains.retail.census_modular_adaptive import learn_adaptive_ports
from mirrormind.domains.retail.census_port_learning import learn_modular_ports

MODULES = ((0, 1), (2, 3), (4, 5))
PORTS = tuple((p, a) for a in range(6) for p in range(6) if p // 2 != a // 2)
MODELS = ("local", "open", "sparse", "balanced", "adaptive", "oracle")
SCENARIOS = ("local", "cross", "parity", "switch")
ORIGINS = (47, 51, 55, 59)
MAX_BYTES = 1024 * 1024


def truth(scenario: str, t: int) -> tuple[State, ...]:
    if scenario == "switch":
        scenario = "local" if t < 53 else "parity"
    if scenario == "local":
        return tuple((a,) for a in range(6))
    if scenario == "cross":
        return tuple(((a - 2) % 6,) for a in range(6))
    if scenario == "parity":
        return tuple(tuple(sorted((a, (a - 2) % 6))) for a in range(6))
    raise ValueError("unknown scenario")


def fixture(scenario: str, seed: int, path: int) -> History:
    def draw(t: int, a: int) -> int:
        return sha256(f"hyp-v1:{seed}:{path}:{t}:{a}".encode("ascii")).digest()[0] % 4

    states = [tuple(1 if draw(0, a) < 2 else -1 for a in range(6))]
    for t in range(1, 64):
        prev = states[-1]
        states.append(
            tuple(
                prod(prev[p] for p in ps) * (1 if draw(t, a) < 3 else -1)
                for a, ps in enumerate(truth(scenario, t))
            )
        )
    return tuple(states)


def canonical(value: Any) -> bytes:
    def encode(x: Any) -> str:
        if isinstance(x, F):
            return str(x)
        raise TypeError("unsupported report value")

    return json.dumps(
        value,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=True,
        allow_nan=False,
        default=encode,
    ).encode("ascii")


def issue(history: History) -> dict[str, Any]:
    """All fitted hypotheses receive exactly the same observed window."""
    if len(history) != 48:
        raise ValueError("48 observed states required")
    out = {}
    for name, ports, penalty, balanced in (
        ("local", (), F(1), False),
        ("open", PORTS, F(1), False),
        ("sparse", PORTS, F(1, 4), False),
        ("balanced", PORTS, F(1), True),
    ):
        r = learn_modular_ports(
            history, MODULES, ports, external_penalty=penalty, balanced=balanced
        )
        out[name] = {"positive": r.positive, "ports": r.port_mass, "map": r.map_parents}
    r2 = learn_adaptive_ports(history, MODULES, PORTS)
    out["adaptive"] = {"positive": r2.positive, "ports": r2.port_mass, "map": r2.map_parents}
    return out


def _scores(positive: tuple[F, ...], actual: State) -> tuple[F, F]:
    norm = prod((v * v + (1 - v) ** 2 for v in positive), start=F(1))
    observed = prod(
        (v if y == 1 else 1 - v for v, y in zip(positive, actual, strict=True)), start=F(1)
    )
    return 1 + norm - 2 * observed, sum(
        ((v - int(y == 1)) ** 2 for v, y in zip(positive, actual, strict=True)), F()
    ) / 6


def score(
    issued: dict[str, Any], actual: State, observed_graph: tuple[State, ...], oracle: tuple[F, ...]
) -> dict[str, Any]:
    true = {(p, a) for a, ps in enumerate(observed_graph) for p in ps if p // 2 != a // 2}
    result: dict[str, Any] = {}
    for name in MODELS:
        if name == "oracle":
            joint, local = _scores(oracle, actual)
            result[name] = {
                "joint_brier": joint,
                "local_brier": local,
                "port_brier": None,
                "tp": None,
                "fp": None,
                "fn": None,
            }
            continue
        row = issued[name]
        joint, local = _scores(row["positive"], actual)
        mass = {(p, a): v for p, a, v in row["ports"]}
        selected = {(p, a) for a, ps in enumerate(row["map"]) for p in ps if p // 2 != a // 2}
        port_brier = sum(
            ((mass.get(edge, F()) - int(edge in true)) ** 2 for edge in PORTS), F()
        ) / len(PORTS)
        result[name] = {
            "joint_brier": joint,
            "local_brier": local,
            "port_brier": port_brier,
            "tp": len(selected & true),
            "fp": len(selected - true),
            "fn": len(true - selected),
        }
    return result


def _mean(values: list[F]) -> F:
    # Round only aggregate publication values; retain exact per-origin evidence.
    return F(round(sum(values, F()) / len(values) * 10**8), 10**8)


def summarize(rows: list[dict[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for name in MODELS:
        metrics = [r["scores"][name] for r in rows]
        item: dict[str, Any] = {k: _mean([F(m[k]) for m in metrics]) for k in ("joint_brier", "local_brier")}
        if name != "oracle":
            item["port_brier"] = _mean([F(m["port_brier"]) for m in metrics])
            tp, fp, fn = (sum(m[k] for m in metrics) for k in ("tp", "fp", "fn"))
            item["precision"] = F(tp, tp + fp) if tp + fp else None
            item["recall"] = F(tp, tp + fn) if tp + fn else None
        result[name] = item
    return result


def build_report() -> dict[str, Any]:
    groups = []
    for i, s in enumerate(SCENARIOS):
        rows = []
        for seed in (340001 + i, 341001 + i):
            for k in range(2):
                states = fixture(s, seed, k)
                for t in ORIGINS:
                    h = states[t - 47 : t + 1]
                    issued = issue(h)
                    oracle = tuple(
                        F(3, 4) if prod(h[-1][p] for p in ps) == 1 else F(1, 4)
                        for ps in truth(s, t + 1)
                    )
                    scores = score(issued, states[t + 1], truth(s, t), oracle)
                    rows.append(
                        {
                            "seed": seed,
                            "path": k,
                            "origin": t,
                            "observed_start": t - 47,
                            "observed_end": t,
                            "target": t + 1,
                            "phase": "pre"
                            if s == "switch" and t < 53
                            else "post"
                            if s == "switch"
                            else "stable",
                            "history_sha256": sha256(canonical(h)).hexdigest(),
                            "scores": scores,
                            "issuance_sha256": sha256(canonical(issued)).hexdigest(),
                        }
                    )
        groups.append(
            {
                "scenario": s,
                "rows": rows,
                "summary": summarize(rows),
                "phases": {
                    phase: summarize([r for r in rows if r["phase"] == phase])
                    for phase in ("pre", "post")
                }
                if s == "switch"
                else {},
            }
        )
    report: dict[str, Any] = json.loads(
        canonical(
            {
                "schema": "mirrormind.synthetic-hypothesis-comparison.v1",
                "groups": groups,
                "scope": {
                    "models": MODELS,
                    "origins": ORIGINS,
                    "history_length": 48,
                    "horizon": 1,
                    "paths_per_seed": 2,
                    "candidate_ports": PORTS,
                    "modules": MODULES,
                },
                "origin_count": 64,
                "score_count": 384,
                "synthetic_only": True,
                "holdout_executed": False,
                "forecast_eligible": False,
                "action_authorized": False,
                "causal_identification": False,
                "model_promoted": False,
                "limitations": [
                    "Matched exploratory synthetic paths, not an independent empirical holdout.",
                    "Oracle knows the next generator mechanism and is not a deployable fitted model.",
                    "Structural scores use the last observed mechanism, not the future target.",
                    "Unlisted candidate ports receive zero mass for comparison on a common edge universe.",
                    "Overlapping histories and small path count preclude independent-origin significance claims.",
                    "No automatic winner, calibrated graph discovery or causal authority.",
                ],
            }
        )
    )
    report["report_sha256"] = sha256(canonical(report)).hexdigest()
    return report


def verify_report(raw: bytes) -> bool:
    return type(raw) is bytes and len(raw) <= MAX_BYTES and raw == canonical(build_report())


def render_html(report: dict[str, Any]) -> str:
    def esc(v: Any) -> str:
        return escape(str(v), quote=True)

    def number(v: Any) -> str:
        return "N/A" if v is None else f"{float(F(v)):.5f}"

    def table(summary: dict[str, Any], label: str) -> str:
        return (
            "<div class='scroll'><table><caption>"
            + esc(label)
            + "</caption><thead><tr>"
            + "".join(
                "<th scope='col'>" + v + "</th>"
                for v in (
                    "Hypothesis",
                    "Joint Brier",
                    "Local Brier",
                    "Port Brier",
                    "MAP precision",
                    "MAP recall",
                )
            )
            + "</tr></thead><tbody>"
            + "".join(
                "<tr><th scope='row'>"
                + esc(name)
                + "</th>"
                + "".join(
                    "<td>" + number(summary[name].get(k)) + "</td>"
                    for k in ("joint_brier", "local_brier", "port_brier", "precision", "recall")
                )
                + "</tr>"
                for name in MODELS
            )
            + "</tbody></table></div>"
        )

    out = [
        """<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>MirrorMind Hypothesis Observatory</title><style>
*{box-sizing:border-box}body{margin:0;background:#111820;color:#eef4fb;font:16px/1.5 system-ui}main{max-width:1060px;margin:auto;padding:clamp(12px,3vw,32px)}section{background:#1c2733;border:1px solid #405365;border-radius:10px;padding:16px;margin:20px 0}a{color:#80e4cf}.scroll{overflow-x:auto;max-width:100%}table{width:100%;border-collapse:collapse;font-variant-numeric:tabular-nums}td,th{padding:8px;border-bottom:1px solid #405365;text-align:left}caption{text-align:left;font-weight:bold;margin:8px 0}code{overflow-wrap:anywhere}.warning{border-left:4px solid #f1c76b;padding-left:12px}</style></head><body><main><h1>MirrorMind Hypothesis Observatory</h1><p class="warning">Synthetic exploratory comparison only. No model promoted, no causal or operational authority.</p><p>All fitted hypotheses receive the same 48 observed states and one-step target. Lower Brier is better. The oracle is privileged. N/A means the metric is undefined or not applicable.</p><p><a href="world_hypotheses.json">Exact report JSON</a></p>"""
    ]
    for group in report["groups"]:
        out.append(
            "<section><h2>"
            + esc(group["scenario"]).title()
            + "</h2>"
            + table(group["summary"], "Matched origins")
        )
        for phase, summary in group["phases"].items():
            out.append(table(summary, phase + "-shift issuance"))
        out.append("</section>")
    out.append(
        "<section><h2>Limitations</h2><ul>"
        + "".join("<li>" + esc(v) + "</li>" for v in report["limitations"])
        + "</ul><p>Digest: <code>"
        + esc(report["report_sha256"])
        + "</code></p></section></main></body></html>"
    )
    return "".join(out)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--output-dir", type=Path)
    group.add_argument("--verify", type=Path)
    args = parser.parse_args()
    if args.verify:
        with args.verify.open("rb") as stream:
            raw = stream.read(MAX_BYTES + 1)
        matched = verify_report(raw)
        print("REPLAY MATCH" if matched else "REPLAY MISMATCH")
        return 0 if matched else 1
    report = build_report()
    raw = canonical(report)
    if len(raw) > MAX_BYTES:
        raise ValueError("bounded report exceeded")
    args.output_dir.mkdir(parents=True, exist_ok=False)
    (args.output_dir / "world_hypotheses.json").write_bytes(raw)
    (args.output_dir / "world_hypotheses.html").write_text(render_html(report), encoding="utf-8")
    print(report["report_sha256"])
    for g in report["groups"]:
        print(
            g["scenario"], *(f"{m}={float(F(g['summary'][m]['joint_brier'])):.6f}" for m in MODELS)
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
