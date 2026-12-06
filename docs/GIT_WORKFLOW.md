# Tempo - Git Workflow

## Where each part goes
| Folder / file | What it holds | Owner suggestion |
|---|---|---|
| `app/services/` | Algorithms: CPM, dates, simulation, success chance, risk, reassignment (no Flask, easy to test) | whoever leads EPIC-03 |
| `app/views.py`, `app/auth.py`, `app/db.py`, `app/schema.sql` | Routes, login, database | EPIC-01 / EPIC-02 |
| `app/templates/`, `app/static/` | Pages, CSS, charts | UI/UX owner |
| `tests/` | `test_cpm.py` for algorithms, `test_app.py` for routes | everyone adds tests with their feature |
| `docs/` | Requirements, design, enhancements, testing | whoever changes behaviour updates docs |

## Branches
`main` always runs. Work happens on short branches and returns through a pull request that one teammate reviews:
`feature/epic-05-gantt`, `feature/epic-05-montecarlo`, `fix/cycle-message`, `docs/update-srs`.

## Commit messages
`type(scope): what changed`  e.g. `feat(cpm): add near-critical flag (US-15)`, `test(app): cover member permissions`, `docs(srs): add EPIC-05`.
Put the story id in the message or PR body (`Closes #17`) so the GitHub Issue closes itself.

## Issues
Create one issue per story: `US-13` to `US-18` under label `EPIC-05` (same style as `US-01` to `US-12`).

## First push of this code (suggested split into 4 small PRs)
```bash
git checkout -b feature/app-skeleton
git add app/__init__.py app/db.py app/schema.sql app/auth.py run.py requirements.txt .gitignore app/templates/base.html app/templates/login.html app/templates/register.html app/static/style.css
git commit -m "feat(core): Flask app, SQLite schema, login and register (US-01)"

git checkout -b feature/cpm-engine
git add app/services/cpm.py app/services/workdays.py app/services/bottleneck.py app/services/simulation.py tests/test_cpm.py
git commit -m "feat(cpm): CPM, bottlenecks, delay simulation with tests (US-08..US-10)"

git checkout -b feature/epic-05
git add app/services/montecarlo.py app/services/risk.py app/services/reassign.py app/static/charts.js
git commit -m "feat(epic-05): success chance, risk score, early warning, Gantt (US-13..US-18)"

git checkout -b feature/pages
git add app/views.py app/templates tests/test_app.py seed.py run_tests.py
git commit -m "feat(ui): pages, forms, reports and route tests"
```
Open one pull request per branch, in that order. Run `pytest` before every push.
