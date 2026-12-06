"""Workload bottleneck detection: remaining work per member vs. their limit."""
INACTIVE = ("Completed", "Cancelled")


def remaining_work(task):
    days = task.get("actual_duration") or task["duration"]
    return days * (100 - task.get("progress", 0)) / 100


def member_loads(tasks):
    loads = {}
    for t in tasks:
        if t["assignee_id"] is None or t["status"] in INACTIVE:
            continue
        loads[t["assignee_id"]] = loads.get(t["assignee_id"], 0) + remaining_work(t)
    return loads


def detect(tasks, limits):
    out = []
    for uid, load in member_loads(tasks).items():
        limit = limits.get(uid)
        if limit is not None and load > limit:
            out.append({"user_id": uid, "load": round(load, 1), "limit": limit,
                        "excess": round(load - limit, 1)})
    return sorted(out, key=lambda r: -r["excess"])
