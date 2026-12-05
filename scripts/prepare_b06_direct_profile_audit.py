"""Preparation-only timing diagnostics; never an acquisition acceptance authority."""
from __future__ import annotations

from collections import defaultdict
from statistics import mean, median

from scripts import prepare_b06_direct_monitor as monitor

MAX_TRACES = 30
INVENTORY = (
    ("initial WSL state", "wsl"), ("initial profile", "local"),
    ("initial WSL state", "wsl"), ("initial endpoint", "endpoint"),
    ("first WSL state", "wsl"), ("first before WSL state", "wsl"),
    ("first before endpoint", "endpoint"), ("first daemon", "daemon"),
    ("first after WSL state", "wsl"), ("first after endpoint", "endpoint"),
    ("first daemon decode", "local"), ("guest WSL state", "wsl"),
    ("guest", "guest"), ("host", "host"), ("second WSL state", "wsl"),
    ("second before WSL state", "wsl"), ("second before endpoint", "endpoint"),
    ("second daemon", "daemon"), ("second after WSL state", "wsl"),
    ("second after endpoint", "endpoint"), ("daemon comparison", "local"),
    ("final profile", "local"), ("final WSL state", "wsl"),
    ("final WSL state", "wsl"), ("final endpoint", "endpoint"),
    ("reconcile", "local"),
)


def _duration(value):
    if type(value) is not int or not 0 <= value < 2**63:
        raise ValueError("invalid diagnostic duration")
    return value


def audit_trace(timings, metric_ns, cycle_ns, finish_gap_ns, *, accepted):
    """Check ordered diagnostic rows, not the authenticity of acceptance."""
    if type(accepted) is not bool or type(timings) is not list or len(timings) > len(INVENTORY):
        raise ValueError("trace type or size")
    _duration(cycle_ns)
    if finish_gap_ns is not None:
        _duration(finish_gap_ns)
    if metric_ns is not None:
        _duration(metric_ns)
        if metric_ns > cycle_ns:
            raise ValueError("metric duration exceeds cycle")
    elif timings or accepted:
        raise ValueError("missing metric duration")
    categories = defaultdict(int)
    stages = []
    all_returned = True
    for pos, (row, (label, category)) in enumerate(zip(timings, INVENTORY), 1):
        if (type(row) is not dict or set(row) != {"stage", "elapsed_ns", "returned"}
                or type(row["stage"]) is not str or row["stage"] != label
                or type(row["returned"]) is not bool):
            raise ValueError("invalid stage row")
        elapsed = _duration(row["elapsed_ns"])
        if not all_returned:
            raise ValueError("stage followed an exception")
        all_returned = row["returned"]
        categories[category] += elapsed
        stages.append({"position": pos, "stage": label, "category": category,
                       "elapsed_ns": elapsed, "returned": all_returned})
    observed = sum(categories.values())
    if metric_ns is not None and observed > metric_ns:
        raise ValueError("inconsistent timings")
    complete = len(stages) == len(INVENTORY)
    if accepted and (not complete or not all_returned
                     or not 0 < metric_ns <= cycle_ns <= monitor.MAX_SAMPLE_NS
                     or (finish_gap_ns is not None and not 0 < finish_gap_ns <= monitor.MAX_SAMPLE_NS)):
        raise ValueError("incomplete or late accepted trace")
    return {"trace_complete": complete, "all_returned": all_returned,
            "reported_accepted": accepted, "stages": stages, "category_ns": dict(categories),
            "unmeasured_metric_ns": None if metric_ns is None else metric_ns-observed,
            "outside_metric_ns": None if metric_ns is None else cycle_ns-metric_ns,
            "metric_ns": metric_ns, "cycle_ns": cycle_ns, "finish_gap_ns": finish_gap_ns,
            "operational_release": False}


def _stats(values):
    ordered = sorted(values)
    return {"count": len(ordered), "mean_ns": mean(ordered), "median_ns": median(ordered),
            "p95_ns": ordered[(95*len(ordered)+99)//100-1], "max_ns": ordered[-1]}


def aggregate(rows):
    """Aggregate one caller-bound session's audited successes; no acceptance claim."""
    if type(rows) is not list or not 1 <= len(rows) <= MAX_TRACES:
        raise ValueError("trace count")
    audited = [audit_trace(**row) for row in rows]
    if not all(row["reported_accepted"] for row in audited):
        raise ValueError("refused traces must not enter accepted aggregate")
    if audited[0]["finish_gap_ns"] is not None or any(
            row["finish_gap_ns"] is None for row in audited[1:]):
        raise ValueError("invalid finish gap inventory")
    gaps = [row["finish_gap_ns"] for row in audited[1:]]
    return {"cycles": len(audited),
            "stages": [{"position": pos+1, "stage": name, "category": cat,
                        **_stats([row["stages"][pos]["elapsed_ns"] for row in audited])}
                       for pos, (name, cat) in enumerate(INVENTORY)],
            "categories": {cat: _stats([row["category_ns"][cat] for row in audited])
                           for cat in audited[0]["category_ns"]},
            **{key: _stats([row[key] for row in audited]) for key in
               ("metric_ns", "cycle_ns", "unmeasured_metric_ns", "outside_metric_ns")},
            "finish_gap_ns": _stats(gaps) if gaps else None,
            "operational_release": False}
