# Tempo

**Smart Project Planning and Delay Prevention System**

Tempo helps small project teams plan work, understand task dependencies, identify schedule-critical tasks and workload bottlenecks, simulate the impact of delays, and generate actionable project status reports.

## Project Documents
- [Concept and Tools](CONCEPT_AND_TOOLS.md)
- [Project Requirements (SRS)](REQUIREMENTS.md)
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
- **Database:** SQLite
- **Frontend:** HTML5, CSS3, JavaScript
- **Diagrams:** Mermaid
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
1. **Arabic / English interface**: switch language from any page (`app/i18n.py`).
2. **Kanban board**: drag and drop tasks between statuses (`app/static/board.js`).
3. **My Tasks**: each member sees their own tasks and quickly updates status, progress and revised days.
4. **Team page**: add teammates and set a workload limit per project (stored on the membership, not the user).
5. **Register / join flow** and subtle motion effects (`app/static/motion.js`).

## Run it
```bash
python -m venv .venv && source .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python seed.py        # optional demo data: demo@tempo.dev / demo1234
python run.py         # open http://127.0.0.1:5000  (debug is off; see below)
pytest                # or: python run_tests.py
```

## Settings (environment variables)
| Variable | Meaning |
|---|---|
| `TEMPO_ENV=production` | Production mode: the app refuses to start without `TEMPO_SECRET` |
| `TEMPO_SECRET` | Secret key for sessions (use a long random value) |
| `TEMPO_DEBUG=1` | Turn Flask debug mode on (development only; off by default) |

The database is `instance/tempo.sqlite`. An older `instance/flowguard.sqlite` is still used if it exists. All POST forms are protected with a CSRF token.

## Current Status
The Flask application implements `EPIC-01` to `EPIC-05` and is covered by automated tests (`tests/`). Remaining work is tracked in GitHub Issues.

## Team
- John Youssef
- Hussien Antar
- Abdelaziz Kholif

## Project Structure

```text
Tempo/
├── run.py  seed.py  run_tests.py  requirements.txt
├── app/
│   ├── __init__.py  db.py  schema.sql  auth.py  views.py     # routes / controllers
│   ├── services/                                             # business logic, no Flask inside
│   │   ├── cpm.py  workdays.py  bottleneck.py  simulation.py
│   │   └── montecarlo.py  risk.py  reassign.py
│   ├── templates/                                            # Jinja pages
│   └── static/  style.css  charts.js                         # design system + Gantt/graph
├── tests/  test_cpm.py  test_app.py  test_regressions.py
├── README.md
├── CONCEPT_AND_TOOLS.md
├── REQUIREMENTS.md
├── WIREFRAMES.md
└── docs/
    ├── PROJECT_PLAN.md
    ├── TESTING.md
    ├── designs/
    │   └── DESIGN_DIAGRAMS.md
    └── ui-ux/
        ├── FIGMA_LINK.md
        └── UI_UX.md
```
