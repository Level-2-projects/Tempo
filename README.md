# Tempo

**Smart Project Planning and Delay Prevention System**

Tempo helps small project teams plan work, understand task dependencies, identify schedule-critical tasks and workload bottlenecks, simulate the impact of delays, and generate actionable project status reports.

## Project Documents
- [Concept and Tools](CONCEPT_AND_TOOLS.md)
- [Requirements: roles, stories, acceptance criteria, NFRs, MVP](docs/requirements.md)
- [Design principles and patterns (Lab 5)](docs/DESIGN_PATTERNS.md)
- [Use case, class, ER, sequence and state diagrams](docs/designs/DESIGN_DIAGRAMS.md) (`docs/diagrams/*.puml`)
- [Project Development Plan](docs/PROJECT_PLAN.md)
- [Software Design Diagrams](docs/designs/DESIGN_DIAGRAMS.md)
- [UI/UX Design Specification](docs/ui-ux/UI_UX.md)
- [UI/UX Wireframes](WIREFRAMES.md)
- [Figma Prototype Link](docs/ui-ux/FIGMA_LINK.md)
- [Testing Plan](docs/TESTING.md)
- [Enhancements (EPIC-05)](docs/ENHANCEMENTS.md)
- [Git Workflow](docs/GIT_WORKFLOW.md)
- [Suggested GitHub Issues](docs/SUGGESTED_ISSUES.md)
- [Issues ready to create / close](docs/issues/ISSUES_TO_CREATE.md)
- [Figma Spec](docs/ui-ux/FIGMA_SPEC.md)

## Main Features
1. User authentication and project management (`US-01`, `US-02`).
2. Create, edit, delete, and assign tasks with durations, priorities, and statuses (`US-03` – `US-05`).
3. Define task dependencies with circular-dependency validation and visualize the dependency graph (`US-06`, `US-07`).
4. Calculate the Critical Path (`ES`, `EF`, `LS`, `LF`, `Slack`) using the Critical Path Method (CPM) (`US-08`).
5. Detect overloaded team members and schedule bottlenecks (`US-09`).
6. Simulate task delays without overwriting the baseline plan and compare original vs. simulated finish dates (`US-10`).
7. Provide advisory task-reassignment recommendations and generate project status reports (`US-11`, `US-12`).

## Proposed MVP Technology
- **Backend:** Python + Flask
- **Database:** SQLite by default (`instance/tempo.sqlite`), MySQL when `TEMPO_MYSQL_HOST` is set
- **Frontend:** HTML5, CSS3, JavaScript
- **Diagrams:** PlantUML sources in `docs/diagrams/`, rendered PNG next to each one
- **UI/UX:** Figma
- **Testing:** `pytest`

## Enhancements (EPIC-05)
Beyond the MVP, Tempo adds an **early-warning layer** (details in [docs/ENHANCEMENTS.md](docs/ENHANCEMENTS.md)):
1. **Gantt timeline** next to the dependency graph, with slack bars, progress and a deadline marker (`US-13`).
2. **Real calendar dates** that skip days off (Fri/Sat or Sat/Sun) (`US-14`).
3. **Near-critical tasks**: slack of 1 to 2 days is flagged before it becomes critical (`US-15`).
4. **Actual vs planned**: a task's revised duration updates the forecast and raises a warning (`US-16`).
5. **Success chance**: 1,000 simulated runs using best/expected/worst estimates give "70% chance to finish on time" (`US-17`).
6. **Risk score** per task, CSV export and a printable report (`US-18`).

## Extra Features (beyond the MVP)
1. **Arabic / English interface**: switch language from any page (`app/i18n.py`). Arabic is a complete second language, not a partial skin: every page, label, button, table header, badge, empty state, flash message, validation error, chart axis and tooltip, page title, error page and email is Arabic, dates print as `الثلاثاء 22 ديسمبر 2026`, day counts follow Arabic grammar (`يوم عمل واحد`, `يومين عمل`, `4 أيام عمل`, `11 يوم عمل`), and the layout mirrors to right-to-left. The product name, account emails and the technical words the team actually says in English (Gantt, CPM, CSV, ES/EF/LS/LF, backend) stay as they are.
2. **Kanban board**: drag and drop tasks between statuses (`app/static/board.js`).
3. **My Tasks**: each member sees their own tasks and quickly updates status, progress and revised days.
4. **Team page**: add teammates and set a workload limit per project (stored on the membership, not the user).
5. **Register / join flow** and subtle motion effects (`app/static/motion.js`).
6. **Roles and access**: the manager has full access; for each member the manager switches on or off: seeing the whole project, seeing What-if/Report, and managing tasks. Everyone always sees and updates their own tasks.
7. **Member profiles and skills**: job title, exact duties, skills with a 1 to 5 level (set by the manager), and a backup person (chosen by the manager or suggested from matching skills).
8. **Commitment points**: late work and on-time work create *suggested* point changes (100 is the start, 0 to 100). They count only after the manager approves or edits them (`app/services/performance.py`, Performance page).
9. **Late work hand-over**: for each overdue task Tempo ranks who can take it by skill, commitment points and free time. The new owner gets a fresh due date so they are not blamed for the delay.
10. **Board help**: the Kanban board explains itself, and cards show due dates and a Late tag.
11. **Email notifications** (`app/mail_queue.py`, `app/services/notify.py`): each member gets a daily progress email and a warning 2 days, 1 day and on the day a task is due; a late-task email; an email when a task is assigned or handed over; and an email when the manager approves a points change. Members can turn their own emails off.
12. **Manager summary and client-deadline alert**: a daily email with progress, forecast vs plan, late and due-soon tasks (with a suggested person to hand each late task to), people over capacity, and approvals waiting. A separate alert fires when the forecast passes the client deadline.
13. **Salary deductions are the manager's decision**: the manager writes the amount, confirms it, and only then the member is emailed. Tempo never calculates or applies a deduction. Deductions can be cancelled and are visible only to the manager and the person concerned.
14. **Email log** (Notifications page): every email, its status, and a "Send alerts now" button. Without SMTP the emails wait in the log and go out when it is set up. Nothing is ever sent twice.

## Run it
```bash
python -m venv .venv && source .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python seed.py        # sample data: demo@tempo.dev / demo1234
python run.py         # open http://127.0.0.1:5000  (debug is off; see below)
pytest                # or: python run_tests.py
```

## Sample data
`seed.py` fills the app with the real work breakdown of building Tempo itself, in three projects:
v1.0 (the MVP, finished), v1.1 (the enhancements, mid-flight and running late) and the final
submission. Every task is assigned to John, Hussein or Abdelaziz, with dependencies, revised
durations and progress that make the critical path, the bottleneck, the forecast and the
what-if page show real numbers. Dates are worked out from the day you run it.

```bash
python seed.py            # delete the saved projects and load the sample set
python seed.py --keep     # add the sample set and keep what is already there
python seed.py --reset    # delete instance/tempo.sqlite first, then load
```
Sign in with `demo@tempo.dev` / `demo1234`; `hussien@tempo.dev` and `aziz@tempo.dev` use the
same password. The script only touches SQLite, and it refuses to run when `TEMPO_MYSQL_HOST` is set.

## Settings (environment variables)
| Variable | Meaning |
|---|---|
| `TEMPO_ENV=production` | Production mode: the app refuses to start without `TEMPO_SECRET` |
| `TEMPO_SECRET` | Secret key for sessions (use a long random value) |
| `TEMPO_DEBUG=1` | Turn Flask debug mode on (development only; off by default) |
| `TEMPO_SMTP_HOST` | Mail server, e.g. `smtp.gmail.com` (emails stay in the log until it is set) |
| `TEMPO_SMTP_PORT` | Default `587` |
| `TEMPO_SMTP_USER` | The sender mailbox login |
| `TEMPO_SMTP_PASSWORD` | For Gmail: an App Password (never commit it) |
| `TEMPO_SMTP_FROM` | Optional; defaults to the user |
| `TEMPO_SMTP_SECURITY` | `starttls` (default), `ssl` or `none` |
| `TEMPO_MAIL_LANG` | `ar` (default) or `en`: the language of the emails |

Run `python notify.py` once a day (Windows Task Scheduler or cron) to prepare and send the daily alerts and summaries. It is safe to run more often.

Without `TEMPO_MYSQL_HOST` the database is the file `instance/tempo.sqlite` (an older `instance/flowguard.sqlite` is still used if it exists). With it, Tempo uses MySQL (see below). All POST forms are protected with a CSRF token.

## Run it on MySQL
Tempo uses MySQL whenever `TEMPO_MYSQL_HOST` is set, and SQLite otherwise. The tables are created on first start, and the database itself is created too if the MySQL user is allowed to.

| Variable | Meaning |
|---|---|
| `TEMPO_MYSQL_HOST` | Server address, e.g. `127.0.0.1`. Setting it switches Tempo to MySQL |
| `TEMPO_MYSQL_PORT` | Default `3306` |
| `TEMPO_MYSQL_USER` | Default `root` |
| `TEMPO_MYSQL_PASSWORD` | Default empty |
| `TEMPO_MYSQL_DB` | Database name, default `tempo` (letters, digits and `_` only) |

```bash
# Linux / macOS                          # Windows PowerShell
export TEMPO_MYSQL_HOST=127.0.0.1        $env:TEMPO_MYSQL_HOST = "127.0.0.1"
export TEMPO_MYSQL_USER=tempo            $env:TEMPO_MYSQL_USER = "tempo"
export TEMPO_MYSQL_PASSWORD=secret       $env:TEMPO_MYSQL_PASSWORD = "secret"
python seed.py     # sample data (SQLite only; it stops when MySQL is configured)
python run.py
```

Already have data in the old SQLite file? Copy it once into an **empty** MySQL database: `python migrate_to_mysql.py` (it stops if MySQL already has users).

How it works: the code still writes SQLite-style SQL, and `app/mysql_compat.py` translates it for MySQL (placeholders, `INSERT OR IGNORE`, column types, foreign keys).

**Tests on MySQL.** `pytest` uses a throwaway SQLite file by default. To run the same tests on MySQL set `TEMPO_MYSQL_TEST=1` and point `TEMPO_MYSQL_DB` at a database whose name contains `test` (for example `tempo_test`): the database is **dropped before every test**, and Tempo refuses any other name so real data is never erased.

## The Arabic layer

Three pieces, all in `app/i18n.py`:

- `tr()` and `translate_html()` rewrite the finished page on the way out, so the templates stay in English and any string missing from the dictionary simply stays English (nothing crashes, nothing disappears). A template marks user data with `|raw` so a task called "Save" is never rewritten into Arabic.
- `t()` builds a sentence in Python - flash messages, the CSV export, the error pages - where the data sits inside the sentence and the word order changes with the language.
- `fmt_date()` / `fmt_short()` / `fmt_drange()` / `fmt_datetime()` print dates the way each language writes them, and `days_plain()` / `days_work()` pick the right Arabic plural.

Charts get their labels from Python through the chart data, so the Gantt axis, its tooltips and the deadline marker are Arabic too. Emails are written in `app/services/notify.py` in both languages and use the same date formatting.

## Current Status
The Flask application implements `EPIC-01` to `EPIC-05` and is covered by automated tests (`tests/`). Remaining work is tracked in GitHub Issues.

## Team and who owns what
- **John Youssef** — project manager: back-end logic, CPM and the forecast, requirements, release.
- **Hussien Antar** — UI/UX: templates, the design system, the Arabic layout and accessibility.
- **Abdelaziz Kholif** — database: the SQL, `schema.sql`, migrations, and the ER and class diagrams.

Each person owns one part of the tree and pushes it on their own branch through a reviewed pull
request; [CONTRIBUTING.md](CONTRIBUTING.md) has the exact paths per person, the branch names and the
commit-message format. In short: **Hussien** owns `app/templates/` and `app/static/`,
**Abdelaziz** owns `app/schema.sql`, `app/mysql_compat.py` and `docs/diagrams/data/`, **John** owns
`app/services/`, the routes, the tests and the requirements documents.

## Where each deliverable lives

| Deliverable | Path |
|---|---|
| Requirements: roles, 12 stories, acceptance criteria, NFRs, MVP | `docs/requirements.md` |
| The same 12 stories as issue texts (title, labels, Gherkin, DoD) | `docs/issues/lab2/US-01.md` … `US-12.md` |
| Design principles and patterns, each with the problem it solves | `docs/DESIGN_PATTERNS.md` |
| Who owns which part of the tree, and how to branch and open a pull request | `CONTRIBUTING.md` |
| Diagrams, by owner | `docs/diagrams/interface/` (Hussien), `docs/diagrams/data/` (Abdelaziz), `docs/diagrams/behaviour/` (John) — a `.puml` source with its `.png` beside it |
| How to read the diagrams and what each one traces to | `docs/designs/DESIGN_DIAGRAMS.md` |
| Test plan, test cases and the current results | `docs/TESTING.md` |
| Git workflow: branches, commit messages, pull requests | `docs/GIT_WORKFLOW.md` |

The diagrams are PlantUML. To re-render after editing a `.puml` file:

```bash
java -jar plantuml.jar -tpng docs/diagrams/behaviour/*.puml docs/diagrams/data/*.puml docs/diagrams/interface/*.puml
```

## The database

There is no database file in the repository, and there should not be one: the schema and the data are
both reproducible from source.

- `app/schema.sql` creates all 11 tables (users, projects, members, member_skills, tasks,
  task_criteria, dependencies, reviews, score_events, deductions, email_log). The app runs it on first
  start, so an empty folder becomes a working database.
- `app/db.py` holds the `MIGRATIONS` list: a column added after the first release is added to an older
  database on start-up, without touching its rows.
- `python seed.py --reset` deletes `instance/tempo.sqlite` and loads the sample team, the three
  projects and their 37 tasks in both languages.

`instance/` is in `.gitignore`. Every environment variable that holds a secret (SMTP password, MySQL
password, `TEMPO_SECRET`, `GEMINI_API_KEY`) is read at run time and is never written to a file.

## Project Structure

```text
Tempo/
├── run.py  seed.py  run_tests.py  notify.py  migrate_to_mysql.py
├── requirements.txt  pyproject.toml  .pre-commit-config.yaml  .gitignore
├── app/
│   ├── __init__.py            # create_app: config, database, CSRF, error pages
│   ├── constants.py           # statuses, priorities and every named number
│   ├── analysis.py            # the schedule analysis: load, CPM, dates, forecast, chart
│   ├── forms.py               # form validation, away from the routes
│   ├── views.py  planner.py  reviews.py  auth.py
│   ├── db.py  schema.sql      # connection, schema, migrations
│   ├── mysql_compat.py        # Adapter: the same SQL on MySQL
│   ├── i18n.py  mail_queue.py
│   ├── services/              # cpm, workdays, bottleneck, simulation, montecarlo,
│   │                          # risk, reassign, performance, notify, mailer, review, ai
│   ├── templates/             # Jinja pages (Hussien)
│   └── static/                # style.css, charts.js, board.js, motion.js (Hussien)
├── tests/                     # test_cpm, test_app, test_regressions, test_reviews, test_planner
├── README.md  CONTRIBUTING.md  CONCEPT_AND_TOOLS.md  WIREFRAMES.md
└── docs/
    ├── requirements.md        # roles, 12 stories, Gherkin, NFRs, MVP
    ├── DESIGN_PATTERNS.md     # each pattern and the problem it solves
    ├── diagrams/
    │   ├── interface/         # use case (Hussien)
    │   ├── data/              # ER (Abdelaziz)
    │   └── behaviour/         # class, architecture, 5 sequences, state (John)
    ├── designs/DESIGN_DIAGRAMS.md
    ├── issues/lab2/           # the 12 issue texts, ready to paste
    ├── TESTING.md  GIT_WORKFLOW.md  PROJECT_PLAN.md  ENHANCEMENTS.md
    └── ui-ux/
```
