import json
from datetime import date

from flask import Blueprint, abort, current_app, flash, g, redirect, render_template, request, url_for

from . import mail_queue
from .auth import login_required
from .db import get_db
from .services import notify
from .services import review as engine
from .views import _task_or_404

bp = Blueprint("reviews", __name__)


@bp.route("/tasks/<int:tid>/review", methods=("GET", "POST"))
@login_required
def task_review(tid):
    task, project = _task_or_404(tid)
    is_manager = project["my_role"] == "manager"
    if not is_manager and task["assignee_id"] != g.user["id"]:
        abort(403)
    db = get_db()
    saved = db.execute("SELECT criteria FROM task_criteria WHERE task_id=?", (tid,)).fetchone()
    criteria = saved["criteria"] if saved else ""
    if request.method == "POST":
        action = request.form.get("action")
        if action == "criteria" and is_manager:
            db.execute(
                "INSERT OR REPLACE INTO task_criteria VALUES (?, ?)",
                (tid, request.form.get("criteria", "").strip()),
            )
        elif action == "submit":
            lines = [c.strip() for c in criteria.splitlines() if c.strip()][:15]
            if not lines:
                flash("The manager has to add acceptance criteria first.")
            else:
                try:
                    url = request.form.get("repo_url", "").strip()
                    upload, sent = None, request.files.get("work_file")
                    if sent and sent.filename:
                        upload = (sent.read(), sent.filename)
                        url = f"File: {sent.filename}"
                    result, estimate = engine.review(url, lines, upload)
                    db.execute(
                        "INSERT INTO reviews (task_id, repo_url, result, estimate, claimed) "
                        "VALUES (?,?,?,?,?)",
                        (tid, url, json.dumps(result), estimate, task["progress"]),
                    )
                except ValueError as e:
                    flash(str(e))
                except OSError:
                    flash("Could not read the link. Check that it is public, or try again later.")
        elif action in ("approve", "reject") and is_manager:
            rid = request.form.get("review_id", type=int)
            progress = request.form.get("progress", type=int)
            row = db.execute(
                "SELECT * FROM reviews WHERE id=? AND task_id=? AND state='pending'", (rid, tid)
            ).fetchone()
            if row is None or (action == "approve" and (progress is None or not 0 <= progress <= 100)):
                abort(400)
            db.execute(
                "UPDATE reviews SET state=? WHERE id=?",
                ("approved" if action == "approve" else "rejected", rid),
            )
            if action == "approve":
                status = (
                    "Completed"
                    if progress == 100
                    else "In Progress"
                    if progress and task["status"] in ("To Do", "Completed")
                    else task["status"]
                )
                done = (task["completed_at"] or date.today().isoformat()) if status == "Completed" else None
                db.execute(
                    "UPDATE tasks SET progress=?, status=?, completed_at=? WHERE id=?",
                    (progress, status, done, tid),
                )
                if task["assignee_id"]:
                    subject, body = notify.review_approved(
                        mail_queue.lang(), project["name"], task["title"], progress
                    )
                    mail_queue.enqueue(
                        db, project["id"], task["assignee_id"], "review", subject, body, f"review:{rid}"
                    )
        else:
            abort(403)
        db.commit()
        if action == "approve":
            mail_queue.kick(current_app._get_current_object())
        return redirect(url_for("reviews.task_review", tid=tid))
    history = [
        dict(r, result=json.loads(r["result"]))
        for r in db.execute("SELECT * FROM reviews WHERE task_id=? ORDER BY id DESC", (tid,))
    ]
    return render_template(
        "review.html", project=project, task=task, criteria=criteria, history=history, is_manager=is_manager
    )
