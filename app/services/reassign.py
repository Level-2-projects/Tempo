"""Rule-based (greedy) reassignment advice. Nothing changes until a manager accepts."""
from .bottleneck import INACTIVE, member_loads, remaining_work


def recommend(tasks, limits, slack_by_task, names):
    loads = {uid: 0.0 for uid in limits}
    loads.update(member_loads(tasks))
    movable = {}
    for t in tasks:
        if t["assignee_id"] is not None and t["status"] not in INACTIVE:
            movable.setdefault(t["assignee_id"], []).append(t)

    recs = []
    for uid in sorted(loads, key=lambda u: loads[u] - limits.get(u, 10**9), reverse=True):
        limit = limits.get(uid)
        if limit is None or loads[uid] <= limit:
            continue
        # Move tasks that haven't started and have the most slack first: least schedule risk.
        candidates = sorted(movable.get(uid, []),
                            key=lambda t: (t["status"] != "To Do", -slack_by_task.get(t["id"], 0),
                                           -remaining_work(t)))
        for t in candidates:
            if loads[uid] <= limit:
                break
            work = remaining_work(t)
            targets = [v for v in limits if v != uid and loads.get(v, 0) + work <= limits[v]]
            if not targets:
                continue
            to = min(targets, key=lambda v: loads.get(v, 0) / limits[v])
            from_before, to_before = loads[uid], loads[to]
            loads[uid] -= work
            loads[to] += work
            slack = slack_by_task.get(t["id"], 0)
            recs.append({
                "task_id": t["id"], "task_title": t["title"], "from_id": uid, "to_id": to,
                "from_name": names.get(uid, "?"), "to_name": names.get(to, "?"),
                "work": round(work, 1),
                "reason": (f"{names.get(uid)} goes from {round(from_before, 1)}d to {round(loads[uid], 1)}d "
                           f"(limit {limit}d); {names.get(to)} goes from {round(to_before, 1)}d to "
                           f"{round(loads[to], 1)}d. The task has {slack}d of slack."),
            })
    return recs
