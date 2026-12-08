import csv
import io
from datetime import date

from flask import (Blueprint, Response, abort, flash, g, redirect,
                   render_template, request, url_for)

from .auth import login_required
from .db import get_db
from .services import bottleneck, cpm, montecarlo, reassign, risk, simulation
from .services.workdays import (WEEKEND_CHOICES, parse_weekend, workday_date,
                                workdays_between)

bp = Blueprint("views", __name__)
PRIORITIES = ("Low", "Medium", "High")
STATUSES = ("To Do", "In Progress", "Blocked", "Completed", "Cancelled")
NEAR_CRITICAL_DAYS = 2


@bp.app_template_filter("d")
def fmt_date(value):
    if isinstance(value, str):
        value = date.fromisoformat(value)
    return value.strftime("%a %d %b %Y") if value else "-"


# ----------------------------------------------------------------- access ----
def get_project(pid):
    row = get_db().execute(
        "SELECT p.*, m.role AS my_role FROM projects p "
        "JOIN members m ON m.project_id = p.id WHERE p.id = ? AND m.user_id = ?",
        (pid, g.user["id"])).fetchone()
    if row is None:
        abort(404)
    return row


def manager_only(project):
    if project["my_role"] != "manager":
        abort(403)


# --------------------------------------------------------------- analysis ----
def analyze(project):
    """Everything the pages need: CPM, dates, loads, risk, early warning, simulation."""
    db, pid = get_db(), project["id"]
    rows = [dict(r) for r in db.execute(
        "SELECT t.*, u.name AS assignee_name FROM tasks t "
        "LEFT JOIN users u ON u.id = t.assignee_id WHERE t.project_id = ? ORDER BY t.id", (pid,))]
    members = [dict(r) for r in db.execute(
        "SELECT m.user_id, m.role, m.workload_limit, u.name, u.email FROM members m "
        "JOIN users u ON u.id = m.user_id WHERE m.project_id = ? ORDER BY u.name", (pid,))]
    dep_rows = [dict(r) for r in db.execute(
        "SELECT d.id, d.predecessor_id, d.successor_id, p.title AS pred_title, s.title AS succ_title "
        "FROM dependencies d JOIN tasks p ON p.id = d.predecessor_id "
        "JOIN tasks s ON s.id = d.successor_id WHERE d.project_id = ? ORDER BY d.id", (pid,))]
    limits = {m["user_id"]: m["workload_limit"] for m in members}
    names = {m["user_id"]: m["name"] for m in members}

    tasks = [t for t in rows if t["status"] != "Cancelled"]   # cancelled work leaves the schedule
    ids = {t["id"] for t in tasks}
    for d in dep_rows:                    # a link to cancelled work no longer constrains anything
        d["active"] = d["predecessor_id"] in ids and d["successor_id"] in ids
    deps = [(d["predecessor_id"], d["successor_id"]) for d in dep_rows if d["active"]]
    start = date.fromisoformat(project["start_date"])
    weekend = parse_weekend(project["weekend"])
    deadline_day = None
    if project["deadline"]:
        deadline_day = workdays_between(start, date.fromisoformat(project["deadline"]), weekend)

    a = {"project": project, "members": members, "limits": limits, "names": names,
         "all_tasks": rows, "tasks": tasks, "deps": deps, "dep_rows": dep_rows,
         "empty": not tasks, "deadline_day": deadline_day, "start": start}
    if not tasks:
        return a

    for t in tasks:
        t["effective"] = t["actual_duration"] or t["duration"]
    planned = cpm.compute_schedule({t["id"]: t["duration"] for t in tasks}, deps, NEAR_CRITICAL_DAYS)
    sched = cpm.compute_schedule({t["id"]: t["effective"] for t in tasks}, deps, NEAR_CRITICAL_DAYS)
    lv = cpm.levels(sched["order"], deps)
    for t in tasks:                       # es/ef first: the workload model reads the task windows
        t.update(sched["tasks"][t["id"]])
    loads = bottleneck.member_loads(tasks)
    scores = risk.score_tasks(tasks, sched, deps, loads, limits)
    for t in tasks:
        t["start_date"] = workday_date(start, t["es"], weekend)
        t["finish_date"] = workday_date(start, t["ef"] - 1, weekend)
        t["level"] = lv[t["id"]]
        t["risk"], t["risk_level"] = scores[t["id"]]["score"], scores[t["id"]]["level"]

    mc = montecarlo.run(
        [{"id": t["id"], "duration": t["effective"], "optimistic": t["optimistic"],
          "pessimistic": t["pessimistic"], "fixed": t["status"] == "Completed"} for t in tasks],
        deps, runs=1000, seed=pid, deadline_day=deadline_day)
    slipping = [t["title"] for t in tasks if t["actual_duration"] and t["actual_duration"] > t["duration"]]
    by_id = {t["id"]: t for t in tasks}
    horizon = max(sched["duration"], deadline_day or 0)
    total = min(horizon, sched["duration"] + 400) + 1     # room for the deadline marker

    rebalance = reassign.plan(tasks, limits, {t["id"]: t["slack"] for t in tasks}, names)
    a.update({
        "weekend": weekend, "planned": planned["duration"], "forecast": sched["duration"],
        "planned_finish": workday_date(start, planned["duration"] - 1, weekend),
        "forecast_finish": workday_date(start, sched["duration"] - 1, weekend),
        "critical_path": [by_id[i] for i in sched["critical_path"]],
        "near_critical": [t for t in tasks if t["near"]],
        "bottlenecks": [dict(b, name=names.get(b["user_id"], "?")) for b in bottleneck.detect(tasks, limits)],
        "loads": loads, "mc": dict(mc, p50_date=workday_date(start, mc["p50"] - 1, weekend),
                                    p90_date=workday_date(start, mc["p90"] - 1, weekend)),
        "criticality": sorted(((t, mc["criticality"][t["id"]]) for t in tasks if t["status"] != "Completed"),
                              key=lambda x: -x[1])[:6],
        "warning": risk.early_warning(planned["duration"], sched["duration"], deadline_day,
                                      mc["on_time_chance"], slipping),
        "recs": rebalance["recs"], "still_over": rebalance["still_over"],
        "progress": round(sum(t["effective"] * t["progress"] for t in tasks) /
                          sum(t["effective"] for t in tasks)),
        "top_risks": sorted((t for t in tasks if t["status"] != "Completed"),
                            key=lambda t: -t["risk"])[:5],
        "chart": {
            "duration": sched["duration"],
            "deadline_day": min(deadline_day, total - 1) if deadline_day is not None else None,
            "calendar": [workday_date(start, i, weekend).strftime("%d %b") for i in range(total)],
            "tasks": [{"id": t["id"], "title": t["title"], "es": t["es"], "ef": t["ef"],
                       "slack": t["slack"], "critical": t["critical"], "near": t["near"],
                       "level": t["level"], "progress": t["progress"], "status": t["status"],
                       "assignee": t["assignee_name"] or "Unassigned"} for t in tasks],
            "edges": [list(e) for e in deps],
        },
    })
    return a


def page(template, project, **extra):
    return render_template(template, project=project, a=analyze(project), **extra)


# --------------------------------------------------------------- projects ----
@bp.route("/projects", methods=("GET", "POST"))
@login_required
def projects():
    db = get_db()
    if request.method == "POST":
        f = request.form
        name = f.get("name", "").strip()
        start = f.get("start_date") or date.today().isoformat()
        deadline = f.get("deadline") or None
        weekend = f.get("weekend", "fri,sat")
        error = None
        try:
            start_d = date.fromisoformat(start)
            deadline_d = date.fromisoformat(deadline) if deadline else None
        except ValueError:
            error = "Enter the dates in a valid format."
        if error is None and not name:
            error = "Give the project a name."
        elif error is None and weekend not in WEEKEND_CHOICES:
            error = "Pick one of the weekend options."
        elif error is None and deadline_d and deadline_d < start_d:
            error = "The deadline can't be before the start date."
        if error:
            flash(error, "error")
        else:
            cur = db.execute(
                "INSERT INTO projects (name, description, start_date, deadline, weekend, owner_id) "
                "VALUES (?, ?, ?, ?, ?, ?)",
                (name, f.get("description", "").strip(), start, deadline, weekend, g.user["id"]))
            db.execute("INSERT INTO members (project_id, user_id, role) VALUES (?, ?, 'manager')",
                       (cur.lastrowid, g.user["id"]))
            db.commit()
            flash("Project created. Add your first tasks.", "success")
            return redirect(url_for("views.tasks", pid=cur.lastrowid))
    rows = db.execute(
        "SELECT p.*, m.role AS my_role, (SELECT COUNT(*) FROM tasks t WHERE t.project_id = p.id) AS n_tasks "
        "FROM projects p JOIN members m ON m.project_id = p.id WHERE m.user_id = ? ORDER BY p.id DESC",
        (g.user["id"],)).fetchall()
    return render_template("projects.html", project=None, projects=rows,
                           weekends=WEEKEND_CHOICES, today=date.today().isoformat())


@bp.route("/projects/<int:pid>")
@login_required
def dashboard(pid):
    return page("dashboard.html", get_project(pid))


# ------------------------------------------------------------------ tasks ----
def parse_task_form(f, member_ids):
    """Validate a task form. Returns (values, None) or (None, error message)."""
    def num(key, minimum, message, optional=False):
        raw = f.get(key, "").strip()
        if raw == "":
            if optional:
                return None
            raise ValueError(message)
        try:
            n = int(raw)
        except ValueError:
            raise ValueError(message)
        if n < minimum:
            raise ValueError(message)
        return n

    try:
        title = f.get("title", "").strip()
        if not title:
            raise ValueError("Give the task a title.")
        duration = num("duration", 1, "Duration must be a whole number of days, 1 or more.")
        optimistic = num("optimistic", 1, "Best case must be a whole number of days, 1 or more.", True)
        pessimistic = num("pessimistic", 1, "Worst case must be a whole number of days, 1 or more.", True)
        if optimistic and optimistic > duration:
            raise ValueError("Best case can't be longer than the expected duration.")
        if pessimistic and pessimistic < duration:
            raise ValueError("Worst case can't be shorter than the expected duration.")
        progress = num("progress", 0, "Progress must be a number from 0 to 100.", True) or 0
        if progress > 100:
            raise ValueError("Progress must be a number from 0 to 100.")
        actual = num("actual_duration", 1, "Revised duration must be a whole number of days, 1 or more.", True)
        priority, status = f.get("priority", "Medium"), f.get("status", "To Do")
        if priority not in PRIORITIES:
            raise ValueError("Pick a priority: Low, Medium or High.")
        if status not in STATUSES:
            raise ValueError("Pick a valid status.")
        raw_assignee = f.get("assignee_id", "").strip()
        try:
            assignee = int(raw_assignee) if raw_assignee else None
        except ValueError:
            raise ValueError("Pick an assignee from the team list.")
        if assignee is not None and assignee not in member_ids:
            raise ValueError("Pick an assignee from the team list.")
    except ValueError as e:
        return None, str(e)
    if status == "Completed":
        progress = 100
    return {"title": title, "description": f.get("description", "").strip(), "duration": duration,
            "optimistic": optimistic, "pessimistic": pessimistic, "priority": priority,
            "status": status, "assignee_id": assignee, "progress": progress,
            "actual_duration": actual}, None


@bp.route("/projects/<int:pid>/tasks")
@login_required
def tasks(pid):
    return page("tasks.html", get_project(pid), priorities=PRIORITIES, statuses=STATUSES)


@bp.route("/projects/<int:pid>/tasks/add", methods=("POST",))
@login_required
def task_add(pid):
    project = get_project(pid)
    manager_only(project)
    db = get_db()
    member_ids = {r["user_id"] for r in db.execute("SELECT user_id FROM members WHERE project_id = ?", (pid,))}
    values, error = parse_task_form(request.form, member_ids)
    if error:
        flash(error, "error")
    else:
        db.execute(
            "INSERT INTO tasks (project_id, title, description, duration, optimistic, pessimistic, "
            "priority, status, assignee_id, progress, actual_duration) "
            "VALUES (:pid, :title, :description, :duration, :optimistic, :pessimistic, :priority, "
            ":status, :assignee_id, :progress, :actual_duration)", dict(values, pid=pid))
        db.commit()
        flash("Task added.", "success")
    return redirect(url_for("views.tasks", pid=pid))


def _task_or_404(tid):
    task = get_db().execute("SELECT * FROM tasks WHERE id = ?", (tid,)).fetchone()
    if task is None:
        abort(404)
    return task, get_project(task["project_id"])


@bp.route("/tasks/<int:tid>/edit", methods=("GET", "POST"))
@login_required
def task_edit(tid):
    task, project = _task_or_404(tid)
    db = get_db()
    is_manager = project["my_role"] == "manager"
    if not is_manager and task["assignee_id"] != g.user["id"]:
        abort(403)
    members = db.execute("SELECT m.user_id, u.name FROM members m JOIN users u ON u.id = m.user_id "
                         "WHERE m.project_id = ? ORDER BY u.name", (project["id"],)).fetchall()
    if request.method == "POST":
        form = request.form
        if not is_manager:   # team members may only report progress on their own tasks
            form = {k: ("" if task[k] is None else str(task[k])) for k in
                    ("title", "description", "duration", "optimistic", "pessimistic",
                     "priority", "assignee_id")}
            for k in ("status", "progress", "actual_duration"):
                form[k] = request.form.get(k, "")
        values, error = parse_task_form(form, {m["user_id"] for m in members})
        if error:
            flash(error, "error")
        else:
            if is_manager:
                db.execute(
                    "UPDATE tasks SET title=:title, description=:description, duration=:duration, "
                    "optimistic=:optimistic, pessimistic=:pessimistic, priority=:priority, status=:status, "
                    "assignee_id=:assignee_id, progress=:progress, actual_duration=:actual_duration "
                    "WHERE id=:id", dict(values, id=tid))
            else:
                db.execute("UPDATE tasks SET status=?, progress=?, actual_duration=? WHERE id=?",
                           (values["status"], values["progress"], values["actual_duration"], tid))
            db.commit()
            flash("Task updated.", "success")
            return redirect(url_for("views.tasks", pid=project["id"]))
    return render_template("task_edit.html", project=project, task=task, members=members,
                           priorities=PRIORITIES, statuses=STATUSES, is_manager=is_manager)


@bp.route("/tasks/<int:tid>/delete", methods=("POST",))
@login_required
def task_delete(tid):
    task, project = _task_or_404(tid)
    manager_only(project)
    db = get_db()
    db.execute("DELETE FROM tasks WHERE id = ?", (tid,))
    db.commit()
    flash(f"Deleted \"{task['title']}\" and its dependency links.", "success")
    return redirect(url_for("views.tasks", pid=project["id"]))


# ----------------------------------------------------------- dependencies ----
@bp.route("/projects/<int:pid>/dependencies/add", methods=("POST",))
@login_required
def dependency_add(pid):
    project = get_project(pid)
    manager_only(project)
    db = get_db()
    try:
        pred, succ = int(request.form["predecessor_id"]), int(request.form["successor_id"])
    except (KeyError, ValueError):
        flash("Pick both tasks.", "error")
        return redirect(url_for("views.tasks", pid=pid))
    rows = {r["id"]: r for r in db.execute("SELECT id, title, status FROM tasks WHERE project_id = ?", (pid,))}
    titles = {i: r["title"] for i, r in rows.items()}
    existing = [(r["predecessor_id"], r["successor_id"]) for r in
                db.execute("SELECT predecessor_id, successor_id FROM dependencies WHERE project_id = ?", (pid,))]
    if pred not in titles or succ not in titles:
        flash("Both tasks must belong to this project.", "error")
    elif pred == succ:
        flash("A task can't depend on itself.", "error")
    elif "Cancelled" in (rows[pred]["status"], rows[succ]["status"]):
        flash("Cancelled tasks can't be part of a dependency.", "error")
    elif (pred, succ) in existing:
        flash("That dependency already exists.", "error")
    else:
        loop = cpm.would_create_cycle(existing, pred, succ)
        if loop:
            chain = " → ".join(titles[i] for i in loop + [loop[0]] if i in titles)
            flash(f"Circular dependency: this would create the loop {titles[succ]} → … → "
                  f"{titles[pred]} → {titles[succ]} ({chain}).", "error")
        else:
            db.execute("INSERT INTO dependencies (project_id, predecessor_id, successor_id) VALUES (?, ?, ?)",
                       (pid, pred, succ))
            db.commit()
            flash(f"\"{titles[succ]}\" now waits for \"{titles[pred]}\".", "success")
    return redirect(url_for("views.tasks", pid=pid))


@bp.route("/dependencies/<int:did>/delete", methods=("POST",))
@login_required
def dependency_delete(did):
    db = get_db()
    dep = db.execute("SELECT * FROM dependencies WHERE id = ?", (did,)).fetchone()
    if dep is None:
        abort(404)
    project = get_project(dep["project_id"])
    manager_only(project)
    db.execute("DELETE FROM dependencies WHERE id = ?", (did,))
    db.commit()
    flash("Dependency removed.", "success")
    return redirect(url_for("views.tasks", pid=project["id"]))


# ------------------------------------------------------------------- team ----
@bp.route("/projects/<int:pid>/team")
@login_required
def team(pid):
    return page("team.html", get_project(pid))


@bp.route("/projects/<int:pid>/team/add", methods=("POST",))
@login_required
def team_add(pid):
    project = get_project(pid)
    manager_only(project)
    db = get_db()
    email = request.form.get("email", "").strip().lower()
    user = db.execute("SELECT id, name FROM users WHERE email = ?", (email,)).fetchone()
    try:
        limit = int(request.form.get("workload_limit", "10"))
        if limit < 1:
            raise ValueError
    except ValueError:
        flash("Workload limit must be a whole number of days, 1 or more.", "error")
        return redirect(url_for("views.team", pid=pid))
    if user is None:
        flash("No Tempo account uses that email. Ask them to register first.", "error")
    elif db.execute("SELECT 1 FROM members WHERE project_id = ? AND user_id = ?", (pid, user["id"])).fetchone():
        flash(f"{user['name']} is already on this project.", "error")
    else:
        db.execute("INSERT INTO members (project_id, user_id, role, workload_limit) VALUES (?, ?, 'member', ?)",
                   (pid, user["id"], limit))
        db.commit()
        flash(f"{user['name']} joined the project.", "success")
    return redirect(url_for("views.team", pid=pid))


@bp.route("/projects/<int:pid>/team/<int:uid>/limit", methods=("POST",))
@login_required
def team_limit(pid, uid):
    project = get_project(pid)
    manager_only(project)
    try:
        limit = int(request.form.get("workload_limit", ""))
        if limit < 1:
            raise ValueError
    except ValueError:
        flash("Workload limit must be a whole number of days, 1 or more.", "error")
    else:
        db = get_db()
        if db.execute("SELECT 1 FROM members WHERE project_id = ? AND user_id = ?",
                      (pid, uid)).fetchone() is None:
            abort(404)
        db.execute("UPDATE members SET workload_limit = ? WHERE project_id = ? AND user_id = ?", (limit, pid, uid))
        db.commit()
        flash("Workload limit updated.", "success")
    return redirect(url_for("views.team", pid=pid))


# --------------------------------------------------------------- analysis ----
@bp.route("/projects/<int:pid>/schedule")
@login_required
def schedule(pid):
    return page("schedule.html", get_project(pid))


@bp.route("/projects/<int:pid>/simulator", methods=("GET", "POST"))
@login_required
def simulator(pid):
    project = get_project(pid)
    a = analyze(project)
    result = None
    if request.method == "POST" and not a["empty"]:
        delays, error = {}, None
        for raw_task, raw_days in zip(request.form.getlist("task_id"), request.form.getlist("delay")):
            if not raw_task or raw_days.strip() == "":
                continue
            try:
                tid, days = int(raw_task), int(raw_days)
            except ValueError:
                error = "Delay must be a whole number of days, 0 or more."
                break
            if days < 0:
                error = "Delay must be a whole number of days, 0 or more."
                break
            delays[tid] = delays.get(tid, 0) + days
        if error is None and not delays:
            error = "Pick a task and enter its delay in days."
        if error is None:
            try:
                result = simulation.simulate_delays({t["id"]: t["effective"] for t in a["tasks"]}, a["deps"], delays)
            except ValueError as e:
                error = str(e)
        if error:
            flash(error, "error")
        else:
            titles = {t["id"]: t["title"] for t in a["tasks"]}
            result["delays"] = [(titles[k], v) for k, v in delays.items()]
            result["newly_critical"] = [titles[i] for i in result["newly_critical"]]
            result["simulated_finish_date"] = workday_date(a["start"], result["simulated_finish"] - 1, a["weekend"])
            result["late_vs_deadline"] = (result["simulated_finish"] - a["deadline_day"]
                                          if a["deadline_day"] is not None else None)
    return render_template("simulator.html", project=project, a=a, result=result)


@bp.route("/projects/<int:pid>/reassign", methods=("POST",))
@login_required
def reassign_apply(pid):
    project = get_project(pid)
    manager_only(project)
    if request.form.get("action") != "accept":
        flash("Suggestion dismissed. Assignments are unchanged.", "success")
        return redirect(url_for("views.simulator", pid=pid))
    db = get_db()
    try:
        tid, to_id = int(request.form["task_id"]), int(request.form["to_id"])
    except (KeyError, ValueError):
        abort(400)
    task = db.execute("SELECT id FROM tasks WHERE id = ? AND project_id = ?", (tid, pid)).fetchone()
    member = db.execute("SELECT 1 FROM members WHERE project_id = ? AND user_id = ?", (pid, to_id)).fetchone()
    if task is None or member is None:
        abort(400)
    db.execute("UPDATE tasks SET assignee_id = ? WHERE id = ?", (to_id, tid))
    db.commit()
    flash("Task reassigned.", "success")
    return redirect(url_for("views.simulator", pid=pid))


# ----------------------------------------------------------------- report ----
@bp.route("/projects/<int:pid>/report")
@login_required
def report(pid):
    return page("report.html", get_project(pid))


def csv_cell(value):
    """Keep a title like =HYPERLINK(...) from running as a formula when the CSV opens in Excel."""
    text = "" if value is None else str(value)
    return "'" + text if text[:1] in ("=", "+", "-", "@", "\t", "\r") else text


@bp.route("/projects/<int:pid>/report.csv")
@login_required
def report_csv(pid):
    project = get_project(pid)
    a = analyze(project)
    out = io.StringIO()
    w = csv.writer(out)
    w.writerow(["Task", "Assignee", "Status", "Priority", "Planned days", "Current days", "Start",
                "Finish", "Slack", "Critical", "Risk"])
    for t in a["tasks"]:
        w.writerow([csv_cell(t["title"]), csv_cell(t["assignee_name"]), t["status"], t["priority"], t["duration"],
                    t["effective"], t["start_date"].isoformat(), t["finish_date"].isoformat(),
                    t["slack"], "yes" if t["critical"] else "no", t["risk"]])
    return Response("\ufeff" + out.getvalue(), mimetype="text/csv",
                    headers={"Content-Disposition": f"attachment; filename=tempo-project-{pid}.csv"})


# --------------------------------------------------------------- my tasks ----
@bp.route("/my-tasks")
@login_required
def my_tasks():
    """Everything assigned to me, across all my projects, sorted by what needs attention."""
    today = date.today()
    groups = {"overdue": [], "today": [], "week": [], "later": [], "done": []}
    projects = get_db().execute(
        "SELECT p.*, m.role AS my_role FROM projects p JOIN members m ON m.project_id = p.id "
        "WHERE m.user_id = ? ORDER BY p.name", (g.user["id"],)).fetchall()
    for p in projects:
        for t in analyze(p)["tasks"]:
            if t["assignee_id"] != g.user["id"]:
                continue
            t["project_name"], t["project_id"] = p["name"], p["id"]
            if t["status"] == "Completed":
                key = "done"
            elif t["finish_date"] < today:
                key = "overdue"
            elif t["finish_date"] == today:
                key = "today"
            elif (t["finish_date"] - today).days <= 7:
                key = "week"
            else:
                key = "later"
            groups[key].append(t)
    for items in groups.values():
        items.sort(key=lambda t: (t["finish_date"], t["title"]))
    total = sum(len(v) for v in groups.values())
    return render_template("my_tasks.html", groups=groups, today=today, total=total)


@bp.route("/tasks/<int:tid>/quick", methods=("POST",))
@login_required
def task_quick(tid):
    task, project = _task_or_404(tid)
    if project["my_role"] != "manager" and task["assignee_id"] != g.user["id"]:
        abort(403)
    action, db = request.form.get("action"), get_db()
    if action == "done":
        db.execute("UPDATE tasks SET status='Completed', progress=100 WHERE id=?", (tid,))
        flash("Marked as done.", "success")
    elif action == "start":
        progress = 90 if task["progress"] >= 100 else task["progress"]   # reopened work isn't done
        db.execute("UPDATE tasks SET status='In Progress', progress=? WHERE id=?", (progress, tid))
        flash("Task started.", "success")
    elif action == "progress":
        new = min(100, task["progress"] + 25)
        db.execute("UPDATE tasks SET progress=?, status=? WHERE id=?",
                   (new, "Completed" if new == 100 else "In Progress", tid))
        flash("Progress updated.", "success")
    else:
        abort(400)
    db.commit()
    return redirect(url_for("views.my_tasks"))


# ------------------------------------------------------------------ board ----
BOARD_COLUMNS = ("To Do", "In Progress", "Blocked", "Completed")


@bp.route("/projects/<int:pid>/board")
@login_required
def board(pid):
    return page("board.html", get_project(pid), columns=BOARD_COLUMNS)


@bp.route("/tasks/<int:tid>/move", methods=("POST",))
@login_required
def task_move(tid):
    """Drag-and-drop on the board: change status (and keep progress consistent with it)."""
    task, project = _task_or_404(tid)
    if project["my_role"] != "manager" and task["assignee_id"] != g.user["id"]:
        abort(403)
    status = request.form.get("status")
    if status not in BOARD_COLUMNS:
        abort(400)
    progress = task["progress"]
    if status == "Completed":
        progress = 100
    elif task["status"] == "Completed" and progress == 100:
        progress = 0 if status == "To Do" else 90   # back in the backlog, or mostly done
    db = get_db()
    db.execute("UPDATE tasks SET status=?, progress=? WHERE id=?", (status, progress, tid))
    db.commit()
    return {"ok": True, "status": status, "progress": progress}
