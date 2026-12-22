"""Send the daily alerts and summaries for every project.

    python notify.py

Run it once a day (Windows: Task Scheduler; Mac/Linux: cron). It is safe to run more often:
nothing is ever emailed twice. Set the TEMPO_SMTP_* variables first (see README).
"""

from app import create_app, mail_queue
from app.db import get_db

app = create_app()
with app.app_context():
    db = get_db()
    total = 0
    for project in db.execute("SELECT * FROM projects").fetchall():
        total += mail_queue.run_for_project(project)["queued"]
    r = mail_queue.deliver_pending(db)
    print(
        f"Prepared {total} alert(s). Sent {r['sent']}, failed {r['failed']}, waiting for email setup {r['not_configured']}."
    )
