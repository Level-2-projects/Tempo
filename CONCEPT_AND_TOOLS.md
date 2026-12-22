# Tempo – Concept and Tools

## 1. Project Concept
Tempo is a lightweight project planning, schedule-risk analysis, and workload monitoring system for small teams. It plans the work, follows it while it is running, and warns the team before a delay reaches the deadline. Every page exists in Arabic and in English, and the reader switches between them with one control.

## 2. Problem
Teams often lose time because tasks are not clearly organized, dependencies are overlooked, team members become overloaded, and the impact of a delayed task is not immediately visible. A delay in one critical task may cascade through dependent tasks and push back the final delivery date.

A spreadsheet holds the list of tasks but not the chain between them, so nobody notices that one task carries the whole deadline. A manager and a team member also need different things from the same plan: the manager needs the forecast and the bottlenecks, the member needs their own tasks and a way to report progress. On a team that reads two languages, a plan that exists in one language is only half usable.

## 3. Solution
Tempo lets a team:
- Sign in, create a project with a start date, a deadline and the days off, and break it into tasks with durations, priorities, assignees and skills.
- Define dependencies between tasks with automatic cycle detection, and see the workflow as a graph.
- Calculate the Critical Path using the Critical Path Method (CPM), and flag the tasks that are one small delay away from becoming critical.
- Turn working-day numbers into real calendar dates that skip the project's days off.
- Forecast the finish with 1,000 simulated runs, giving the chance of finishing on time and the range the finish is likely to fall in.
- Detect workload bottlenecks when a member carries more work at once than their limit.
- Simulate a hypothetical delay, on one task or on three at the same time, and compare the expected finish before and after it. The saved plan is never changed.
- Review advisory task-reassignment recommendations and hand late work to another member, ranked by skill, commitment points and free time.
- Follow the work itself on a board and on a personal My tasks page, and submit finished work for review against the acceptance criteria the manager wrote.
- Generate a consolidated project status report, printable or as CSV.
- Email each member their progress and deadline warnings, and send the manager a daily summary, in the language the team chose.

The interface exists in Arabic and in English. One control in the header switches the language, the layout mirrors to right-to-left, dates and day counts are written the way each language writes them, and the stored project, task and member text keeps an Arabic version next to the English one.

## 4. Target Audience
- University student teams working on course or graduation projects.
- Small teams coordinating short-term projects.
- Team leaders who need a clear view of task dependencies, workload bottlenecks, and schedule risks.
- Teams that work in Arabic and English at the same time, where the plan has to be readable to both.

## 5. Core Technical Idea
The project represents tasks and dependencies as a Directed Acyclic Graph (DAG). CPM is used to calculate:
- **ES:** Earliest Start
- **EF:** Earliest Finish
- **LS:** Latest Start
- **LF:** Latest Finish
- **Slack / Float:** Allowable delay (`LS - ES` or `LF - EF`) without delaying the project

Tasks with zero total slack (`Slack == 0`) are **critical**. Tasks with a slack of 1 or 2 days are **near-critical**: they are the first ones to watch, because one small slip puts them on the critical path.

The finish date is not a single number. Each task can carry a best case and a worst case next to its expected duration (empty means 20% faster to 50% slower), and a Monte Carlo simulation draws a duration for every task 1,000 times, runs the forward pass each time, and reports the spread: the P50, P80 and P90 finish, the share of runs that meet the deadline, and the share of runs in which each task sat on the longest chain. That last figure says which tasks really decide the finish.

A member's load is the most work they carry on any single day, not the sum of everything they own: two tasks that run one after the other never add up, two that overlap do. That peak is compared with the workload limit set on the membership, per project.

A delay simulation temporarily adjusts one or more task durations, recalculates the CPM schedule in memory, and compares the simulated completion time with the original baseline. It also reports whether the delay was absorbed by slack, which tasks became critical, and how far the new finish sits past the deadline. The saved project plan remains unchanged.

## 6. Bilingual Interface and Data
The application is written in English, and Arabic is a complete second language rather than a partial skin. Four pieces make that work, three of them in `app/i18n.py` and the fourth in `app/analysis.py`:

- `translate_html()` rewrites the finished page on the way out (text, titles, placeholders, aria-labels), so the templates stay in one language and a string that is missing from the dictionary simply stays English. A template marks user data with the `|raw` filter, so a task called "Save" is never rewritten into Arabic.
- `t()` builds a sentence in Python, for flash messages, the CSV export and the error pages, where the data sits inside the sentence and the word order has to change with it.
- `fmt_date()` / `fmt_short()` / `date_range()` / `fmt_datetime()` print dates the way each language writes them, and `days_plain()` / `days_work()` pick the right Arabic plural (يوم عمل واحد, يومين عمل, 4 أيام عمل). Numbers stay in Latin digits in both languages, so a percentage never looks different from the number next to it.
- `pick()` / `localize()` in `app/analysis.py` read the Arabic twin of a field when the page is Arabic: `projects.name_ar`, `description_ar`, `tasks.title_ar`, `description_ar`, `members.job_title_ar`, `duties_ar`. The Arabic column is optional, so an older database or a missing value falls back to the English text instead of failing.

The chosen language lives in the session, is kept across sign-in and sign-out, and is set by one link in the header (`/lang/ar` or `/lang/en`) that returns the reader to the page they were on. The page then renders with `dir="rtl"`, the stylesheet mirrors the layout, and the Gantt, the dependency graph and their tooltips are labelled in the same language, because the chart labels come from Python. Emails follow `TEMPO_MAIL_LANG` and use the same date formatting.

## 7. Technology Stack

| Layer | Technology | Used for |
|---|---|---|
| Language | Python 3.10+ | Application, scheduling, forecast and email logic |
| Web framework | Flask 3 | Routes, sessions, server-rendered pages, CSRF token on every form, blueprint per area (`auth`, `views`, `planner`, `reviews`) |
| Templates | Jinja2 | One template per page on a shared `base.html`, macros for task fields and status badges |
| Database | SQLite (default) | `instance/tempo.sqlite`, created and migrated on first start |
| Database (optional) | MySQL 8 / MariaDB | The same code runs on MySQL when `TEMPO_MYSQL_HOST` is set; `PyMySQL` is the driver, `cryptography` covers MySQL 8 password login, and `app/mysql_compat.py` translates the SQLite SQL |
| Front end | HTML5 + CSS3 | Layout and design tokens in `app/static/style.css`, one stylesheet for both directions |
| Client-side behavior | JavaScript, no framework | `charts.js` draws the Gantt and the dependency graph as plain SVG, `board.js` handles drag and drop, `motion.js` the page motion |
| Type | Manrope, Cairo | Latin and Arabic text, from Google Fonts |
| Passwords | Werkzeug `generate_password_hash` / `check_password_hash` | Salted scrypt hashes, never the password itself |
| Email | Python `smtplib` and `email.message` | Outbox in the `email_log` table, dedupe key per message, status per row |
| Optional AI | Google Gemini API (`GEMINI_API_KEY`) | Suggested task list from a project description, answers on the advisor page, and a first pass over submitted work; every one of them has a rule-based path that works without a key |
| File reading | `pypdf` | Text of an uploaded PDF for the work review |
| Testing | pytest, pytest-cov | `tests/`, unit tests for the services plus route tests, on a throwaway SQLite file and optionally on MySQL |
| Lint | ruff | Style and clean-code rules, configured in `pyproject.toml` |
| Diagrams | PlantUML | Sources in `docs/diagrams/*.puml`, rendered PNG next to each one |
| Design | Figma | Prototype and screen exports in `docs/ui-ux/` |
| Version control | Git + GitHub | Branches, pull requests, issues, project board |

The scheduling, forecast, workload and performance code in `app/services/` uses only the standard library (`math`, `random`, `datetime`), so each function runs without Flask and without a database and is tested on its own. GitHub links and the Gemini calls use `urllib` from the standard library.

## 8. Development Tools
- **Visual Studio Code:** Code editing.
- **Git & GitHub:** Version control, issue tracking, and collaboration.
- **Figma:** Interface design and interactive prototyping.
- **PlantUML and Mermaid:** Diagrams, from source files kept with the documentation.
- **pytest and ruff:** Tests and lint before a pull request.
- **Task Scheduler (Windows) or cron:** Runs `python notify.py` once a day to prepare and send the daily alerts.

## 9. Delivered Scope
1. Registration and sign-in, with hashed passwords, a CSRF token on every form and a language that survives the session.
2. Projects with a start date, a deadline, days off and a per-project membership, plus tasks with expected, best and worst duration, priority, status, assignee, skill, progress and revised duration.
3. Dependencies with cycle and self-reference validation, a dependency list, and a graph drawn from the same data.
4. CPM schedule with ES, EF, LS, LF and slack, critical and near-critical flags, a Gantt timeline with slack bars and a deadline marker, and real calendar dates.
5. Forecast from 1,000 simulated runs: on-time chance, P50/P80/P90 finish, a histogram, and the tasks that most often decide the finish.
6. Workload bottlenecks from peak concurrent work against a per-project limit, with rebalance suggestions that never move a critical task.
7. What-if simulation for up to three delays at once, with absorbed delays, newly critical tasks and the gap to the deadline reported separately.
8. Kanban board with drag and drop, a personal My tasks page with quick status and progress actions, and a work review against acceptance criteria, from a public repository link or an uploaded file.
9. Team page with job title, duties, skills rated 1 to 5, a backup person, per-member access switches, commitment points that only count after the manager approves them, late work hand-over, and salary deductions recorded by the manager only.
10. Status report, printable or exported as CSV with formula cells neutralized, and email notifications with an outbox, a log and no repeats.
11. Arabic and English interface, right-to-left layout, bilingual stored text, and Arabic or English emails.
