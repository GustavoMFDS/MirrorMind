"""Bounded synthetic world laboratory. Optional loopback-only browser interface."""

from __future__ import annotations

import argparse
import json
import secrets
from dataclasses import asdict, dataclass
from fractions import Fraction as F
from hashlib import sha256
from html import escape
from http.server import BaseHTTPRequestHandler, HTTPServer
from math import fsum
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs

from mirrormind.domains.retail.census_joint_experts import EXPERT_NAMES
from mirrormind.domains.retail.census_joint_sequence import STRATEGIES, run_joint_sequence
from mirrormind.domains.retail.census_joint_trajectory import SEMANTICS, predict_frozen_joint
from mirrormind.domains.retail.census_modular import (
    History,
    Modules,
    Ports,
    State,
    predict_modular,
)
from mirrormind.domains.retail.census_modular_interventions import (
    Schedule,
    compare_modular_interventions,
    intervene_modular,
)
from mirrormind.domains.retail.census_modular_sampling import sample_modular
from mirrormind.domains.retail.census_port_learning import learn_modular_ports

LIMIT = 4096
DEFAULTS = {
    "scenario": "shift",
    "dimension": "6",
    "module_size": "2",
    "ports": "0:2,2:4,4:0",
    "axes": "2,4",
    "event": "0,0",
    "horizon": "2",
    "method": "exact",
    "schedule_a": "1:0:-1",
    "schedule_b": "1:0:1",
    "seed": "320101",
    "samples": "2048",
}


@dataclass(frozen=True, slots=True)
class Config:
    scenario: str
    dimension: int
    modules: Modules
    ports: Ports
    axes: State
    event: State
    horizon: int
    method: str
    schedule_a: Schedule
    schedule_b: Schedule
    seed: int
    samples: int


def _integer(raw: str, low: int, high: int) -> int:
    if not raw or len(raw) > 11 or not raw.isascii() or not raw.lstrip("-").isdigit():
        raise ValueError("expected bounded decimal integer")
    value = int(raw)
    if not low <= value <= high:
        raise ValueError("integer outside permitted range")
    return value


def _vector(raw: str, low: int, high: int, maximum: int) -> State:
    items = raw.split(",")
    if not 1 <= len(items) <= maximum:
        raise ValueError("invalid vector length")
    return tuple(_integer(v.strip(), low, high) for v in items)


def _ports(raw: str, d: int) -> Ports:
    if not raw:
        return ()
    items = raw.split(",")
    if len(items) > 24:
        raise ValueError("at most 24 candidate ports")
    result = []
    for item in items:
        pair = item.split(":")
        if len(pair) != 2:
            raise ValueError("port syntax is source:destination")
        result.append((_integer(pair[0], 0, d - 1), _integer(pair[1], 0, d - 1)))
    return tuple(result)


def _schedule(raw: str, d: int, h: int) -> Schedule:
    if not raw:
        return ()
    items = raw.split(",")
    if len(items) > d * h:
        raise ValueError("too many intervention entries")
    result = []
    for item in items:
        parts = item.split(":")
        if len(parts) != 3:
            raise ValueError("schedule syntax is step:axis:value")
        t, a, v = parts
        value = _integer(v, -1, 1)
        if value == 0:
            raise ValueError("intervention value must be -1 or +1")
        result.append((_integer(t, 1, h), _integer(a, 0, d - 1), value))
    return tuple(result)


def parse_config(fields: dict[str, str]) -> Config:
    if set(fields) != set(DEFAULTS) or any(
        type(v) is not str or len(v) > LIMIT for v in fields.values()
    ):
        raise ValueError("unknown, missing or oversized configuration fields")
    d = _integer(fields["dimension"], 2, 12)
    size = _integer(fields["module_size"], 1, 6)
    modules = tuple(tuple(range(a, min(a + size, d))) for a in range(0, d, size))
    h = _integer(fields["horizon"], 1, 12)
    scenario, method = fields["scenario"], fields["method"]
    if scenario not in ("stable", "shift") or method not in ("exact", "sampled"):
        raise ValueError("unknown scenario or method")
    if method == "exact" and h > 2:
        raise ValueError("exact method supports only horizons 1 and 2; choose sampled explicitly")
    axes = _vector(fields["axes"], 0, d - 1, 2)
    event = _vector(fields["event"], -h, h, 2)
    if len(set(axes)) != len(axes) or len(event) != len(axes):
        raise ValueError("distinct axes and matching threshold vector required")
    samples = _integer(fields["samples"], 512, 2048)
    if samples not in (512, 1024, 2048):
        raise ValueError("sample budget must be 512, 1024 or 2048")
    return Config(
        scenario,
        d,
        modules,
        _ports(fields["ports"], d),
        axes,
        event,
        h,
        method,
        _schedule(fields["schedule_a"], d, h),
        _schedule(fields["schedule_b"], d, h),
        _integer(fields["seed"], 0, 2**32 - 1),
        samples,
    )


def _synthetic_history(scenario: str, dimension: int, seed: int, count: int) -> History:
    """Shared fixed generator; the bounded caller chooses the history length."""

    def draw(t: int, a: int) -> int:
        return sha256(f"lab-v1:{seed}:{t}:{a}".encode("ascii")).digest()[0] % 4

    out = [tuple(1 if draw(0, a) < 2 else -1 for a in range(dimension))]
    for t in range(1, count):
        prev = out[-1]
        out.append(
            tuple(
                (
                    prev[a]
                    if scenario == "shift" and t < 40
                    else prev[a] * prev[(a - 1) % dimension]
                )
                * (1 if draw(t, a) < 3 else -1)
                for a in range(dimension)
            )
        )
    return tuple(out)



def fixture(c: Config) -> History:
    """Fixed generator; scenario selection changes history, not the candidate graph."""
    return _synthetic_history(c.scenario, c.dimension, c.seed, 48)


def canonical(report: Any) -> bytes:
    def encode(value: Any) -> str:
        if isinstance(value, F):
            return str(value)
        raise TypeError("unsupported report value")

    return json.dumps(
        report,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=True,
        allow_nan=False,
        default=encode,
    ).encode("ascii")


def run(c: Config) -> dict[str, Any]:
    h = fixture(c)
    args = (h, c.modules, c.ports, c.axes, c.horizon)
    fixed = learn_modular_ports(h, c.modules, c.ports)

    def event(pmf: Any) -> F:
        return sum(
            (p for k, p in pmf if all(x >= v for x, v in zip(k, c.event, strict=True))), F(0)
        )

    if c.method == "exact":
        pmf, closure = predict_modular(*args)
        a, _ = intervene_modular(*args, c.schedule_a)
        b, _ = intervene_modular(*args, c.schedule_b)
        comparison = {
            "p_a": event(a),
            "p_b": event(b),
            "contrast": event(b) - event(a),
            "interval": None,
            "pmf_a": a,
            "pmf_b": b,
        }
    else:
        pmf = sample_modular(*args, samples=c.samples, seed=c.seed)
        closure = ()
        comparison = asdict(
            compare_modular_interventions(
                *args, c.event, c.schedule_a, c.schedule_b, samples=c.samples, seed=c.seed
            )
        )
    payload = {
        "schema": "mirrormind.synthetic-world-lab.v1",
        "config": asdict(c),
        "history": h,
        "closure": closure,
        "pmf": pmf,
        "event_probability": event(pmf),
        "comparison": comparison,
        "structure": asdict(fixed),
        "synthetic_only": True,
        "forecast_eligible": False,
        "action_authorized": False,
        "causal_identification": False,
    }
    result: dict[str, Any] = json.loads(canonical(payload))
    result["report_sha256"] = sha256(canonical(result)).hexdigest()
    return result


@dataclass(frozen=True, slots=True)
class JointLabConfig:
    scenario: str
    dimension: int
    seed: int
    updates: int


def _joint_config(fields: dict[str, str]) -> JointLabConfig:
    if type(fields) is not dict or set(fields) != {"scenario", "dimension", "seed", "updates"}:
        raise ValueError("joint pool requires exactly scenario, dimension, seed, updates")
    if any(type(v) is not str or len(v) > 32 for v in fields.values()):
        raise ValueError("joint pool fields must be bounded strings")
    if fields["scenario"] not in ("stable", "shift"):
        raise ValueError("unknown synthetic scenario")
    return JointLabConfig(
        fields["scenario"],
        _integer(fields["dimension"], 2, 6),
        _integer(fields["seed"], 0, 2**32 - 1),
        _integer(fields["updates"], 0, 8),
    )


def parse_joint_config(raw: bytes) -> JointLabConfig:
    """Offline-only bounded JSON; reject duplicate keys rather than overwrite."""
    if len(raw) > LIMIT:
        raise ValueError("configuration too large")

    def unique(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
        result: dict[str, Any] = {}
        for key, value in pairs:
            if key in result:
                raise ValueError("duplicate configuration field")
            result[key] = value
        return result

    fields = json.loads(raw.decode("utf-8", errors="strict"), object_pairs_hook=unique)
    return _joint_config(fields)


def run_joint_lab(c: JointLabConfig) -> dict[str, Any]:
    """Explicit one-step synthetic report; never a browser or intervention route."""
    if type(c) is not JointLabConfig or (
        type(c.dimension) is not int or type(c.seed) is not int or type(c.updates) is not int
        or type(c.scenario) is not str
    ):
        raise ValueError("joint laboratory configuration required")
    _joint_config({key: str(value) for key, value in asdict(c).items()})
    history = _synthetic_history(c.scenario, c.dimension, c.seed, 48 + c.updates)
    sequence = run_joint_sequence(history)
    names = EXPERT_NAMES + STRATEGIES
    rows = []
    for step in sequence.steps:
        laws = step.pools[0].laws + tuple(pool.pmf for pool in step.pools)
        scores = None
        if step.observed is not None:
            scores = {
                name: fsum((probability - (state == step.observed)) ** 2
                           for state, probability in law)
                for name, law in zip(names, laws, strict=True)
            }
        rows.append({
            "target_index": step.target_index,
            "observed": step.observed,
            "weights": {name: pool.state.weights
                        for name, pool in zip(STRATEGIES, step.pools, strict=True)},
            "observed_joint_brier": scores,
        })
    final = sequence.steps[-1]
    final_laws = final.pools[0].laws + tuple(pool.pmf for pool in final.pools)
    payload = {
        "schema": "mirrormind.synthetic-world-lab.joint-pool.v1",
        "config": asdict(c),
        "history_sha256": sha256(canonical(history)).hexdigest(),
        "expert_order": EXPERT_NAMES,
        "steps": rows,
        "final_pmfs": dict(zip(names, final_laws, strict=True)),
        "synthetic_only": True,
        "forecast_eligible": False,
        "action_authorized": False,
        "causal_identification": False,
        "multistep": False,
    }
    result: dict[str, Any] = json.loads(canonical(payload))
    result["report_sha256"] = sha256(canonical(result)).hexdigest()
    return result


def parse_trajectory_config(raw: bytes) -> dict[str, Any]:
    """Explicit offline configuration; no external observations or intervention."""
    if len(raw) > LIMIT:
        raise ValueError("configuration too large")

    def unique(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
        result: dict[str, Any] = {}
        for key, value in pairs:
            if key in result:
                raise ValueError("duplicate configuration field")
            result[key] = value
        return result

    return _trajectory_config(json.loads(raw.decode("utf-8", errors="strict"), object_pairs_hook=unique))


def _trajectory_config(fields: dict[str, str]) -> dict[str, Any]:
    required = {"scenario", "dimension", "seed", "updates", "axes", "horizon", "strategy", "semantics"}
    if type(fields) is not dict or set(fields) != required:
        raise ValueError("trajectory mode requires exactly eight fields")
    if any(type(v) is not str or len(v) > 32 for v in fields.values()):
        raise ValueError("trajectory fields must be bounded strings")
    base = _joint_config({k: fields[k] for k in ("scenario", "dimension", "seed", "updates")})
    if base.dimension > 3:
        raise ValueError("trajectory dimension must be two or three")
    axes = tuple(_integer(v, 0, base.dimension - 1) for v in fields["axes"].split(","))
    if not 1 <= len(axes) <= 2 or len(set(axes)) != len(axes):
        raise ValueError("one or two distinct ordered axes required")
    if fields["strategy"] not in STRATEGIES or fields["semantics"] not in SEMANTICS:
        raise ValueError("explicit valid strategy and semantics required")
    return {
        **asdict(base),
        "axes": axes,
        "horizon": _integer(fields["horizon"], 1, 5),
        "strategy": fields["strategy"],
        "semantics": fields["semantics"],
    }


def run_trajectory_lab(raw: bytes) -> dict[str, Any]:
    """Unscored synthetic future law, with evidence restricted to the observed prefix."""
    c = parse_trajectory_config(raw)
    history = _synthetic_history(c["scenario"], c["dimension"], c["seed"], 48 + c["updates"])
    result = predict_frozen_joint(
        history, c["axes"], c["horizon"], strategy=c["strategy"], semantics=c["semantics"]
    )
    payload = {
        "schema": "mirrormind.synthetic-world-lab.joint-trajectory.v1",
        "config": c,
        "history_sha256": sha256(canonical(history)).hexdigest(),
        "last_observed_state": history[-1],
        "first_target_index": len(history),
        "expert_order": EXPERT_NAMES,
        "weights": result.weights,
        "updates": result.updates,
        "paths": result.paths,
        "terminal": result.terminal,
        "cumulative": result.cumulative,
        "path_count": len(result.paths),
        "observed_future": None,
        "observed_score": None,
        "scope": result.scope,
        "synthetic_only": True,
        "multistep": True,
        "forecast_eligible": False,
        "action_authorized": False,
        "causal_identification": False,
    }
    report: dict[str, Any] = json.loads(canonical(payload))
    report["report_sha256"] = sha256(canonical(report)).hexdigest()
    return report


def parse_form(raw: bytes) -> dict[str, str]:
    if len(raw) > LIMIT:
        raise ValueError("request too large")
    data = parse_qs(
        raw.decode("utf-8", errors="strict"),
        keep_blank_values=True,
        strict_parsing=True,
        max_num_fields=len(DEFAULTS) + 1,
        encoding="utf-8",
        errors="strict",
    )
    if any(len(v) != 1 for v in data.values()):
        raise ValueError("duplicate fields")
    return {k: v[0] for k, v in data.items()}


def page(
    fields: dict[str, str], token: str, report: dict[str, Any] | None = None, error: str = ""
) -> bytes:
    def esc(v: Any) -> str:
        return escape(str(v), quote=True)

    labels = {
        "scenario": "Synthetic scenario (stable / shift)",
        "dimension": "Binary variables (2–12)",
        "module_size": "Module size (1–6)",
        "ports": "Candidate ports (source:destination, comma separated)",
        "axes": "Query axes (1–2, zero-based)",
        "event": "Cumulative event thresholds",
        "horizon": "Future steps (1–12; exact max 2)",
        "method": "Method",
        "schedule_a": "Schedule A (step:axis:value)",
        "schedule_b": "Schedule B (step:axis:value)",
        "seed": "Explicit seed (0–4294967295)",
        "samples": "Sample pairs (512 / 1024 / 2048)",
    }
    inputs = []
    for key, default in DEFAULTS.items():
        value = fields.get(key, default)
        options = {
            "scenario": ("stable", "shift"),
            "method": ("exact", "sampled"),
            "samples": ("512", "1024", "2048"),
        }.get(key)
        if options:
            control = (
                f"<select name='{key}' id='{key}'>"
                + "".join(
                    f"<option value='{v}'{' selected' if v == value else ''}>{v}</option>"
                    for v in options
                )
                + "</select>"
            )
        else:
            control = f"<input name='{key}' id='{key}' value='{esc(value)}' maxlength='512'>"
        inputs.append(f"<label for='{key}'>{esc(labels[key])}</label>{control}")
    result = ""
    if error:
        result = f"<p role='alert' class='warning'>{esc(error)}</p>"
    if report is not None:
        comparison = report["comparison"]
        result += (
            "<section id='result'><h2>Conditional model results</h2>"
            f"<p>Method: {esc(report['config']['method'])}; horizon: {esc(report['config']['horizon'])}</p>"
            f"<p>Natural event probability: {esc(report['event_probability'])}; "
            f"contrast B - A: {esc(comparison['contrast'])}</p>"
            f"<p>Sampling interval: {esc(comparison['interval'])} (conditional Monte Carlo error only; exact has no sampling interval).</p>"
            "<h3>Candidate dependencies (not causal edges)</h3><table><thead><tr><th>Source</th><th>Destination</th><th>Posterior inclusion</th></tr></thead><tbody>"
            + "".join(
                f"<tr><td>{esc(a)}</td><td>{esc(b)}</td><td>{esc(p)}</td></tr>"
                for a, b, p in report["structure"]["port_mass"]
            )
            + "</tbody></table><details><summary>Exact report JSON and digest</summary><pre>"
            + esc(canonical(report).decode("ascii"))
            + "</pre></details></section>"
        )
    return (
        """<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>MirrorMind World Laboratory</title><style>body{font:16px/1.5 system-ui;background:#111820;color:#eef4fb;margin:0}main{max-width:900px;margin:auto;padding:20px}form,section{background:#1c2733;padding:18px;border-radius:10px;margin:20px 0}label{display:block;margin-top:12px}input,select,button{box-sizing:border-box;width:100%;font:inherit;padding:8px;background:#111820;color:#eef4fb;border:1px solid #8293a5;border-radius:5px}button{background:#80e4cf;color:#111820;font-weight:bold;margin-top:16px}pre{white-space:pre-wrap;overflow-wrap:anywhere}td,th{text-align:left;padding:7px}.warning{border-left:4px solid #f1c76b;padding:10px}input:focus-visible,button:focus-visible,select:focus-visible{outline:3px solid #80e4cf}</style></head><body><main><h1>MirrorMind World Laboratory</h1><p class="warning">Synthetic research only. Not a real-world forecast, causal discovery or action authorization. No data upload. Candidate ports restrict inference, not the generator.</p><p>Exact mode supports 1–2 steps and the existing closure bound. Sampled mode is explicit and has conditional sampling uncertainty. All histories contain 48 synthetic observed states.</p><form method="post" action="/run">"""
        + f"<input type='hidden' name='token' value='{esc(token)}'>"
        + "".join(inputs)
        + "<button type='submit'>Run synthetic experiment</button></form>"
        + result
        + "</main></body></html>"
    ).encode("utf-8")


def make_handler(token: str, host: str) -> type[BaseHTTPRequestHandler]:
    class Handler(BaseHTTPRequestHandler):
        timeout = 5

        def log_message(self, format: str, *args: Any) -> None:
            return

        def _reply(self, status: int, body: bytes) -> None:
            self.send_response(status)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header(
                "Content-Security-Policy",
                "default-src 'none'; style-src 'unsafe-inline'; form-action 'self'; frame-ancestors 'none'; base-uri 'none'",
            )
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self) -> None:
            if self.headers.get("Host") != host or self.path != "/":
                self._reply(403, b"Forbidden")
                return
            self._reply(200, page(DEFAULTS, token))

        def do_POST(self) -> None:
            if (
                self.headers.get("Host") != host
                or self.path != "/run"
                or self.headers.get("Origin") != f"http://{host}"
                or self.headers.get_content_type() != "application/x-www-form-urlencoded"
            ):
                self._reply(403, b"Forbidden")
                return
            try:
                size = _integer(self.headers.get("Content-Length", ""), 1, LIMIT)
                raw = self.rfile.read(size)
                if len(raw) != size:
                    raise ValueError("incomplete request")
                fields = parse_form(raw)
                submitted = fields.pop("token", "")
                if not submitted.isascii() or not secrets.compare_digest(submitted, token):
                    self._reply(403, b"Forbidden")
                    return
                report = run(parse_config(fields))
            except (ValueError, UnicodeError):
                self._reply(
                    400,
                    page(
                        DEFAULTS,
                        token,
                        error="Invalid or unsupported bounded configuration. Check scope, axes, schedules and horizon.",
                    ),
                )
                return
            self._reply(200, page(fields, token, report))

    return Handler


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument(
        "--config", type=Path, help="local bounded JSON object with all form fields as strings"
    )
    group.add_argument(
        "--serve", action="store_true", help="explicit loopback-only local browser interface"
    )
    group.add_argument(
        "--joint-pool-config", type=Path,
        help="explicit offline synthetic joint-pool JSON (0-8 observed updates)",
    )
    group.add_argument(
        "--trajectory-config", type=Path,
        help="explicit offline synthetic frozen trajectory JSON (2-3 axes, 1-5 steps)",
    )
    args = parser.parse_args()
    if args.trajectory_config:
        with args.trajectory_config.open("rb") as stream:
            raw = stream.read(LIMIT + 1)
        print(canonical(run_trajectory_lab(raw)).decode("ascii"))
        return 0
    if args.joint_pool_config:
        with args.joint_pool_config.open("rb") as stream:
            raw = stream.read(LIMIT + 1)
        print(canonical(run_joint_lab(parse_joint_config(raw))).decode("ascii"))
        return 0
    if args.config:
        with args.config.open("rb") as stream:
            raw = stream.read(LIMIT + 1)
        if len(raw) > LIMIT:
            raise ValueError("configuration too large")
        fields = json.loads(raw)
        if type(fields) is not dict:
            raise ValueError("configuration object required")
        print(canonical(run(parse_config(fields))).decode("ascii"))
        return 0
    # No external bind or service startup without --serve.
    with HTTPServer(("127.0.0.1", 0), BaseHTTPRequestHandler) as server:
        host = f"127.0.0.1:{server.server_port}"
        server.RequestHandlerClass = make_handler(secrets.token_urlsafe(32), host)
        print(f"http://{host}/", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
