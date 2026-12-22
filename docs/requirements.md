# Requirements: Tempo

Project board: `<paste the link to the GitHub project board here>`

Tempo is a project-planning web application (Flask + SQLite/MySQL) that computes the critical path,
detects workload bottlenecks, simulates delays and forecasts the finish date.
This file follows the five sections of Lab 2, in the order the lab asks for.

## 1. Roles

- **Project Manager:** creates the project, plans tasks, defines dependencies, sets workload limits, reads the analysis and approves point changes.
- **Team Member:** sees their own tasks, updates their status and progress, reports a revised duration, and can be given more access per project by the manager.
- **Viewer / Stakeholder:** read-only access. Sees the schedule and the report, changes nothing. This role is the existing permission set in the code: `can_view_all` on, `can_manage_tasks` off, `can_view_reports` on (`app/schema.sql:28-30`).

## 2. User stories

The twelve stories below are the Lab 2 backlog; each one is a GitHub Issue with the same ID, text and
priority. They are the stories that are detailed, estimated and built.

- US-01 As a **team member**, I want to log in with my e-mail and password so that my projects and my tasks stay private to the team. `[Must]` — Issue #2
- US-02 As a **project manager**, I want to create a project with a start date, a deadline and the days off so that the schedule is computed on real working days. `[Must]` — Issue #3
- US-03 As a **project manager**, I want to add a task with a duration, a priority and an owner so that the work is planned before anyone starts it. `[Should]` — Issue #4
- US-04 As a **team member**, I want to update the status and the progress of my own task so that the manager sees the real state of the work without asking me. `[Should]` — Issue #5
- US-05 As a **project manager**, I want to delete a task I no longer need so that the plan does not carry work that will never happen. `[Could]` — Issue #6
- US-06 As a **project manager**, I want to say that one task waits for another so that Tempo knows the real order of the work and refuses impossible plans. `[Must]` — Issue #8
- US-07 As a **project manager**, I want to see the tasks and their dependencies as a graph so that I can spot a chain I did not intend before it delays the project. `[Should]` — Issue #9
- US-08 As a **project manager**, I want Tempo to calculate ES, EF, LS, LF and slack for every task so that I know which tasks cannot slip without moving the deadline. `[Should]` — Issue #11
- US-09 As a **project manager**, I want Tempo to show who is carrying more work than their limit at the same time so that I rebalance the team before the schedule breaks. `[Must]` — Issue #12
- US-10 As a **project manager**, I want to add a hypothetical delay to one task and see the new finish date so that I can answer "what if this slips?" without touching the saved plan. `[Should]` — Issue #13
- US-11 As a **project manager**, I want Tempo to suggest who could take an overloaded member's task so that I fix a bottleneck without rebuilding the plan by hand. `[Should]` — Issue #15
- US-12 As a **viewer or stakeholder**, I want a single report of the schedule, the critical path, the bottlenecks and the owners so that I can follow the project without opening every page. `[Must]` — Issue #16

### Stories delivered beyond the Lab 2 backlog

After the twelve above were built, the team kept the same format and filed the rest of the work as
US-13 to US-41 (Issues #18 to #50). They are traceable to this document by ID, and their priority
labels are the same MoSCoW labels. The most important of them:

| ID | Story (short) | Priority | Issue |
|---|---|---|---|
| US-13 | Gantt timeline next to the dependency graph | Should | #18 |
| US-14 | Real calendar dates that skip the days off | Should | #19 |
| US-15 | Near-critical tasks (slack 1 to 2 days) | Should | #20 |
| US-16 | Actual vs planned: a revised duration moves the forecast | Should | #21 |
| US-17 | Success chance from 1,000 simulated runs | Should | #22 |
| US-18 | Risk score, CSV export and a printable report | Should | #23 |
| US-19 | Kanban board with drag and drop | Could | #24 |
| US-20 | My Tasks page for each member | Could | #25 |
| US-21 | Arabic / English interface | Could | #26 |
| US-22 | Team page and per-project workload limit | Should | #27 |
| US-23 | CSRF protection on every form | Must | #29 |
| US-24 | A real SECRET_KEY in production | Must | #30 |
| US-25 | Debug mode off in production | Must | #31 |
| US-26 | Rate-limit login attempts | Should | #32 |

The remaining stories (US-27 to US-41) are improvements and are listed with their labels on the board.

## 3. Acceptance criteria

The five **Must** stories, each with a success scenario and at least one failure scenario.
The same Gherkin is in each Issue, so the file and the board cannot disagree.

### US-01 Log In

```gherkin
Feature: Log in

  Scenario: A registered user logs in with the right password
    Given a registered account for "john@tempo.dev" with the password "demo1234"
    When the user submits "john@tempo.dev" and "demo1234" on the login page
    Then the user is signed in
    And the page shows "Your projects"

  Scenario: Wrong password
    Given a registered account for "john@tempo.dev"
    When the user submits "john@tempo.dev" with the password "nope"
    Then the user stays on the login page
    And the page shows the message "Email or password is incorrect."
```

### US-02 Create Project

```gherkin
Feature: Create a project

  Scenario: A valid project is created
    Given the manager is logged in
    When the manager submits the name "Capstone", the start date "2026-12-06" and the days off "Friday and Saturday"
    Then the project is saved
    And the page shows "Project created"

  Scenario: The deadline is before the start date
    Given the manager is logged in
    When the manager submits the start date "2026-12-31" and the deadline "2026-12-06"
    Then the project is not created
    And the page shows "The deadline can't be before the start date."
```

### US-06 Manage Task Dependencies

```gherkin
Feature: Manage task dependencies

  Scenario: A valid dependency is saved
    Given the project has the tasks "A" and "B"
    When the manager makes "B" wait for "A"
    Then the dependency is saved
    And the page shows "B" now waits for "A"

  Scenario: The dependency would create a loop
    Given "A" waits for "B" and "B" waits for "C"
    When the manager makes "C" wait for "A"
    Then the dependency is not saved
    And the page shows "Circular dependency"

  Scenario: A task depends on itself
    Given the project has the task "A"
    When the manager makes "A" wait for "A"
    Then the dependency is not saved
    And the page shows "A task can't depend on itself."
```

### US-09 Detect Workload Bottlenecks

```gherkin
Feature: Workload bottlenecks

  Scenario: One member is over the limit
    Given the member "Abdelaziz" has the workload limit 10 days
    And two tasks of 8 and 6 days are assigned to him and run at the same time
    When the manager opens the overview
    Then "Abdelaziz" is listed as overloaded with 4 days over the limit

  Scenario: Sequential work is not an overload
    Given the member has the limit 10 days
    And two tasks of 6 days each, the second waiting for the first
    When the manager opens the overview
    Then nobody is listed as overloaded

  Scenario: The limit is not a whole number
    Given the manager is on the Team page
    When the manager sets the workload limit to 0
    Then the limit is not saved
    And the page shows "Workload limit must be a whole number of days, 1 or more."
```

### US-12 Generate a Project Report

```gherkin
Feature: Project report

  Scenario: A project with tasks
    Given the project "Tempo v1.1" has 16 tasks, a deadline and one overloaded member
    When the viewer opens the report
    Then it shows the forecast finish, the critical path, the bottlenecks and the owner of each task

  Scenario: An empty project
    Given a project with no tasks
    When the viewer opens the report
    Then the page says there are no tasks yet
    And it shows no schedule figures

  Scenario: A task title that starts with "="
    Given a task titled "=HYPERLINK(""http://x"",""c"")"
    When the viewer exports the CSV
    Then the cell is written so that a spreadsheet cannot run it as a formula
```

## 4. Non-functional requirements

| ID | Type | Requirement | Priority |
|---|---|---|---|
| NFR-01 | Performance | The project overview returns in under **2 s** for a project with **200 tasks and 20 members** on a modern desktop browser. | Should |
| NFR-02 | Security | A password is stored only as a salted **scrypt** hash produced by `werkzeug.security.generate_password_hash` (N=32768, r=8, p=1). A database dump contains no value equal to any submitted password. | Must |
| NFR-03 | Validation / usability | **100%** of the POST forms reject invalid input with a message that names the field, and leave **0** orphan rows: after 100 rejected submissions the task, dependency and member counts are unchanged. | Must |
| NFR-04 | Testability | Every function in `app/services/` runs with **no** Flask application and **no** database, and line coverage of `app/services/` stays **>= 70%** under `pytest --cov=app/services`. | Should |
| NFR-05 | Data safety | **100%** of CSV cells that start with `=`, `+`, `-` or `@` are neutralised, so opening the export in Excel runs nothing. | Must |
| NFR-06 | Portability | The same code runs on SQLite and on MySQL 8; switching needs only the `TEMPO_MYSQL_*` environment variables and **0** code changes. | Could |

## 5. MVP scope

**Must stories in the MVP:** US-01, US-02, US-06, US-09, US-12.
**Must NFRs in the MVP:** NFR-02, NFR-03, NFR-05.

**Reason.** Those five stories are one complete loop of the product: a manager signs in (US-01),
creates a project on real working days (US-02), plans the order of the work (US-06), sees who is
overloaded (US-09) and hands a stakeholder one report of the result (US-12). Without any one of them
the tool either cannot be used or produces a plan nobody can act on.

The Should stories (US-03, US-04, US-07, US-08, US-10, US-11) make the plan richer and are the first
things built after the MVP; the Could stories (US-05) wait. Everything from US-13 onwards was built
after the MVP was demonstrated and stays in the backlog as improvement work.
