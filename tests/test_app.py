import html
import os
import tempfile

from app import create_app


def make_client():
    app = create_app(
        {
            "TESTING": True,
            "SECRET_KEY": "t",
            "CSRF_ENABLED": False,
            "DATABASE": os.path.join(tempfile.mkdtemp(), "t.sqlite"),
        }
    )
    return app.test_client()


def register_login(c, email="boss@x.com", name="Boss", pw="secret1"):
    c.post("/register", data={"name": name, "email": email, "password": pw})
    return c.post("/login", data={"email": email, "password": pw}, follow_redirects=True)


def text(r):
    return html.unescape(r.get_data(as_text=True))


def q(app, sql, params=()):
    """Read rows straight from the app's own database (SQLite or MySQL) as plain tuples."""
    from app.db import get_db

    with app.app_context():
        return [tuple(r) for r in get_db().execute(sql, params).fetchall()]


def q1(app, sql, params=()):
    rows = q(app, sql, params)
    return rows[0] if rows else None


def test_tc01_tc02_login():
    c = make_client()
    c.post("/register", data={"name": "Boss", "email": "boss@x.com", "password": "secret1"})
    bad = c.post("/login", data={"email": "boss@x.com", "password": "nope"})
    assert "Email or password is incorrect" in text(bad)
    ok = c.post("/login", data={"email": "boss@x.com", "password": "secret1"}, follow_redirects=True)
    assert "Your projects" in text(ok)
    assert make_client().get("/projects").status_code == 302  # login required


def test_tc03_tc04_projects():
    c = make_client()
    register_login(c)
    assert "Give the project a name" in text(c.post("/projects", data={"name": " "}))
    r = c.post(
        "/projects",
        data={"name": "Capstone", "start_date": "2026-12-06", "deadline": "2026-12-31", "weekend": "fri,sat"},
        follow_redirects=True,
    )
    assert "Project created" in text(r)


def build_project(c):
    c.post(
        "/projects",
        data={"name": "Capstone", "start_date": "2026-12-06", "deadline": "2026-12-24", "weekend": "fri,sat"},
    )
    for title, dur in (("A", 3), ("B", 2), ("C", 5), ("D", 4)):
        c.post(
            "/projects/1/tasks/add",
            data={"title": title, "duration": dur, "priority": "High", "status": "To Do"},
        )
    for pred, succ in ((1, 2), (1, 3), (3, 4), (2, 4)):
        c.post("/projects/1/dependencies/add", data={"predecessor_id": pred, "successor_id": succ})


def test_tc05_tc06_tasks_validation_and_pages():
    c = make_client()
    register_login(c)
    c.post("/projects", data={"name": "Capstone", "start_date": "2026-12-06", "weekend": "fri,sat"})
    assert "Duration must be" in text(
        c.post("/projects/1/tasks/add", data={"title": "x", "duration": "0"}, follow_redirects=True)
    )
    assert "Give the task a title" in text(
        c.post("/projects/1/tasks/add", data={"title": "", "duration": "2"}, follow_redirects=True)
    )
    assert "Best case can't be longer" in text(
        c.post(
            "/projects/1/tasks/add",
            data={"title": "x", "duration": "2", "optimistic": "5"},
            follow_redirects=True,
        )
    )
    assert "Task added" in text(
        c.post("/projects/1/tasks/add", data={"title": "x", "duration": "2"}, follow_redirects=True)
    )


def test_tc10_tc11_dependencies():
    c = make_client()
    register_login(c)
    build_project(c)
    r = c.post(
        "/projects/1/dependencies/add", data={"predecessor_id": 4, "successor_id": 1}, follow_redirects=True
    )
    assert "Circular dependency" in text(r)
    assert "can't depend on itself" in text(
        c.post(
            "/projects/1/dependencies/add",
            data={"predecessor_id": 2, "successor_id": 2},
            follow_redirects=True,
        )
    )
    assert "already exists" in text(
        c.post(
            "/projects/1/dependencies/add",
            data={"predecessor_id": 1, "successor_id": 2},
            follow_redirects=True,
        )
    )


def test_pages_render_with_real_numbers():
    c = make_client()
    register_login(c)
    build_project(c)
    dash = text(c.get("/projects/1"))
    assert "Original plan" in dash and "Critical path" in dash
    sched = text(c.get("/projects/1/schedule"))
    assert (
        'id="gantt"' in sched and '"duration": 12' in sched.replace('":12', '": 12')
    ) or '"duration":12' in sched
    assert "Chance of finishing on time" in text(c.get("/projects/1/simulator"))


def test_tc17_tc18_simulator():
    c = make_client()
    register_login(c)
    build_project(c)
    ok = text(c.post("/projects/1/simulator", data={"task_id": ["3", "", ""], "delay": ["3", "", ""]}))
    # the delta is wrapped in <bdi> so an RTL page cannot reorder "(+3)", so check the two parts
    assert "Day 15" in ok and "(+3)" in ok and "saved plan has not changed" in ok
    absorbed = text(c.post("/projects/1/simulator", data={"task_id": ["2", "", ""], "delay": ["3", "", ""]}))
    assert "The delay is absorbed" in absorbed
    neg = text(c.post("/projects/1/simulator", data={"task_id": ["3", "", ""], "delay": ["-2", "", ""]}))
    assert "Delay must be a whole number of days" in neg
    assert "Day 12" in text(c.get("/projects/1/simulator"))  # baseline unchanged


def test_early_warning_from_revised_duration():
    c = make_client()
    register_login(c)
    build_project(c)
    c.post(
        "/tasks/3/edit",
        data={
            "title": "C",
            "duration": "5",
            "priority": "High",
            "status": "In Progress",
            "progress": "40",
            "actual_duration": "8",
        },
    )
    dash = text(c.get("/projects/1"))
    assert "Taking longer than planned: C" in dash and "banner ok" not in dash  # warning replaces "On track"


def test_tc09_delete_and_tc20_reports():
    c = make_client()
    register_login(c)
    c.post("/projects", data={"name": "Empty", "start_date": "2026-12-06", "weekend": "fri,sat"})
    assert "no tasks yet" in text(c.get("/projects/1/report"))
    assert "no tasks yet" in text(c.get("/projects/1"))
    c.post("/projects/1/tasks/add", data={"title": "A", "duration": "3"})
    assert "Critical path" in text(c.get("/projects/1/report"))
    csv = c.get("/projects/1/report.csv")
    assert csv.mimetype == "text/csv" and "Task,Assignee" in text(csv)
    assert "Deleted" in text(c.post("/tasks/1/delete", follow_redirects=True))


def test_team_permissions_and_member_progress():
    boss, mate, stranger = make_client(), None, make_client()
    app = create_app(
        {
            "TESTING": True,
            "SECRET_KEY": "t",
            "CSRF_ENABLED": False,
            "DATABASE": os.path.join(tempfile.mkdtemp(), "t.sqlite"),
        }
    )
    boss, mate, stranger = app.test_client(), app.test_client(), app.test_client()
    register_login(boss)
    register_login(mate, "mate@x.com", "Mate")
    register_login(stranger, "s@x.com", "Stranger")
    build_project(boss)
    assert "Mate joined" in text(
        boss.post(
            "/projects/1/team/add", data={"email": "mate@x.com", "workload_limit": "6"}, follow_redirects=True
        )
    )
    assert "No Tempo account" in text(
        boss.post("/projects/1/team/add", data={"email": "ghost@x.com"}, follow_redirects=True)
    )
    boss.post(
        "/tasks/3/edit",
        data={
            "title": "C",
            "duration": "5",
            "priority": "High",
            "status": "To Do",
            "assignee_id": "2",
            "progress": "0",
        },
    )
    assert stranger.get("/projects/1").status_code == 404  # data isolation
    assert mate.post("/projects/1/tasks/add", data={"title": "z", "duration": "1"}).status_code == 403
    assert mate.get("/tasks/1/edit").status_code == 403  # not assigned to them
    r = mate.post(
        "/tasks/3/edit",
        data={"title": "HACK", "duration": "99", "status": "In Progress", "progress": "50"},
        follow_redirects=True,
    )
    assert "Task updated" in text(r)
    page = text(boss.get("/projects/1/tasks"))
    assert "HACK" not in page and "In Progress" in page  # member could only report progress


def test_my_tasks_and_quick_actions():
    c = make_client()
    register_login(c)
    c.post("/projects", data={"name": "P", "start_date": "2020-01-06", "weekend": "fri,sat"})
    c.post("/projects/1/tasks/add", data={"title": "Old job", "duration": "2", "assignee_id": "1"})
    c.post("/projects/1/tasks/add", data={"title": "Other", "duration": "2"})
    page = text(c.get("/my-tasks"))
    assert (
        "Old job" in page and "Overdue" in page and "Other" not in page
    )  # only my tasks; past dates are overdue
    assert "Progress updated" in text(
        c.post("/tasks/1/quick", data={"action": "progress"}, follow_redirects=True)
    )
    assert "Marked as done" in text(c.post("/tasks/1/quick", data={"action": "done"}, follow_redirects=True))
    assert c.post("/tasks/1/quick", data={"action": "nope"}).status_code == 400
    assert make_client().get("/my-tasks").status_code == 302  # login required


def test_arabic_switch():
    c = make_client()
    register_login(c)
    assert 'dir="ltr"' in text(c.get("/projects"))
    c.get("/lang/ar")
    ar = text(c.get("/projects"))
    assert 'dir="rtl"' in ar and "مشاريعك" in ar and "Your projects" not in ar
    c.post("/projects", data={"name": "P", "start_date": "2026-12-06", "weekend": "fri,sat"})
    assert 'value="Medium"' in text(c.get("/projects/1/tasks"))  # form values stay English
    c.get("/lang/en")
    assert "Your projects" in text(c.get("/projects"))


def test_language_survives_login_and_logout():
    c = make_client()
    c.get("/lang/ar")
    register_login(c)
    assert "مشاريعك" in text(c.get("/projects"))
    c.get("/logout")
    assert 'dir="rtl"' in text(c.get("/login"))


def test_board_and_drag_move():
    c = make_client()
    register_login(c)
    build_project(c)
    page = text(c.get("/projects/1/board"))
    assert "Drag cards" in page and 'data-status="In Progress"' in page
    r = c.post("/tasks/1/move", data={"status": "Completed"})
    assert r.get_json() == {"ok": True, "status": "Completed", "progress": 100}
    assert c.post("/tasks/1/move", data={"status": "In Progress"}).get_json()["progress"] == 90
    assert c.post("/tasks/1/move", data={"status": "Nope"}).status_code == 400
    assert make_client().post("/tasks/1/move", data={"status": "To Do"}).status_code == 302


# ---- security (US-23, US-24, US-25, US-27)
def test_csrf_blocks_post_without_token_and_accepts_with_token():
    app = create_app(
        {"TESTING": True, "SECRET_KEY": "t", "DATABASE": os.path.join(tempfile.mkdtemp(), "t.sqlite")}
    )
    c = app.test_client()
    page = c.get("/register")
    assert 'name="csrf_token"' in text(page)
    bad = c.post("/register", data={"name": "A", "email": "a@x.com", "password": "secret1"})
    assert bad.status_code == 400
    token = text(page).split('name="csrf_token" value="')[1].split('"')[0]
    ok = c.post(
        "/register", data={"name": "A", "email": "a@x.com", "password": "secret1", "csrf_token": token}
    )
    assert ok.status_code in (200, 302)
    # the Board's fetch() sends the token in a header instead of a form field
    assert c.post("/tasks/1/move", data={"status": "Completed"}).status_code == 400


def test_production_requires_secret():
    keys = ("TEMPO_ENV", "TEMPO_SECRET", "FLOWGUARD_SECRET")
    saved = {k: os.environ.get(k) for k in keys}
    try:
        os.environ["TEMPO_ENV"] = "production"
        os.environ.pop("TEMPO_SECRET", None)
        os.environ.pop("FLOWGUARD_SECRET", None)
        try:
            create_app({"TESTING": True})
            raise AssertionError("production started without a secret")
        except RuntimeError:
            pass
        os.environ["TEMPO_SECRET"] = "x" * 32
        create_app({"TESTING": True, "DATABASE": os.path.join(tempfile.mkdtemp(), "t.sqlite")})
    finally:
        for k, v in saved.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v


# ---- access, skills, commitment points, late-work hand-over
def make_app_clients(n=3):
    app = create_app(
        {
            "TESTING": True,
            "SECRET_KEY": "t",
            "CSRF_ENABLED": False,
            "DATABASE": os.path.join(tempfile.mkdtemp(), "t.sqlite"),
        }
    )
    return app, [app.test_client() for _ in range(n)]


def team_setup():
    """Boss (id 1) owns an old project with three tasks; Mate (id 2) and Sam (id 3) are members."""
    app, (boss, mate, sam) = make_app_clients()
    register_login(boss)
    register_login(mate, "mate@x.com", "Mate")
    register_login(sam, "sam@x.com", "Sam")
    boss.post("/projects", data={"name": "Old", "start_date": "2020-01-06", "weekend": "fri,sat"})
    boss.post("/projects/1/team/add", data={"email": "mate@x.com", "workload_limit": "10"})
    boss.post("/projects/1/team/add", data={"email": "sam@x.com", "workload_limit": "10"})
    boss.post(
        "/projects/1/tasks/add",
        data={
            "title": "Late API",
            "duration": "2",
            "priority": "High",
            "assignee_id": "2",
            "skill": "Backend",
        },
    )
    return app, boss, mate, sam


def test_access_flags_limit_what_a_member_sees():
    _app, boss, mate, _sam = team_setup()
    assert mate.get("/projects/1").status_code == 200  # default: sees the project
    assert mate.post("/projects/1/tasks/add", data={"title": "z", "duration": "1"}).status_code == 403
    boss.post(
        "/projects/1/team/2/profile", data={"workload_limit": "10", "can_view_all": "on"}
    )  # reports off, no task rights
    assert mate.get("/projects/1/report").status_code == 403
    assert "Report" not in text(mate.get("/projects/1/tasks")).split('class="dock"')[1].split("</nav>")[0]
    boss.post(
        "/projects/1/team/2/profile", data={"workload_limit": "10", "can_manage_tasks": "on"}
    )  # sees nothing but may manage
    assert mate.get("/projects/1/board").status_code == 403
    assert mate.get("/my-tasks").status_code == 200  # own tasks always work
    boss.post(
        "/projects/1/team/2/profile",
        data={"workload_limit": "10", "can_view_all": "on", "can_manage_tasks": "on"},
    )
    assert "Task added" in text(
        mate.post("/projects/1/tasks/add", data={"title": "z", "duration": "1"}, follow_redirects=True)
    )


def test_member_edits_own_profile_but_only_manager_rates_and_grants():
    _app, boss, mate, _sam = team_setup()
    assert "Profile saved" in text(
        mate.post(
            "/projects/1/team/2/profile",
            data={
                "job_title": "API dev",
                "duties": "REST endpoints",
                "can_manage_tasks": "on",
                "workload_limit": "99",
            },
            follow_redirects=True,
        )
    )
    team = text(boss.get("/projects/1/team"))
    assert "API dev" in team and "REST endpoints" in team
    assert "Manage tasks" not in team and ">99<" not in team  # a member can't give themselves rights
    assert (
        mate.post("/projects/1/team/3/profile", data={"job_title": "x"}).status_code == 403
    )  # nor edit others
    mate.post(
        "/projects/1/team/2/skills/add", data={"skill": "Backend", "level": "5"}
    )  # level ignored for self
    assert "Backend ?" in text(boss.get("/projects/1/team")) or "Backend ?" in text(
        boss.get("/projects/1/team")
    ).replace("\n", " ")
    assert (
        mate.post("/projects/1/team/2/skills/rate", data={"skill": "Backend", "level": "5"}).status_code
        == 403
    )
    boss.post("/projects/1/team/2/skills/rate", data={"skill": "Backend", "level": "4"})
    assert "Backend 4/5" in text(boss.get("/projects/1/team"))
    assert "already on the list" in text(
        boss.post("/projects/1/team/2/skills/add", data={"skill": "backend"}, follow_redirects=True)
    )


def test_late_task_gets_suggested_penalty_that_counts_only_after_approval():
    app, boss, mate, _sam = team_setup()
    page = text(boss.get("/projects/1/performance"))
    assert "Late API" in page and "past its due date" in page
    assert "100" in page  # nothing approved yet
    pts, status = q1(app, "SELECT points, status FROM score_events WHERE user_id = 2")
    assert pts < 0 and status == "pending"
    eid = q1(app, "SELECT id FROM score_events WHERE user_id = 2")[0]
    assert mate.post(f"/projects/1/score/{eid}", data={"action": "approve"}).status_code == 403
    assert "Points must be" in text(
        boss.post(
            f"/projects/1/score/{eid}", data={"action": "approve", "points": "999"}, follow_redirects=True
        )
    )
    assert "Approved" in text(
        boss.post(
            f"/projects/1/score/{eid}", data={"action": "approve", "points": "-6"}, follow_redirects=True
        )
    )
    assert q1(app, "SELECT points, status FROM score_events WHERE id = ?", (eid,)) == (-6, "approved")
    assert "94" in text(boss.get("/projects/1/team"))  # 100 - 6
    again = text(boss.post(f"/projects/1/score/{eid}", data={"action": "dismiss"}, follow_redirects=True))
    assert "already decided" in again
    mine = text(mate.get("/projects/1/performance"))
    assert "Mate" in mine and "Sam" not in mine  # members see only themselves


def test_handing_over_late_work_picks_skill_and_resets_due_date():
    app, boss, _mate, _sam = team_setup()
    boss.post("/projects/1/team/3/skills/add", data={"skill": "Backend", "level": "5"})
    page = text(boss.get("/projects/1/performance"))
    assert "Late work to hand over" in page and "Sam" in page and "Skill 5/5" in page
    r = boss.post(
        "/projects/1/reassign",
        data={"action": "accept", "task_id": "1", "to_id": "3", "late": "1", "next": "performance"},
        follow_redirects=True,
    )
    assert "Task reassigned" in text(r)
    row = q1(app, "SELECT assignee_id, due_override FROM tasks WHERE id = 1")
    assert row[0] == 3 and row[1] and row[1] > "2020-01-06"  # new owner gets a fresh due date
    after = text(boss.get("/projects/1/performance"))
    assert "Late work to hand over" not in after  # no longer late for Sam
    assert q1(app, "SELECT COUNT(*) FROM score_events WHERE user_id = 3")[0] == 0  # Sam isn't blamed
    assert (
        q1(app, "SELECT status FROM score_events WHERE user_id = 2")[0] == "pending"
    )  # Mate's stays for the manager


def test_finishing_on_time_suggests_bonus_and_completed_date_is_recorded():
    c = make_client()
    register_login(c)
    c.post("/projects", data={"name": "P", "start_date": "2099-01-05", "weekend": "fri,sat"})
    c.post(
        "/projects/1/tasks/add",
        data={"title": "Soon", "duration": "5", "assignee_id": "1", "priority": "Medium"},
    )
    c.post("/tasks/1/quick", data={"action": "done"})
    c.get("/projects/1/performance")
    app = c.application
    assert q1(app, "SELECT completed_at FROM tasks WHERE id = 1")[0]
    kind, pts = q1(app, "SELECT kind, points FROM score_events")
    assert kind == "ontime" and pts == 3  # Medium (2) + critical task (1)
    c.post("/tasks/1/move", data={"status": "In Progress"})
    assert q1(app, "SELECT completed_at FROM tasks WHERE id = 1")[0] is None  # reopened


OLD_TABLES = """
CREATE TABLE users (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL, email TEXT NOT NULL UNIQUE, password_hash TEXT NOT NULL);
CREATE TABLE projects (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL, description TEXT NOT NULL DEFAULT '', start_date TEXT NOT NULL, deadline TEXT, weekend TEXT NOT NULL DEFAULT 'fri,sat', owner_id INTEGER NOT NULL, created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE members (project_id INTEGER NOT NULL, user_id INTEGER NOT NULL, role TEXT NOT NULL DEFAULT 'member', workload_limit INTEGER NOT NULL DEFAULT 10, PRIMARY KEY (project_id, user_id));
CREATE TABLE tasks (id INTEGER PRIMARY KEY AUTOINCREMENT, project_id INTEGER NOT NULL, title TEXT NOT NULL, description TEXT NOT NULL DEFAULT '', duration INTEGER NOT NULL, optimistic INTEGER, pessimistic INTEGER, priority TEXT NOT NULL DEFAULT 'Medium', status TEXT NOT NULL DEFAULT 'To Do', assignee_id INTEGER, progress INTEGER NOT NULL DEFAULT 0, actual_duration INTEGER);
CREATE TABLE dependencies (id INTEGER PRIMARY KEY AUTOINCREMENT, project_id INTEGER NOT NULL, predecessor_id INTEGER NOT NULL, successor_id INTEGER NOT NULL, UNIQUE (predecessor_id, successor_id));
"""
OLD_ROWS = [
    "INSERT INTO users VALUES (1, 'Old User', 'old@x.com', 'x')",
    "INSERT INTO projects (id, name, start_date, owner_id) VALUES (1, 'Legacy', '2026-01-04', 1)",
    "INSERT INTO members VALUES (1, 1, 'manager', 8)",
    "INSERT INTO tasks (project_id, title, duration, assignee_id) VALUES (1, 'Keep me', 3, 1)",
]


def test_old_database_is_upgraded_without_losing_data():
    path = os.path.join(tempfile.mkdtemp(), "old.sqlite")
    from tests import _mysql

    if _mysql.enabled():  # old tables go into MySQL, not a file
        from app.mysql_compat import Connection

        con = Connection()
        con.executescript(OLD_TABLES)
        for sql in OLD_ROWS:
            con.execute(sql)
    else:
        import sqlite3

        con = sqlite3.connect(path)
        con.executescript(OLD_TABLES)
        for sql in OLD_ROWS:
            con.execute(sql)
    con.commit()
    con.close()
    app = create_app({"TESTING": True, "SECRET_KEY": "t", "CSRF_ENABLED": False, "DATABASE": path})
    assert q1(app, "SELECT title FROM tasks")[0] == "Keep me"
    assert q1(app, "SELECT workload_limit, can_view_all, can_manage_tasks FROM members") == (8, 1, 0)
    assert q1(app, "SELECT skill, completed_at, due_override FROM tasks") == ("", None, None)


def test_long_descriptions_are_saved_in_full():
    c = make_client()
    register_login(c)
    c.post(
        "/projects",
        data={"name": "P", "description": "p" * 600, "start_date": "2099-01-05", "weekend": "fri,sat"},
    )
    r = c.post("/projects/1/tasks/add", data={"title": "Long one", "duration": "2", "description": "x" * 400})
    assert r.status_code < 400
    app = c.application
    assert len(q1(app, "SELECT description FROM tasks WHERE id = 1")[0]) == 400
    assert len(q1(app, "SELECT description FROM projects WHERE id = 1")[0]) == 600


def test_board_explains_itself_and_flags_late_cards():
    _app, boss, _mate, _sam = team_setup()
    page = text(boss.get("/projects/1/board"))
    assert "What is this board?" in page and "Blocked" in page
    assert 'badge b-late">Late' in page and "Due " in page
    c = make_client()
    register_login(c)
    c.get("/lang/ar")
    c.post("/projects", data={"name": "P", "start_date": "2026-12-06", "weekend": "fri,sat"})
    assert "ما هذه اللوحة" in text(c.get("/projects/1/board"))


# ---- emails, warnings, deductions
def capture(app):
    box = []
    app.config["MAIL_SENDER"] = lambda to, subject, body: box.append((to, subject, body))
    return box


def test_alerts_go_to_the_right_people_and_never_twice():
    app, boss, _mate, _sam = team_setup()
    box = capture(app)
    assert "alert(s) prepared" in text(boss.post("/projects/1/notifications/run", follow_redirects=True))
    to = {b[0] for b in box}
    assert "mate@x.com" in to and "sam@x.com" not in to  # Sam has no tasks, so no email
    mate_mail = [b for b in box if b[0] == "mate@x.com"]
    assert any("Late API" in b[1] for b in mate_mail)  # late-task warning
    assert any("ملخصك اليومي" in b[1] for b in mate_mail)  # daily progress summary
    manager_mail = [b for b in box if "الملخص اليومي" in b[1]]
    assert manager_mail and "Late API" in manager_mail[0][2]  # the manager's summary names the late task
    n = len(box)
    boss.post("/projects/1/notifications/run")
    assert len(box) == n  # running again sends nothing new


def test_member_gets_a_warning_two_days_before_the_deadline():
    c = make_client()
    register_login(c)
    box = capture(c.application)
    from datetime import date

    c.post("/projects", data={"name": "Soon", "start_date": date.today().isoformat(), "weekend": ""})
    c.post(
        "/projects/1/tasks/add",
        data={"title": "Ship it", "duration": "3", "assignee_id": "1", "priority": "High"},
    )
    c.post("/projects/1/notifications/run")
    assert any("موعد مهمتك يقترب" in b[1] and "Ship it" in b[1] for b in box)


def test_member_can_turn_their_emails_off_but_deductions_still_arrive():
    app, boss, mate, _sam = team_setup()
    box = capture(app)
    mate.post("/projects/1/team/2/profile", data={"prefs_form": "1"})  # box unticked = off
    boss.post("/projects/1/notifications/run")
    assert not [b for b in box if b[0] == "mate@x.com"]
    boss.post(
        "/projects/1/deductions",
        data={"user_id": "2", "amount": "150", "currency": "EGP", "note": "Missed the API"},
    )
    got = [b for b in box if b[0] == "mate@x.com"]
    assert len(got) == 1 and "150" in got[0][2] and "Missed the API" in got[0][2]


def test_deduction_is_the_managers_decision_only():
    app, boss, mate, sam = team_setup()
    box = capture(app)
    assert mate.post("/projects/1/deductions", data={"user_id": "3", "amount": "50"}).status_code == 403
    assert "Check the person" in text(
        boss.post("/projects/1/deductions", data={"user_id": "2", "amount": "-5"}, follow_redirects=True)
    )
    assert "Check the person" in text(
        boss.post(
            "/projects/1/deductions",
            data={"user_id": "2", "amount": "10", "task_id": "999"},
            follow_redirects=True,
        )
    )
    r = boss.post(
        "/projects/1/deductions",
        data={"user_id": "2", "task_id": "1", "amount": "75.5", "note": "Late"},
        follow_redirects=True,
    )
    assert "Deduction recorded" in text(r) and "75.5 EGP" in text(r)
    assert box and "Late API" in box[-1][2] and "75.5" in box[-1][2]
    assert "75.5" in text(mate.get("/projects/1/performance"))  # the person sees their own
    assert "75.5" not in text(sam.get("/projects/1/performance"))  # nobody else does
    assert mate.post("/projects/1/deductions/1/cancel").status_code == 403
    assert "Deduction cancelled" in text(boss.post("/projects/1/deductions/1/cancel", follow_redirects=True))


def test_without_smtp_emails_wait_and_go_out_once_it_is_set_up():
    app, boss, _mate, _sam = team_setup()
    page = text(boss.post("/projects/1/notifications/run", follow_redirects=True))
    assert "waiting for email setup" in page and "Not set up" in page
    assert q1(app, "SELECT COUNT(*) FROM email_log WHERE status = 'not_configured'")[0] > 0
    box = capture(app)  # SMTP "gets configured"
    assert "Sent " in text(boss.post("/projects/1/notifications/run", follow_redirects=True))
    assert box and q1(app, "SELECT COUNT(*) FROM email_log WHERE status = 'not_configured'")[0] == 0


def test_failed_send_is_logged_and_retried_not_crashing():
    app, boss, _mate, _sam = team_setup()

    def broken(to, subject, body):
        raise OSError("connection refused")

    app.config["MAIL_SENDER"] = broken
    page = text(boss.post("/projects/1/notifications/run", follow_redirects=True))
    assert "failed" in page.lower() and "connection refused" in page
    box = capture(app)
    boss.post("/projects/1/notifications/run")
    assert box  # the retry delivered them


def test_assignment_and_points_emails():
    app, boss, _mate, _sam = team_setup()
    box = capture(app)
    boss.post("/projects/1/tasks/add", data={"title": "New job", "duration": "2", "assignee_id": "3"})
    assert any(b[0] == "sam@x.com" and "New job" in b[1] for b in box)
    boss.post("/projects/1/team/3/skills/add", data={"skill": "Backend", "level": "5"})
    box.clear()
    boss.post("/projects/1/reassign", data={"action": "accept", "task_id": "1", "to_id": "3", "late": "1"})
    handed = [b for b in box if b[0] == "sam@x.com"]
    assert handed and "Mate" in handed[0][2]  # says who it came from
    box.clear()
    boss.get("/projects/1/performance")
    eid = q1(app, "SELECT id FROM score_events WHERE user_id = 2")[0]
    boss.post(f"/projects/1/score/{eid}", data={"action": "approve", "points": "-8"})
    assert any(b[0] == "mate@x.com" and "-8" in b[2] for b in box)


def test_manager_is_warned_when_the_client_deadline_is_at_risk():
    c = make_client()
    register_login(c)
    box = capture(c.application)
    c.post(
        "/projects",
        data={"name": "Client", "start_date": "2020-01-06", "deadline": "2020-01-10", "weekend": "fri,sat"},
    )
    c.post("/projects/1/tasks/add", data={"title": "Huge", "duration": "20", "assignee_id": "1"})
    c.post("/projects/1/notifications/run")
    assert any("موعد العميل مهدد" in b[1] for b in box)


def test_notifications_page_is_manager_only_and_arabic():
    _app, boss, mate, _sam = team_setup()
    assert mate.get("/projects/1/notifications").status_code == 403
    assert "Send alerts now" in text(boss.get("/projects/1/notifications"))
    boss.get("/lang/ar")
    assert "إرسال التنبيهات الآن" in text(boss.get("/projects/1/notifications"))


def test_a_ratio_is_bidi_isolated_so_arabic_cannot_reverse_it():
    """In an RTL page "3 / 16" must not read "16 / 3", so the ratio is isolated."""
    c = make_client()
    register_login(c)
    build_project(c)
    assert '<bdi class="ratio">' in text(c.get("/projects/1"))
    c.get("/lang/ar")
    assert '<bdi class="ratio">' in text(c.get("/projects/1"))


def test_cancelling_a_cancelled_deduction_is_a_404():
    """The second cancel must not silently succeed: the row is already cancelled."""
    _app, boss, _mate, _sam = team_setup()
    boss.post("/projects/1/deductions", data={"user_id": "2", "amount": "100", "currency": "EGP"})
    assert "Deduction cancelled" in text(boss.post("/projects/1/deductions/1/cancel", follow_redirects=True))
    assert boss.post("/projects/1/deductions/1/cancel").status_code == 404


def test_deleting_a_dependency_that_does_not_exist_is_a_404():
    c = make_client()
    register_login(c)
    build_project(c)
    assert c.post("/dependencies/999/delete").status_code == 404
