"""Load Tempo with the real project work: the build of Tempo itself.

    python seed.py            wipe the saved projects and load the sample data
    python seed.py --keep     add the sample projects without deleting anything
    python seed.py --reset    delete the SQLite database first, then load

Sign in with demo@tempo.dev / demo1234.
Hussien (hussien@tempo.dev) and Abdelaziz (aziz@tempo.dev) use the same password.

Every row goes in through the app's own validation: projects through
views.project_values(), tasks through views.parse_task_form(), dependencies
through cpm.would_create_cycle(). Dates are worked out from today, so the
calendar, the critical path, the forecast and the lateness all stay live
whenever you run this.
"""

import argparse
import os
from datetime import date, timedelta

from app import create_app, views
from app.db import get_db
from app.services import cpm
from app.services.workdays import next_workday, parse_weekend, workday_date
from werkzeug.security import generate_password_hash

WEEKEND = "fri,sat"

# key, name, email. The names and the project data are in Arabic because this is the
# sample the app is shown with; the emails stay English (they are the login).
PEOPLE = [
    ("john", "John Youssef", "demo@tempo.dev"),
    ("hussien", "Hussien Antar", "hussien@tempo.dev"),
    ("aziz", "Abdelaziz Kholif", "aziz@tempo.dev"),
]

# Who does what, and what they are good at. Levels are 1 (learning) to 5 (expert).
# The skill tags stay in English: that is what the team actually calls them.
# role, workload limit, job title and duties - each one written in Arabic and in English,
# so the same project reads properly whichever language the page is in.
TEAM = {
    "john": (
        "manager",
        10,
        "مدير المشروع ومطوّر الباك إند",
        "يخطط الشغل، ويكتب منطق الباك إند ومحرك المسار الحرج والتوقع، ومسؤول عن وثيقة المتطلبات والتقارير ويعتمد كل إصدار.",
        "Project manager and back-end developer",
        "Plans the work, writes the back-end logic, the CPM engine and the forecast, owns the requirements and the reports, and signs off each release.",
    ),
    "hussien": (
        "member",
        10,
        "مصمم واجهات وتجربة مستخدم",
        "القوالب ونظام التصميم وتخطيط الواجهة العربية (RTL) وإمكانية الوصول.",
        "UI/UX designer",
        "Templates, the design system, the Arabic RTL layout and accessibility.",
    ),
    "aziz": (
        "member",
        10,
        "مهندس قواعد بيانات",
        "الـ SQL والمخطط (schema) والترحيلات (migrations)، ومخططات قاعدة البيانات والـ ER.",
        "Database engineer",
        "The SQL, the schema, the migrations, and the database and ER diagrams.",
    ),
}

# What each person is good at (1 learning .. 5 expert). The tags stay in English: that is what
# the team calls them in the app.
SKILLS = {
    "john": [("analysis", 4), ("backend", 4), ("docs", 4), ("testing", 3), ("deployment", 3)],
    "hussien": [("frontend", 5), ("design", 5), ("testing", 2), ("docs", 2)],
    "aziz": [("database", 5), ("sql", 5), ("backend", 3), ("docs", 3)],
}

# The English twin of every task, by the task key used below: (title, note).
EN = {
    "srs": (
        "Requirements and SRS",
        "Use cases, functional requirements and the acceptance criteria for each feature.",
    ),
    "ui": ("UI/UX wireframes and design spec", ""),
    "db": ("Database schema and SQLite setup", ""),
    "auth": ("Register, login and sessions", ""),
    "projects": ("Projects: create, list and open", ""),
    "tasks": ("Tasks: add, edit, delete, priorities", ""),
    "deps": ("Dependencies with the cycle check", ""),
    "cpm": (
        "CPM engine: ES, EF, LS, LF and slack",
        "Forward and backward pass on the task graph, then the critical path.",
    ),
    "bottleneck": ("Bottleneck detection", ""),
    "simulator": ("Delay simulator (what-if)", ""),
    "reassign": ("Reassignment advice", ""),
    "reports": ("Reports page and CSV export", ""),
    "testing": ("MVP testing and bug fixing", ""),
    "release": ("Git workflow and v1.0 release", ""),
    "workdays": (
        "Workdays and real calendar dates",
        "Every duration is working days; Friday and Saturday are skipped.",
    ),
    "near": ("Near-critical tasks (slack 1 to 2)", ""),
    "actual": (
        "Actual vs planned duration and the warning",
        "A revised duration rebuilds the forecast without touching the saved plan.",
    ),
    "montecarlo": (
        "Monte Carlo forecast (1,000 runs)",
        "Best, expected and worst case per task; the run reports the chance of finishing on time.",
    ),
    "risk": ("Risk score per task", "Waiting on the slack numbers from the forecast task."),
    "gantt": ("Gantt timeline with slack and deadline", ""),
    "i18n": (
        "Arabic / English interface layer",
        "Dictionary-based pass over the rendered pages, with the language kept in the session.",
    ),
    "board": ("Kanban board with drag and drop", ""),
    "mytasks": ("My Tasks page", ""),
    "team": ("Team page, roles and access switches", ""),
    "profiles": ("Member profiles and skills", ""),
    "points": ("Commitment points and approvals", ""),
    "mail": ("Email notifications and the mail queue", ""),
    "notiflog": ("Notifications log page", ""),
    "login": ("New login and register screens", ""),
    "newtests": ("Tests for the new features", ""),
    "deploy": (
        "Deployment guide and environment setup",
        "requirements.txt, the environment variables and the production secret.",
    ),
    "a11y": ("Accessibility pass: labels, focus, contrast", ""),
    "mobile": ("Mobile layout and RTL fixes", ""),
    "regression": ("Regression tests for the whole app", ""),
    "manual": ("User manual with screenshots", ""),
    "finalreport": ("Final report and diagrams", ""),
    "demo": ("Demo script and viva rehearsal", ""),
    "migrations": (
        "Database migrations for the new columns",
        "Adding columns to a database that already has rows, without losing any.",
    ),
    "erdiagram": (
        "ER diagram and schema update for the new tables",
        "The ER diagram in docs/diagrams follows schema.sql, table for table.",
    ),
    "sqlindex": ("Query tuning and indexes", "The slow pages: workload, forecast and the report."),
}


def task(
    key,
    title,
    days,
    opt,
    pess,
    priority,
    status,
    who,
    skill,
    after=(),
    progress=0,
    actual=None,
    late=0,
    note="",
):
    return {
        "key": key,
        "title": title,
        "days": days,
        "opt": opt,
        "pess": pess,
        "priority": priority,
        "status": status,
        "who": who,
        "skill": skill,
        "after": list(after),
        "progress": progress,
        "actual": actual,
        "late": late,
        "note": note,
    }


PROJECTS = [
    # ------------------------------------------------------------------ v1.0
    {
        "name_en": "Tempo v1.0 - MVP build",
        "description_en": "First working version of the planning tool: projects, tasks, dependencies, "
        "critical path, bottlenecks, delay simulation and the report. Released as v1.0.",
        "name": "Tempo v1.0 - بناء النسخة الأولى",
        "description": "أول نسخة شغالة من أداة التخطيط: المشاريع والمهام والاعتماديات والمسار الحرج "
        "واختناقات الحمل ومحاكاة التأخير والتقرير. اتصدرت كـ v1.0.",
        "start": -63,
        "buffer": 2,
        "tasks": [
            task(
                "srs",
                "المتطلبات ووثيقة SRS",
                4,
                3,
                6,
                "High",
                "Completed",
                "john",
                "analysis",
                note="حالات الاستخدام والمتطلبات الوظيفية ومعايير القبول لكل ميزة.",
            ),
            task(
                "ui",
                "الوايرفريمز ومواصفات التصميم",
                6,
                5,
                9,
                "High",
                "Completed",
                "hussien",
                "design",
                ["srs"],
            ),
            task(
                "db",
                "مخطط قاعدة البيانات وإعداد SQLite",
                4,
                3,
                6,
                "High",
                "Completed",
                "aziz",
                "database",
                ["srs"],
            ),
            task("auth", "التسجيل والدخول والجلسات", 4, 3, 6, "High", "Completed", "john", "backend", ["db"]),
            task(
                "projects",
                "المشاريع: إنشاء وعرض وفتح",
                3,
                2,
                5,
                "High",
                "Completed",
                "hussien",
                "frontend",
                ["ui"],
            ),
            task(
                "tasks",
                "المهام: إضافة وتعديل وحذف والأولويات",
                5,
                4,
                8,
                "High",
                "Completed",
                "hussien",
                "frontend",
                ["projects"],
            ),
            task(
                "deps", "الاعتماديات مع فحص الدوران", 4, 3, 6, "High", "Completed", "john", "backend", ["db"]
            ),
            task(
                "cpm",
                "محرك CPM: ES وEF وLS وLF والفُسحة",
                5,
                4,
                8,
                "High",
                "Completed",
                "john",
                "backend",
                ["deps"],
                note="حساب أمامي وخلفي على مخطط المهام، وبعده المسار الحرج.",
            ),
            task(
                "bottleneck", "كشف اختناقات الحمل", 3, 2, 5, "Medium", "Completed", "john", "backend", ["cpm"]
            ),
            task(
                "simulator",
                "محاكي التأخير (ماذا لو)",
                3,
                2,
                5,
                "Medium",
                "Completed",
                "john",
                "backend",
                ["cpm"],
            ),
            task(
                "reassign",
                "اقتراحات إعادة التوزيع",
                3,
                2,
                5,
                "Medium",
                "Completed",
                "john",
                "analysis",
                ["bottleneck"],
            ),
            task(
                "reports",
                "صفحة التقرير وتصدير CSV",
                3,
                2,
                5,
                "Medium",
                "Completed",
                "hussien",
                "frontend",
                ["tasks", "simulator", "reassign"],
            ),
            task(
                "testing",
                "اختبار النسخة الأولى وإصلاح الأخطاء",
                4,
                3,
                6,
                "High",
                "Completed",
                "john",
                "testing",
                ["auth", "reports"],
                late=2,
            ),
            task(
                "release",
                "سير عمل Git وإصدار v1.0",
                2,
                1,
                3,
                "Medium",
                "Completed",
                "john",
                "deployment",
                ["testing"],
            ),
        ],
    },
    # -------------------------------------------------------------- v1.1 work
    {
        "name_en": "Tempo v1.1 - enhancements",
        "description_en": "The work after v1.0: real calendar dates, risk, the Monte Carlo forecast, "
        "the Gantt chart, the Arabic interface, the board and the team pages.",
        "name": "Tempo v1.1 - التحسينات",
        "description": "الشغل اللي بعد v1.0: تواريخ حقيقية على التقويم، المخاطرة، توقع مونت كارلو، "
        "مخطط Gantt، الواجهة العربية، اللوحة وصفحات الفريق.",
        "start": -19,
        "buffer": 0,
        "tasks": [
            task(
                "workdays",
                "أيام العمل والتواريخ الحقيقية",
                4,
                3,
                6,
                "High",
                "Completed",
                "john",
                "backend",
                note="كل مدة بتتحسب بأيام عمل، والجمعة والسبت بيتخطّوا.",
            ),
            task(
                "near",
                "المهام شبه الحرجة (فُسحة من 1 إلى 2)",
                2,
                1,
                4,
                "Medium",
                "Completed",
                "john",
                "backend",
                ["workdays"],
            ),
            task(
                "actual",
                "المدة الفعلية مقابل المخططة والتنبيه",
                3,
                2,
                6,
                "High",
                "In Progress",
                "john",
                "backend",
                ["workdays"],
                progress=60,
                actual=5,
                note="المدة المعدّلة بتعيد بناء التوقع من غير ما تلمس الخطة المحفوظة.",
            ),
            task(
                "montecarlo",
                "توقع مونت كارلو (1000 محاكاة)",
                4,
                3,
                8,
                "High",
                "In Progress",
                "john",
                "backend",
                ["workdays"],
                progress=35,
                actual=6,
                note="أفضل حالة ومتوقعة وأسوأ حالة لكل مهمة، والنتيجة بتقول فرصة الانتهاء في الموعد.",
            ),
            task(
                "risk",
                "درجة المخاطرة لكل مهمة",
                3,
                2,
                5,
                "Medium",
                "Blocked",
                "john",
                "backend",
                ["actual"],
                note="مستنية أرقام الفُسحة من مهمة التوقع.",
            ),
            task(
                "gantt",
                "خط زمني Gantt بالفُسحة والموعد النهائي",
                6,
                5,
                10,
                "High",
                "In Progress",
                "hussien",
                "frontend",
                ["near"],
                progress=20,
                actual=9,
            ),
            task(
                "i18n",
                "طبقة الواجهة العربية والإنجليزية",
                7,
                6,
                11,
                "High",
                "In Progress",
                "hussien",
                "frontend",
                ["near"],
                progress=20,
                note="ترجمة على الصفحة الجاهزة من خلال قاموس، واللغة محفوظة في الجلسة.",
            ),
            task(
                "board",
                "لوحة Kanban بالسحب والإفلات",
                5,
                4,
                8,
                "Medium",
                "To Do",
                "hussien",
                "frontend",
                ["gantt"],
            ),
            task("mytasks", "صفحة مهامي", 2, 1, 4, "Medium", "To Do", "hussien", "frontend", ["board"]),
            task(
                "team",
                "صفحة الفريق والأدوار وصلاحيات الوصول",
                4,
                3,
                7,
                "High",
                "In Progress",
                "john",
                "frontend",
                ["near"],
                progress=50,
            ),
            task(
                "profiles",
                "ملفات الأعضاء والمهارات",
                3,
                2,
                5,
                "Medium",
                "To Do",
                "hussien",
                "frontend",
                ["team"],
            ),
            task(
                "points", "نقاط الالتزام والاعتمادات", 4, 3, 7, "Medium", "To Do", "john", "backend", ["risk"]
            ),
            task(
                "mail",
                "إشعارات الإيميل وطابور الرسائل",
                5,
                4,
                9,
                "Medium",
                "To Do",
                "john",
                "backend",
                ["points"],
            ),
            task("notiflog", "صفحة سجل الإشعارات", 2, 1, 4, "Low", "To Do", "hussien", "frontend", ["mail"]),
            task(
                "login",
                "شاشات الدخول والتسجيل الجديدة",
                5,
                4,
                8,
                "High",
                "Completed",
                "hussien",
                "frontend",
                ["near"],
                progress=100,
                actual=7,
                late=2,
            ),
            task(
                "newtests",
                "اختبارات الميزات الجديدة",
                3,
                2,
                5,
                "High",
                "To Do",
                "john",
                "testing",
                ["gantt", "i18n", "login"],
            ),
            task(
                "migrations",
                "ترحيلات قاعدة البيانات للأعمدة الجديدة",
                3,
                2,
                5,
                "High",
                "In Progress",
                "aziz",
                "database",
                [],
                progress=40,
                note="إضافة أعمدة لقاعدة موجودة من غير ما تضيع صفوفها.",
            ),
            task(
                "erdiagram",
                "تحديث مخطط ER والجداول الجديدة",
                2,
                1,
                4,
                "Medium",
                "To Do",
                "aziz",
                "docs",
                ["migrations"],
                note="المخطط في docs/diagrams بيتحرك مع schema.sql.",
            ),
            task(
                "sqlindex",
                "فهرسة الاستعلامات البطيئة",
                3,
                2,
                5,
                "Medium",
                "To Do",
                "aziz",
                "database",
                ["migrations"],
                note="الصفحات البطيئة: الحمل والتوقع والتقرير.",
            ),
        ],
    },
    # ------------------------------------------------------- submission work
    {
        "name_en": "Tempo - final submission",
        "description_en": "Deployment, accessibility, the mobile layout, the documentation and the "
        "final submission for the course.",
        "name": "Tempo - التسليم النهائي",
        "description": "النشر، والوصول، وتخطيط الموبايل، والتوثيق، والتسليم النهائي للمادة.",
        "start": -12,
        "deadline_offset": 18,
        "tasks": [
            task(
                "deploy",
                "دليل النشر وإعداد البيئة",
                3,
                2,
                5,
                "High",
                "Completed",
                "john",
                "deployment",
                note="ملف requirements والمتغيرات البيئية وسر الإنتاج.",
            ),
            task(
                "a11y",
                "مراجعة الوصول: التسميات والتركيز والتباين",
                4,
                3,
                6,
                "High",
                "In Progress",
                "hussien",
                "frontend",
                ["deploy"],
                progress=40,
            ),
            task(
                "mobile",
                "تخطيط الموبايل وإصلاحات RTL",
                4,
                3,
                7,
                "High",
                "To Do",
                "hussien",
                "frontend",
                ["a11y"],
            ),
            task(
                "regression",
                "اختبارات الانحدار للتطبيق كله",
                3,
                2,
                5,
                "High",
                "In Progress",
                "john",
                "testing",
                ["deploy"],
                progress=30,
            ),
            task("manual", "دليل المستخدم بالصور", 3, 2, 5, "Medium", "To Do", "hussien", "docs", ["mobile"]),
            task(
                "finalreport",
                "التقرير النهائي والرسوم",
                4,
                3,
                6,
                "High",
                "To Do",
                "john",
                "docs",
                ["regression", "manual"],
            ),
            task(
                "demo",
                "سيناريو العرض والتدريب على المناقشة",
                2,
                1,
                3,
                "Medium",
                "To Do",
                "john",
                "docs",
                ["finalreport"],
            ),
        ],
    },
]


def plan_of(tasks):
    """Task key -> (duration, predecessors as keys), in the order the tasks are listed."""
    keys = [t["key"] for t in tasks]
    if len(set(keys)) != len(keys):
        raise SystemExit("two sample tasks share a key")
    index = {t["key"]: i for i, t in enumerate(tasks)}
    durations = {i: t["days"] for i, t in enumerate(tasks)}
    deps = []
    for i, t in enumerate(tasks):
        for before in t["after"]:
            deps.append((index[before], i))
    return durations, deps


def ensure_people(db):
    """Keep the three accounts, and put their password back to demo1234."""
    pw = generate_password_hash("demo1234")
    ids = {}
    for key, name, email in PEOPLE:
        row = db.execute("SELECT id FROM users WHERE email = ?", (email,)).fetchone()
        if row is None:
            ids[key] = db.execute(
                "INSERT INTO users (name, email, password_hash) VALUES (?, ?, ?)", (name, email, pw)
            ).lastrowid
        else:
            db.execute("UPDATE users SET name = ?, password_hash = ? WHERE id = ?", (name, pw, row["id"]))
            ids[key] = row["id"]
    db.commit()
    return ids


def wipe_projects(db):
    db.execute("DELETE FROM projects")  # members, tasks, links and the rest follow the cascade
    db.execute("DELETE FROM email_log")
    for table in (
        "projects",
        "tasks",
        "dependencies",
        "members",
        "member_skills",
        "reviews",
        "score_events",
        "deductions",
        "email_log",
    ):
        db.execute("DELETE FROM sqlite_sequence WHERE name = ?", (table,))  # ids start at 1 again
    db.commit()


def add_project(db, ids, spec):
    start = next_workday(date.today() + timedelta(days=spec["start"]), parse_weekend(WEEKEND))
    durations, deps = plan_of(spec["tasks"])
    planned = cpm.compute_schedule(durations, deps)["duration"]
    if spec.get("deadline_offset") is not None:
        deadline = workday_date(date.today(), spec["deadline_offset"], parse_weekend(WEEKEND))
    else:
        deadline = workday_date(start, planned + spec["buffer"] - 1, parse_weekend(WEEKEND))

    values, error = views.project_values(
        {
            "name": spec["name"],
            "description": spec["description"],
            "start_date": start.isoformat(),
            "deadline": deadline.isoformat(),
            "weekend": WEEKEND,
        }
    )
    if error:
        raise SystemExit(f"{spec['name']}: {error}")
    pid = db.execute(
        "INSERT INTO projects (name, name_ar, description, description_ar, start_date, deadline, weekend, owner_id) "
        "VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
        (
            spec["name_en"],
            values["name"],
            spec["description_en"],
            values["description"],
            values["start_date"],
            values["deadline"],
            values["weekend"],
            ids["john"],
        ),
    ).lastrowid

    for key, (role, limit, job, duties, job_en, duties_en) in TEAM.items():
        db.execute(
            "INSERT INTO members (project_id, user_id, role, workload_limit, job_title, duties, "
            "job_title_ar, duties_ar) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (pid, ids[key], role, limit, job_en, duties_en, job, duties),
        )
    for key, skills in SKILLS.items():
        for skill, level in skills:
            db.execute(
                "INSERT INTO member_skills (project_id, user_id, skill, level) VALUES (?, ?, ?, ?)",
                (pid, ids[key], skill, level),
            )

    member_ids = set(ids.values())
    tid = {}
    for t in spec["tasks"]:
        form = {
            "title": t["title"],
            "description": t["note"],
            "duration": str(t["days"]),
            "optimistic": str(t["opt"]),
            "pessimistic": str(t["pess"]),
            "priority": t["priority"],
            "status": t["status"],
            "assignee_id": str(ids[t["who"]]),
            "progress": str(t["progress"]),
            "skill": t["skill"],
            "actual_duration": str(t["actual"]) if t["actual"] else "",
        }
        fields, error = views.parse_task_form(form, member_ids)
        if error:
            raise SystemExit(f"{spec['name']} / {t['title']}: {error}")
        title_en, note_en = EN.get(t["key"], (t["title"], t["note"]))
        tid[t["key"]] = db.execute(
            "INSERT INTO tasks (project_id, title, title_ar, description, description_ar, duration, "
            "optimistic, pessimistic, priority, status, assignee_id, progress, actual_duration, skill) "
            "VALUES (:pid, :title_en, :title_ar, :description_en, :description_ar, :duration, :optimistic, "
            ":pessimistic, :priority, :status, :assignee_id, :progress, :actual_duration, :skill)",
            dict(
                fields,
                pid=pid,
                title_en=title_en,
                title_ar=fields["title"],
                description_en=note_en,
                description_ar=fields["description"],
            ),
        ).lastrowid

    links = []
    for t in spec["tasks"]:
        for before in t["after"]:
            loop = cpm.would_create_cycle(links, tid[before], tid[t["key"]])
            if loop:
                raise SystemExit(f"{spec['name']}: {t['title']} would close a dependency loop")
            db.execute(
                "INSERT INTO dependencies (project_id, predecessor_id, successor_id) VALUES (?, ?, ?)",
                (pid, tid[before], tid[t["key"]]),
            )
            links.append((tid[before], tid[t["key"]]))

    # Finished work gets the date it really finished, taken from the plan it was built on.
    schedule = cpm.compute_schedule({tid[t["key"]]: t["days"] for t in spec["tasks"]}, links)
    weekend = parse_weekend(WEEKEND)
    for t in spec["tasks"]:
        if t["status"] == "Completed":
            done = workday_date(start, schedule["tasks"][tid[t["key"]]]["ef"] - 1 + t["late"], weekend)
            db.execute("UPDATE tasks SET completed_at = ? WHERE id = ?", (done.isoformat(), tid[t["key"]]))
    db.commit()
    return pid


def main():
    parser = argparse.ArgumentParser(description="Load the Tempo sample data (the build of Tempo itself).")
    parser.add_argument(
        "--keep", action="store_true", help="do not delete the projects that are already saved"
    )
    parser.add_argument("--reset", action="store_true", help="delete the SQLite database first, then load")
    args = parser.parse_args()

    if os.environ.get("TEMPO_MYSQL_HOST"):
        raise SystemExit("This script only resets the SQLite database. Unset TEMPO_MYSQL_HOST to use it.")

    if args.reset:
        here = os.path.dirname(os.path.abspath(__file__))
        for name in ("tempo.sqlite", "flowguard.sqlite"):
            path = os.path.join(here, "instance", name)
            if os.path.exists(path):
                os.remove(path)

    app = create_app()
    with app.app_context():
        db = get_db()
        ids = ensure_people(db)
        if not args.keep:
            wipe_projects(db)
        for spec in PROJECTS:
            pid = add_project(db, ids, spec)
            print(f"  {spec['name']}: project {pid}, {len(spec['tasks'])} tasks")
        print(
            "\nDone. Sign in with demo@tempo.dev / demo1234 "
            "(hussien@tempo.dev and aziz@tempo.dev use the same password)."
        )


if __name__ == "__main__":
    main()
