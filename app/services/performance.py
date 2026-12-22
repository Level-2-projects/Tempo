"""Commitment points, skill-based picks for late work, and suggested backups.

Nothing here touches Flask or the database: views.py passes plain data in and gets plain data
back. Penalties are only ever *suggested*; they count after the manager approves them.
"""

from datetime import date, timedelta

from ..constants import CANCELLED, COMPLETED
from .bottleneck import remaining_work
from .workdays import workdays_between

BASE_POINTS = 100
PRIORITY_WEIGHT = {"High": 3, "Medium": 2, "Low": 1}
MAX_PENALTY = 20  # one task can cost at most this many points
UNRATED = 2  # a skill the manager hasn't rated yet counts as level 2 of 5


def norm_skill(s):
    return " ".join((s or "").split()).lower()


def level_of(raw):
    return UNRATED if raw is None else raw


def days_late(due, ref, weekend):
    """Working days between the day after `due` and `ref` (inclusive). 0 when on time."""
    if ref <= due:
        return 0
    return workdays_between(due + timedelta(days=1), ref, weekend)


def build_events(tasks, today, weekend):
    """One suggested event per assigned task that is late or finished on time.

    `tasks` need: id, title, assignee_id, status, priority, critical, due (date),
    completed_at (ISO string or None).
    """
    out = []
    for t in tasks:
        uid = t["assignee_id"]
        if uid is None or t["status"] == CANCELLED:
            continue
        w = PRIORITY_WEIGHT.get(t["priority"], 2) + (1 if t.get("critical") else 0)
        if t["status"] == COMPLETED:
            if not t.get("completed_at"):
                continue  # finished before Tempo tracked dates: nothing to judge
            done = date.fromisoformat(t["completed_at"])
            late = days_late(t["due"], done, weekend)
            if late:
                out.append(
                    {
                        "task_id": t["id"],
                        "user_id": uid,
                        "kind": "late",
                        "days_late": late,
                        "points": -min(MAX_PENALTY, late * w),
                        "reason": f"Finished {late} working day(s) after its due date",
                    }
                )
            else:
                out.append(
                    {
                        "task_id": t["id"],
                        "user_id": uid,
                        "kind": "ontime",
                        "days_late": 0,
                        "points": w,
                        "reason": "Finished on or before its due date",
                    }
                )
        else:
            late = days_late(t["due"], today, weekend)
            if late:
                out.append(
                    {
                        "task_id": t["id"],
                        "user_id": uid,
                        "kind": "late",
                        "days_late": late,
                        "points": -min(MAX_PENALTY, late * w),
                        "reason": f"Still open, {late} working day(s) past its due date",
                    }
                )
    return out


def commitment(approved_points):
    return max(0, min(100, BASE_POINTS + approved_points))


def rating_label(score):
    return (
        "Excellent"
        if score >= 90
        else "Good"
        if score >= 75
        else "Needs attention"
        if score >= 50
        else "At risk"
    )


def rank_candidates(task, members, skills, loads, limits, scores, exclude=()):
    """Who should take a late task: skill match first, then commitment, then free capacity."""
    need = norm_skill(task.get("skill"))
    work = remaining_work(task)
    ranked = []
    for m in members:
        uid = m["user_id"]
        if uid in exclude:
            continue
        if need:
            has = (uid, need) in skills
            lvl = level_of(skills[(uid, need)]) if has else 0
        else:
            has, lvl = True, 3
        spare = limits.get(uid, 10) - loads.get(uid, 0)
        fits = spare >= work
        points = scores.get(uid, BASE_POINTS)
        rank = lvl * 20 + points * 0.3 + max(-10, min(10, spare)) * 2 + (10 if fits else 0)
        ranked.append(
            {
                "user_id": uid,
                "name": m["name"],
                "level": lvl,
                "has_skill": has,
                "points": points,
                "spare": round(spare, 1),
                "fits": fits,
                "rank": round(rank, 1),
            }
        )
    qualified = [r for r in ranked if r["has_skill"]]
    pool = qualified or ranked
    return sorted(pool, key=lambda r: -r["rank"])[:3]


def suggest_backups(uid, members, skills_by_user, scores, limit=2):
    """Who could cover `uid`: how much of their skill set the other person matches."""
    mine = skills_by_user.get(uid, {})
    if not mine:
        return []
    total = sum(level_of(v) for v in mine.values())
    out = []
    for m in members:
        other = m["user_id"]
        if other == uid:
            continue
        theirs = skills_by_user.get(other, {})
        covered = sum(min(level_of(theirs[s]), level_of(v)) if s in theirs else 0 for s, v in mine.items())
        coverage = covered / total
        if coverage == 0:
            continue
        out.append(
            {
                "user_id": other,
                "name": m["name"],
                "coverage": round(coverage * 100),
                "points": scores.get(other, BASE_POINTS),
                "rank": coverage * 70 + scores.get(other, BASE_POINTS) * 0.3,
            }
        )
    return sorted(out, key=lambda r: -r["rank"])[:limit]
