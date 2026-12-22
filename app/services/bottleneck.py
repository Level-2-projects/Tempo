"""Workload bottleneck detection: remaining work per member vs. their limit."""

from ..constants import CANCELLED, COMPLETED

INACTIVE = (COMPLETED, CANCELLED)


def remaining_work(task):
    days = task.get("actual_duration") or task["duration"]
    return days * (100 - task.get("progress", 0)) / 100


def member_loads(tasks):
    """The most work a member carries on any single day, not the sum of everything they own.

    A task occupies [es, ef) on the project calendar, so two tasks that run one
    after the other never add up; two that overlap do.
    """
    windows = {}
    for t in tasks:
        if t["assignee_id"] is None or t["status"] in INACTIVE:
            continue
        work = remaining_work(t)
        if work <= 0:
            continue
        start = t.get("es", 0)
        end = max(t.get("ef", start + 1), start + 1)
        windows.setdefault(t["assignee_id"], []).append((start, end, work))
    loads = {}
    for uid, items in windows.items():
        edges = sorted({p for s, e, _w in items for p in (s, e)})
        peak = 0
        for day in edges[:-1]:
            total = sum(w for s, e, w in items if s <= day < e)
            peak = max(peak, total)
        loads[uid] = peak
    return loads


def detect(tasks, limits):
    out = []
    for uid, load in member_loads(tasks).items():
        limit = limits.get(uid)
        if limit is not None and load > limit:
            out.append(
                {"user_id": uid, "load": round(load, 1), "limit": limit, "excess": round(load - limit, 1)}
            )
    return sorted(out, key=lambda r: -r["excess"])
