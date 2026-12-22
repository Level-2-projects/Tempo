"""Rule-based (greedy) reassignment advice. Nothing changes until a manager accepts."""

from ..constants import TO_DO
from .bottleneck import INACTIVE, member_loads, remaining_work


def _loads(tasks, limits):
    loads = dict.fromkeys(limits, 0.0)
    loads.update(member_loads(tasks))
    return loads


def plan(tasks, limits, slack_by_task, names, max_moves=5):
    """Suggest moves that bring a member under their limit without moving the finish date.

    Every suggestion is checked against the real peak load the move would produce, so the
    numbers quoted in the reason are the ones the team page would show afterwards. Members
    the suggestions do not fix come back in ``still_over``.
    """
    state = [dict(t) for t in tasks]
    loads = _loads(state, limits)
    recs = []
    for _ in range(max_moves):
        over = [u for u in loads if limits.get(u) is not None and loads[u] > limits[u]]
        if not over:
            break
        uid = max(over, key=lambda u: loads[u] - limits[u])
        limit = limits[uid]
        # Only work with float can move: a task on the critical path takes the finish
        # date with it, so it is never a safe suggestion.
        movable = [
            t
            for t in state
            if t["assignee_id"] == uid and t["status"] not in INACTIVE and slack_by_task.get(t["id"], 0) > 0
        ]
        movable.sort(key=lambda t: (t["status"] != TO_DO, -slack_by_task[t["id"]], -remaining_work(t)))
        best = None
        for t in movable:
            for v in limits:
                if v == uid:
                    continue
                trial = [dict(x, assignee_id=v) if x["id"] == t["id"] else x for x in state]
                after = _loads(trial, limits)
                if after[v] > limits[v]:  # would just move the problem
                    continue
                cut = loads[uid] - after[uid]
                if cut <= 1e-9:  # leaves the overload exactly as it was
                    continue
                key = (round(cut, 6), -after[v] / limits[v])
                if best is None or key > best[0]:
                    best = (key, t, v, trial, after)
        if best is None:
            break
        _, t, to, trial, after = best
        slack = slack_by_task.get(t["id"], 0)
        recs.append(
            {
                "task_id": t["id"],
                "task_title": t["title"],
                "from_id": uid,
                "to_id": to,
                "from_name": names.get(uid, "?"),
                "to_name": names.get(to, "?"),
                "work": round(remaining_work(t), 1),
                "reason": (
                    f"{names.get(uid)} goes from {round(loads[uid], 1)}d to {round(after[uid], 1)}d "
                    f"(limit {limit}d); {names.get(to)} goes from {round(loads[to], 1)}d to "
                    f"{round(after[to], 1)}d. The task has {slack}d of slack."
                ),
            }
        )
        state, loads = trial, after
    still = [
        {
            "user_id": u,
            "name": names.get(u, "?"),
            "load": round(loads[u], 1),
            "limit": limits[u],
            "excess": round(loads[u] - limits[u], 1),
        }
        for u in loads
        if limits.get(u) is not None and loads[u] > limits[u]
    ]
    still.sort(key=lambda r: -r["excess"])
    return {"recs": recs, "still_over": still, "loads": loads}


def recommend(tasks, limits, slack_by_task, names):
    return plan(tasks, limits, slack_by_task, names)["recs"]
