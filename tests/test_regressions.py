"""Regression tests for bugs I fixed in the scheduler.

Each test pins down one behaviour that used to be wrong, so I notice straight
away if it breaks again. Run with:  python -m pytest tests/test_regressions.py -v
"""

import os
import re
import tempfile
from datetime import date, timedelta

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


def setup(c, deadline=None, weekend="fri,sat", start="2026-12-06"):
    c.post("/register", data={"name": "Boss", "email": "boss@x.com", "password": "secret1"})
    c.post("/login", data={"email": "boss@x.com", "password": "secret1"})
    data = {"name": "P", "start_date": start, "weekend": weekend}
    if deadline:
        data["deadline"] = deadline
    c.post("/projects", data=data)
    return 1


def text(r):
    return r.get_data(as_text=True)


def chart(page):
    import json

    m = re.search(r'<script type="application/json" id="chart-data">(.*?)</script>', page, re.S)
    return json.loads(m.group(1))


# forecast
def test_criticality_counts_every_task_on_the_longest_path():
    """Two independent 5-day tasks are both on a longest chain, so both should read 100%."""
    c = make_client()
    pid = setup(c, deadline="2026-12-10")
    for t in ("X", "Y"):
        c.post(
            f"/projects/{pid}/tasks/add",
            data={"title": t, "duration": "5", "optimistic": "5", "pessimistic": "5"},
        )
    page = text(c.get(f"/projects/{pid}/simulator"))
    crit = dict(re.findall(r"<li><span>(.*?)</span><span class=\"muted\">(\d+)% of runs", page))
    assert crit["X"] == "100"
    assert crit["Y"] == "100", f"Y is on a longest chain in every run but shows {crit['Y']}%"


def test_likely_range_is_shown_as_dates():
    """The range should read as two dates next to the forecast date, not as bare day numbers."""
    c = make_client()
    pid = setup(c, deadline="2026-12-31")
    c.post(f"/projects/{pid}/tasks/add", data={"title": "A", "duration": "5"})
    c.post(f"/projects/{pid}/tasks/add", data={"title": "B", "duration": "6"})
    c.post(f"/projects/{pid}/dependencies/add", data={"predecessor_id": 1, "successor_id": 2})
    page = text(c.get(f"/projects/{pid}"))
    tail = page.split("Likely range</dt><dd>")[1][:40]
    assert re.match(r"\w{3} \d{2} \w{3} \d{4} to \w{3} \d{2} \w{3} \d{4}", tail), tail
    lo = tail[:15]
    forecast = re.search(r"<dt>Forecast</dt><dd>(.*?)</dd>", page).group(1)
    assert lo >= forecast, f"the middle of the range ({lo}) is before the plain forecast ({forecast})"


# dependencies
def test_cancelled_predecessor_frees_its_successor():
    """Cancelling a task should remove the constraint it puts on the next one."""
    c = make_client()
    pid = setup(c)
    c.post(f"/projects/{pid}/tasks/add", data={"title": "Pre", "duration": "3"})
    c.post(f"/projects/{pid}/tasks/add", data={"title": "Post", "duration": "2"})
    c.post(f"/projects/{pid}/dependencies/add", data={"predecessor_id": 1, "successor_id": 2})
    c.post(
        "/tasks/1/edit",
        data={"title": "Pre", "duration": "3", "priority": "Medium", "status": "Cancelled", "progress": "0"},
    )
    page = text(c.get(f"/projects/{pid}/tasks"))
    post = next(t for t in chart(text(c.get(f"/projects/{pid}/schedule")))["tasks"] if t["title"] == "Post")
    assert post["es"] == 0, "cancelled work must not hold its successor back"
    assert "no longer applies" in page, "the link is shown as if it still applied"
    row = re.search(r"<td>Post[\s<].*?</tr>", page, re.S).group(0)
    assert "Pre" not in row, "the Waits for column still lists the cancelled task"
    c.post(f"/projects/{pid}/tasks/add", data={"title": "Third", "duration": "1"})
    r = text(
        c.post(
            f"/projects/{pid}/dependencies/add",
            data={"predecessor_id": 1, "successor_id": 3},
            follow_redirects=True,
        )
    )
    assert "Cancelled tasks can" in r and "part of a dependency" in r


# quick actions
def test_start_now_on_a_completed_task_resets_progress():
    """Starting a task that was already finished should drop the progress bar back."""
    c = make_client()
    pid = setup(c)
    c.post(f"/projects/{pid}/tasks/add", data={"title": "T", "duration": "2", "assignee_id": "1"})
    c.post("/tasks/1/quick", data={"action": "done"})
    c.post("/tasks/1/quick", data={"action": "start"})
    page = text(c.get(f"/projects/{pid}/tasks"))
    row = re.search(r"<td>T[\s<].*?</tr>", page, re.S).group(0)
    assert re.search(r">In Progress<", row)
    assert not re.search(r'class="num">100%</td>', row), "task is In Progress again but still 100% done"


# gantt
def test_deadline_marker_survives_a_far_deadline():
    """A deadline well past the plan should still get a marker on the chart."""
    c = make_client()
    pid = setup(c, deadline=(date.today() + timedelta(days=400)).isoformat())
    c.post(f"/projects/{pid}/tasks/add", data={"title": "T", "duration": "5"})
    data = chart(text(c.get(f"/projects/{pid}/schedule")))
    assert data["deadline_day"] is not None, "deadline is set but the Gantt gets no marker"


# workload
def test_overload_counts_concurrent_work_not_total_work():
    """6 days then 6 days with a 10-day limit is fine: it is never more than 6 days at once."""
    c = make_client()
    pid = setup(c)
    c.post(f"/projects/{pid}/team/1/limit", data={"workload_limit": "10"})
    c.post(f"/projects/{pid}/tasks/add", data={"title": "first", "duration": "6", "assignee_id": "1"})
    c.post(f"/projects/{pid}/tasks/add", data={"title": "second", "duration": "6", "assignee_id": "1"})
    c.post(f"/projects/{pid}/dependencies/add", data={"predecessor_id": 1, "successor_id": 2})
    dash = text(c.get(f"/projects/{pid}"))
    assert "Overloaded members" in dash
    n = re.search(r"<b>(\d+)</b><span>Overloaded members", dash).group(1)
    assert n == "0", "the two tasks never overlap in time but the member is still flagged"


def test_reassignment_never_moves_a_task_with_no_slack():
    """Only tasks with float can move, and the numbers should be the loads after the move."""
    c = make_client()
    pid = setup(c)  # Boss is user 1
    mate = c.application.test_client()
    mate.post("/register", data={"name": "Mate", "email": "mate@x.com", "password": "secret1"})
    c.post(f"/projects/{pid}/team/add", data={"email": "mate@x.com", "workload_limit": "10"})
    c.post(f"/projects/{pid}/team/1/limit", data={"workload_limit": "4"})
    c.post(f"/projects/{pid}/tasks/add", data={"title": "crit", "duration": "5", "assignee_id": "1"})
    c.post(f"/projects/{pid}/tasks/add", data={"title": "crit2", "duration": "5", "assignee_id": "1"})
    c.post(f"/projects/{pid}/tasks/add", data={"title": "loose", "duration": "2", "assignee_id": "1"})
    c.post(f"/projects/{pid}/dependencies/add", data={"predecessor_id": 1, "successor_id": 2})
    page = text(c.get(f"/projects/{pid}/simulator"))
    recs = re.findall(r'<strong>Move "(.*?)" from (.*?) to (.*?)</strong>', page)
    assert recs, "the member is over their limit with a movable task"
    assert all(title == "loose" for title, _f, _t in recs), recs
    assert "from 7.0d to 5.0d" in page, "the quoted load is not the peak load after the move"
    # moving the only loose task still leaves the member over, and the page says so
    assert "Boss is over the limit. No task can move" in page, "the remaining overload is hidden"


# team
def test_limit_change_for_someone_not_on_the_project_is_rejected():
    """Only members have a limit, so an unknown id must not report success."""
    c = make_client()
    pid = setup(c)
    r = c.post(f"/projects/{pid}/team/99/limit", data={"workload_limit": "7"})
    assert r.status_code == 404, "says the limit was updated for a user id that is not a member"


def test_board_move_back_to_the_backlog_clears_progress():
    """Moving a card back to the backlog means the work is not done any more."""
    c = make_client()
    pid = setup(c)
    c.post(f"/projects/{pid}/tasks/add", data={"title": "T", "duration": "2", "assignee_id": "1"})
    assert c.post("/tasks/1/move", data={"status": "Completed"}).get_json()["progress"] == 100
    assert c.post("/tasks/1/move", data={"status": "In Progress"}).get_json()["progress"] == 90
    c.post("/tasks/1/move", data={"status": "Completed"})
    assert c.post("/tasks/1/move", data={"status": "To Do"}).get_json()["progress"] == 0


# csv export
def test_csv_neutralises_formula_prefixes():
    """A title that starts with = must not reach Excel as a formula."""
    c = make_client()
    pid = setup(c)
    c.post(f"/projects/{pid}/tasks/add", data={"title": '=HYPERLINK("http://x","c")', "duration": "2"})
    csv = c.get(f"/projects/{pid}/report.csv").get_data(as_text=True)
    cells = [ln.split(",")[0] for ln in csv.splitlines()[1:]]
    assert not any(cell.lstrip('"').startswith(("=", "+", "-", "@")) for cell in cells), (
        "a task title starting with = reaches Excel as a formula"
    )


# my tasks
def test_due_today_only_lists_work_due_today():
    """A task that finishes in three weeks is not due today."""
    c = make_client()
    pid = setup(c, start=date.today().isoformat())
    c.post(f"/projects/{pid}/tasks/add", data={"title": "three weeks", "duration": "15", "assignee_id": "1"})
    page = text(c.get("/my-tasks"))
    block = re.search(r"Due today</h2>.*?(?=<div class=\"sec-h|\Z)", page, re.S)
    assert block is None or "three weeks" not in block.group(0), (
        "a task due in three weeks is filed under 'Due today'"
    )


# arabic
def test_arabic_translates_risk_levels_and_page_titles():
    """Arabic pages should translate the risk levels and the page title."""
    c = make_client()
    pid = setup(c)
    c.post(f"/projects/{pid}/tasks/add", data={"title": "T", "duration": "3", "assignee_id": "1"})
    c.get("/lang/ar")
    dash = text(c.get(f"/projects/{pid}"))
    assert ">High " not in dash, "risk badges stay English inside the Arabic table"
    edit = text(c.get("/tasks/1/edit"))
    assert "Edit task" not in edit.split("<title>")[1].split("</title>")[0], (
        "the page title stays English in Arabic"
    )
