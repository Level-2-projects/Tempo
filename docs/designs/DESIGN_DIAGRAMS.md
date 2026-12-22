# Tempo — Software Design Diagrams

Every diagram below is **diagrams as code**: the source is a PlantUML file in `docs/diagrams/`, it is
reviewed in a pull request like any other file, and the rendered PNG next to it is committed so the
diagram can be read without installing anything.

| Diagram | Source | Rendered | Traces to |
|---|---|---|---|
| Use case | `docs/diagrams/interface/use-case.puml` | `docs/diagrams/interface/tempo-use-case.png` | US-01 … US-12, US-22 |
| Class | `docs/diagrams/behaviour/class-diagram.puml` | `docs/diagrams/behaviour/tempo-class-diagram.png` | `app/schema.sql`, `app/services/` |
| Database ER | `docs/diagrams/data/er-diagram.puml` | `docs/diagrams/data/tempo-er-diagram.png` | `app/schema.sql` (all 11 tables) |
| Architecture | `docs/diagrams/behaviour/architecture.puml` | `docs/diagrams/behaviour/tempo-architecture.png` | `app/` package layout |
| Sequence — log in | `docs/diagrams/behaviour/seq-login.puml` | `docs/diagrams/behaviour/tempo-seq-login.png` | US-01 |
| Sequence — dependencies | `docs/diagrams/behaviour/seq-dependency.puml` | `docs/diagrams/behaviour/tempo-seq-dependency.png` | US-06 |
| Sequence — analyse schedule | `docs/diagrams/behaviour/seq-analyze.puml` | `docs/diagrams/behaviour/tempo-seq-analyze.png` | US-08, US-09 |
| Sequence — report and CSV | `docs/diagrams/behaviour/seq-report.puml` | `docs/diagrams/behaviour/tempo-seq-report.png` | US-12 |
| Sequence — board move | `docs/diagrams/behaviour/seq-board-move.puml` | `docs/diagrams/behaviour/tempo-seq-board-move.png` | US-14, US-19 |
| State — task lifecycle | `docs/diagrams/behaviour/state-task.puml` | `docs/diagrams/tempo-task-state.png` | US-03, US-04, US-19 |

How to re-render after an edit:

```bash
java -jar plantuml.jar -tpng docs/diagrams/behaviour/*.puml docs/diagrams/data/*.puml docs/diagrams/interface/*.puml
```

## 1. Use case diagram

Actors: **Project Manager**, **Team Member**, and **Viewer / Stakeholder**, which inherits from
Team Member (it is a member with the write rights switched off).

Every **Must** story is covered: US-01 → *Log In*, US-02 → *Create Project*, US-06 → *Define
Dependencies* (which *includes* the cycle check), US-09 → *Detect Workload Bottlenecks*, US-12 →
*Generate Project Report*.

Two relationships are not plain associations:

- **`<<include>>`** — always performed. Logging in always verifies the credentials; analysing the
  schedule always checks the dependencies for a cycle; a report always includes the schedule analysis.
- **`<<extend>>`** — performed only under a condition. *Recommend Task Reassignment* extends
  *Detect Workload Bottlenecks* and is only offered when somebody is over their limit. *Export CSV*
  extends *Generate Project Report* and only happens when the manager asks for a file.

![Use case diagram](diagrams/interface/tempo-use-case.png)

## 2. Class diagram

Two packages:

1. **Domain entities** — one class per table in `app/schema.sql`, with the real columns. This is the
   vocabulary of the system, and the multiplicities carry business rules (a project has 1..* members
   because the creator is always a member; a task has 0..1 assignee).
2. **Analysis services** — the modules in `app/services/`. They are modules of functions, not classes,
   so they are drawn as `<<module>>` with their **real** signatures (`compute_schedule`,
   `would_create_cycle`, `workday_date`, `simulate_delays`, `score_tasks`, …). The earlier version of
   this diagram named methods that did not exist in the code; that has been corrected.

![Class diagram](diagrams/behaviour/tempo-class-diagram.png)

## 3. Database entity-relationship diagram

All **11** tables of `app/schema.sql`, with primary keys, foreign keys and the unique keys that stop
duplicates (`users.email`, `dependencies (predecessor_id, successor_id)`, `email_log.dedupe_key`,
`score_events (task_id, user_id, kind)`).

![ER diagram](diagrams/data/tempo-er-diagram.png)

## 4. Architecture

Layers as they exist in the code:

- **Presentation** — `app/templates/` (Jinja) and `app/static/` (`charts.js`, `board.js`, `motion.js`).
- **Controllers** — `app/auth.py` and `app/views.py`, plus `app/i18n.py` as a template filter.
- **Domain services** — `app/services/`: CPM, workdays, bottlenecks, simulation, Monte Carlo, risk,
  reassignment, performance, notifications, planner. **No Flask and no SQL inside** — that is what
  makes them unit-testable.
- **Data access** — `app/db.py` (connection, schema, migrations) and `app/mysql_compat.py` (the
  Adapter that lets the same SQL run on MySQL).

Known gap, stated rather than hidden: the SQL lives in the controllers (62 `db.execute` calls in
`views.py`). There is no repository layer, so this is **MVC plus a service layer**, not the
Controller/Service/Repository shape drawn in the lab example.

![Architecture](diagrams/behaviour/tempo-architecture.png)

## 5. Sequence diagrams

One per main use case: log in, define a dependency (with the cycle check), analyse the schedule, build
the report, and move a card on the board. Each uses `alt`/`else` so the failure path is explicit.

![Log in](diagrams/behaviour/tempo-seq-login.png)

![Dependency](diagrams/behaviour/tempo-seq-dependency.png)

![Analyse](diagrams/behaviour/tempo-seq-analyze.png)

![Report](diagrams/behaviour/tempo-seq-report.png)

![Board move](diagrams/behaviour/tempo-seq-board-move.png)

## 6. State diagram — task lifecycle

Five states, matching `STATUSES` in `app/views.py:18`. Three transitions are easy to miss and are all
in the code, so they are all in the diagram:

- `Completed → In Progress` — a manager reopens finished work; progress drops to 90 (`views.py:698`).
- `Completed → To Do` — the card is dragged back to the backlog; progress drops to 0 (`views.py:738`).
- `To Do → Completed` — a card can be dragged straight to Done (`views.py:733`).

![Task lifecycle](diagrams/behaviour/tempo-task-state.png)

## 7. Design notes

- A project contains zero or more tasks; an empty project shows an empty state instead of misleading
  schedule figures.
- Dependencies connect tasks inside one project and are checked for a cycle **before** the row is
  written (`cpm.would_create_cycle`, `cpm.py:94`).
- A cancelled task leaves the schedule and every dependency that points at it stops constraining.
- Delay simulations run in memory and never touch the saved baseline.
- Workload limits belong to the membership, so one person can have a different limit per project.
- The forecast uses the revised duration when one is set; the plan always uses the expected duration.
- A reassignment only happens when the manager accepts it.
