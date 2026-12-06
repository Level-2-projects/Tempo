import html
import os
import tempfile

from app import create_app


def make_client():
    app = create_app({"TESTING": True, "SECRET_KEY": "t", "CSRF_ENABLED": False,
                      "DATABASE": os.path.join(tempfile.mkdtemp(), "t.sqlite")})
    return app.test_client()


def register_login(c, email="boss@x.com", name="Boss", pw="secret1"):
    c.post("/register", data={"name": name, "email": email, "password": pw})
    return c.post("/login", data={"email": email, "password": pw}, follow_redirects=True)


def text(r):
    return html.unescape(r.get_data(as_text=True))


def test_tc01_tc02_login():
    c = make_client()
    c.post("/register", data={"name": "Boss", "email": "boss@x.com", "password": "secret1"})
    bad = c.post("/login", data={"email": "boss@x.com", "password": "nope"})
    assert "Email or password is incorrect" in text(bad)
    ok = c.post("/login", data={"email": "boss@x.com", "password": "secret1"}, follow_redirects=True)
    assert "Your projects" in text(ok)
    assert make_client().get("/projects").status_code == 302       # login required


def test_tc03_tc04_projects():
    c = make_client(); register_login(c)
    assert "Give the project a name" in text(c.post("/projects", data={"name": " "}))
    r = c.post("/projects", data={"name": "Capstone", "start_date": "2026-12-06", "deadline": "2026-12-31",
                                  "weekend": "fri,sat"}, follow_redirects=True)
    assert "Project created" in text(r)


def build_project(c):
    c.post("/projects", data={"name": "Capstone", "start_date": "2026-12-06", "deadline": "2026-12-24", "weekend": "fri,sat"})
    for title, dur in (("A", 3), ("B", 2), ("C", 5), ("D", 4)):
        c.post("/projects/1/tasks/add", data={"title": title, "duration": dur, "priority": "High", "status": "To Do"})
    for pred, succ in ((1, 2), (1, 3), (3, 4), (2, 4)):
        c.post("/projects/1/dependencies/add", data={"predecessor_id": pred, "successor_id": succ})


def test_tc05_tc06_tasks_validation_and_pages():
    c = make_client(); register_login(c)
    c.post("/projects", data={"name": "Capstone", "start_date": "2026-12-06", "weekend": "fri,sat"})
    assert "Duration must be" in text(c.post("/projects/1/tasks/add", data={"title": "x", "duration": "0"}, follow_redirects=True))
    assert "Give the task a title" in text(c.post("/projects/1/tasks/add", data={"title": "", "duration": "2"}, follow_redirects=True))
    assert "Best case can't be longer" in text(c.post("/projects/1/tasks/add", data={"title": "x", "duration": "2", "optimistic": "5"}, follow_redirects=True))
    assert "Task added" in text(c.post("/projects/1/tasks/add", data={"title": "x", "duration": "2"}, follow_redirects=True))


def test_tc10_tc11_dependencies():
    c = make_client(); register_login(c); build_project(c)
    r = c.post("/projects/1/dependencies/add", data={"predecessor_id": 4, "successor_id": 1}, follow_redirects=True)
    assert "Circular dependency" in text(r)
    assert "can't depend on itself" in text(c.post("/projects/1/dependencies/add", data={"predecessor_id": 2, "successor_id": 2}, follow_redirects=True))
    assert "already exists" in text(c.post("/projects/1/dependencies/add", data={"predecessor_id": 1, "successor_id": 2}, follow_redirects=True))


def test_pages_render_with_real_numbers():
    c = make_client(); register_login(c); build_project(c)
    dash = text(c.get("/projects/1"))
    assert "Original plan" in dash and "Critical path" in dash
    sched = text(c.get("/projects/1/schedule"))
    assert 'id="gantt"' in sched and '"duration": 12' in sched.replace('":12', '": 12') or '"duration":12' in sched
    assert "Chance of finishing on time" in text(c.get("/projects/1/simulator"))


def test_tc17_tc18_simulator():
    c = make_client(); register_login(c); build_project(c)
    ok = text(c.post("/projects/1/simulator", data={"task_id": ["3", "", ""], "delay": ["3", "", ""]}))
    assert "Day 15 (+3)" in ok and "saved plan has not changed" in ok
    absorbed = text(c.post("/projects/1/simulator", data={"task_id": ["2", "", ""], "delay": ["3", "", ""]}))
    assert "The delay is absorbed" in absorbed
    neg = text(c.post("/projects/1/simulator", data={"task_id": ["3", "", ""], "delay": ["-2", "", ""]}))
    assert "Delay must be a whole number of days" in neg
    assert "Day 12" in text(c.get("/projects/1/simulator"))          # baseline unchanged


def test_early_warning_from_revised_duration():
    c = make_client(); register_login(c); build_project(c)
    c.post("/tasks/3/edit", data={"title": "C", "duration": "5", "priority": "High", "status": "In Progress",
                                  "progress": "40", "actual_duration": "8"})
    dash = text(c.get("/projects/1"))
    assert "Taking longer than planned: C" in dash and 'banner ok' not in dash   # warning replaces "On track"


def test_tc09_delete_and_tc20_reports():
    c = make_client(); register_login(c)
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
    app = create_app({"TESTING": True, "SECRET_KEY": "t", "CSRF_ENABLED": False, "DATABASE": os.path.join(tempfile.mkdtemp(), "t.sqlite")})
    boss, mate, stranger = app.test_client(), app.test_client(), app.test_client()
    register_login(boss); register_login(mate, "mate@x.com", "Mate"); register_login(stranger, "s@x.com", "Stranger")
    build_project(boss)
    assert "Mate joined" in text(boss.post("/projects/1/team/add", data={"email": "mate@x.com", "workload_limit": "6"}, follow_redirects=True))
    assert "No Tempo account" in text(boss.post("/projects/1/team/add", data={"email": "ghost@x.com"}, follow_redirects=True))
    boss.post("/tasks/3/edit", data={"title": "C", "duration": "5", "priority": "High", "status": "To Do",
                                     "assignee_id": "2", "progress": "0"})
    assert stranger.get("/projects/1").status_code == 404           # data isolation
    assert mate.post("/projects/1/tasks/add", data={"title": "z", "duration": "1"}).status_code == 403
    assert mate.get("/tasks/1/edit").status_code == 403            # not assigned to them
    r = mate.post("/tasks/3/edit", data={"title": "HACK", "duration": "99", "status": "In Progress", "progress": "50"}, follow_redirects=True)
    assert "Task updated" in text(r)
    page = text(boss.get("/projects/1/tasks"))
    assert "HACK" not in page and "In Progress" in page            # member could only report progress


def test_my_tasks_and_quick_actions():
    c = make_client(); register_login(c)
    c.post("/projects", data={"name": "P", "start_date": "2020-01-06", "weekend": "fri,sat"})
    c.post("/projects/1/tasks/add", data={"title": "Old job", "duration": "2", "assignee_id": "1"})
    c.post("/projects/1/tasks/add", data={"title": "Other", "duration": "2"})
    page = text(c.get("/my-tasks"))
    assert "Old job" in page and "Overdue" in page and "Other" not in page   # only my tasks; past dates are overdue
    assert "Progress updated" in text(c.post("/tasks/1/quick", data={"action": "progress"}, follow_redirects=True))
    assert "Marked as done" in text(c.post("/tasks/1/quick", data={"action": "done"}, follow_redirects=True))
    assert c.post("/tasks/1/quick", data={"action": "nope"}).status_code == 400
    assert make_client().get("/my-tasks").status_code == 302                  # login required


def test_arabic_switch():
    c = make_client(); register_login(c)
    assert 'dir="ltr"' in text(c.get("/projects"))
    c.get("/lang/ar")
    ar = text(c.get("/projects"))
    assert 'dir="rtl"' in ar and "مشاريعك" in ar and "Your projects" not in ar
    c.post("/projects", data={"name": "P", "start_date": "2026-12-06", "weekend": "fri,sat"})
    assert 'value="Medium"' in text(c.get("/projects/1/tasks"))               # form values stay English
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
    c = make_client(); register_login(c)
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
    app = create_app({"TESTING": True, "SECRET_KEY": "t",
                      "DATABASE": os.path.join(tempfile.mkdtemp(), "t.sqlite")})
    c = app.test_client()
    page = c.get("/register")
    assert 'name="csrf_token"' in text(page)
    bad = c.post("/register", data={"name": "A", "email": "a@x.com", "password": "secret1"})
    assert bad.status_code == 400
    token = text(page).split('name="csrf_token" value="')[1].split('"')[0]
    ok = c.post("/register", data={"name": "A", "email": "a@x.com", "password": "secret1", "csrf_token": token})
    assert ok.status_code in (200, 302)
    # the Board's fetch() sends the token in a header instead of a form field
    assert c.post("/tasks/1/move", data={"status": "Completed"}).status_code == 400


def test_production_requires_secret():
    keys = ("TEMPO_ENV", "TEMPO_SECRET", "FLOWGUARD_SECRET")
    saved = {k: os.environ.get(k) for k in keys}
    try:
        os.environ["TEMPO_ENV"] = "production"
        os.environ.pop("TEMPO_SECRET", None); os.environ.pop("FLOWGUARD_SECRET", None)
        try:
            create_app({"TESTING": True})
            raise AssertionError("production started without a secret")
        except RuntimeError:
            pass
        os.environ["TEMPO_SECRET"] = "x" * 32
        create_app({"TESTING": True, "DATABASE": os.path.join(tempfile.mkdtemp(), "t.sqlite")})
    finally:
        for k, v in saved.items():
            if v is None: os.environ.pop(k, None)
            else: os.environ[k] = v
