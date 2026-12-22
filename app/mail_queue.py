"""The email outbox: queue messages in the database, send them, keep a log.

Nothing is ever sent twice (dedupe_key), a member can opt out, and if SMTP is not set up
the messages wait in the log as "not_configured" and go out as soon as it is.
"""

import threading
from datetime import date

from flask import current_app

from .constants import ERROR_TEXT_MAX
from .db import get_db
from .services import mailer, notify

ALWAYS = ("deduction", "test")  # formal notices and tests ignore the opt-out


def enqueue(db, project_id, user_id, kind, subject, body, key=None, force=False):
    """Add one email to the outbox. Returns its id, or None if skipped (opted out, unknown user, repeat)."""
    row = db.execute(
        "SELECT u.email, m.email_notifications FROM users u "
        "LEFT JOIN members m ON m.user_id = u.id AND m.project_id = ? WHERE u.id = ?",
        (project_id, user_id),
    ).fetchone()
    if row is None or not row["email"]:
        return None
    if not force and row["email_notifications"] == 0:
        return None
    cur = db.execute(
        "INSERT OR IGNORE INTO email_log (project_id, user_id, to_email, kind, subject, body, dedupe_key) "
        "VALUES (?, ?, ?, ?, ?, ?, ?)",
        (project_id, user_id, row["email"], kind, subject, body, key),
    )
    return cur.lastrowid if cur.rowcount else None


def deliver_pending(db, limit=100):
    """Try to send everything waiting. Returns {'sent': n, 'failed': n, 'not_configured': n}."""
    sender = current_app.config.get("MAIL_SENDER")
    ready = sender is not None or mailer.configured()
    result = {"sent": 0, "failed": 0, "not_configured": 0}
    rows = db.execute(
        "SELECT * FROM email_log WHERE status IN ('pending', 'not_configured') "
        "OR (status = 'failed' AND attempts < 3) ORDER BY id LIMIT ?",
        (limit,),
    ).fetchall()
    for r in rows:
        if r["kind"] not in ALWAYS and r["user_id"] is not None:
            pref = db.execute(
                "SELECT email_notifications FROM members WHERE project_id = ? AND user_id = ?",
                (r["project_id"], r["user_id"]),
            ).fetchone()
            if pref is not None and pref["email_notifications"] == 0:  # they opted out after it was queued
                db.execute(
                    "UPDATE email_log SET status = 'skipped', error = ? WHERE id = ?",
                    ("The member turned emails off", r["id"]),
                )
                continue
        if not ready:
            db.execute(
                "UPDATE email_log SET status = 'not_configured', error = ? WHERE id = ?",
                ("SMTP is not set up", r["id"]),
            )
            result["not_configured"] += 1
            continue
        try:
            (sender or mailer.smtp_send)(r["to_email"], r["subject"], r["body"])
            db.execute(
                "UPDATE email_log SET status = 'sent', error = '', attempts = attempts + 1, "
                "sent_at = CURRENT_TIMESTAMP WHERE id = ?",
                (r["id"],),
            )
            result["sent"] += 1
        except Exception as exc:  # any SMTP/network error is logged, never raised
            db.execute(
                "UPDATE email_log SET status = 'failed', error = ?, attempts = attempts + 1 WHERE id = ?",
                (str(exc)[:ERROR_TEXT_MAX], r["id"]),
            )
            result["failed"] += 1
    db.commit()
    return result


def kick(app):
    """Send what is waiting without making the page wait (a thread; inline when testing)."""

    def work():
        with app.app_context():
            deliver_pending(get_db())

    if app.testing or app.config.get("MAIL_SYNC"):
        work()
    else:
        threading.Thread(target=work, daemon=True).start()


def lang():
    return mailer.mail_lang()


def run_for_project(project, today=None):
    """Build and queue every alert for one project. Safe to run as often as you like."""
    from .views import analyze, sync_events  # imported here: views imports this module

    db, today = get_db(), today or date.today()
    a = analyze(project)
    if a["empty"]:
        return {"queued": 0}
    sync_events(a)
    pending = db.execute(
        "SELECT COUNT(*) FROM score_events WHERE project_id = ? AND status = 'pending'", (project["id"],)
    ).fetchone()[0]
    managers = [m["user_id"] for m in a["members"] if m["role"] == "manager"]
    queued = 0
    for msg in notify.member_messages(a, today, lang()) + notify.manager_messages(a, today, lang(), pending):
        targets = managers if msg["user_id"] == "managers" else [msg["user_id"]]
        for uid in targets:
            key = f"{msg['key']}:{uid}" if msg["user_id"] == "managers" else msg["key"]
            if enqueue(db, project["id"], uid, msg["kind"], msg["subject"], msg["body"], key):
                queued += 1
    db.commit()
    return {"queued": queued}
