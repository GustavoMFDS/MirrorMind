"""WO-08 locked synthetic stress evaluation; no automatic promotion."""

from __future__ import annotations

import argparse
import json
from fractions import Fraction as F
from hashlib import sha256
from html import escape
from itertools import product
from math import prod
from pathlib import Path
from typing import Any

from examples.m1_census_world_hypotheses import _scores, issue
from mirrormind.domains.retail.census_modular import History, State

PROTOCOL = "fb746b78b917423be944178c6062507d750abc46"
SCENARIOS = ("independent", "cross", "double_shift", "common_shock")
MODELS = ("local", "open", "sparse", "balanced", "adaptive", "fair", "frequency", "oracle")
ORIGINS = (47, 51, 55, 59)
STATES = tuple(product((-1, 1), repeat=6))
MAX_BYTES = 1024 * 1024


def canonical(value: Any) -> bytes:
    def encode(x: Any) -> str:
        if isinstance(x, F):
            return str(x)
        raise TypeError("unsupported value")

    return json.dumps(
        value,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=True,
        allow_nan=False,
        default=encode,
    ).encode("ascii")


def digest(value: Any) -> str:
    return sha256(canonical(value)).hexdigest()


def parents(scenario: str, t: int, a: int) -> State:
    if scenario == "double_shift":
        if t < 50:
            return (a,)
        if t < 56:
            return tuple(sorted((a, (a - 2) % 6)))
    if scenario in ("cross", "double_shift", "common_shock"):
        return ((a - 2) % 6,)
    if scenario == "independent":
        return ()
    raise ValueError("unknown scenario")


def fixture(scenario: str, seed: int, path: int) -> History:
    if scenario not in SCENARIOS:
        raise ValueError("unknown scenario")

    def draw(t: int, a: int) -> int:
        return sha256(f"wo08-v1:{seed}:{path}:{t}:{a}".encode("ascii")).digest()[0] % 4

    rows = [tuple(1 if draw(0, a) < 2 else -1 for a in range(6))]
    for t in range(1, 64):
        prev = rows[-1]
        if scenario == "independent":
            nxt = tuple(1 if draw(t, a) < 2 else -1 for a in range(6))
        else:
            nxt = tuple(
                prod(prev[p] for p in parents(scenario, t, a))
                * (1 if draw(t, 0 if scenario == "common_shock" else a) < 3 else -1)
                for a in range(6)
            )
        rows.append(nxt)
    return tuple(rows)


def oracle_law(scenario: str, t: int, prev: State) -> tuple[tuple[State, F], ...]:
    if scenario == "independent":
        return tuple((s, F(1, 64)) for s in STATES)
    predicted = tuple(prod(prev[p] for p in parents(scenario, t, a)) for a in range(6))
    if scenario == "common_shock":
        return tuple(sorted(((predicted, F(3, 4)), (tuple(-x for x in predicted), F(1, 4)))))
    return tuple(
        (
            s,
            prod(
                (F(3, 4) if x == y else F(1, 4) for x, y in zip(s, predicted, strict=True)),
                start=F(1),
            ),
        )
        for s in STATES
    )


def law_scores(law: tuple[tuple[State, F], ...], target: State) -> tuple[F, F]:
    joint = sum((p * p for _, p in law), F()) + 1 - 2 * sum((p for s, p in law if s == target), F())
    positive = tuple(sum((p for s, p in law if s[a] == 1), F()) for a in range(6))
    local = sum(((p - int(y == 1)) ** 2 for p, y in zip(positive, target, strict=True)), F()) / 6
    return joint, local


def fitted(history: History) -> dict[str, tuple[F, ...]]:
    rows = issue(history)
    result = {name: tuple(row["positive"]) for name, row in rows.items()}
    result["fair"] = (F(1, 2),) * 6
    result["frequency"] = tuple(
        F(1 + sum(s[a] == 1 for s in history), len(history) + 2) for a in range(6)
    )
    return result


def rounded(value: F) -> F:
    return F(round(value * 10**8), 10**8)


def mean(values: list[F]) -> F:
    return sum(values, F()) / len(values)


def evaluate(
    scenario: str, seed: int, path: int
) -> tuple[list[dict[str, Any]], dict[str, list[tuple[F, F]]]]:
    h = fixture(scenario, seed, path)
    rows = []
    exact: dict[str, list[tuple[F, F]]] = {m: [] for m in MODELS}
    for t in ORIGINS:
        observed = h[t - 47 : t + 1]
        issued = fitted(observed)
        actual = h[t + 1]
        scores = {m: _scores(p, actual) for m, p in issued.items()}
        scores["oracle"] = law_scores(oracle_law(scenario, t + 1, observed[-1]), actual)
        for m in MODELS:
            exact[m].append(scores[m])
        rows.append(
            {
                "seed": seed,
                "path": path,
                "origin": t,
                "observed_start": t - 47,
                "observed_end": t,
                "target_time": t + 1,
                "target": actual,
                "history_sha256": digest(observed),
                "issuance_sha256": digest(issued),
                "scores": {
                    m: {
                        "joint_brier": rounded(scores[m][0]),
                        "local_brier": rounded(scores[m][1]),
                        "exact_score_sha256": digest(scores[m]),
                    }
                    for m in MODELS
                },
            }
        )
    return rows, exact


def build_report() -> dict[str, Any]:
    groups = []
    for i, s in enumerate(SCENARIOS):
        all_scores: dict[str, list[tuple[F, F]]] = {m: [] for m in MODELS}
        diffs: dict[str, list[F]] = {"open": [], "frequency": []}
        rows = []
        for seed in range(350001 + 10 * i, 350005 + 10 * i):
            for path in range(2):
                part, exact = evaluate(s, seed, path)
                rows.extend(part)
                for m in MODELS:
                    all_scores[m].extend(exact[m])
                for control, differences in diffs.items():
                    differences.append(
                        mean(
                            [
                                a[0] - b[0]
                                for a, b in zip(exact["adaptive"], exact[control], strict=True)
                            ]
                        )
                    )
        summary = {
            m: {
                "joint_brier": rounded(mean([v[0] for v in values])),
                "local_brier": rounded(mean([v[1] for v in values])),
            }
            for m, values in all_scores.items()
        }
        paired = {
            m: {
                "mean_difference": rounded(mean(ds)),
                "wins": sum(v < 0 for v in ds),
                "ties": sum(v == 0 for v in ds),
                "losses": sum(v > 0 for v in ds),
                "path_mean_differences": tuple(rounded(v) for v in ds),
            }
            for m, ds in diffs.items()
        }
        groups.append({"scenario": s, "rows": rows, "summary": summary, "paired": paired})
    report: dict[str, Any] = json.loads(
        canonical(
            {
                "schema": "mirrormind.synthetic-world-validation.v1",
                "protocol_commit": PROTOCOL,
                "groups": groups,
                "scope": {
                    "models": MODELS,
                    "origins": ORIGINS,
                    "history_length": 48,
                    "horizon": 1,
                    "paths_per_scenario": 8,
                    "rounding": "1e-8",
                },
                "origin_count": 128,
                "score_count": 1024,
                "synthetic_only": True,
                "externally_controlled_holdout": False,
                "model_promoted": False,
                "forecast_eligible": False,
                "causal_identification": False,
                "action_authorized": False,
                "limitations": [
                    "Fresh protocol-locked synthetic fixtures, not an external holdout.",
                    "Common shock violates conditional independence of fitted local likelihoods.",
                    "Overlapping origins are not independent trials; paired counts are descriptive.",
                    "Oracle is privileged, not a guaranteed minimum realized sample loss.",
                    "No tuning, calibrated empirical forecasts, causal identification or operational authority.",
                ],
            }
        )
    )
    report["report_sha256"] = digest(report)
    return report


def verify_report(raw: bytes) -> bool:
    return type(raw) is bytes and len(raw) <= MAX_BYTES and raw == canonical(build_report())


def render_html(report: dict[str, Any]) -> str:
    def esc(v: Any) -> str:
        return escape(str(v), quote=True)

    def num(v: Any) -> str:
        return f"{float(F(v)):.6f}"

    out = [
        """<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>MirrorMind Synthetic Stress Evaluation</title><style>body{background:#111820;color:#eef4fb;font:16px/1.5 system-ui;margin:0}main{max-width:1020px;margin:auto;padding:clamp(12px,3vw,32px)}section{background:#1c2733;padding:16px;border-radius:10px;margin:16px 0}table{border-collapse:collapse;width:100%;font-variant-numeric:tabular-nums}th,td{text-align:left;padding:8px;border-bottom:1px solid #405365}caption{text-align:left;font-weight:bold}a{color:#80e4cf}.scroll{overflow-x:auto}code{overflow-wrap:anywhere}</style></head><body><main><h1>WO-08 | Locked synthetic stress evaluation</h1><p>128 matched origins, 1,024 scores. Lower Brier is better. No model promoted. No real-world authority.</p><p>Common-shock fixtures deliberately violate fitted conditional independence. Path-level win counts are descriptive. <a href="world_validation.json">Canonical report JSON</a></p>"""
    ]
    for g in report["groups"]:
        out.append(
            "<section><h2>"
            + esc(g["scenario"])
            + "</h2><div class='scroll'><table><caption>Matched losses</caption><thead><tr><th>Model</th><th>Joint Brier</th><th>Local Brier</th></tr></thead><tbody>"
        )
        for m in MODELS:
            x = g["summary"][m]
            out.append(
                "<tr><th scope='row'>"
                + esc(m)
                + "</th><td>"
                + num(x["joint_brier"])
                + "</td><td>"
                + num(x["local_brier"])
                + "</td></tr>"
            )
        out.append("</tbody></table></div><h3>Adaptive minus control | paired path means</h3>")
        for m, x in g["paired"].items():
            out.append(
                "<p>"
                + esc(m)
                + ": "
                + num(x["mean_difference"])
                + "; wins/ties/losses "
                + esc(f"{x['wins']}/{x['ties']}/{x['losses']}")
                + "</p>"
            )
        out.append("</section>")
    out.append(
        "<section><h2>Limitations</h2><ul>"
        + "".join("<li>" + esc(v) + "</li>" for v in report["limitations"])
        + "</ul><p>Locked protocol: <code>"
        + esc(report["protocol_commit"])
        + "</code></p><p>Digest: <code>"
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
    (args.output_dir / "world_validation.json").write_bytes(raw)
    (args.output_dir / "world_validation.html").write_text(render_html(report), encoding="utf-8")
    print("REPORT", report["report_sha256"])
    for g in report["groups"]:
        print(
            g["scenario"], *(f"{m}={float(F(g['summary'][m]['joint_brier'])):.6f}" for m in MODELS)
        )
        for control, v in g["paired"].items():
            print(
                "PAIRED", control, float(F(v["mean_difference"])), v["wins"], v["ties"], v["losses"]
            )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
