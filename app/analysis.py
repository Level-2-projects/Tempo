"""The schedule analysis every page needs, in one place.

`build()` used to be a single 110-line function inside `views.py`. It is the same
calculation, split into the steps it always had: load, schedule, dates, forecast,
workload, chart. Each step is a function with a name, so a reader can follow one
idea at a time and a test can call one of them.

Nothing here touches Flask: the caller passes the database connection and the
project row, and gets a plain dictionary back.
"""

from datetime import date

from . import i18n
from .constants import (
    CANCELLED,
    CHART_EXTRA_DAYS,
    CHART_TOP_CRITICALITY,
    CHART_TOP_RISKS,
    COMPLETED,
    NEAR_CRITICAL_DAYS,
    SIMULATION_RUNS,
)
from .services import bottleneck, cpm, montecarlo, performance, reassign, risk
from .services.workdays import parse_weekend, workday_date, workdays_between


def pick(row, field):
    """The value of a field in the language of the page (``title`` -> ``title_ar``).

    The Arabic column is optional: an older database may not have it, and a row read from MySQL
    raises a different error than one read from SQLite, so both count as "no Arabic value".
    """
    if row is None:
        return None
    try:
        arabic = row[f"{field}_ar"]
    except (KeyError, IndexError, ValueError):
        arabic = None
    if i18n.is_arabic() and arabic:
        return arabic
    return row[field]


def localize(row, *fields):
    """Copy a row and put the right language into the fields that have a twin."""
    if row is None:
        return None
    out = dict(row)
    for field in fields:
        out[field] = pick(row, field)
    return out


# ------------------------------------------------------------------ loading --
def load_inputs(db, pid):
    """Read everything the analysis needs, in the language of the page."""
    rows = [
        localize(r, "title", "description")
        for r in db.execute(
            "SELECT t.*, u.name AS assignee_name FROM tasks t "
            "LEFT JOIN users u ON u.id = t.assignee_id WHERE t.project_id = ? ORDER BY t.id",
            (pid,),
        )
    ]
    members = [
        localize(r, "job_title", "duties")
        for r in db.execute(
            "SELECT m.user_id, m.role, m.workload_limit, m.job_title, m.job_title_ar, m.duties, m.duties_ar, "
            "m.backup_user_id, m.can_manage_tasks, m.can_view_all, m.can_view_reports, u.name, u.email FROM members m "
            "JOIN users u ON u.id = m.user_id WHERE m.project_id = ? ORDER BY u.name",
            (pid,),
        )
    ]
    dep_rows = [
        localize(r, "pred_title", "succ_title")
        for r in db.execute(
            "SELECT d.id, d.predecessor_id, d.successor_id, p.title AS pred_title, p.title_ar AS pred_title_ar, "
            "s.title AS succ_title, s.title_ar AS succ_title_ar "
            "FROM dependencies d JOIN tasks p ON p.id = d.predecessor_id "
            "JOIN tasks s ON s.id = d.successor_id WHERE d.project_id = ? ORDER BY d.id",
            (pid,),
        )
    ]

    limits = {m["user_id"]: m["workload_limit"] for m in members}
    names = {m["user_id"]: m["name"] for m in members}
    skills, skills_by_user = {}, {m["user_id"]: {} for m in members}
    skill_list = {m["user_id"]: [] for m in members}
    for r in db.execute(
        "SELECT user_id, skill, level FROM member_skills WHERE project_id = ? ORDER BY skill", (pid,)
    ):
        skill_list.setdefault(r["user_id"], []).append((r["skill"], r["level"]))
        key = performance.norm_skill(r["skill"])
        skills[(r["user_id"], key)] = r["level"]
        skills_by_user.setdefault(r["user_id"], {})[key] = r["level"]
    skill_names = sorted(
        {r["skill"] for r in db.execute("SELECT skill FROM member_skills WHERE project_id = ?", (pid,))},
        key=str.lower,
    )
    approved = {
        r["user_id"]: r["pts"]
        for r in db.execute(
            "SELECT user_id, SUM(points) AS pts FROM score_events WHERE project_id = ? AND status = 'approved' "
            "GROUP BY user_id",
            (pid,),
        )
    }
    scores = {m["user_id"]: performance.commitment(approved.get(m["user_id"], 0)) for m in members}

    return {
        "rows": rows,
        "members": members,
        "dep_rows": dep_rows,
        "limits": limits,
        "names": names,
        "skills": skills,
        "skills_by_user": skills_by_user,
        "skill_list": skill_list,
        "skill_names": skill_names,
        "scores": scores,
    }


def live_tasks(rows, dep_rows):
    """Drop cancelled work, and the links that pointed at it."""
    tasks = [t for t in rows if t["status"] != CANCELLED]
    ids = {t["id"] for t in tasks}
    for d in dep_rows:
        d["active"] = d["predecessor_id"] in ids and d["successor_id"] in ids
    deps = [(d["predecessor_id"], d["successor_id"]) for d in dep_rows if d["active"]]
    return tasks, deps


# ----------------------------------------------------------------- schedule --
def build_schedules(tasks, deps):
    """The plan (expected durations) and the forecast (revised durations)."""
    for t in tasks:
        t["effective"] = t["actual_duration"] or t["duration"]
    planned = cpm.compute_schedule({t["id"]: t["duration"] for t in tasks}, deps, NEAR_CRITICAL_DAYS)
    sched = cpm.compute_schedule({t["id"]: t["effective"] for t in tasks}, deps, NEAR_CRITICAL_DAYS)
    return planned, sched, cpm.levels(sched["order"], deps)


def apply_schedule(tasks, sched):
    """Put ES, EF, LS, LF, slack and the critical flag on every task."""
    for t in tasks:  # es/ef first: the workload model reads the task windows
        t.update(sched["tasks"][t["id"]])


def attach_dates(tasks, planned, levels, scores, start, weekend):
    """Give every task its calendar dates, due date, level and risk."""
    for t in tasks:
        t["start_date"] = workday_date(start, t["es"], weekend)
        t["finish_date"] = workday_date(start, t["ef"] - 1, weekend)
        # Due date = the original plan (not the forecast), unless the manager moved it when reassigning.
        t["planned_start"] = workday_date(start, planned["tasks"][t["id"]]["es"], weekend)
        t["due"] = (
            date.fromisoformat(t["due_override"])
            if t["due_override"]
            else workday_date(start, planned["tasks"][t["id"]]["ef"] - 1, weekend)
        )
        t["level"] = levels[t["id"]]
        t["risk"], t["risk_level"] = scores[t["id"]]["score"], scores[t["id"]]["level"]


def run_forecast(tasks, deps, deadline_day, pid):
    """1,000 simulated runs give the chance of finishing by the deadline."""
    return montecarlo.run(
        [
            {
                "id": t["id"],
                "duration": t["effective"],
                "optimistic": t["optimistic"],
                "pessimistic": t["pessimistic"],
                "fixed": t["status"] == COMPLETED,
            }
            for t in tasks
        ],
        deps,
        runs=SIMULATION_RUNS,
        seed=pid,
        deadline_day=deadline_day,
    )


def build_workload(tasks, limits, names):
    """Load per member, who is over the limit, and what could move."""
    loads = bottleneck.member_loads(tasks)
    rebalance = reassign.plan(tasks, limits, {t["id"]: t["slack"] for t in tasks}, names)
    return loads, rebalance


def build_chart(tasks, deps, sched, start, weekend, deadline_day):
    """The data the Gantt and the dependency graph draw, with its labels translated."""
    horizon = max(sched["duration"], deadline_day or 0)
    total = min(horizon, sched["duration"] + CHART_EXTRA_DAYS) + 1  # room for the deadline marker
    return {
        "duration": sched["duration"],
        "deadline_day": min(deadline_day, total - 1) if deadline_day is not None else None,
        "calendar": [i18n.fmt_short(workday_date(start, i, weekend)) for i in range(total)],
        "labels": {
            "deadline": i18n.t("Deadline"),
            "gantt": i18n.t("Gantt chart of the project schedule"),
            "dag": i18n.t("Task dependency graph"),
            "bar": i18n.t("{title}: day {from} to {to}, slack {slack}d, {progress}% done"),
            "sub": i18n.t("Day {from} to {to} · slack {slack}d"),
        },
        "tasks": [
            {
                "id": t["id"],
                "title": t["title"],
                "es": t["es"],
                "ef": t["ef"],
                "slack": t["slack"],
                "critical": t["critical"],
                "near": t["near"],
                "level": t["level"],
                "progress": t["progress"],
                "status": t["status"],
                "assignee": t["assignee_name"] or i18n.t("Unassigned"),
            }
            for t in tasks
        ],
        "edges": [list(e) for e in deps],
    }


# --------------------------------------------------------------------- main --
def build(db, project):
    """Everything the pages need: CPM, dates, loads, risk, early warning, simulation."""
    pid = project["id"]
    data = load_inputs(db, pid)
    rows, members, dep_rows = data["rows"], data["members"], data["dep_rows"]
    limits, names = data["limits"], data["names"]

    tasks, deps = live_tasks(rows, dep_rows)
    start = date.fromisoformat(project["start_date"])
    weekend = parse_weekend(project["weekend"])
    deadline_day = None
    if project["deadline"]:
        deadline_day = workdays_between(start, date.fromisoformat(project["deadline"]), weekend)

    a = {
        "project": project,
        "members": members,
        "limits": limits,
        "names": names,
        "skills": data["skills"],
        "skills_by_user": data["skills_by_user"],
        "skill_list": data["skill_list"],
        "scores": data["scores"],
        "skill_names": data["skill_names"],
        "all_tasks": rows,
        "tasks": tasks,
        "deps": deps,
        "dep_rows": dep_rows,
        "empty": not tasks,
        "deadline_day": deadline_day,
        "start": start,
    }
    if not tasks:
        return a

    planned, sched, levels = build_schedules(tasks, deps)
    apply_schedule(tasks, sched)
    loads, rebalance = build_workload(tasks, limits, names)
    scores = risk.score_tasks(tasks, sched, deps, loads, limits)
    attach_dates(tasks, planned, levels, scores, start, weekend)
    mc = run_forecast(tasks, deps, deadline_day, pid)

    slipping = [t["title"] for t in tasks if t["actual_duration"] and t["actual_duration"] > t["duration"]]
    by_id = {t["id"]: t for t in tasks}
    a.update(
        {
            "weekend": weekend,
            "planned": planned["duration"],
            "forecast": sched["duration"],
            "planned_finish": workday_date(start, planned["duration"] - 1, weekend),
            "forecast_finish": workday_date(start, sched["duration"] - 1, weekend),
            "critical_path": [by_id[i] for i in sched["critical_path"]],
            "near_critical": [t for t in tasks if t["near"]],
            "bottlenecks": [
                dict(b, name=names.get(b["user_id"], "?")) for b in bottleneck.detect(tasks, limits)
            ],
            "loads": loads,
            "mc": dict(
                mc,
                p50_date=workday_date(start, mc["p50"] - 1, weekend),
                p90_date=workday_date(start, mc["p90"] - 1, weekend),
            ),
            "criticality": sorted(
                ((t, mc["criticality"][t["id"]]) for t in tasks if t["status"] != COMPLETED),
                key=lambda x: -x[1],
            )[:CHART_TOP_CRITICALITY],
            "warning": risk.early_warning(
                planned["duration"], sched["duration"], deadline_day, mc["on_time_chance"], slipping
            ),
            "recs": rebalance["recs"],
            "still_over": rebalance["still_over"],
            "progress": round(
                sum(t["effective"] * t["progress"] for t in tasks) / sum(t["effective"] for t in tasks)
            ),
            "top_risks": sorted((t for t in tasks if t["status"] != COMPLETED), key=lambda t: -t["risk"])[
                :CHART_TOP_RISKS
            ],
            "chart": build_chart(tasks, deps, sched, start, weekend, deadline_day),
        }
    )
    return a
