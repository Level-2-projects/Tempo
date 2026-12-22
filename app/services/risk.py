"""Per-task risk score (0-100) and the project-level early warning."""

from ..constants import BLOCKED, COMPLETED

PRIORITY_POINTS = {"High": 20, "Medium": 10, "Low": 0}


def score_tasks(tasks, sched, deps, loads, limits):
    dependents = {}
    for a, _b in deps:
        dependents[a] = dependents.get(a, 0) + 1
    out = {}
    for t in tasks:
        s = sched["tasks"][t["id"]]
        if t["status"] == COMPLETED:
            out[t["id"]] = {"score": 0, "level": "Low"}
            continue
        pts = 40 if s["critical"] else 28 if s["slack"] <= 2 else 14 if s["slack"] <= 5 else 0
        pts += PRIORITY_POINTS.get(t["priority"], 10)
        uid = t["assignee_id"]
        if uid is None:
            pts += 10  # nobody owns it
        else:
            limit, load = limits.get(uid), loads.get(uid, 0)
            if limit and load > limit:
                pts += 20
            elif limit and load >= 0.8 * limit:
                pts += 10
        pts += min(20, 5 * dependents.get(t["id"], 0))  # many tasks wait on this one
        if t["status"] == BLOCKED:
            pts += 10
        pts = min(100, pts)
        out[t["id"]] = {"score": pts, "level": "High" if pts >= 60 else "Medium" if pts >= 35 else "Low"}
    return out


def early_warning(planned, forecast, deadline_day, on_time, slipping_titles):
    """Compare the original plan with the forecast built from revised durations."""
    slip = forecast - planned
    has_deadline = deadline_day is not None
    late_by = forecast - deadline_day if has_deadline else 0
    if late_by > 0:
        level, title = "danger", f"Deadline at risk: the forecast lands {late_by} working day(s) late"
    elif has_deadline and on_time is not None and on_time < 0.5:
        level, title = "danger", "Deadline at risk: less than even odds of finishing on time"
    elif slip > 0:
        level, title = "warn", f"Slipping: {slip} working day(s) behind the original plan"
    elif has_deadline and on_time is not None and on_time < 0.8:
        level, title = "warn", "On plan, but the deadline is tight"
    else:
        level, title = "ok", "On track"
    parts = []
    if slipping_titles:
        parts.append("Taking longer than planned: " + ", ".join(slipping_titles) + ".")
    if has_deadline and on_time is not None:
        parts.append(f"{round(on_time * 100)}% chance of finishing by the deadline.")
    elif not has_deadline:
        parts.append("Set a project deadline to see your on-time chance.")
    return {"level": level, "title": title, "detail": " ".join(parts), "slip": slip}
