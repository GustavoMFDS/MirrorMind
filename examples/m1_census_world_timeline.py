"""Offline temporal exploration with strictly separated issuance and scoring."""

from __future__ import annotations

import argparse
import json
from fractions import Fraction as F
from hashlib import sha256
from html import escape
from pathlib import Path
from typing import Any

from mirrormind.domains.retail.census_modular import History, State, predict_modular
from mirrormind.domains.retail.census_modular_adaptive import learn_adaptive_ports
from mirrormind.domains.retail.census_modular_interventions import intervene_modular
from mirrormind.domains.retail.census_port_learning import learn_modular_ports

MODULES = ((0, 1), (2, 3), (4, 5))
PORTS = ((0, 2), (1, 3), (2, 4), (3, 5), (4, 0), (5, 1))
AXES = (2, 4)
ORIGINS = tuple(range(47, 60, 2))
HORIZON = 2
SWITCH = 53
MAX_BYTES = 512 * 1024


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


def fixture(scenario: str) -> History:
    if scenario not in ("stable", "shift"):
        raise ValueError("unknown scenario")
    seed = 330001 if scenario == "stable" else 330002

    def draw(t: int, a: int) -> int:
        return sha256(f"{seed}:{t}:{a}".encode("ascii")).digest()[0] % 4

    out: list[State] = [tuple(1 if draw(0, a) < 2 else -1 for a in range(6))]
    for t in range(1, 64):
        prev = out[-1]
        out.append(
            tuple(
                (prev[a] if scenario == "shift" and t < SWITCH else prev[a] * prev[(a - 2) % 6])
                * (1 if draw(t, a) < 3 else -1)
                for a in range(6)
            )
        )
    return tuple(out)


def _event(pmf: Any) -> F:
    return sum((p for k, p in pmf if min(k) >= 0), F(0))


def issue(history: History) -> dict[str, Any]:
    """Fit only the 48 states available at issuance. No target or scenario label."""
    fixed = learn_modular_ports(history, MODULES, PORTS)
    adaptive = learn_adaptive_ports(history, MODULES, PORTS)
    pmf, closure = predict_modular(history, MODULES, PORTS, AXES, HORIZON)
    a, _ = intervene_modular(history, MODULES, PORTS, AXES, HORIZON, ((1, 0, -1),))
    b, _ = intervene_modular(history, MODULES, PORTS, AXES, HORIZON, ((1, 0, 1),))
    return {
        "history_sha256": sha256(canonical(history)).hexdigest(),
        "closure": closure,
        "pmf": pmf,
        "event_probability": _event(pmf),
        "intervention": {"p_a": _event(a), "p_b": _event(b), "contrast": _event(b) - _event(a)},
        "fixed_ports": fixed.port_mass,
        "adaptive_ports": adaptive.port_mass,
        "fixed_positive": fixed.positive,
        "adaptive_positive": adaptive.positive,
        "reset_mass": tuple(1 - r[0] for r in adaptive.reset_posteriors),
    }


def score(issued: dict[str, Any], future: History) -> dict[str, Any]:
    """Retrospective scoring, not a predictor input."""
    if (
        type(future) is not tuple
        or len(future) != HORIZON
        or any(
            type(s) is not tuple
            or len(s) != 6
            or any(type(x) is not int or x not in (-1, 1) for x in s)
            for s in future
        )
    ):
        raise ValueError("two complete binary target states required")
    target = tuple(sum(s[a] for s in future) for a in AXES)
    realized = int(min(target) >= 0)

    def binary(values: tuple[F, ...]) -> F:
        return (
            sum(((v - int(y == 1)) ** 2 for v, y in zip(values, future[0], strict=True)), F(0)) / 6
        )

    return {
        "target": target,
        "event": realized,
        "event_brier": (issued["event_probability"] - realized) ** 2,
        "joint_brier": sum(((p - int(k == target)) ** 2 for k, p in issued["pmf"]), F(0)),
        "fixed_one_step_brier": binary(issued["fixed_positive"]),
        "adaptive_one_step_brier": binary(issued["adaptive_positive"]),
    }


def timeline(path: History) -> list[dict[str, Any]]:
    if (
        type(path) is not tuple
        or len(path) != 64
        or any(
            type(s) is not tuple
            or len(s) != 6
            or any(type(x) is not int or x not in (-1, 1) for x in s)
            for s in path
        )
    ):
        raise ValueError("fixed 64-state synthetic path required")
    rows = []
    for t in ORIGINS:
        issued = issue(path[t - 47 : t + 1])
        rows.append(
            {
                "origin": t,
                "observed_start": t - 47,
                "observed_end": t,
                "target_start": t + 1,
                "target_end": t + HORIZON,
                "issuance": issued,
                "evaluation": score(issued, path[t + 1 : t + 1 + HORIZON]),
            }
        )
    return rows


def build_report() -> dict[str, Any]:
    worlds = [
        {
            "scenario": s,
            "generator_switch_transition": SWITCH if s == "shift" else None,
            "rows": timeline(fixture(s)),
        }
        for s in ("stable", "shift")
    ]
    report: dict[str, Any] = json.loads(
        canonical(
            {
                "schema": "mirrormind.synthetic-world-timeline.v1",
                "worlds": worlds,
                "scope": {
                    "modules": MODULES,
                    "ports": PORTS,
                    "axes": AXES,
                    "origins": ORIGINS,
                    "history_length": 48,
                    "horizon": HORIZON,
                    "event": (0, 0),
                },
                "synthetic_only": True,
                "forecast_eligible": False,
                "causal_identification": False,
                "action_authorized": False,
                "holdout_executed": False,
                "limitations": [
                    "Two fixed synthetic paths; overlapping histories, not independent evidence.",
                    "Scores are retrospective and targets never enter issuance.",
                    "Adaptive reset mass is not a calibrated change probability.",
                    "Candidate inclusion is not causal identification.",
                    "Intervention contrasts are conditional model outputs, not scored causal effects.",
                ],
            }
        )
    )
    report["report_sha256"] = sha256(canonical(report)).hexdigest()
    return report


def verify_report(raw: bytes) -> bool:
    return type(raw) is bytes and len(raw) <= MAX_BYTES and raw == canonical(build_report())


def _text(value: Any) -> str:
    return escape(str(value), quote=True)


def _number(value: Any) -> str:
    return f"{float(F(value)):.4f}"


def _table(title: str, headers: tuple[str, ...], rows: list[tuple[Any, ...]]) -> str:
    return (
        "<div class='scroll'><table><caption>"
        + _text(title)
        + "</caption><thead><tr>"
        + "".join("<th scope='col'>" + _text(h) + "</th>" for h in headers)
        + "</tr></thead><tbody>"
        + "".join(
            "<tr>" + "".join("<td>" + _text(v) + "</td>" for v in row) + "</tr>" for row in rows
        )
        + "</tbody></table></div>"
    )


def _plot(
    rows: list[Any],
    title: str,
    series: tuple[tuple[str, str, list[Any]], ...],
    *,
    signed: bool = False,
    switch: int | None = None,
) -> str:
    # Common fixed probability or signed-contrast axis across all panels.
    def x(t: int) -> float:
        return 52 + (t - ORIGINS[0]) * 408 / (ORIGINS[-1] - ORIGINS[0])

    def y(v: Any) -> float:
        n = F(v)
        if not (F(-1) if signed else F(0)) <= n <= 1:
            raise ValueError("chart value out of bounds")
        return 142 - float((n + 1) / 2 if signed else n) * 112

    svg = ["<svg viewBox='0 0 490 178' role='img' aria-label='" + _text(title) + "'>"]
    for v in (-1, 0, 1) if signed else (0, F(1, 2), 1):
        svg.append(
            f"<path d='M52 {y(v):.2f} H460' stroke='#526578'/>"
            f"<text x='42' y='{y(v) + 4:.2f}' text-anchor='end'>{_text(v)}</text>"
        )
    if switch is not None:
        svg.append(f"<path d='M{x(switch):.2f} 22 V146' stroke='#f1c76b' stroke-dasharray='4 4'/>")
    for t in ORIGINS:
        svg.append(f"<text x='{x(t):.2f}' y='163' text-anchor='middle'>{t}</text>")
    for label, color, values in series:
        points = " ".join(
            f"{x(r['origin']):.2f},{y(v):.2f}" for r, v in zip(rows, values, strict=True)
        )
        svg.append(f"<polyline points='{points}' fill='none' stroke='{color}' stroke-width='2.5'/>")
        for r, v in zip(rows, values, strict=True):
            svg.append(
                f"<circle cx='{x(r['origin']):.2f}' cy='{y(v):.2f}' r='3' fill='{color}'>"
                f"<title>{_text(label)} t={r['origin']}: {_number(v)}</title></circle>"
            )
    svg.append("</svg>")
    legend = "; ".join(label for label, _, _ in series)
    return (
        "<figure><figcaption>"
        + _text(title)
        + "</figcaption>"
        + "".join(svg)
        + "<p>"
        + _text(legend)
        + (
            "; dashed gold: generator transition 53 (evaluation annotation only)."
            if switch is not None
            else ""
        )
        + "</p></figure>"
    )


def render_html(report: dict[str, Any]) -> str:
    out = [
        """<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>MirrorMind Temporal Observatory</title><style>
*{box-sizing:border-box}body{margin:0;background:#111820;color:#eef4fb;font:16px/1.5 system-ui}main{max-width:1100px;margin:auto;padding:clamp(12px,3vw,32px)}section,figure{background:#1c2733;border:1px solid #405365;border-radius:10px;padding:14px;margin:16px 0;min-width:0}a{color:#80e4cf}.scroll{max-width:100%;overflow-x:auto}table{width:100%;border-collapse:collapse;font-variant-numeric:tabular-nums}th,td{padding:8px;border-bottom:1px solid #405365;text-align:left;overflow-wrap:anywhere}caption,figcaption{font-weight:bold;text-align:left}svg{width:100%;height:auto;max-width:650px}svg text{fill:#c0cddd;font-size:12px}details{margin:12px 0}summary{cursor:pointer}code{overflow-wrap:anywhere}.warning{border-left:4px solid #f1c76b;padding-left:12px}a:focus-visible,summary:focus-visible{outline:3px solid #80e4cf}</style></head><body><main><h1>MirrorMind Temporal Observatory</h1><p class="warning">Synthetic research only. No real-world forecast, causal identification or action authority.</p><p>Each origin uses exactly 48 observed states. Two subsequent states are used only for retrospective scoring. Histories overlap; this is not a holdout.</p><nav><a href="#stable">Stable</a> | <a href="#shift">Regime shift</a> | <a href="world_timeline.json">Exact JSON</a></nav>"""
    ]
    for world in report["worlds"]:
        rows = world["rows"]
        switch = world["generator_switch_transition"]
        out.append(
            f"<section id='{_text(world['scenario'])}'><h2>{_text(world['scenario']).title()}</h2>"
        )
        out.append(
            _plot(
                rows,
                "Conditional event probability and observed event",
                (
                    (
                        "Teal: issued probability",
                        "#80e4cf",
                        [r["issuance"]["event_probability"] for r in rows],
                    ),
                    ("Lilac: realized event", "#b6a7ff", [r["evaluation"]["event"] for r in rows]),
                ),
                switch=switch,
            )
        )
        out.append(
            _plot(
                rows,
                "Mean declared candidate inclusion",
                (
                    (
                        "Teal: fixed",
                        "#80e4cf",
                        [sum(F(p[2]) for p in r["issuance"]["fixed_ports"]) / 6 for r in rows],
                    ),
                    (
                        "Lilac: adaptive",
                        "#b6a7ff",
                        [sum(F(p[2]) for p in r["issuance"]["adaptive_ports"]) / 6 for r in rows],
                    ),
                ),
                switch=switch,
            )
        )
        out.append(
            _plot(
                rows,
                "Mean experimental reset mass (not calibrated)",
                (
                    (
                        "Teal: reset mass",
                        "#80e4cf",
                        [sum(F(v) for v in r["issuance"]["reset_mass"]) / 6 for r in rows],
                    ),
                ),
                switch=switch,
            )
        )
        out.append(
            _plot(
                rows,
                "Exact model intervention contrast B - A",
                (
                    (
                        "Teal: conditional contrast",
                        "#80e4cf",
                        [r["issuance"]["intervention"]["contrast"] for r in rows],
                    ),
                ),
                signed=True,
                switch=switch,
            )
        )
        out.append(
            _table(
                "Issuance and retrospective evaluation",
                ("Origin", "Observed", "Target", "Issued P", "Realized", "Brier"),
                [
                    (
                        r["origin"],
                        f"{r['observed_start']}..{r['observed_end']}",
                        f"{r['target_start']}..{r['target_end']}",
                        _number(r["issuance"]["event_probability"]),
                        r["evaluation"]["event"],
                        _number(r["evaluation"]["event_brier"]),
                    )
                    for r in rows
                ],
            )
        )
        for r in rows:
            issued = r["issuance"]
            out.append(
                f"<details><summary>Origin {r['origin']} | exact model evidence</summary>"
                + _table(
                    "Candidate inclusion",
                    ("Source", "Destination", "Fixed", "Adaptive"),
                    [
                        (a, b, _number(p), _number(q[2]))
                        for (a, b, p), q in zip(
                            issued["fixed_ports"], issued["adaptive_ports"], strict=True
                        )
                    ],
                )
                + _table(
                    "Exact cumulative distribution",
                    ("State", "Probability"),
                    [(k, _number(p)) for k, p in issued["pmf"]],
                )
                + _table(
                    "Retrospective one-step scores (not comparable to two-step joint Brier)",
                    ("Fixed", "Adaptive"),
                    [
                        (
                            _number(r["evaluation"]["fixed_one_step_brier"]),
                            _number(r["evaluation"]["adaptive_one_step_brier"]),
                        )
                    ],
                )
                + "<p>Conditional intervention contrast: "
                + _number(issued["intervention"]["contrast"])
                + "</p>"
                + "<p>Observed history digest: <code>"
                + _text(issued["history_sha256"])
                + "</code></p></details>"
            )
        out.append("</section>")
    out.append(
        "<section><h2>Limitations</h2><ul>"
        + "".join("<li>" + _text(v) + "</li>" for v in report["limitations"])
        + "</ul><p>Exact JSON digest: <code>"
        + _text(report["report_sha256"])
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
        raise ValueError("report exceeds bounded size")
    args.output_dir.mkdir(parents=True, exist_ok=False)
    (args.output_dir / "world_timeline.json").write_bytes(raw)
    (args.output_dir / "world_timeline.html").write_text(render_html(report), encoding="utf-8")
    print(report["report_sha256"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
