# Tempo — Design Principles and Patterns

Lab 5 rule: **justify every pattern by the problem it solves, not by its name.**
This file lists the patterns that are really in the code, where they are, and which ones are deliberately *not* used and why.

## 1. Patterns that are in the code

### Adapter — `app/mysql_compat.py`

**The problem.** Tempo writes SQLite SQL (62 `db.execute` calls in `views.py` alone). The course also wants it to run on MySQL. Rewriting every query for MySQL would mean touching all of them and risking a silent change in behaviour.

**The solution.** One adapter object presents the `sqlite3` interface over `pymysql`:

| Element | Line | What it adapts |
|---|---|---|
| `translate(sql, params)` | `mysql_compat.py:37` | rewrites `INSERT OR IGNORE`, `INSERT OR REPLACE`, placeholders |
| `class Row(dict)` | `mysql_compat.py:12` | a row that can be read by name or by position, like `sqlite3.Row` |
| `class Result` | `mysql_compat.py:21` | `fetchone()` / `fetchall()` / iteration like a SQLite cursor |
| `class Connection` | `mysql_compat.py:74` | `execute`, `executescript`, `commit`, `rollback`, `close` |
| `execute()` | `mysql_compat.py:93` | also translates `PRAGMA table_info` and `ALTER TABLE` |
| error mapping | `mysql_compat.py:103` | `pymysql.IntegrityError` becomes `sqlite3.IntegrityError` |

**What it buys.** The whole application, including the tests, keeps writing one dialect. Switching database is an environment variable (`TEMPO_MYSQL_HOST`), not a code change. `db.get_db()` (`db.py:9-17`) is the single place that decides which connection is built.

### Factory — `create_app(config)` in `app/__init__.py:13`

**The problem.** The tests need a throwaway database, no CSRF and no debug toolbar; production needs the real file, CSRF on and a mandatory secret. If the app were a module-level singleton, every test would share one database.

**The solution.** A factory function builds a configured application object:

```python
# app/__init__.py:13
def create_app(test_config=None):
```

The tests use it directly: `create_app({"TESTING": True, "CSRF_ENABLED": False, "DATABASE": ...})` (`tests/test_app.py:9-10`). This is the pattern Flask calls the *application factory*; it is the Factory pattern applied to the app object.

**What it buys.** Every test gets a clean application and a clean database (`tests/conftest.py`), and two configurations can exist in one process.

### Facade — `analyze(project)` and `page(template, project)` in `app/views.py:90` and `:199`

**The problem.** Eight pages (overview, tasks, board, team, schedule, what-if, report, member profile) all need the same thing: six queries plus CPM, calendar dates, workload, risk, Monte Carlo and reassignment advice. Without one entry point, each route repeats that sequence and they drift apart.

**The solution.** `analyze()` gathers the data and calls the services in a fixed order; `page()` renders a template with that result as `a`.

**What it buys.** One definition of "the current state of the project". A change in the schedule model happens in one place.

**The cost (honest).** That single function is now 107 lines and does seven jobs — the reason it is the first item on the refactoring list. The pattern is right; the size is not.

### Dependency injection (the useful half of DIP) — `app/mail_queue.py:19` and `:55`

**The problem.** E-mail and the database are the two things that make tests slow and flaky. If `enqueue` opened its own connection and `deliver_pending` called `smtplib` directly, no test could run the notification logic.

**The solution.** Both collaborators arrive as parameters:

```python
def enqueue(db, project_id, user_id, kind, subject, body, key=None, force=False):   # mail_queue.py:19
...
(sender or mailer.smtp_send)(r["to_email"], r["subject"], r["body"])                # mail_queue.py:55
```

**What it buys.** The whole notification path is tested without a network or a mailbox (`tests/test_app.py:433`, `:443`).

**Where it stops.** The routes still call `get_db()` themselves instead of receiving it, so the controller is not injectable. That is the DIP gap, and it is recorded in the audit rather than hidden.

## 2. Patterns that are deliberately **not** used

### Strategy — not used, and not needed yet

The pattern is a family of interchangeable algorithms behind one interface. Tempo has **one** scoring rule (`risk.score_tasks`, `risk.py:5-31`) and **one** label rule (`performance.rating_label`, `performance.py:69`). There is no second implementation to swap in, so an interface plus three classes would be structure without a reason.

If a second policy is ever needed (for example a client who scores risk differently), the place is `risk.py`: `score_tasks` would become a `RiskPolicy` with `CriticalFirstPolicy` and `BalancedPolicy`, and `analyze()` would pick one. Until then the honest answer is: not applicable.

### Observer — not used, and the current shape is better

The pattern needs a subject that keeps a list of subscribers and notifies them when it changes. Tempo has no such object. What it has is an **outbox**:

1. `notify.member_messages()` and `notify.manager_messages()` are pure functions that *build* messages (`notify.py:119`, `:156`).
2. `mail_queue.enqueue()` stores each message in `email_log` with a `dedupe_key` (`mail_queue.py:19`, `schema.sql:115-129`).
3. `mail_queue.deliver_pending()` sends whatever is pending, once, and records the result (`mail_queue.py:34`).

Nobody subscribes and nothing is pushed on change: the alerts are produced on a schedule by `notify.py` run daily, and the queue guarantees "never twice" with a unique key. Calling this Observer would be a name without the problem.

### What about OCP, LSP, ISP?

- **OCP** is the one SOLID letter that is genuinely violated: `if/elif` chains grow with every new case (`views.py:693-708`, `risk.py:15`, `performance.py:69`). The fix is scheduled (constants and small dispatch tables), not pretended away.
- **LSP** has almost nothing to bite on: the application has no inheritance. The only subclass is `Row(dict)` in `mysql_compat.py:12`, and it does change the `dict` contract (`__iter__` yields values, not keys). It is recorded here, and the fix is to stop inheriting from `dict` and expose the same three operations (`fetchone`, `fetchall`, iteration) on a plain object.
- **ISP** does not apply: there are no interfaces or abstract classes to be too fat. Access is controlled by three flags on the membership (`can_manage_tasks`, `can_view_all`, `can_view_reports`, `schema.sql:28-30`), which is a simpler answer to the same problem.

## 3. One line each, for the viva

| Pattern | Where | The problem it solves |
|---|---|---|
| Adapter | `app/mysql_compat.py` | one SQL dialect written once, two databases supported |
| Factory | `app/__init__.py:13` | a test app and a production app from the same code |
| Facade | `app/views.py:90` `analyze()` | eight pages, one definition of the project state |
| Dependency injection | `app/mail_queue.py:19,55` | notifications testable without SMTP or a real database |
| Strategy | not used | only one algorithm exists; an interface would be empty ceremony |
| Observer | not used | the outbox queue with a dedupe key is the honest shape for "send once" |
