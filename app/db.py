import os
import sqlite3

from flask import current_app, g


def get_db():
    # MySQL when configured. Tests stay on a throwaway SQLite file so they never touch real data.
    if (
        "db" not in g
        and os.environ.get("TEMPO_MYSQL_HOST")
        and (not current_app.testing or os.environ.get("TEMPO_MYSQL_TEST"))
    ):
        from .mysql_compat import Connection

        g.db = Connection()
    if "db" not in g:
        g.db = sqlite3.connect(current_app.config["DATABASE"])
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db


def close_db(_exc=None):
    conn = g.pop("db", None)
    if conn is not None:
        conn.close()


# Columns added after the first release. Older databases get them on start-up, data untouched.
MIGRATIONS = {
    "members": [
        ("job_title", "TEXT NOT NULL DEFAULT ''"),
        ("duties", "TEXT NOT NULL DEFAULT ''"),
        ("backup_user_id", "INTEGER"),
        ("can_manage_tasks", "INTEGER NOT NULL DEFAULT 0"),
        ("can_view_all", "INTEGER NOT NULL DEFAULT 1"),
        ("can_view_reports", "INTEGER NOT NULL DEFAULT 1"),
        ("email_notifications", "INTEGER NOT NULL DEFAULT 1"),
        ("job_title_ar", "TEXT NOT NULL DEFAULT ''"),
        ("duties_ar", "TEXT NOT NULL DEFAULT ''"),
    ],
    "tasks": [
        ("skill", "TEXT NOT NULL DEFAULT ''"),
        ("completed_at", "TEXT"),
        ("due_override", "TEXT"),
        ("title_ar", "TEXT NOT NULL DEFAULT ''"),
        ("description_ar", "TEXT NOT NULL DEFAULT ''"),
    ],
    "projects": [("name_ar", "TEXT NOT NULL DEFAULT ''"), ("description_ar", "TEXT NOT NULL DEFAULT ''")],
}


def init_db():
    db = get_db()
    with current_app.open_resource("schema.sql") as f:
        db.executescript(f.read().decode("utf-8"))
    for table, cols in MIGRATIONS.items():
        have = {r["name"] for r in db.execute(f"PRAGMA table_info({table})")}
        for name, ddl in cols:
            if name not in have:
                db.execute(f"ALTER TABLE {table} ADD COLUMN {name} {ddl}")
    db.commit()


def init_app(app):
    app.teardown_appcontext(close_db)
    with app.app_context():
        init_db()
