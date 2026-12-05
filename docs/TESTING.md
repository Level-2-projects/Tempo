# FlowGuard - Testing Plan

## 1. Testing Objectives
The purpose of testing is to verify that **FlowGuard** fulfills all user stories (`US-01` through `US-12`), handles invalid inputs and edge cases gracefully, and produces accurate CPM, bottleneck, simulation, and reporting results.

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

## 3. Testing Types
- **Unit Testing:** CPM calculations, cycle detection, bottleneck checks, delay simulation, and reassignment logic.
- **Integration Testing:** Flask routes, SQLite persistence, and authentication flows.
- **Functional & UI Testing:** End-to-end user story verification across all 6 screens.

## 4. Testing Tools
- `pytest` for automated Python unit and integration tests.
- Manual exploratory and UI/UX testing in modern desktop browsers.

## 5. Testing Status
These test cases are synchronized with `REQUIREMENTS.md` and GitHub Issues `#1`–`#16`. Execution results will be recorded here during Phase 4.
