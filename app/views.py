import csv
import io
import math
from datetime import date

from flask import (
    Blueprint,
    Response,
    abort,
    current_app,
    flash,
    g,
    redirect,
    render_template,
    request,
    url_for,
)

from . import analysis, forms, i18n, mail_queue
from .analysis import localize
from .auth import login_required
from .constants import (
    BOARD_COLUMNS,
    COMPLETED,
    DEFAULT_WORKLOAD_LIMIT,
    MAX_SKILL_NAME,
    POINTS_MAX,
    POINTS_MIN,
    PRIORITIES,
    PROGRESS_STEP,
    REOPEN_PROGRESS,
    STATUSES,
    TO_DO,
)
from .db import get_db
from .services import bottleneck, cpm, mailer, notify, performance, simulation
from .services.workdays import WEEKEND_CHOICES, workday_date

bp = Blueprint("views", __name__)

# The rules live in app/forms.py; these names stay importable from here because seed.py and the
# older code call them through the views module.
project_values = forms.project_values
parse_task_form = forms.parse_task_form


@bp.app_template_filter("d")
def fmt_date(value):
    """A date in the language of the page (see app/i18n.py)."""
    return i18n.fmt_date(value)


@bp.app_template_filter("dshort")
def fmt_short_date(value):
    """22 Dec / 22 ديسمبر."""
    return i18n.fmt_short(value)


@bp.app_template_filter("days")
def fmt_days(value):
    """A duration: 4d in English, 4 أيام in Arabic."""
    return i18n.day_label(value)


@bp.app_template_filter("drange")
def fmt_date_range(start, end):
    """A range of two dates, joined the way the language joins them."""
    return i18n.date_range(start, end)


@bp.app_template_filter("dt")
def fmt_datetime(value):
    """A timestamp from the database, in the language of the page."""
    return i18n.fmt_datetime(value)


# ----------------------------------------------------------------- access ----
def get_project(pid):
    row = (
        get_db()
        .execute(
            "SELECT p.*, m.role AS my_role, m.can_manage_tasks, m.can_view_all, m.can_view_reports "
            "FROM projects p "
            "JOIN members m ON m.project_id = p.id WHERE p.id = ? AND m.user_id = ?",
            (pid, g.user["id"]),
        )
        .fetchone()
    )
    if row is None:
        abort(404)
    return localize(row, "name", "description")


def manager_only(project):
    if project["my_role"] != "manager":
        abort(403)


PERMS = {"manage_tasks": "can_manage_tasks", "view_all": "can_view_all", "view_reports": "can_view_reports"}


@bp.app_template_global("perm")
def perm(project, name):
    """Managers can do everything; other members get what the manager switched on for them."""
    return project["my_role"] == "manager" or bool(project[PERMS[name]])


def require(project, name):
    if not perm(project, name):
        abort(403)


def can_update_task(project, task):
    return perm(project, "manage_tasks") or task["assignee_id"] == g.user["id"]


def email_assignment(project, task_id, user_id, from_name=None):
    """Tell a member that a task is now theirs (skipped quietly if they turned emails off)."""
    db = get_db()
    row = db.execute(
        "SELECT t.title, t.priority, t.due_override, u.name FROM tasks t, users u "
        "WHERE t.id = ? AND u.id = ?",
        (task_id, user_id),
    ).fetchone()
    if row is None or user_id == g.user["id"]:
        return
    a = analyze(project)
    t = next((x for x in a["tasks"] if x["id"] == task_id), None)
    if t is None:
        return
    subject, body = notify.assignment(
        mail_queue.lang(), row["name"], project["name"], row["title"], row["priority"], t["due"], from_name
    )
    mail_queue.enqueue(
        db, project["id"], user_id, "assignment", subject, body, f"assign:{task_id}:{user_id}:{t['due']}"
    )
    db.commit()
    mail_queue.kick(current_app._get_current_object())


def completed_stamp(old, status):
    """Date a task was finished: kept once set, cleared if the task is reopened."""
    if status != COMPLETED:
        return None
    return old["completed_at"] if old is not None and old["completed_at"] else date.today().isoformat()


# --------------------------------------------------------------- analysis ----
def analyze(project):
    """The analysis every page needs (see app/analysis.py for the steps)."""
    return analysis.build(get_db(), project)


def page(template, project, **extra):
    return render_template(template, project=project, a=analyze(project), **extra)


# --------------------------------------------------------------- projects ----
@bp.route("/projects", methods=("GET", "POST"))
@login_required
def projects():
    db = get_db()
    if request.method == "POST":
        values, error = forms.project_values(request.form)
        if error:
            flash(error, "error")
        else:
            cur = db.execute(
                "INSERT INTO projects (name, description, start_date, deadline, weekend, owner_id) "
                "VALUES (?, ?, ?, ?, ?, ?)",
                (
                    values["name"],
                    values["description"],
                    values["start_date"],
                    values["deadline"],
                    values["weekend"],
                    g.user["id"],
                ),
            )
            db.execute(
                "INSERT INTO members (project_id, user_id, role) VALUES (?, ?, 'manager')",
                (cur.lastrowid, g.user["id"]),
            )
            db.commit()
            flash("Project created. Add your first tasks.", "success")
            return redirect(url_for("views.tasks", pid=cur.lastrowid))
    rows = [
        localize(r, "name", "description")
        for r in db.execute(
            "SELECT p.*, m.role AS my_role, (SELECT COUNT(*) FROM tasks t WHERE t.project_id = p.id) AS n_tasks "
            "FROM projects p JOIN members m ON m.project_id = p.id WHERE m.user_id = ? ORDER BY p.id DESC",
            (g.user["id"],),
        ).fetchall()
    ]
    return render_template(
        "projects.html", project=None, projects=rows, weekends=WEEKEND_CHOICES, today=date.today().isoformat()
    )


@bp.route("/projects/<int:pid>")
@login_required
def dashboard(pid):
    project = get_project(pid)
    require(project, "view_all")
    return page("dashboard.html", project)


# ------------------------------------------------------------------ tasks ----
@bp.route("/projects/<int:pid>/tasks")
@login_required
def tasks(pid):
    project = get_project(pid)
    require(project, "view_all")
    return page("tasks.html", project, priorities=PRIORITIES, statuses=STATUSES)


@bp.route("/projects/<int:pid>/tasks/add", methods=("POST",))
@login_required
def task_add(pid):
    project = get_project(pid)
    require(project, "manage_tasks")
    db = get_db()
    member_ids = {
        r["user_id"] for r in db.execute("SELECT user_id FROM members WHERE project_id = ?", (pid,))
    }
    values, error = forms.parse_task_form(request.form, member_ids)
    if error:
        flash(error, "error")
    else:
        cur = db.execute(
            "INSERT INTO tasks (project_id, title, description, duration, optimistic, pessimistic, "
            "priority, status, assignee_id, progress, actual_duration, skill, completed_at) "
            "VALUES (:pid, :title, :description, :duration, :optimistic, :pessimistic, :priority, "
            ":status, :assignee_id, :progress, :actual_duration, :skill, :completed_at)",
            dict(values, pid=pid, completed_at=completed_stamp(None, values["status"])),
        )
        db.commit()
        if values["assignee_id"]:
            email_assignment(project, cur.lastrowid, values["assignee_id"])
        flash("Task added.", "success")
    return redirect(url_for("views.tasks", pid=pid))


def _task_or_404(tid):
    task = get_db().execute("SELECT * FROM tasks WHERE id = ?", (tid,)).fetchone()
    if task is None:
        abort(404)
    return localize(task, "title", "description"), get_project(task["project_id"])


@bp.route("/tasks/<int:tid>/edit", methods=("GET", "POST"))
@login_required
def task_edit(tid):
    task, project = _task_or_404(tid)
    db = get_db()
    is_manager = perm(project, "manage_tasks")  # full edit: managers and members given that access
    if not can_update_task(project, task):
        abort(403)
    members = db.execute(
        "SELECT m.user_id, u.name FROM members m JOIN users u ON u.id = m.user_id "
        "WHERE m.project_id = ? ORDER BY u.name",
        (project["id"],),
    ).fetchall()
    if request.method == "POST":
        form = request.form
        if not is_manager:  # team members may only report progress on their own tasks
            form = {
                k: ("" if task[k] is None else str(task[k]))
                for k in (
                    "title",
                    "description",
                    "duration",
                    "optimistic",
                    "pessimistic",
                    "priority",
                    "assignee_id",
                    "skill",
                )
            }
            for k in ("status", "progress", "actual_duration"):
                form[k] = request.form.get(k, "")
        values, error = forms.parse_task_form(form, {m["user_id"] for m in members})
        if error:
            flash(error, "error")
        else:
            if is_manager:
                db.execute(
                    "UPDATE tasks SET title=:title, description=:description, duration=:duration, "
                    "optimistic=:optimistic, pessimistic=:pessimistic, priority=:priority, status=:status, "
                    "assignee_id=:assignee_id, progress=:progress, actual_duration=:actual_duration, "
                    "skill=:skill, completed_at=:completed_at WHERE id=:id",
                    dict(values, id=tid, completed_at=completed_stamp(task, values["status"])),
                )
            else:
                db.execute(
                    "UPDATE tasks SET status=?, progress=?, actual_duration=?, completed_at=? WHERE id=?",
                    (
                        values["status"],
                        values["progress"],
                        values["actual_duration"],
                        completed_stamp(task, values["status"]),
                        tid,
                    ),
                )
            db.commit()
            if is_manager and values["assignee_id"] and values["assignee_id"] != task["assignee_id"]:
                email_assignment(project, tid, values["assignee_id"])
            flash("Task updated.", "success")
            return redirect(url_for("views.tasks", pid=project["id"]))
    skill_names = sorted(
        {
            r["skill"]
            for r in db.execute("SELECT skill FROM member_skills WHERE project_id = ?", (project["id"],))
        },
        key=str.lower,
    )
    return render_template(
        "task_edit.html",
        project=project,
        task=task,
        members=members,
        priorities=PRIORITIES,
        statuses=STATUSES,
        is_manager=is_manager,
        skill_names=skill_names,
    )


@bp.route("/tasks/<int:tid>/delete", methods=("POST",))
@login_required
def task_delete(tid):
    task, project = _task_or_404(tid)
    require(project, "manage_tasks")
    db = get_db()
    db.execute("DELETE FROM tasks WHERE id = ?", (tid,))
    db.commit()
    flash(i18n.t('Deleted "{title}" and its dependency links.', title=task["title"]), "success")
    return redirect(url_for("views.tasks", pid=project["id"]))


# ----------------------------------------------------------- dependencies ----
@bp.route("/projects/<int:pid>/dependencies/add", methods=("POST",))
@login_required
def dependency_add(pid):
    project = get_project(pid)
    require(project, "manage_tasks")
    db = get_db()
    try:
        pred, succ = int(request.form["predecessor_id"]), int(request.form["successor_id"])
    except (KeyError, ValueError):
        flash("Pick both tasks.", "error")
        return redirect(url_for("views.tasks", pid=pid))
    rows = {
        r["id"]: r for r in db.execute("SELECT id, title, status FROM tasks WHERE project_id = ?", (pid,))
    }
    titles = {i: r["title"] for i, r in rows.items()}
    existing = [
        (r["predecessor_id"], r["successor_id"])
        for r in db.execute(
            "SELECT predecessor_id, successor_id FROM dependencies WHERE project_id = ?", (pid,)
        )
    ]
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
            chain = " → ".join(titles[i] for i in [*loop, loop[0]] if i in titles)
            flash(
                i18n.t(
                    "Circular dependency: this would create the loop {loop} ({chain}).",
                    loop=f"{titles[succ]} → … → {titles[pred]} → {titles[succ]}",
                    chain=chain,
                ),
                "error",
            )
        else:
            db.execute(
                "INSERT INTO dependencies (project_id, predecessor_id, successor_id) VALUES (?, ?, ?)",
                (pid, pred, succ),
            )
            db.commit()
            flash(
                i18n.t(
                    '"{successor}" now waits for "{predecessor}".',
                    successor=titles[succ],
                    predecessor=titles[pred],
                ),
                "success",
            )
    return redirect(url_for("views.tasks", pid=pid))


@bp.route("/dependencies/<int:did>/delete", methods=("POST",))
@login_required
def dependency_delete(did):
    db = get_db()
    dep = db.execute("SELECT * FROM dependencies WHERE id = ?", (did,)).fetchone()
    if dep is None:
        abort(404)
    project = get_project(dep["project_id"])
    require(project, "manage_tasks")
    db.execute("DELETE FROM dependencies WHERE id = ?", (did,))
    db.commit()
    flash("Dependency removed.", "success")
    return redirect(url_for("views.tasks", pid=project["id"]))


# ------------------------------------------------------------------- team ----
@bp.route("/projects/<int:pid>/team")
@login_required
def team(pid):
    project = get_project(pid)
    require(project, "view_all")
    a = analyze(project)
    a["backups"] = {
        m["user_id"]: performance.suggest_backups(
            m["user_id"], a["members"], a["skills_by_user"], a["scores"]
        )
        for m in a["members"]
    }
    return render_template("team.html", project=project, a=a)


@bp.route("/projects/<int:pid>/team/add", methods=("POST",))
@login_required
def team_add(pid):
    project = get_project(pid)
    manager_only(project)
    db = get_db()
    email = request.form.get("email", "").strip().lower()
    user = db.execute("SELECT id, name FROM users WHERE email = ?", (email,)).fetchone()
    try:
        limit = forms.workload_limit(request.form.get("workload_limit"), DEFAULT_WORKLOAD_LIMIT)
    except ValueError as e:
        flash(str(e), "error")
        return redirect(url_for("views.team", pid=pid))
    if user is None:
        flash("No Tempo account uses that email. Ask them to register first.", "error")
    elif db.execute(
        "SELECT 1 FROM members WHERE project_id = ? AND user_id = ?", (pid, user["id"])
    ).fetchone():
        flash(i18n.t("{name} is already on this project.", name=user["name"]), "error")
    else:
        db.execute(
            "INSERT INTO members (project_id, user_id, role, workload_limit) VALUES (?, ?, 'member', ?)",
            (pid, user["id"], limit),
        )
        db.commit()
        flash(i18n.t("{name} joined the project.", name=user["name"]), "success")
    return redirect(url_for("views.team", pid=pid))


@bp.route("/projects/<int:pid>/team/<int:uid>/limit", methods=("POST",))
@login_required
def team_limit(pid, uid):
    project = get_project(pid)
    manager_only(project)
    try:
        limit = forms.workload_limit(request.form.get("workload_limit"))
    except ValueError as e:
        flash(str(e), "error")
    else:
        db = get_db()
        if (
            db.execute("SELECT 1 FROM members WHERE project_id = ? AND user_id = ?", (pid, uid)).fetchone()
            is None
        ):
            abort(404)
        db.execute(
            "UPDATE members SET workload_limit = ? WHERE project_id = ? AND user_id = ?", (limit, pid, uid)
        )
        db.commit()
        flash("Workload limit updated.", "success")
    return redirect(url_for("views.team", pid=pid))


# --------------------------------------------------------------- analysis ----
@bp.route("/projects/<int:pid>/schedule")
@login_required
def schedule(pid):
    project = get_project(pid)
    require(project, "view_all")
    return page("schedule.html", project)


@bp.route("/projects/<int:pid>/simulator", methods=("GET", "POST"))
@login_required
def simulator(pid):
    project = get_project(pid)
    require(project, "view_reports")
    a = analyze(project)
    result = None
    if request.method == "POST" and not a["empty"]:
        delays, error = {}, None
        for raw_task, raw_days in zip(
            request.form.getlist("task_id"), request.form.getlist("delay"), strict=False
        ):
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
                result = simulation.simulate_delays(
                    {t["id"]: t["effective"] for t in a["tasks"]}, a["deps"], delays
                )
            except ValueError as e:
                error = str(e)
        if error:
            flash(error, "error")
        else:
            titles = {t["id"]: t["title"] for t in a["tasks"]}
            result["delays"] = [(titles[k], v) for k, v in delays.items()]
            result["newly_critical"] = [titles[i] for i in result["newly_critical"]]
            result["simulated_finish_date"] = workday_date(
                a["start"], result["simulated_finish"] - 1, a["weekend"]
            )
            result["late_vs_deadline"] = (
                result["simulated_finish"] - a["deadline_day"] if a["deadline_day"] is not None else None
            )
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
    late = request.form.get("late") == "1"
    due_override = None
    if late:
        # Record the first owner's lateness before the task moves, so it is never lost.
        a = analyze(project)
        sync_events(a)
        # Late work gets a fresh, fair deadline for its new owner: today plus what is left to do.
        t = next((x for x in a["tasks"] if x["id"] == tid), None)
        if t is not None:
            days = max(1, math.ceil(bottleneck.remaining_work(t)))
            due_override = workday_date(date.today(), days - 1, a["weekend"]).isoformat()
    before = db.execute(
        "SELECT u.name FROM tasks t LEFT JOIN users u ON u.id = t.assignee_id WHERE t.id = ?", (tid,)
    ).fetchone()
    db.execute(
        "UPDATE tasks SET assignee_id = ?, due_override = COALESCE(?, due_override) WHERE id = ?",
        (to_id, due_override, tid),
    )
    db.commit()
    email_assignment(project, tid, to_id, from_name=before["name"] if before and late else None)
    flash("Task reassigned.", "success")
    if request.form.get("next") == "performance":
        return redirect(url_for("views.performance_page", pid=pid))
    return redirect(url_for("views.simulator", pid=pid))


# ----------------------------------------------------------------- report ----
@bp.route("/projects/<int:pid>/report")
@login_required
def report(pid):
    project = get_project(pid)
    require(project, "view_reports")
    return page("report.html", project)


def csv_cell(value):
    """Keep a title like =HYPERLINK(...) from running as a formula when the CSV opens in Excel."""
    text = "" if value is None else str(value)
    return "'" + text if text[:1] in ("=", "+", "-", "@", "\t", "\r") else text


@bp.route("/projects/<int:pid>/report.csv")
@login_required
def report_csv(pid):
    project = get_project(pid)
    require(project, "view_reports")
    a = analyze(project)
    out = io.StringIO()
    w = csv.writer(out)
    tr = i18n.t  # the export follows the language of the page
    w.writerow(
        [
            tr("Task"),
            tr("Assignee"),
            tr("Status"),
            tr("Priority"),
            tr("Planned days"),
            tr("Current days"),
            tr("Start"),
            tr("Finish"),
            tr("Slack"),
            tr("Critical"),
            tr("Risk"),
        ]
    )
    for t in a["tasks"]:
        w.writerow(
            [
                csv_cell(t["title"]),
                csv_cell(t["assignee_name"]),
                tr(t["status"]),
                tr(t["priority"]),
                t["duration"],
                t["effective"],
                t["start_date"].isoformat(),
                t["finish_date"].isoformat(),
                t["slack"],
                tr("yes") if t["critical"] else tr("no"),
                t["risk"],
            ]
        )
    return Response(
        "\ufeff" + out.getvalue(),
        mimetype="text/csv",
        headers={"Content-Disposition": f"attachment; filename=tempo-project-{pid}.csv"},
    )


# --------------------------------------------------------------- my tasks ----
@bp.route("/my-tasks")
@login_required
def my_tasks():
    """Everything assigned to me, across all my projects, sorted by what needs attention."""
    today = date.today()
    groups = {"overdue": [], "today": [], "week": [], "later": [], "done": []}
    projects = [
        localize(r, "name", "description")
        for r in get_db()
        .execute(
            "SELECT p.*, m.role AS my_role FROM projects p JOIN members m ON m.project_id = p.id "
            "WHERE m.user_id = ? ORDER BY p.name",
            (g.user["id"],),
        )
        .fetchall()
    ]
    for p in projects:
        for t in analyze(p)["tasks"]:
            if t["assignee_id"] != g.user["id"]:
                continue
            t["project_name"], t["project_id"] = p["name"], p["id"]
            if t["status"] == COMPLETED:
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
    if not can_update_task(project, task):
        abort(403)
    action, db = request.form.get("action"), get_db()
    today = date.today().isoformat()
    if action == "done":
        db.execute(
            "UPDATE tasks SET status='Completed', progress=100, completed_at=COALESCE(completed_at, ?) WHERE id=?",
            (today, tid),
        )
        flash("Marked as done.", "success")
    elif action == "start":
        progress = (
            REOPEN_PROGRESS if task["progress"] >= 100 else task["progress"]
        )  # reopened work isn't done
        db.execute(
            "UPDATE tasks SET status='In Progress', progress=?, completed_at=NULL WHERE id=?", (progress, tid)
        )
        flash("Task started.", "success")
    elif action == "progress":
        new = min(100, task["progress"] + PROGRESS_STEP)
        status = COMPLETED if new == 100 else "In Progress"
        db.execute(
            "UPDATE tasks SET progress=?, status=?, completed_at=? WHERE id=?",
            (new, status, completed_stamp(task, status), tid),
        )
        flash("Progress updated.", "success")
    else:
        abort(400)
    db.commit()
    return redirect(url_for("views.my_tasks"))


# ------------------------------------------------------------------ board ----


@bp.route("/projects/<int:pid>/board")
@login_required
def board(pid):
    project = get_project(pid)
    require(project, "view_all")
    return page("board.html", project, columns=BOARD_COLUMNS, today=date.today())


@bp.route("/tasks/<int:tid>/move", methods=("POST",))
@login_required
def task_move(tid):
    """Drag-and-drop on the board: change status (and keep progress consistent with it)."""
    task, project = _task_or_404(tid)
    if not can_update_task(project, task):
        abort(403)
    status = request.form.get("status")
    if status not in BOARD_COLUMNS:
        abort(400)
    progress = task["progress"]
    if status == COMPLETED:
        progress = 100
    elif task["status"] == "Completed" and progress == 100:
        progress = 0 if status == TO_DO else REOPEN_PROGRESS  # back in the backlog, or mostly done
    db = get_db()
    db.execute(
        "UPDATE tasks SET status=?, progress=?, completed_at=? WHERE id=?",
        (status, progress, completed_stamp(task, status), tid),
    )
    db.commit()
    return {"ok": True, "status": status, "progress": progress}


# ------------------------------------------------------- member profiles ----
def _member_or_404(pid, uid):
    row = (
        get_db()
        .execute(
            "SELECT m.*, u.name, u.email FROM members m JOIN users u ON u.id = m.user_id "
            "WHERE m.project_id = ? AND m.user_id = ?",
            (pid, uid),
        )
        .fetchone()
    )
    if row is None:
        abort(404)
    return localize(row, "job_title", "duties")


def _profile_access(project, uid):
    """Managers edit anyone's profile; everyone else only their own. Returns True when allowed."""
    if project["my_role"] != "manager" and uid != g.user["id"]:
        abort(403)
    return project["my_role"] == "manager"


def _skills_of(pid, uid):
    return [
        dict(r)
        for r in get_db().execute(
            "SELECT skill, level FROM member_skills WHERE project_id = ? AND user_id = ? ORDER BY skill",
            (pid, uid),
        )
    ]


@bp.route("/projects/<int:pid>/team/<int:uid>")
@login_required
def member_profile(pid, uid):
    project = get_project(pid)
    is_manager = _profile_access(project, uid)
    member = _member_or_404(pid, uid)
    others = (
        get_db()
        .execute(
            "SELECT m.user_id, u.name FROM members m JOIN users u ON u.id = m.user_id "
            "WHERE m.project_id = ? AND m.user_id != ? ORDER BY u.name",
            (pid, uid),
        )
        .fetchall()
    )
    return render_template(
        "member.html",
        project=project,
        member=member,
        skills=_skills_of(pid, uid),
        others=others,
        is_manager=is_manager,
    )


@bp.route("/projects/<int:pid>/team/<int:uid>/profile", methods=("POST",))
@login_required
def member_profile_save(pid, uid):
    project = get_project(pid)
    is_manager = _profile_access(project, uid)
    _member_or_404(pid, uid)
    f, db = request.form, get_db()
    job_title, duties = " ".join(f.get("job_title", "").split()), f.get("duties", "").strip()
    if len(job_title) > 60 or len(duties) > 500:
        flash("Keep the job title under 60 characters and the duties under 500.", "error")
        return redirect(url_for("views.member_profile", pid=pid, uid=uid))
    db.execute(
        "UPDATE members SET job_title = ?, duties = ? WHERE project_id = ? AND user_id = ?",
        (job_title, duties, pid, uid),
    )
    if uid == g.user["id"] and f.get("prefs_form"):  # only people can change their own email setting
        db.execute(
            "UPDATE members SET email_notifications = ? WHERE project_id = ? AND user_id = ?",
            (1 if f.get("email_notifications") else 0, pid, uid),
        )
    if is_manager:
        try:
            limit = forms.workload_limit(f.get("workload_limit"))
        except ValueError as e:
            flash(str(e), "error")
            db.commit()
            return redirect(url_for("views.member_profile", pid=pid, uid=uid))
        backup = f.get("backup_user_id", "").strip()
        backup_id = None
        if backup:
            ok = (
                backup.isdigit()
                and int(backup) != uid
                and db.execute(
                    "SELECT 1 FROM members WHERE project_id = ? AND user_id = ?", (pid, int(backup))
                ).fetchone()
            )
            if not ok:
                flash("Pick the backup from the team list.", "error")
                db.commit()
                return redirect(url_for("views.member_profile", pid=pid, uid=uid))
            backup_id = int(backup)
        db.execute(
            "UPDATE members SET workload_limit = ?, backup_user_id = ?, can_manage_tasks = ?, "
            "can_view_all = ?, can_view_reports = ? WHERE project_id = ? AND user_id = ?",
            (
                limit,
                backup_id,
                1 if f.get("can_manage_tasks") else 0,
                1 if f.get("can_view_all") else 0,
                1 if f.get("can_view_reports") else 0,
                pid,
                uid,
            ),
        )
    db.commit()
    flash("Profile saved.", "success")
    return redirect(url_for("views.member_profile", pid=pid, uid=uid))


def _level(raw):
    try:
        n = int(raw)
    except (TypeError, ValueError):
        return None
    return n if 1 <= n <= 5 else None


@bp.route("/projects/<int:pid>/team/<int:uid>/skills/add", methods=("POST",))
@login_required
def skill_add(pid, uid):
    project = get_project(pid)
    is_manager = _profile_access(project, uid)
    _member_or_404(pid, uid)
    skill = " ".join(request.form.get("skill", "").split())
    db = get_db()
    if not skill or len(skill) > MAX_SKILL_NAME:
        flash("Write a skill name (up to {MAX_SKILL_NAME} characters).", "error")
    elif db.execute(
        "SELECT 1 FROM member_skills WHERE project_id = ? AND user_id = ? AND lower(skill) = ?",
        (pid, uid, skill.lower()),
    ).fetchone():
        flash("That skill is already on the list.", "error")
    else:
        level = _level(request.form.get("level")) if is_manager else None  # only managers rate
        db.execute(
            "INSERT INTO member_skills (project_id, user_id, skill, level) VALUES (?, ?, ?, ?)",
            (pid, uid, skill, level),
        )
        db.commit()
        flash("Skill added.", "success")
    return redirect(url_for("views.member_profile", pid=pid, uid=uid))


@bp.route("/projects/<int:pid>/team/<int:uid>/skills/rate", methods=("POST",))
@login_required
def skill_rate(pid, uid):
    project = get_project(pid)
    manager_only(project)
    _member_or_404(pid, uid)
    level = _level(request.form.get("level"))
    if level is None:
        flash("Pick a level from 1 to 5.", "error")
    else:
        db = get_db()
        db.execute(
            "UPDATE member_skills SET level = ? WHERE project_id = ? AND user_id = ? AND skill = ?",
            (level, pid, uid, request.form.get("skill", "")),
        )
        db.commit()
        flash("Skill rated.", "success")
    return redirect(url_for("views.member_profile", pid=pid, uid=uid))


@bp.route("/projects/<int:pid>/team/<int:uid>/skills/remove", methods=("POST",))
@login_required
def skill_remove(pid, uid):
    project = get_project(pid)
    _profile_access(project, uid)
    _member_or_404(pid, uid)
    db = get_db()
    db.execute(
        "DELETE FROM member_skills WHERE project_id = ? AND user_id = ? AND skill = ?",
        (pid, uid, request.form.get("skill", "")),
    )
    db.commit()
    flash("Skill removed.", "success")
    return redirect(url_for("views.member_profile", pid=pid, uid=uid))


# ------------------------------------------------------------ performance ----
def sync_events(a):
    """Create or refresh the suggested +/- points. Decided (approved/dismissed) events never change."""
    if a["empty"]:
        return
    db, pid = get_db(), a["project"]["id"]
    wanted = performance.build_events(a["tasks"], date.today(), a["weekend"])
    keys = set()
    for e in wanted:
        keys.add((e["task_id"], e["user_id"], e["kind"]))
        row = db.execute(
            "SELECT id, status FROM score_events WHERE task_id = ? AND user_id = ? AND kind = ?",
            (e["task_id"], e["user_id"], e["kind"]),
        ).fetchone()
        if row is None:
            db.execute(
                "INSERT INTO score_events (project_id, user_id, task_id, kind, points, days_late, reason) "
                "VALUES (?, ?, ?, ?, ?, ?, ?)",
                (pid, e["user_id"], e["task_id"], e["kind"], e["points"], e["days_late"], e["reason"]),
            )
        elif row["status"] == "pending":
            db.execute(
                "UPDATE score_events SET points = ?, days_late = ?, reason = ? WHERE id = ?",
                (e["points"], e["days_late"], e["reason"], row["id"]),
            )
    owner = {t["id"]: t["assignee_id"] for t in a["all_tasks"]}
    for r in db.execute(
        "SELECT id, task_id, user_id, kind FROM score_events WHERE project_id = ? AND status = 'pending'",
        (pid,),
    ).fetchall():
        # Only the current owner's open suggestions can go stale; a previous owner's stay for the manager to decide.
        if owner.get(r["task_id"]) == r["user_id"] and (r["task_id"], r["user_id"], r["kind"]) not in keys:
            db.execute("DELETE FROM score_events WHERE id = ?", (r["id"],))
    db.commit()


@bp.route("/projects/<int:pid>/performance")
@login_required
def performance_page(pid):
    project = get_project(pid)
    a = analyze(project)
    sync_events(a)
    db, today = get_db(), date.today()
    is_manager = project["my_role"] == "manager"
    sql = (
        "SELECT e.*, t.title AS task_title, t.title_ar AS task_title_ar, t.priority, u.name AS user_name "
        "FROM score_events e "
        "JOIN tasks t ON t.id = e.task_id JOIN users u ON u.id = e.user_id WHERE e.project_id = ? "
    )
    args = [pid]
    if not is_manager:
        sql += "AND e.user_id = ? "
        args.append(g.user["id"])
    events = [localize(r, "task_title") for r in db.execute(sql + "ORDER BY e.id DESC", args)]
    pending = [e for e in events if e["status"] == "pending"]
    history = [e for e in events if e["status"] != "pending"][:30]
    pend_sum = {}
    for e in pending:
        pend_sum[e["user_id"]] = pend_sum.get(e["user_id"], 0) + e["points"]
    shown = a["members"] if is_manager else [m for m in a["members"] if m["user_id"] == g.user["id"]]
    rows = [
        dict(
            m,
            score=a["scores"][m["user_id"]],
            label=performance.rating_label(a["scores"][m["user_id"]]),
            pending=pend_sum.get(m["user_id"], 0),
            skills=_skills_of(pid, m["user_id"]),
        )
        for m in shown
    ]
    late_work = []
    if is_manager and not a["empty"]:
        for t in a["tasks"]:
            if t["assignee_id"] is None or t["status"] in bottleneck.INACTIVE or t["due"] >= today:
                continue
            late_work.append(
                {
                    "task": t,
                    "days_late": performance.days_late(t["due"], today, a["weekend"]),
                    "options": performance.rank_candidates(
                        t,
                        a["members"],
                        a["skills"],
                        a["loads"],
                        a["limits"],
                        a["scores"],
                        exclude={t["assignee_id"]},
                    ),
                }
            )
        late_work.sort(key=lambda x: -x["days_late"])
    dsql = (
        "SELECT d.*, u.name AS user_name, t.title AS task_title, t.title_ar AS task_title_ar FROM deductions d "
        "JOIN users u ON u.id = d.user_id LEFT JOIN tasks t ON t.id = d.task_id WHERE d.project_id = ? "
    )
    dargs = [pid]
    if not is_manager:
        dsql += "AND d.user_id = ? "
        dargs.append(g.user["id"])
    deductions = [localize(r, "task_title") for r in db.execute(dsql + "ORDER BY d.id DESC", dargs)]
    return render_template(
        "performance.html",
        project=project,
        a=a,
        rows=rows,
        pending=pending,
        history=history,
        late_work=late_work,
        is_manager=is_manager,
        deductions=deductions,
    )


@bp.route("/projects/<int:pid>/score/<int:eid>", methods=("POST",))
@login_required
def score_decide(pid, eid):
    project = get_project(pid)
    manager_only(project)
    db = get_db()
    ev = db.execute("SELECT * FROM score_events WHERE id = ? AND project_id = ?", (eid, pid)).fetchone()
    if ev is None:
        abort(404)
    if ev["status"] != "pending":
        flash("That suggestion was already decided.", "error")
        return redirect(url_for("views.performance_page", pid=pid))
    if request.form.get("action") == "approve":
        points = ev["points"]
        raw = request.form.get("points", "").strip()
        if raw:
            try:
                points = int(raw)
            except ValueError:
                points = None
            if points is None or not POINTS_MIN <= points <= POINTS_MAX:
                flash("Points must be a whole number from {POINTS_MIN} to {POINTS_MAX}.", "error")
                return redirect(url_for("views.performance_page", pid=pid))
        db.execute("UPDATE score_events SET status = 'approved', points = ? WHERE id = ?", (points, eid))
        who = db.execute(
            "SELECT u.name, t.title FROM users u, tasks t WHERE u.id = ? AND t.id = ?",
            (ev["user_id"], ev["task_id"]),
        ).fetchone()
        total = performance.commitment(
            db.execute(
                "SELECT COALESCE(SUM(points), 0) FROM score_events WHERE project_id = ? AND user_id = ? AND status = 'approved'",
                (pid, ev["user_id"]),
            ).fetchone()[0]
        )
        subject, body = notify.points_change(
            mail_queue.lang(), who["name"], project["name"], who["title"], points, total, ev["kind"]
        )
        mail_queue.enqueue(db, pid, ev["user_id"], "points", subject, body, f"points:{eid}")
        flash("Approved. The points now count.", "success")
    else:
        db.execute("UPDATE score_events SET status = 'dismissed' WHERE id = ?", (eid,))
        flash("Dismissed. No points change.", "success")
    db.commit()
    mail_queue.kick(current_app._get_current_object())
    return redirect(url_for("views.performance_page", pid=pid))


# ------------------------------------------------------------- deductions ----
@bp.route("/projects/<int:pid>/deductions", methods=("POST",))
@login_required
def deduction_add(pid):
    """The manager records a salary deduction with their own amount. Tempo never decides or applies one."""
    project = get_project(pid)
    manager_only(project)
    f, db = request.form, get_db()
    back = redirect(url_for("views.performance_page", pid=pid) + "#deductions")
    try:
        uid = int(f.get("user_id", ""))
        amount = round(float(f.get("amount", "")), 2)
    except ValueError:
        flash("Pick a person and write the amount as a number.", "error")
        return back
    member = db.execute(
        "SELECT u.name FROM members m JOIN users u ON u.id = m.user_id "
        "WHERE m.project_id = ? AND m.user_id = ?",
        (pid, uid),
    ).fetchone()
    note = f.get("note", "").strip()
    currency = " ".join(f.get("currency", "EGP").split())[:8] or "EGP"
    task_id = f.get("task_id", "").strip()
    task = None
    if task_id:
        task = db.execute(
            "SELECT id, title FROM tasks WHERE id = ? AND project_id = ?",
            (task_id if task_id.isdigit() else -1, pid),
        ).fetchone()
    if member is None or not 0 < amount <= 1_000_000 or len(note) > 300 or (task_id and task is None):
        flash("Check the person, the amount (more than 0) and keep the note under 300 characters.", "error")
        return back
    did = db.execute(
        "INSERT INTO deductions (project_id, user_id, task_id, amount, currency, note, created_by) "
        "VALUES (?, ?, ?, ?, ?, ?, ?)",
        (pid, uid, task["id"] if task else None, amount, currency, note, g.user["id"]),
    ).lastrowid
    subject, body = notify.deduction(
        mail_queue.lang(),
        member["name"],
        project["name"],
        g.user["name"],
        amount,
        currency,
        note,
        task["title"] if task else None,
    )
    mail_queue.enqueue(db, pid, uid, "deduction", subject, body, f"deduction:{did}", force=True)
    db.commit()
    mail_queue.kick(current_app._get_current_object())
    flash("Deduction recorded and the member was notified.", "success")
    return back


@bp.route("/projects/<int:pid>/deductions/<int:did>/cancel", methods=("POST",))
@login_required
def deduction_cancel(pid, did):
    project = get_project(pid)
    manager_only(project)
    db = get_db()
    row = db.execute(
        "SELECT id FROM deductions WHERE id = ? AND project_id = ? AND status = 'confirmed'", (did, pid)
    ).fetchone()
    if row is None:
        abort(404)
    db.execute("UPDATE deductions SET status = 'cancelled' WHERE id = ?", (did,))
    db.commit()
    flash("Deduction cancelled.", "success")
    return redirect(url_for("views.performance_page", pid=pid) + "#deductions")


# ---------------------------------------------------------- notifications ----
@bp.route("/projects/<int:pid>/notifications")
@login_required
def notifications(pid):
    project = get_project(pid)
    manager_only(project)
    db = get_db()
    log = db.execute(
        "SELECT e.*, u.name AS user_name FROM email_log e LEFT JOIN users u ON u.id = e.user_id "
        "WHERE e.project_id = ? ORDER BY e.id DESC LIMIT 60",
        (pid,),
    ).fetchall()
    counts = {
        r["status"]: r["n"]
        for r in db.execute(
            "SELECT status, COUNT(*) AS n FROM email_log WHERE project_id = ? GROUP BY status", (pid,)
        )
    }
    return render_template(
        "notifications.html",
        project=project,
        log=log,
        counts=counts,
        smtp_ready=mailer.configured() or current_app.config.get("MAIL_SENDER") is not None,
        smtp_host=mailer.settings()["host"],
        lang=mailer.mail_lang(),
    )


@bp.route("/projects/<int:pid>/notifications/run", methods=("POST",))
@login_required
def notifications_run(pid):
    project = get_project(pid)
    manager_only(project)
    queued = mail_queue.run_for_project(project)["queued"]
    sent = mail_queue.deliver_pending(get_db())
    flash(
        i18n.t(
            "{queued} new alert(s) prepared. Sent {sent}, failed {failed}, waiting for email setup {waiting}.",
            queued=queued,
            sent=sent["sent"],
            failed=sent["failed"],
            waiting=sent["not_configured"],
        ),
        "error" if sent["failed"] else "success",
    )
    return redirect(url_for("views.notifications", pid=pid))


@bp.route("/projects/<int:pid>/notifications/test", methods=("POST",))
@login_required
def notifications_test(pid):
    project = get_project(pid)
    manager_only(project)
    db = get_db()
    subject, body = notify.test_message(mail_queue.lang())
    mail_queue.enqueue(db, pid, g.user["id"], "test", subject, body, None, force=True)
    db.commit()
    sent = mail_queue.deliver_pending(get_db())
    if sent["sent"]:
        flash("Test email sent to your account email.", "success")
    elif sent["not_configured"]:
        flash(
            "Email is not set up yet. Set the TEMPO_SMTP_* variables and restart (see the box below).",
            "error",
        )
    else:
        flash("The test email failed. See the error in the log below.", "error")
    return redirect(url_for("views.notifications", pid=pid))
