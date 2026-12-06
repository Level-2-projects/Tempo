# Issues to Create / Close

Everything below is ready to copy. Part A = comments to close the 16 existing issues. Part B = new issues.

## Part A - Close existing issues

| Issue | Comment to write, then Close as completed |
|---|---|
| #2 | Implemented and tested. Code: app/auth.py. Tests: TC-01, TC-02 (see docs/TESTING.md). Closing as completed. |
| #3 | Implemented and tested. Code: app/views.py (projects). Tests: TC-03, TC-04 (see docs/TESTING.md). Closing as completed. |
| #4 | Implemented and tested. Code: app/views.py (tasks/add). Tests: TC-05, TC-06 (see docs/TESTING.md). Closing as completed. |
| #5 | Implemented and tested. Code: app/views.py (tasks/edit). Tests: TC-07, TC-08 (see docs/TESTING.md). Closing as completed. |
| #6 | Implemented and tested. Code: app/views.py (tasks/delete). Tests: TC-09 (see docs/TESTING.md). Closing as completed. |
| #8 | Implemented and tested. Code: app/views.py + app/services/cpm.py (cycle check). Tests: TC-10, TC-11 (see docs/TESTING.md). Closing as completed. |
| #9 | Implemented and tested. Code: app/static/charts.js, schedule.html. Tests: TC-12 (see docs/TESTING.md). Closing as completed. |
| #11 | Implemented and tested. Code: app/services/cpm.py. Tests: TC-13, TC-14 (see docs/TESTING.md). Closing as completed. |
| #12 | Implemented and tested. Code: app/services/bottleneck.py. Tests: TC-15, TC-16 (see docs/TESTING.md). Closing as completed. |
| #13 | Implemented and tested. Code: app/services/simulation.py. Tests: TC-17, TC-18 (see docs/TESTING.md). Closing as completed. |
| #15 | Implemented and tested. Code: app/services/reassign.py. Tests: TC-19 (see docs/TESTING.md). Closing as completed. |
| #16 | Implemented and tested. Code: report.html, /report.csv. Tests: TC-20 (see docs/TESTING.md). Closing as completed. |
| #1 | All stories in this epic (US-01 to US-05) are implemented and tested. Closing as completed. |
| #7 | All stories in this epic (US-06 and US-07) are implemented and tested. Closing as completed. |
| #10 | All stories in this epic (US-08 to US-10) are implemented and tested. Closing as completed. |
| #14 | All stories in this epic (US-11 and US-12) are implemented and tested. Closing as completed. |

## Part B - New issues

### EPIC-05 — Early Warning & Forecasting
- **Labels:** should,epic
- **Close after creating:** yes (already done)

**User story**
As a project manager, I want Tempo to tell me whether the plan is still true and what will break it, so I can act before a delay happens.

**Acceptance criteria**
- [ ] US-13 to US-18 are done and covered by TC-21 to TC-28.

**Notes**
See docs/ENHANCEMENTS.md.

**Status:** implemented (see notes). Closed as completed.

### US-13 — Gantt Timeline
- **Labels:** should
- **Close after creating:** yes (already done)

**User story**
As a project manager, I want a Gantt timeline next to the dependency graph so I can see the schedule over time.

**Acceptance criteria**
- [ ] Given a project with tasks, when the Schedule page opens, then each task is a bar placed by its earliest start.
- [ ] Slack is a dashed extension, progress is shown, and a deadline marker appears when a deadline exists.

**Notes**
Code: app/static/charts.js, schedule.html. Test: TC-21.

**Status:** implemented (see notes). Closed as completed.

### US-14 — Real Calendar Dates
- **Labels:** should
- **Close after creating:** yes (already done)

**User story**
As a project manager, I want real dates that skip days off so the forecast matches the calendar.

**Acceptance criteria**
- [ ] Given a start date and days off (Fri/Sat or Sat/Sun), when dates are shown, then no task starts or finishes on a day off.

**Notes**
Code: app/services/workdays.py. Test: TC-22.

**Status:** implemented (see notes). Closed as completed.

### US-15 — Near-Critical Tasks
- **Labels:** should
- **Close after creating:** yes (already done)

**User story**
As a project manager, I want tasks with 1 to 2 days of slack flagged so I see risks before they become critical.

**Acceptance criteria**
- [ ] Given a task with slack of 1 or 2 days, when the schedule is calculated, then it is marked near-critical (amber).

**Notes**
Code: app/services/cpm.py. Test: TC-23.

**Status:** implemented (see notes). Closed as completed.

### US-16 — Actual vs Planned
- **Labels:** should
- **Close after creating:** yes (already done)

**User story**
As a project manager or assignee, I want to enter a revised duration so the forecast and warning banner update.

**Acceptance criteria**
- [ ] Given a task taking longer, when a revised duration is saved, then the forecast moves, the banner names the slipping task, and the original plan stays visible.

**Notes**
Code: views.analyze, app/services/risk.py. Test: TC-24.

**Status:** implemented (see notes). Closed as completed.

### US-17 — Success Chance Simulation
- **Labels:** should
- **Close after creating:** yes (already done)

**User story**
As a project manager, I want the chance of finishing on time so I can judge the deadline risk.

**Acceptance criteria**
- [ ] Given best/expected/worst estimates (default 20% faster / 50% slower), when the page loads, then 1,000 runs give P50, P80, P90 and the chance of meeting the deadline.
- [ ] The result is stable between refreshes.

**Notes**
Code: app/services/montecarlo.py. Tests: TC-25, TC-26.

**Status:** implemented (see notes). Closed as completed.

### US-18 — Risk Score, CSV and Printable Report
- **Labels:** should
- **Close after creating:** yes (already done)

**User story**
As a project manager, I want a risk score per task and a CSV/printable report to share with the team.

**Acceptance criteria**
- [ ] Given a populated project, when the report opens, then it lists the critical path, bottlenecks, assignments with dates and risk.
- [ ] The report can be printed or downloaded as CSV.

**Notes**
Code: app/services/risk.py, report.html. Tests: TC-27, TC-28.

**Status:** implemented (see notes). Closed as completed.

### US-19 — Kanban Board
- **Labels:** could
- **Close after creating:** yes (already done)

**User story**
As a team member, I want to drag task cards between status columns so updating work is fast.

**Acceptance criteria**
- [ ] Given the Board page, when I drag a card to another column, then the status is saved.
- [ ] A member can only move their own tasks; others get 403.

**Notes**
Code: app/static/board.js, /tasks/<id>/move.

**Status:** implemented (see notes). Closed as completed.

### US-20 — My Tasks
- **Labels:** could
- **Close after creating:** yes (already done)

**User story**
As a team member, I want a page with only my tasks and quick actions for status, progress and revised days.

**Acceptance criteria**
- [ ] Given I am assigned tasks, when I open My Tasks, then I see them across projects and can update only status, progress and revised days.

**Notes**
Code: /my-tasks, /tasks/<id>/quick. Test: TC-30.

**Status:** implemented (see notes). Closed as completed.

### US-21 — Arabic / English Interface
- **Labels:** could
- **Close after creating:** yes (already done)

**User story**
As a user, I want to switch the interface between Arabic (RTL) and English.

**Acceptance criteria**
- [ ] Given any page, when I choose Arabic, then the page is translated and right-to-left.
- [ ] The language stays after login and logout.

**Notes**
Code: app/i18n.py.

**Status:** implemented (see notes). Closed as completed.

### US-22 — Team Page and Per-Project Workload Limit
- **Labels:** should
- **Close after creating:** yes (already done)

**User story**
As a project manager, I want to add teammates and set a workload limit per project so one person can have different limits in different projects.

**Acceptance criteria**
- [ ] Given a project, when I add a registered user and set a limit, then the limit is stored on the membership and used by bottleneck detection.
- [ ] Members who are not managers cannot change limits (403).

**Notes**
Code: /projects/<id>/team, table members. Test: TC-29.

**Status:** implemented (see notes). Closed as completed.

### EPIC-06 — Security and Quality
- **Labels:** must,epic
- **Close after creating:** no (leave open)

**User story**
As the team, we want Tempo to be safe and well tested before it is shared or deployed.

**Acceptance criteria**
- [ ] US-23 to US-28 are closed.

### US-23 — CSRF Protection on All Forms
- **Labels:** must,security
- **Close after creating:** no (leave open)

**User story**
As a user, I want my actions protected from forged requests.

**Acceptance criteria**
- [ ] Given any POST form, when the request has no valid token, then it is rejected with 400.
- [ ] All existing forms and fetch calls (Board move, quick update) send the token.
- [ ] Tests cover both cases.

**Notes**
Use Flask-WTF CSRFProtect or a session token checked in before_request.

### US-24 — Require a Real SECRET_KEY
- **Labels:** must,security
- **Close after creating:** no (leave open)

**User story**
As the team, we do not want a guessable secret in production.

**Acceptance criteria**
- [ ] Given production mode, when the secret environment variable is missing, then the app refuses to start.
- [ ] Development mode still works with a default.

**Notes**
Today the fallback is 'dev-change-me' in app/__init__.py.

### US-25 — Disable debug Mode in Production
- **Labels:** must,security
- **Close after creating:** no (leave open)

**User story**
As the team, we do not want the Flask debugger exposed.

**Acceptance criteria**
- [ ] Given production mode, when run.py starts, then debug is off.
- [ ] Debug is on only when an environment variable asks for it.

**Notes**
run.py currently uses debug=True.

### US-26 — Rate-Limit Login Attempts
- **Labels:** should,security
- **Close after creating:** no (leave open)

**User story**
As a user, I want my account protected from password guessing.

**Acceptance criteria**
- [ ] Given 5 failed logins for the same email or IP, when another attempt is made, then it is blocked for a few minutes with a clear message.

### US-27 — Rename FlowGuard Leftovers
- **Labels:** could,chore
- **Close after creating:** no (leave open)

**User story**
As the team, we want the project name to be Tempo everywhere.

**Acceptance criteria**
- [ ] Rename env var FLOWGUARD_SECRET, file flowguard.sqlite and demo email demo@flowguard.dev.
- [ ] An existing flowguard.sqlite still opens (fallback) and the demo seed still works.

### US-28 — Tests for the Extra Features
- **Labels:** should,testing
- **Close after creating:** no (leave open)

**User story**
As the team, we want every extra feature covered by tests.

**Acceptance criteria**
- [ ] Add tests for CSV content, Arabic RTL rendering, workload-limit edit, simulator edge cases and cycle errors through the UI.
- [ ] Add a coverage report to run_tests.py.

### EPIC-07 — Team Collaboration
- **Labels:** should,epic
- **Close after creating:** no (leave open)

**User story**
As a team, we want to talk about and track work inside Tempo.

**Acceptance criteria**
- [ ] US-29 to US-32 are closed.

### US-29 — Task Comments
- **Labels:** should,feature
- **Close after creating:** no (leave open)

**User story**
As a team member, I want to comment on a task so decisions stay with the work.

**Acceptance criteria**
- [ ] Given a task, when I post a comment, then it shows with my name and time on the task page.
- [ ] Only project members can read and write comments.

### US-30 — Join a Project by Code or Link
- **Labels:** should,feature
- **Close after creating:** no (leave open)

**User story**
As a team member, I want to join a project with a code instead of waiting to be added by email.

**Acceptance criteria**
- [ ] Given a project code, when a registered user enters it, then they join as member.
- [ ] A manager can regenerate or disable the code.

### US-31 — Notifications for Late and Near-Critical Tasks
- **Labels:** should,feature
- **Close after creating:** no (leave open)

**User story**
As a project manager, I want to be notified when a task is late or becomes near-critical.

**Acceptance criteria**
- [ ] Given a task passes its planned finish or slack drops to 2 or less, when the owner opens Tempo, then a notification badge appears.
- [ ] E-mail is a later step.

### US-32 — Activity Log
- **Labels:** could,feature
- **Close after creating:** no (leave open)

**User story**
As a project manager, I want to see who changed status or duration and when.

**Acceptance criteria**
- [ ] Given a change to status, progress, assignee or revised days, then a log entry with user and time is saved and shown per project.

### EPIC-08 — Smarter Planning
- **Labels:** could,epic
- **Close after creating:** no (leave open)

**User story**
As a project manager, I want smarter suggestions and more flexible dependencies.

**Acceptance criteria**
- [ ] US-33 to US-36 are closed.

### US-33 — Skill Tags for Reassignment
- **Labels:** could,feature
- **Close after creating:** no (leave open)

**User story**
As a project manager, I want reassignment suggestions to consider skills, not only free time.

**Acceptance criteria**
- [ ] Given tasks and members with skill tags, when recommendations are built, then only people with the needed tag are suggested.

### US-34 — More Dependency Types
- **Labels:** could,feature
- **Close after creating:** no (leave open)

**User story**
As a project manager, I want Start-to-Start and Finish-to-Finish dependencies.

**Acceptance criteria**
- [ ] Given a dependency type, when CPM runs, then ES/EF/LS/LF follow that type.
- [ ] Cycle detection still works.

### US-35 — Learn Estimation Bias
- **Labels:** could,feature
- **Close after creating:** no (leave open)

**User story**
As a project manager, I want the success-chance simulation to learn how each member under- or over-estimates.

**Acceptance criteria**
- [ ] Given finished tasks with planned and actual days, when the simulation runs, then each member's bias adjusts their tasks' durations.

### US-36 — Copy Project / Templates
- **Labels:** could,feature
- **Close after creating:** no (leave open)

**User story**
As a project manager, I want to start a new project from an old one.

**Acceptance criteria**
- [ ] Given a project, when I copy it, then tasks and dependencies are duplicated with reset progress and new dates.

### EPIC-09 — UX and Delivery
- **Labels:** should,epic
- **Close after creating:** no (leave open)

**User story**
As the team, we want Tempo to be accessible, mobile friendly, documented and deployable.

**Acceptance criteria**
- [ ] US-37 to US-41 are closed.

### US-37 — Mobile Layout and RTL Polish
- **Labels:** should,ui
- **Close after creating:** no (leave open)

**User story**
As a user, I want every screen to work on a phone and in Arabic.

**Acceptance criteria**
- [ ] Given a 390 px wide screen, when I open any page, then there is no horizontal scroll.
- [ ] Arabic pages are checked screen by screen.

### US-38 — Accessibility Pass
- **Labels:** should,ui
- **Close after creating:** no (leave open)

**User story**
As a user who uses a keyboard or screen reader, I want to use all features.

**Acceptance criteria**
- [ ] Board has a keyboard alternative to dragging.
- [ ] Text contrast meets WCAG AA.
- [ ] Charts have text alternatives.

### US-39 — Finish the Figma Prototype
- **Labels:** must,design
- **Close after creating:** no (leave open)

**User story**
As the team, we need the Figma prototype for the project deliverable.

**Acceptance criteria**
- [ ] Frames are built from docs/ui-ux/screens/ using FIGMA_SPEC.md.
- [ ] Click-through prototype is wired.
- [ ] Sharing is Anyone with the link can view and the URL is in docs/ui-ux/FIGMA_LINK.md.

### US-40 — Deployment Guide
- **Labels:** should,docs
- **Close after creating:** no (leave open)

**User story**
As the team, we want a guide to run Tempo online.

**Acceptance criteria**
- [ ] README explains gunicorn, a persistent database folder, environment variables and one free host (Render or PythonAnywhere).

### US-41 — Database Backup and Migrations
- **Labels:** could,chore
- **Close after creating:** no (leave open)

**User story**
As the team, we want to back up the database and change the schema safely.

**Acceptance criteria**
- [ ] A script exports the SQLite file.
- [ ] A schema-version table and simple migration step exist.
