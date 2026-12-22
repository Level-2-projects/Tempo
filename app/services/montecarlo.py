"""Success chance by simulation (PERT-style three-point estimates).

Every run draws a random duration for each task from a triangular distribution
(best case, expected, worst case), runs the forward pass, and records the finish.
After N runs we can say "70% chance to finish by the deadline".
"""

import math
import random

from .cpm import topological_order


def default_range(expected):
    """When the user gave no best/worst case: -20% / +50% of the expected duration."""
    return max(1, round(expected * 0.8)), max(expected, math.ceil(expected * 1.5))


def _percentile(sorted_vals, p):
    return sorted_vals[max(0, math.ceil(p * len(sorted_vals)) - 1)]


def run(tasks, deps, runs=1000, seed=None, deadline_day=None):
    """tasks: [{id, duration, optimistic, pessimistic, fixed}] -> summary dict or None."""
    if not tasks:
        return None
    rng = random.Random(seed)
    ids = [t["id"] for t in tasks]
    order = topological_order(ids, deps)
    preds = {i: [] for i in ids}
    for a, b in deps:
        if a in preds and b in preds:
            preds[b].append(a)

    spec = {}
    for t in tasks:
        m = t["duration"]
        if t.get("fixed"):  # finished work has no uncertainty left
            spec[t["id"]] = (m, m, m)
            continue
        dlo, dhi = default_range(m)
        lo, hi = t.get("optimistic") or dlo, t.get("pessimistic") or dhi
        spec[t["id"]] = (min(lo, m), m, max(hi, m))

    succs = {i: [] for i in ids}
    for a, b in deps:
        if a in succs and b in succs:
            succs[a].append(b)

    finishes, on_path = [], dict.fromkeys(ids, 0)
    for _ in range(runs):
        ef, drawn = {}, {}
        for n in order:
            lo, m, hi = spec[n]
            d = m if lo == hi else math.ceil(rng.triangular(lo, hi, m))
            drawn[n] = d
            ef[n] = max((ef[p] for p in preds[n]), default=0) + d
        end = max(ef.values())
        finishes.append(end)
        ls = {}  # backward pass on the same draw
        for n in reversed(order):
            lf = min((ls[s] for s in succs[n]), default=end)
            ls[n] = lf - drawn[n]
        for n in ids:  # every task with no float was on a longest chain
            if ls[n] == ef[n] - drawn[n]:
                on_path[n] += 1

    finishes.sort()
    lo_f, hi_f = finishes[0], finishes[-1]
    width = max(1, math.ceil((hi_f - lo_f + 1) / 20))
    counts = {}
    for f in finishes:
        b = lo_f + ((f - lo_f) // width) * width
        counts[b] = counts.get(b, 0) + 1
    peak = max(counts.values())
    histogram = [
        {
            "lo": b,
            "hi": b + width - 1,
            "count": c,
            "height": max(4, round(100 * c / peak)),
            "late": deadline_day is not None and b > deadline_day,
        }
        for b, c in sorted(counts.items())
    ]
    return {
        "runs": runs,
        "min": lo_f,
        "max": hi_f,
        "mean": round(sum(finishes) / runs, 1),
        "p50": _percentile(finishes, 0.5),
        "p80": _percentile(finishes, 0.8),
        "p90": _percentile(finishes, 0.9),
        "on_time_chance": (
            sum(1 for f in finishes if f <= deadline_day) / runs if deadline_day is not None else None
        ),
        "histogram": histogram,
        "criticality": {i: on_path[i] / runs for i in ids},
    }
