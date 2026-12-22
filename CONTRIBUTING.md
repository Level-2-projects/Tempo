# Contributing — who owns what, and how work reaches `main`

Tempo is a three-person project. Each person owns one part of the tree, works on their own branch,
and their work reaches `main` through a reviewed pull request. That way the history shows who built
what, and two people never edit the same file by accident.

## 1. The split

| Person | Role | Owns (paths) | Deliverables |
|---|---|---|---|
| **John Youssef** | Project manager, back-end | `app/services/`, `app/analysis.py`, `app/forms.py`, `app/views.py`, `app/planner.py`, `app/reviews.py`, `app/auth.py`, `app/db.py`, `app/mail_queue.py`, `app/i18n.py`, `tests/`, `run.py`, `run_tests.py`, `seed.py`, `notify.py`, `docs/requirements.md`, `docs/DESIGN_PATTERNS.md`, `docs/TESTING.md`, `docs/issues/lab2/`, `docs/diagrams/behaviour/` | Requirements file, the 12 issue texts, the patterns document, the sequence/state/class/architecture diagrams, the test suite |
| **Hussien Antar** | UI/UX | `app/templates/`, `app/static/`, `docs/ui-ux/`, `docs/diagrams/interface/` | Every page and form, the design system, the Arabic RTL layout, the use case diagram, the wireframes and Figma spec |
| **Abdelaziz Kholif** | Database | `app/schema.sql`, `app/mysql_compat.py`, `migrate_to_mysql.py`, `docs/diagrams/data/`, the database sections of `README.md` | The schema (11 tables), the ER diagram, the migrations, the MySQL adapter, the seed data shape |

Shared and read by everyone, edited by John with a review from whoever it affects:
`README.md`, `docs/GIT_WORKFLOW.md`, `docs/designs/DESIGN_DIAGRAMS.md`, `requirements.txt`,
`pyproject.toml`, `.gitignore`.

## 2. What each person commits

**Hussien — the interface**

```text
app/templates/*.html
app/static/style.css
app/static/charts.js
app/static/board.js
app/static/motion.js
app/static/logo.jpg
docs/ui-ux/
docs/diagrams/interface/use-case.puml
docs/diagrams/interface/tempo-use-case.png
```

**Abdelaziz — the database**

```text
app/schema.sql
app/mysql_compat.py
migrate_to_mysql.py
docs/diagrams/data/er-diagram.puml
docs/diagrams/data/tempo-er-diagram.png
```

**John — the logic**

```text
app/__init__.py  app/db.py  app/auth.py  app/views.py  app/planner.py  app/reviews.py
app/analysis.py  app/forms.py  app/constants.py  app/i18n.py  app/mail_queue.py
app/services/*.py
tests/*.py
run.py  run_tests.py  seed.py  notify.py
docs/requirements.md  docs/DESIGN_PATTERNS.md  docs/TESTING.md
docs/issues/lab2/*.md
docs/diagrams/behaviour/*.puml  docs/diagrams/behaviour/*.png
```

## 3. Branch, commit, pull request

The same flow as `docs/GIT_WORKFLOW.md`, one branch per piece of work:

```bash
git switch main
git pull
git switch -c feature/<what-you-build>        # fix/… for a bug, docs/… for documentation
git add <only your own paths>
git commit -m "feat(<scope>): what changed (US-xx)"
git push -u origin feature/<what-you-build>
```

Then on GitHub: **Compare & pull request**, ask one teammate to review, they approve, you merge,
and you `git switch main && git pull` before starting the next branch.

- **Branch names:** `feature/gantt-timeline`, `fix/cycle-message`, `docs/requirements`, `data/er-diagram`.
- **Commit messages:** `type(scope): what changed`, for example
  `feat(cpm): add the near-critical flag (US-15)`, `docs(requirements): add the MVP scope`,
  `data(schema): add the bilingual title columns`. Never "update" or "Add files via upload".
- **One PR, one purpose.** Do not mix a fix, a feature and a formatting pass in one commit.
- **Reviewer:** whoever owns the neighbouring part — Hussein reviews a page change, Abdelaziz reviews
  a schema change, John reviews anything that touches the schedule.

## 4. Before you push

```bash
python -m pytest -q          # or: python run_tests.py
python -m ruff check .       # linter
python -m ruff format --check .
```

All three must be clean. The full checklist is in `docs/GIT_WORKFLOW.md`.

## 5. Never commit

- `instance/` and any `*.sqlite` / `*.db` — the database is rebuilt from `app/schema.sql` + `seed.py`.
- `__pycache__/`, `*.pyc`, `.venv/`, `.pytest_cache/`, `.ruff_cache/`.
- `.env` and anything holding a key. `TEMPO_SECRET`, `TEMPO_SMTP_PASSWORD`, `TEMPO_MYSQL_PASSWORD`
  and `GEMINI_API_KEY` are read from the environment at run time and never stored in a file.
- Screenshot or audit output folders (`out/`, `audit/`), logs, and editor folders (`.vscode/`, `.idea/`).

`.gitignore` already covers all of the above.
