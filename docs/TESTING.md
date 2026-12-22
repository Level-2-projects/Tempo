# Tempo - Testing Plan

## 1. Testing Objectives
The purpose of testing is to verify that **Tempo** fulfills all user stories (`US-01` through `US-12`), handles invalid inputs and edge cases gracefully, and produces accurate CPM, bottleneck, simulation, and reporting results.

## 2. Test Cases

| ID | Story | Test Case | Expected Result |
|---|---|---|---|
| TC-01 | US-01 | Log in with valid registered credentials | User is authenticated and redirected to dashboard |
| TC-02 | US-01 | Log in with invalid credentials | Access is denied and an error message is shown |
| TC-03 | US-02 | Create a project with valid name and description | Project is saved and listed on dashboard |
| TC-04 | US-02 | Submit project form without a project name | Creation fails with a validation message |
| TC-05 | US-03 | Add a task with valid title, positive duration, and priority | Task is saved under the project |
| TC-06 | US-03 | Add a task with duration `<= 0` | Task is rejected with a duration validation error |
| TC-07 | US-04 | Edit an existing task's duration or assignee | Updated values are saved and reflected in UI |
| TC-08 | US-04 | Attempt to edit a nonexistent task ID | Update is rejected with an appropriate error |
| TC-09 | US-05 | Delete a task with confirmation vs. cancellation | Confirmed deletes task; cancelled preserves task |
| TC-10 | US-06 | Create valid dependency `A -> B` in same project | Dependency is saved and `A` precedes `B` |
| TC-11 | US-06 | Attempt self-dependency or cycle (`A -> B -> C -> A`) | Dependency is rejected with circular-dependency error |
| TC-12 | US-07 | Open dependency graph for connected vs. independent tasks | Nodes render cleanly; edges appear only when dependencies exist |
| TC-13 | US-08 | Run CPM on dependent tasks | `ES`, `EF`, `LS`, `LF`, `Slack`, and critical path are accurate |
| TC-14 | US-08 | Run CPM on independent tasks (no edges) | Estimated finish equals longest task duration |
| TC-15 | US-09 | Run bottleneck analysis when member exceeds `workload_limit` | Overloaded team member and workload issue are reported |
| TC-16 | US-09 | Run bottleneck analysis when all members are within limits | System reports no workload bottlenecks |
| TC-17 | US-10 | Simulate a positive delay (e.g., `+3` days) | Simulated finish updates; saved baseline plan stays unchanged |
| TC-18 | US-10 | Enter a negative delay (`< 0`) in delay simulator | Simulation is rejected with validation message |
| TC-19 | US-11 | Request reassignment with vs. without beneficial move | Beneficial move shown with Accept/Reject; otherwise reports none found |
| TC-20 | US-12 | Generate report for populated vs. empty project | Populated includes full metrics; empty displays empty-project message |

| TC-21 | US-13 | Open Schedule for a populated project | Gantt and graph render; deadline marker shown when a deadline exists |
| TC-22 | US-14 | Start on a Sunday with Fri/Sat off; place task index 5 | Date is the following Sunday |
| TC-23 | US-15 | Task with slack of 2 or less | Task is flagged near-critical |
| TC-24 | US-16 | Set a revised duration longer than planned | Banner leaves "On track" and names the slipping task |
| TC-25 | US-17 | Run success chance with no uncertainty and deadline equal to / one day below the plan | Chance is 100% / 0% |
| TC-26 | US-17 | Run success chance twice with the same data | Results are identical and P50 <= P80 <= P90 |
| TC-27 | US-18 | Score a critical task with many dependents vs a task with slack | Critical task scores higher |
| TC-28 | US-18 | Download the CSV report | File downloads with a header row |
| TC-29 | FR-01 | Team member edits a task not assigned to them / project they don't belong to | 403 / 404 |
| TC-30 | FR-06 | Team member updates their own task | Only status, progress and revised days change |
| TC-31 | US-23 | POST without a CSRF token / with the token (form field or `X-CSRF-Token` header) | 400 / accepted |
| TC-32 | US-24 | Start in production mode with and without `TEMPO_SECRET` | Refuses to start / starts |

## 3. Testing Types
- **Unit Testing:** CPM calculations, cycle detection, bottleneck checks, delay simulation, and reassignment logic.
- **Integration Testing:** Flask routes, SQLite persistence, and authentication flows.
- **Functional & UI Testing:** End-to-end user story verification across all 6 screens.

## 4. Testing Tools
- `pytest` for automated Python unit and integration tests.
- Manual exploratory and UI/UX testing in modern desktop browsers.

## 5. Testing Status
Automated tests live in `tests/test_cpm.py` (algorithms) and `tests/test_app.py` (routes, validation, permissions). Run `pytest` (or `python run_tests.py`). Last run: 40 passed, 0 failed. `test_regressions.py` holds one test per bug fixed in the scheduler.

## Running the tests on MySQL
By default the tests use a temporary SQLite file. To run them on MySQL, set `TEMPO_MYSQL_HOST` (and `_USER`, `_PASSWORD`), `TEMPO_MYSQL_TEST=1` and `TEMPO_MYSQL_DB=tempo_test`. The database is dropped before every test; a name without `test` in it is refused. `pytest` and `python run_tests.py` both behave this way.
