import io
import zipfile

from app.db import get_db
from app.services import review as engine

from tests.test_app import make_client, register_login, text


def test_review_needs_manager_approval():
    c = make_client()
    register_login(c)
    with c.application.app_context():
        db = get_db()
        db.execute("INSERT INTO projects (id,name,start_date,owner_id) VALUES (1,'P','2026-12-01',1)")
        db.execute("INSERT INTO members (project_id,user_id,role) VALUES (1,1,'manager')")
        db.execute("INSERT INTO tasks (id,project_id,title,duration,assignee_id) VALUES (1,1,'T',3,1)")
        db.commit()
    real, engine.fetch_repo = (
        engine.fetch_repo,
        lambda url, words=(): (["login.py"], {"login.py": "def login(): pass"}),
    )
    try:
        c.post("/tasks/1/review", data={"action": "criteria", "criteria": "login page\npayment"})
        page = c.post(
            "/tasks/1/review",
            data={"action": "submit", "repo_url": "https://github.com/a/b"},
            follow_redirects=True,
        )
        assert "Estimate: 25%" in text(page)  # one partial, one missing

        def progress():
            return get_db().execute("SELECT progress FROM tasks").fetchone()[0]

        with c.application.app_context():
            assert progress() == 0  # nothing changes before approval
        c.post("/tasks/1/review", data={"action": "approve", "review_id": 1, "progress": 40})
        with c.application.app_context():
            assert progress() == 40
    finally:
        engine.fetch_repo = real


def test_uploaded_zip_is_read_and_secrets_are_skipped():
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        z.writestr("app/login.py", "def login(): pass")
        z.writestr(".env", "PASSWORD=1")
    paths, _ = engine.read_bytes(buf.getvalue(), "p.zip")
    assert paths == ["app/login.py"]
