import json

from app.db import get_db

from tests.test_app import make_client, register_login, text


def test_plan_suggest_apply_and_advisor():
    c = make_client()
    register_login(c)
    with c.application.app_context():
        db = get_db()
        db.execute("INSERT INTO projects (id,name,start_date,owner_id) VALUES (1,'P','2026-12-13',1)")
        db.execute("INSERT INTO members (project_id,user_id,role) VALUES (1,1,'manager')")
        db.commit()
    page = c.post(
        "/projects/1/plan", data={"action": "suggest", "description": "متجر فيه دفع", "size": "small"}
    )
    assert "Online payment" in text(page)  # the plan follows the language of the page
    c.get("/lang/ar")
    page = c.post(
        "/projects/1/plan", data={"action": "suggest", "description": "متجر فيه دفع", "size": "small"}
    )
    assert "الدفع الإلكتروني" in text(page)
    plan = [
        {"title": "a", "days": 2, "skill": "", "after": []},
        {"title": "b", "days": 3, "skill": "", "after": [0]},
    ]
    c.post(
        "/projects/1/plan",
        data={
            "action": "apply",
            "plan": json.dumps(plan),
            "use0": "on",
            "title0": "a",
            "days0": "2",
            "use1": "on",
            "title1": "b",
            "days1": "3",
            "set_deadline": "on",
            "deadline": "2027-01-10",
        },
    )
    with c.application.app_context():
        db = get_db()
        assert db.execute("SELECT COUNT(*) FROM tasks").fetchone()[0] == 2
        assert db.execute("SELECT COUNT(*) FROM dependencies").fetchone()[0] == 1
        assert db.execute("SELECT deadline FROM projects").fetchone()[0] == "2027-01-10"
    assert "بدون مسؤول" in text(c.get("/projects/1/advisor"))
