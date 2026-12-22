"""Copy the old SQLite data into MySQL, once:  py migrate_to_mysql.py"""

import os
import sqlite3

from app import create_app
from app.db import get_db

if not os.environ.get("TEMPO_MYSQL_HOST"):
    raise SystemExit("Set TEMPO_MYSQL_HOST first.")
app = create_app()
with app.app_context():
    old, new = sqlite3.connect(app.config["DATABASE"]), get_db()
    if new.execute("SELECT COUNT(*) FROM users").fetchone()[0]:
        raise SystemExit("MySQL already has data; nothing was copied.")
    tables = [
        "users",
        "projects",
        "members",
        "tasks",
        "dependencies",
        "member_skills",
        "score_events",
        "deductions",
        "email_log",
        "task_criteria",
        "reviews",
    ]
    have = {r[0] for r in old.execute("SELECT name FROM sqlite_master WHERE type='table'")}
    for t in [t for t in tables if t in have]:
        cur = old.execute(f"SELECT * FROM {t}")
        cols = [c[0] for c in cur.description]
        rows = cur.fetchall()
        for row in rows:
            new.execute(f"INSERT INTO {t} ({','.join(cols)}) VALUES ({','.join('?' * len(cols))})", row)
        print(t, len(rows))
    new.commit()
    print("Done.")
