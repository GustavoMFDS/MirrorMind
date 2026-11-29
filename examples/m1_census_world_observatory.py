"""Offline integrated synthetic observatory; fixed queries, no live data or authority."""

from __future__ import annotations

import argparse
import json
from dataclasses import asdict
from fractions import Fraction as F
from hashlib import sha256
from html import escape
from pathlib import Path
from typing import Any

from mirrormind.domains.retail.census_counterfactual import (
    counterfactual,
    counterfactual_bounds,
)
from mirrormind.domains.retail.census_modular import History, State, predict_modular
from mirrormind.domains.retail.census_modular_adaptive import learn_adaptive_ports
from mirrormind.domains.retail.census_modular_interventions import (
    compare_modular_interventions,
    intervene_modular,
)
from mirrormind.domains.retail.census_modular_sampling import (
    estimate_modular_events,
    sample_modular,
)
from mirrormind.domains.retail.census_port_learning import learn_modular_ports

SCHEMA = "mirrormind.synthetic-world-observatory.v1"
MODULES = ((0, 1), (2, 3), (4, 5))
PORTS = ((0, 2), (1, 3), (2, 4), (3, 5), (4, 0), (5, 1))
AXES = (2, 4)
SEED = 320101
EVENTS = ((0, 0), (2, 2))
SCHEDULE_A = ((1, 0, -1),)
SCHEDULE_B = ((1, 0, 1),)
MAX_REPORT_BYTES = 512 * 1024


def _draw(seed: int, t: int, a: int) -> int:
    return sha256(f"{seed}:{t}:{a}".encode("ascii")).digest()[0] % 4


def fixture(scenario: str) -> History:
    """Only observed transitions are returned, with no forecast target."""
    if scenario not in ("stable", "shift"):
        raise ValueError("unknown fixed fixture")
    seed = 320001 if scenario == "stable" else 320002
    rows: list[State] = [tuple(1 if _draw(seed, 0, a) < 2 else -1 for a in range(6))]
    for t in range(1, 48):
        prev = rows[-1]
        rows.append(
            tuple(
                (prev[a] if scenario == "shift" and t < 40 else prev[a] * prev[(a - 2) % 6])
                * (1 if _draw(seed, t, a) < 3 else -1)
                for a in range(6)
            )
        )
    return tuple(rows)


def _event(pmf: tuple[tuple[State, F], ...], thresholds: State) -> F:
    return sum(
        (w for key, w in pmf if all(x >= v for x, v in zip(key, thresholds, strict=True))), F(0)
    )


def _json_default(value: Any) -> str:
    if isinstance(value, F):
        return str(value)
    raise TypeError("unsupported report value")


def canonical(value: Any) -> bytes:
    return json.dumps(
        value,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=True,
        allow_nan=False,
        default=_json_default,
    ).encode("ascii")


def build_report() -> dict[str, Any]:
    worlds = []
    for scenario in ("stable", "shift"):
        h = fixture(scenario)
        exact, closure = predict_modular(h, MODULES, PORTS, AXES, 2)
        approximate = sample_modular(h, MODULES, PORTS, AXES, 6, samples=2048, seed=SEED)
        precision = estimate_modular_events(
            h, MODULES, PORTS, AXES, 6, EVENTS, tolerance=F(1, 20), alpha=F(1, 20), seed=SEED
        )
        # Exact comparison is a separate horizon-two query.
        a, _ = intervene_modular(h, MODULES, PORTS, AXES, 2, SCHEDULE_A)
        b, _ = intervene_modular(h, MODULES, PORTS, AXES, 2, SCHEDULE_B)
        contrast = compare_modular_interventions(
            h, MODULES, PORTS, AXES, 6, EVENTS[0], SCHEDULE_A, SCHEDULE_B, samples=2048, seed=SEED
        )
        fixed = learn_modular_ports(h, MODULES, PORTS)
        adaptive = learn_adaptive_ports(h, MODULES, PORTS)
        worlds.append(
            {
                "id": scenario,
                "observed_history": h,
                "history_sha256": sha256(canonical(h)).hexdigest(),
                "exact": {
                    "horizon": 2,
                    "closure": closure,
                    "pmf": exact,
                    "event": _event(exact, EVENTS[0]),
                },
                "sample": {"horizon": 6, "samples": 2048, "seed": SEED, "pmf": approximate},
                "precision": asdict(precision),
                "exact_intervention": {
                    "horizon": 2,
                    "event": EVENTS[0],
                    "p_a": _event(a, EVENTS[0]),
                    "p_b": _event(b, EVENTS[0]),
                    "contrast": _event(b, EVENTS[0]) - _event(a, EVENTS[0]),
                    "pmf_a": a,
                    "pmf_b": b,
                },
                "paired_intervention": asdict(contrast),
                "fixed_structure": asdict(fixed),
                "adaptive_structure": asdict(adaptive),
            }
        )
    # This retrospective SCM is deliberately separate from the learned network.
    graph = ((2,), (0,), (1,))
    factual = ((-1, -1, -1),) * 3
    alternatives = []
    for mode in ("flip", "threshold"):
        a_cf = counterfactual(factual, graph, (1,), SCHEDULE_A, mechanism=mode)
        b_cf = counterfactual(factual, graph, (1,), SCHEDULE_B, mechanism=mode)
        alternatives.append(
            {
                "mechanism": mode,
                "a": asdict(a_cf),
                "b": asdict(b_cf),
                "contrast": _event(b_cf.pmf, (0,)) - _event(a_cf.pmf, (0,)),
            }
        )
    bounds = counterfactual_bounds(factual, graph, (1,), (0,), SCHEDULE_A, SCHEDULE_B)
    payload = {
        "schema": SCHEMA,
        "synthetic_only": True,
        "forecast_eligible": False,
        "action_authorized": False,
        "causal_identification": False,
        "scope": {
            "modules": MODULES,
            "candidate_ports": PORTS,
            "axes": AXES,
            "events": EVENTS,
            "schedule_a": SCHEDULE_A,
            "schedule_b": SCHEDULE_B,
            "prior": "uniform_subset_beta_1_1",
            "history_length": 48,
        },
        "worlds": worlds,
        "retrospective": {
            "supplied_graph": graph,
            "factual": factual,
            "axes": (1,),
            "event": (0,),
            "alternatives": alternatives,
            "bounds": asdict(bounds),
        },
        "limitations": [
            "Synthetic fixtures only; no real-world forecast skill, calibration or action authority.",
            "Candidate ports are declared, not causal discoveries or admitted connections.",
            "Sampling intervals bound conditional Monte Carlo error under ideal iid draws, not model error.",
            "The adaptive reset mixture is experimental, not a replacement for the fixed model.",
            "Retrospective counterfactuals use a separate supplied SCM and complete factual observations.",
            "Structural bounds are sharp only in the specified independent response-type class.",
        ],
    }
    normalized: dict[str, Any] = json.loads(canonical(payload))
    normalized["report_sha256"] = sha256(canonical(normalized)).hexdigest()
    return normalized


def verify_report(raw: bytes) -> bool:
    """Exact replay of a bounded fixed report, not external authentication."""
    if type(raw) is not bytes or len(raw) > MAX_REPORT_BYTES:
        return False
    return raw == canonical(build_report())


def _text(value: Any) -> str:
    return escape(str(value), quote=True)


def _number(value: Any) -> str:
    return f"{float(F(value)):.5f}"


def _table(title: str, headers: tuple[str, ...], rows: list[tuple[Any, ...]]) -> str:
    return (
        "<div class='table-wrap'><table><caption>"
        + _text(title)
        + "</caption><thead><tr>"
        + "".join("<th scope='col'>" + _text(h) + "</th>" for h in headers)
        + "</tr></thead><tbody>"
        + "".join(
            "<tr>" + "".join("<td>" + _text(v) + "</td>" for v in row) + "</tr>" for row in rows
        )
        + "</tbody></table></div>"
    )


def _pmf(title: str, pmf: list[Any]) -> str:
    return _table(
        title, ("Cumulative state", "Probability (rounded)"), [(str(k), _number(v)) for k, v in pmf]
    )


def _port_bars(world: dict[str, Any]) -> str:
    rows = []
    for (src, dst, fixed), (_, _, adaptive) in zip(
        world["fixed_structure"]["port_mass"],
        world["adaptive_structure"]["port_mass"],
        strict=True,
    ):
        bars = "".join(
            f"<div class='bar-row'><span>{label}</span><span class='bar-track'>"
            f"<span class='bar-fill {kind}' style='width:{float(F(value)) * 100:.6f}%'></span>"
            f"</span><span>{_number(value)}</span></div>"
            for label, kind, value in (
                ("Fixed", "fixed", fixed),
                ("Adaptive", "adaptive", adaptive),
            )
        )
        rows.append(f"<div class='port-row'><strong>Axis {src} to {dst}</strong>{bars}</div>")
    return (
        "<figure aria-label='Candidate port posterior comparisons'><figcaption>"
        "Candidate port inclusion | probability 0 to 1</figcaption>" + "".join(rows) + "</figure>"
    )


def _heatmap(pmf: list[Any], horizon: int, sampled: bool) -> str:
    values = range(-horizon, horizon + 1, 2)
    mass = {tuple(key): F(value) for key, value in pmf}
    cells = []
    for y in reversed(values):
        cells.append(f"<span class='axis-label'>{y}</span>")
        for x in values:
            v = mass.get((x, y), F(0))
            # Common absolute 0..1 scale; do not normalize each panel separately.
            opacity = float(v)
            label = f"Axis 2={x}, axis 4={y}: {_number(v)}"
            cells.append(
                f"<span class='heat-cell' title='{_text(label)}' "
                f"style='background:rgba(128,228,207,{opacity:.6f})'>"
                f"{_number(v) if horizon == 2 else ''}</span>"
            )
    cells.append("<span></span>")
    cells.extend(f"<span class='axis-label'>{x}</span>" for x in values)
    kind = "Sampled frequencies" if sampled else "Exact probability"
    missing = "An empty sampled cell means no observed draw, not impossibility." if sampled else ""
    return (
        f"<figure aria-label='{kind} joint distribution at horizon {horizon}'>"
        f"<figcaption>{kind} | {horizon} steps</figcaption><p class='muted'>"
        f"Vertical: axis 4. Horizontal: axis 2. Shared absolute intensity scale 0 to 1. {missing}</p>"
        f"<div class='heat-grid' style='--cols:{horizon + 2}' aria-hidden='true'>"
        + "".join(cells)
        + "</div><div class='heat-legend'><span>0</span><span></span><span>1</span></div>"
        + "</figure>"
    )


def _interval_plot(label: str, low: Any, high: Any, estimate: Any | None = None) -> str:
    lo, hi = F(low), F(high)
    if not -1 <= lo <= hi <= 1:
        raise ValueError("contrast interval outside [-1,1]")

    def position(value: F) -> float:
        return float((value + 1) / 2) * 100

    dot = (
        ""
        if estimate is None
        else (f"<span class='interval-dot' style='left:{position(F(estimate)):.6f}%'></span>")
    )
    return (
        f"<figure aria-label='{_text(label)}'><figcaption>{_text(label)}</figcaption>"
        f"<p>{_number(lo)} to {_number(hi)}</p><div class='interval-track' aria-hidden='true'>"
        f"<span class='zero-line'></span><span class='interval-range' style='left:{position(lo):.6f}%;"
        f"width:{position(hi) - position(lo):.6f}%'></span>{dot}</div>"
        "<div class='interval-labels'><span>-1</span><span>0</span><span>+1</span></div></figure>"
    )


def _history_plot(history: list[list[int]]) -> str:
    rows = []
    for a in range(6):
        cells = "".join(
            f"<span class='history-cell {'plus' if state[a] == 1 else 'minus'}' "
            f"title='t={t}, axis={a}, value={state[a]}'></span>"
            for t, state in enumerate(history)
        )
        rows.append(f"<span class='axis-label'>{a}</span>{cells}")
    return (
        "<figure><figcaption>Observed binary history | 48 states, no future observations</figcaption>"
        "<p class='muted'>Rows: axes 0 to 5. Columns: observed times 0 to 47. "
        "Teal = +1, slate = -1. Exact values in the JSON and table below.</p>"
        "<div class='history-grid' aria-hidden='true'>" + "".join(rows) + "</div></figure>"
        "<details><summary>Observed history values</summary>"
        + _table(
            "Observed states only",
            ("Time", "Axis 0", "Axis 1", "Axis 2", "Axis 3", "Axis 4", "Axis 5"),
            [(t, *state) for t, state in enumerate(history)],
        )
        + "</details>"
    )


def render_html(report: dict[str, Any]) -> str:
    """Static accessible view of the fixed report. Exact fractions remain in JSON."""
    out = [
        """<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>MirrorMind World Observatory | Synthetic research</title>
<style>
:root{color-scheme:dark;--bg:#111820;--panel:#1c2733;--ink:#eef4fb;--muted:#c0cddd;--line:#405365;--accent:#80e4cf}
*{box-sizing:border-box}body{background:var(--bg);color:var(--ink);margin:0;font:16px/1.55 system-ui,sans-serif}main{max-width:1160px;margin:auto;padding:clamp(14px,4vw,42px)}
h1{font-size:clamp(27px,5vw,44px);line-height:1.12;margin:0 0 12px}h2{font-size:25px}h3{font-size:19px}p,li{max-width:80ch}a{color:var(--accent)}a:focus-visible,summary:focus-visible{outline:3px solid var(--accent);outline-offset:4px}
nav{display:flex;flex-wrap:wrap;gap:12px;margin:22px 0}section{margin:26px 0;padding:clamp(12px,3vw,24px);background:var(--panel);border:1px solid var(--line);border-radius:12px}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,280px),1fr));gap:16px}.metric{border:1px solid var(--line);padding:14px;border-radius:8px;min-width:0}.metric strong{display:block;font-size:22px;color:var(--accent)}
small,.muted{color:var(--muted)}.warning{border-left:4px solid #f1c76b;padding-left:14px}.table-wrap{max-width:100%;overflow-x:auto}table{border-collapse:collapse;width:100%;font-variant-numeric:tabular-nums;font-size:14px}caption{text-align:left;font-weight:600;padding:10px 0;color:var(--ink)}td,th{text-align:left;padding:8px;border-bottom:1px solid var(--line);overflow-wrap:anywhere}th{color:var(--muted)}details{margin:14px 0;border-top:1px solid var(--line);padding-top:10px}summary{cursor:pointer;font-weight:600}code{overflow-wrap:anywhere}svg{max-width:100%;height:auto}

figure{margin:16px 0;padding:14px;border:1px solid var(--line);border-radius:9px;min-width:0}figcaption{font-weight:650;margin-bottom:8px}.port-row{margin:12px 0}.bar-row{display:grid;grid-template-columns:74px minmax(0,1fr) 68px;gap:8px;align-items:center;font-size:13px}.bar-track{height:11px;background:#354556;border-radius:4px;overflow:hidden}.bar-fill{display:block;height:100%;background:#80e4cf}.bar-fill.adaptive{background:#a8b9fc}.heat-grid{display:grid;grid-template-columns:repeat(var(--cols),minmax(0,1fr));gap:3px;align-items:center}.heat-cell{aspect-ratio:1;border:1px solid #64778b;border-radius:3px;display:grid;place-items:center;font-size:clamp(9px,1.4vw,13px);color:#fff;text-shadow:0 1px 3px #111820}.axis-label{text-align:center;font-size:12px;color:var(--muted)}.heat-legend{display:flex;gap:10px;align-items:center;justify-content:center;margin-top:10px;font-size:12px}.heat-legend span:nth-child(2){width:100px;height:9px;background:linear-gradient(90deg,#1c2733,#80e4cf);border:1px solid var(--line)}.interval-track{height:22px;border:1px solid var(--line);border-radius:4px;background:#111820;position:relative;margin:10px 0}.zero-line{position:absolute;left:50%;height:100%;border-left:1px dashed #eef4fb}.interval-range{position:absolute;top:7px;height:6px;background:#80e4cf;min-width:1px}.interval-dot{position:absolute;top:3px;width:12px;height:12px;background:#f1c76b;border-radius:50%;transform:translateX(-50%)}.interval-labels{display:flex;justify-content:space-between;font-size:12px;color:var(--muted)}.history-grid{display:grid;grid-template-columns:18px repeat(48,minmax(0,1fr));gap:2px}.history-cell{height:13px;background:#65778a}.history-cell.plus{background:#80e4cf}@media(max-width:480px){figure{padding:9px}.history-grid{gap:1px}.bar-row{grid-template-columns:65px minmax(0,1fr) 58px;gap:5px}.heat-grid{gap:2px}.heat-cell{font-size:9px}}
</style></head><body><main><header><p class="muted">MIRRORMIND / RESEARCH / SYNTHETIC ONLY</p>
<h1>World Observatory</h1><p>Explore model-implied futures, dependencies, interventions and structural ambiguity in a fixed offline study.</p>
<p class="warning"><strong>Not a real-world forecast or decision system.</strong> No external data, causal identification, or action authority.</p>
<nav aria-label="Report sections"><a href="#stable">Stable world</a><a href="#shift">Regime shift</a><a href="#counterfactual">Retrospective SCM</a><a href="#limitations">Limitations</a><a href="world_observatory.json">Exact JSON</a></nav></header>"""
    ]
    out.append(
        "<p><strong>Shared candidate scope:</strong> 6 binary axes in 3 modules; 48 observed states; 6 declared cross-module candidate ports. Query axes 2 and 4 (zero-based). Event: both cumulative values at least zero. A forces axis 0 to -1 at step 1; B forces +1.</p>"
    )
    for w in report["worlds"]:
        name = "Stable world" if w["id"] == "stable" else "Regime shift world"
        p = w["precision"]
        look = p["attempts"][-1]
        paired = w["paired_intervention"]
        out.append(
            f"<section id='{_text(w['id'])}'><h2>{name}</h2><p class='muted'>Observed history digest: <code>{_text(w['history_sha256'])}</code></p>"
        )
        out.append(
            "<div class='grid'>"
            + f"<div class='metric'><small>Exact event · horizon 2</small><strong>{_number(w['exact']['event'])}</strong>Conditional model probability</div>"
            + f"<div class='metric'><small>Sampled event · horizon 6</small><strong>{_number(look['estimates'][0])}</strong>{_text(p['status'])} · {look['samples']} draws</div>"
            + f"<div class='metric'><small>Paired contrast B − A · horizon 6</small><strong>{_number(paired['contrast'])}</strong>Conditional model estimate</div></div>"
        )
        out.append(_history_plot(w["observed_history"]))
        out.append(
            "<h3>Dependency evidence</h3><p>Declared candidate ports only; these are not proven causal edges. Adaptive is experimental.</p>"
        )
        out.append(_port_bars(w))
        out.append(
            _table(
                "Candidate port inclusion",
                ("Source", "Destination", "Fixed", "Adaptive"),
                [
                    (a, b, _number(v), _number(z[2]))
                    for (a, b, v), z in zip(
                        w["fixed_structure"]["port_mass"],
                        w["adaptive_structure"]["port_mass"],
                        strict=True,
                    )
                ],
            )
        )
        out.append(
            _table(
                "Current one-step positive probabilities and MAP parents",
                ("Axis", "Fixed P(+)", "Adaptive P(+)", "Fixed MAP", "Adaptive MAP"),
                [
                    (
                        a,
                        _number(v),
                        _number(w["adaptive_structure"]["positive"][a]),
                        w["fixed_structure"]["map_parents"][a],
                        w["adaptive_structure"]["map_parents"][a],
                    )
                    for a, v in enumerate(w["fixed_structure"]["positive"])
                ],
            )
        )
        out.append(
            "<details><summary>Reset hypothesis probabilities</summary>"
            + _table(
                "Local reset posteriors (not calibrated change probabilities)",
                ("Axis", "No reset", "4", "8", "12", "16"),
                [
                    (a, *(_number(v) for v in row))
                    for a, row in enumerate(w["adaptive_structure"]["reset_posteriors"])
                ],
            )
            + "</details>"
        )
        out.append(
            "<h3>Prospective distributions</h3><p>Exact and sampled queries use different horizons; they are not accuracy comparisons.</p>"
        )
        out.append(
            "<div class='grid'>"
            + _heatmap(w["exact"]["pmf"], 2, False)
            + _heatmap(w["sample"]["pmf"], 6, True)
            + "</div>"
        )
        out.append(
            "<details><summary>Exact cumulative distribution · 2 steps</summary>"
            + _pmf("Exact model distribution", w["exact"]["pmf"])
            + "</details>"
        )
        out.append(
            "<details><summary>Sampled cumulative distribution · 6 steps</summary>"
            + _pmf("Empirical frequencies, 2,048 draws", w["sample"]["pmf"])
            + "</details>"
        )
        out.append(
            _table(
                "Finite-look precision (conditional sampling error only)",
                ("Draws", "Threshold", "Estimate", "Lower", "Upper", "Radius"),
                [
                    (
                        look["samples"],
                        event,
                        _number(v),
                        _number(iv[0]),
                        _number(iv[1]),
                        _number(look["radius"]),
                    )
                    for look in p["attempts"]
                    for event, v, iv in zip(
                        p["events"], look["estimates"], look["intervals"], strict=True
                    )
                ],
            )
        )
        out.append(
            "<h3>Explicit interventions</h3><p>Forced outcomes replace local mechanisms. Pairing shares simulation randomness, not identified individual disturbances.</p>"
        )
        exact = w["exact_intervention"]
        out.append(
            _interval_plot(
                "Paired contrast | conditional sampling interval only",
                paired["interval"][0],
                paired["interval"][1],
                paired["contrast"],
            )
        )
        out.append(
            _table(
                "Conditional event contrasts",
                ("Method", "Horizon", "P(A)", "P(B)", "B − A", "Sampling interval"),
                [
                    (
                        "Exact",
                        2,
                        _number(exact["p_a"]),
                        _number(exact["p_b"]),
                        _number(exact["contrast"]),
                        "Not applicable",
                    ),
                    (
                        "Paired",
                        6,
                        _number(paired["p_a"]),
                        _number(paired["p_b"]),
                        _number(paired["contrast"]),
                        " to ".join(_number(v) for v in paired["interval"]),
                    ),
                ],
            )
        )
        out.append(
            "<details><summary>Exact intervention distributions</summary>"
            + _pmf("Schedule A", exact["pmf_a"])
            + _pmf("Schedule B", exact["pmf_b"])
            + "</details>"
        )
        out.append("</section>")
    cf = report["retrospective"]
    bounds = cf["bounds"]
    out.append(
        "<section id='counterfactual'><h2>Separate retrospective structural experiment</h2><p>Known three-axis ring graph, two observed transitions. This SCM is supplied independently of the prospective learned models. It conditions on a complete natural factual trajectory.</p>"
    )
    out.append(
        _table(
            "Same factual likelihood, different counterfactual contrasts",
            ("Mechanism", "Factual likelihood", "Contrast B − A"),
            [
                (m["mechanism"], m["a"]["factual_likelihood"], m["contrast"])
                for m in cf["alternatives"]
            ],
        )
    )
    out.append(
        f"<p><strong>Scoped exact contrast bounds:</strong> {_text(bounds['lower'])} to {_text(bounds['upper'])}. Direction: {_text(bounds['direction'])}. {_text(bounds['vertices'])} vertices.</p>"
    )
    out.append(
        _interval_plot(
            "Structural sensitivity | supplied response-type class only",
            bounds["lower"],
            bounds["upper"],
        )
    )
    out.append(
        "<details><summary>Witness configurations</summary>"
        + _table(
            "Response-type extrema",
            ("Time / child", "Lower witness", "Upper witness"),
            [
                (k, a, b)
                for k, a, b in zip(
                    bounds["keys"], bounds["lower_witness"], bounds["upper_witness"], strict=True
                )
            ],
        )
        + "</details></section>"
    )
    out.append(
        "<section id='limitations'><h2>Limitations and reproducibility</h2><ul>"
        + "".join("<li>" + _text(v) + "</li>" for v in report["limitations"])
        + "</ul><p>Displayed decimal values are rounded. Exact fractions are in the accompanying JSON. Report SHA-256: <code>"
        + _text(report["report_sha256"])
        + "</code></p><p>Replay verifies fixed computation, not external authenticity. <a href='world_observatory.json'>Open exact JSON</a>.</p></section></main></body></html>"
    )
    return "".join(out)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--output-dir", type=Path)
    group.add_argument("--verify", type=Path)
    args = parser.parse_args()
    if args.verify is not None:
        with args.verify.open("rb") as stream:
            raw = stream.read(MAX_REPORT_BYTES + 1)
        matched = verify_report(raw)
        print("REPLAY MATCH" if matched else "REPLAY MISMATCH")
        return 0 if matched else 1
    report = build_report()
    raw = canonical(report)
    if len(raw) > MAX_REPORT_BYTES:
        raise ValueError("report exceeds bounded size")
    args.output_dir.mkdir(parents=True, exist_ok=False)
    (args.output_dir / "world_observatory.json").write_bytes(raw)
    (args.output_dir / "world_observatory.html").write_text(render_html(report), encoding="utf-8")
    print(report["report_sha256"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
