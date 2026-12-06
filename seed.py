"""Fill the database with a demo project so you can see every screen working.

    python seed.py          then          python run.py
    Sign in with  demo@flowguard.dev / demo1234
"""
from datetime import date, timedelta

from werkzeug.security import generate_password_hash

from app import create_app
from app.db import get_db

app = create_app()
with app.app_context():
    db = get_db()
    if db.execute("SELECT 1 FROM users WHERE email = 'demo@flowguard.dev'").fetchone():
        raise SystemExit("Demo data already exists. Delete instance/flowguard.sqlite to start over.")
    pw = generate_password_hash("demo1234")
    ids = {}
    for key, name, email in (("john", "John Youssef", "demo@flowguard.dev"),
                             ("hussien", "Hussien Antar", "hussien@flowguard.dev"),
                             ("aziz", "Abdelaziz Kholif", "aziz@flowguard.dev")):
        ids[key] = db.execute("INSERT INTO users (name, email, password_hash) VALUES (?, ?, ?)",
                              (name, email, pw)).lastrowid
    start = date.today()
    deadline = start + timedelta(days=32)
    pid = db.execute("INSERT INTO projects (name, description, start_date, deadline, weekend, owner_id) "
                     "VALUES (?, ?, ?, ?, 'fri,sat', ?)",
                     ("Capstone: Tempo", "Graduation project: planning and delay prevention tool.",
                      start.isoformat(), deadline.isoformat(), ids["john"])).lastrowid
    for key, role, limit in (("john", "manager", 10), ("hussien", "member", 10), ("aziz", "member", 10)):
        db.execute("INSERT INTO members VALUES (?, ?, ?, ?)", (pid, ids[key], role, limit))

    # key, title, days, best, worst, priority, status, owner, progress, revised days
    rows = [
        ("db", "Database schema", 3, 2, 5, "High", "Completed", "john", 100, None),
        ("auth", "Login and accounts", 2, 1, 4, "Medium", "In Progress", "aziz", 50, None),
        ("cpm", "CPM engine", 5, 4, 9, "High", "In Progress", "hussien", 40, 7),
        ("ui", "Dashboard screens", 8, 6, 12, "Medium", "To Do", "aziz", 0, None),
        ("graph", "Dependency graph view", 3, 2, 5, "Medium", "To Do", "hussien", 0, None),
        ("bott", "Bottleneck detector", 3, 2, 5, "High", "To Do", "hussien", 0, None),
        ("sim", "Delay simulator", 3, 2, 5, "High", "To Do", "hussien", 0, None),
        ("test", "Testing", 4, 3, 7, "High", "To Do", "hussien", 0, None),
        ("report", "Reports and export", 2, 1, 4, "Low", "To Do", "aziz", 0, None),
        ("docs", "Final documentation", 3, 2, 5, "Medium", "To Do", "john", 0, None),
    ]
    tid = {}
    for key, title, dur, lo, hi, prio, status, who, prog, rev in rows:
        tid[key] = db.execute(
            "INSERT INTO tasks (project_id, title, duration, optimistic, pessimistic, priority, status, "
            "assignee_id, progress, actual_duration) VALUES (?,?,?,?,?,?,?,?,?,?)",
            (pid, title, dur, lo, hi, prio, status, ids[who], prog, rev)).lastrowid
    for pre, suc in (("db", "auth"), ("db", "cpm"), ("cpm", "bott"), ("cpm", "sim"), ("auth", "ui"),
                     ("cpm", "graph"), ("ui", "report"), ("bott", "test"), ("sim", "test"),
                     ("graph", "test"), ("report", "docs"), ("test", "docs")):
        db.execute("INSERT INTO dependencies (project_id, predecessor_id, successor_id) VALUES (?,?,?)",
                   (pid, tid[pre], tid[suc]))
    db.commit()
    print("Demo ready. Sign in as demo@flowguard.dev / demo1234")
