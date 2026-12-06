# Tempo – Software Requirements Specification

## 1. Purpose
This document defines the functional and non-functional requirements, epics, user stories, and acceptance criteria for **Tempo**. It is synchronized with the repository's GitHub Issues (`EPIC-01` through `EPIC-04` and `US-01` through `US-12`) to define the MVP scope that will be designed, implemented, and demonstrated by the team.

## 2. Problem Statement
Small project teams often manage tasks informally. They may not clearly understand which tasks depend on others, which team members are overloaded, which delays can affect the final deadline, or where work should be reassigned. As a result, schedule risks and bottlenecks are often noticed too late.

## 3. Proposed Solution
Tempo provides a lightweight project-planning workspace. It authenticates users, stores projects, tasks, durations, priorities, assignments, and dependencies; visualizes the dependency graph; calculates the critical path (CPM); detects workload bottlenecks; simulates task delays; recommends task reassignments; and generates project status reports.

## 4. Target Users
- **Project Manager / Team Leader:** creates projects, plans tasks, assigns work, defines dependencies, analyzes schedules and bottlenecks, simulates delays, and generates reports.
- **Team Member:** logs in, views assigned tasks, and updates task progress/status.

## 5. Functional Requirements

| ID | Requirement | Related Story | Priority |
|---|---|---|---|
| FR-01 | The system shall authenticate registered users via login credentials before granting access to projects. | US-01 | Must |
| FR-02 | The system shall allow authenticated users to create and manage projects with name and description. | US-02 | Must |
| FR-03 | The system shall allow a project manager to add tasks with title, description, positive duration, priority, status, and optional assignee. | US-03 | Should |
| FR-04 | The system shall allow a project manager to edit existing task details and reject edits to nonexistent tasks. | US-04 | Could |
| FR-05 | The system shall allow a project manager to delete tasks with explicit confirmation. | US-05 | Could |
| FR-06 | The system shall allow team members to update the status of their assigned tasks and display overall project progress. | US-04 | Should |
| FR-07 | The system shall allow defining predecessor/dependency relationships between tasks in the same project. | US-06 | Must |
| FR-08 | The system shall validate dependencies and prevent self-dependencies and circular dependency chains. | US-06 | Must |
| FR-09 | The system shall visualize project tasks as nodes and dependencies as directed edges in a dependency graph. | US-07 | Should |
| FR-10 | The system shall calculate ES, EF, LS, LF, and Slack values and identify the project's critical path (including independent tasks). | US-08 | Should |
| FR-11 | The system shall detect overloaded team members who exceed configured workload limits and explain bottleneck risks. | US-09 | Must |
| FR-12 | The system shall allow simulating a non-negative delay on a task and display the before/after completion time without modifying the saved plan. | US-10 | Should |
| FR-13 | The system shall recommend feasible task reassignments to reduce workload bottlenecks or shorten the schedule, requiring manager approval before applying changes. | US-11 | Should |
| FR-14 | The system shall generate a consolidated project status report (completion time, critical path, bottlenecks, and assignments) and handle empty projects cleanly. | US-12 | Must |
| FR-15 | The system shall display a Gantt timeline with critical, near-critical, slack, progress, and deadline indicators. | US-13 | Should |
| FR-16 | The system shall convert working-day offsets into calendar dates using a project start date and configurable days off. | US-14 | Should |
| FR-17 | The system shall flag near-critical tasks (slack of 1 to 2 days). | US-15 | Should |
| FR-18 | The system shall let users enter a revised duration and progress per task, recompute the forecast, and warn when the forecast is later than the plan or deadline. | US-16 | Should |
| FR-19 | The system shall estimate the probability of finishing by the deadline by simulating task durations from best/expected/worst estimates. | US-17 | Should |
| FR-20 | The system shall score each task's risk, export the schedule to CSV, and provide a printable report. | US-18 | Could |

## 6. Non-Functional Requirements

| ID | Requirement |
|---|---|
| NFR-01 | The interface should be clean, intuitive, and usable for first-time users on desktop browsers. |
| NFR-02 | Schedule calculations, cycle checks, and simulations should execute within a sub-second response time for typical student/small-team projects. |
| NFR-03 | The system should validate all user inputs (empty names, non-positive durations, negative delays, circular dependencies) and display clear error messages. |
| NFR-04 | Users, projects, tasks, and dependencies must be stored persistently in SQLite. |
| NFR-05 | Passwords must be stored securely using cryptographic hashing (never plaintext), and project data must remain isolated to authorized users/teams. |
| NFR-06 | The backend code should follow a modular architecture separating routes/controllers, business logic (CPM/bottlenecks/simulation), and data access. |

## 7. Epics, User Stories & Acceptance Criteria

### EPIC-01 – User & Project Management (`Must`)

#### US-01 – User Login (`Must`, Issue #2)
> As a registered user, I want to log in securely so that I can access my projects.
- **Valid credentials:** Given a registered user exists, when valid credentials are entered, then the user is logged in and redirected to the projects dashboard.
- **Invalid credentials:** Given a registered user exists, when invalid credentials are entered, then access is denied and a clear error message is displayed.

#### US-02 – Create Project (`Must`, Issue #3)
> As a project manager, I want to create a project so that I can organize tasks and monitor progress.
- **Valid project:** Given the user is logged in, when a project name and description are submitted, then the project is saved and appears in the projects dashboard.
- **Missing name:** Given the user is logged in, when the form is submitted without a project name, then the project is not created and a validation message is displayed.

#### US-03 – Add Task (`Should`, Issue #4)
> As a project manager, I want to add tasks with durations and priorities so that I can build a project schedule.
- **Valid task:** Given a project exists, when the manager enters a task name, positive duration, and priority (`Low`, `Medium`, `High`), then the task is saved under that project.
- **Invalid duration:** Given a project exists, when the manager enters a duration less than or equal to zero, then the task is not saved and a duration validation message is displayed.

#### US-04 – Edit Task (`Could`, Issue #5)
> As a project manager, I want to edit task details so that the schedule reflects the latest project information.
- **Update existing task:** Given a task exists in the project, when the manager updates its details (such as title, duration, priority, assignee, or status) and saves, then the updated values are persisted.
- **Nonexistent task:** Given the requested task does not exist, when an update is attempted, then the update is rejected and an appropriate error is returned.

#### US-05 – Delete Task (`Could`, Issue #6)
> As a project manager, I want to delete tasks that are no longer needed so that my project remains accurate.
- **Confirm deletion:** Given a task exists in the project, when the manager confirms deletion, then the task (and its dependency links) is removed from the project.
- **Cancel deletion:** Given a task exists in the project, when the manager cancels deletion, then the task remains unchanged.

---

### EPIC-02 – Dependency Management & Visualization (`Should`)

#### US-06 – Manage Task Dependencies (`Must`, Issue #8)
> As a project manager, I want to define dependencies between tasks so that tasks follow the correct execution order.
- **Valid dependency:** Given tasks A and B exist in the same project, when task B is set to depend on task A, then the dependency is saved and A precedes B.
- **Self/circular dependency:** Given task B depends on A and C depends on B (or A equals B), when A is set to depend on C (or itself), then the dependency is rejected and a circular-dependency error is displayed.

#### US-07 – Visualize Dependency Graph (`Should`, Issue #9)
> As a project manager, I want to see tasks and their dependencies in a graph so that I can understand the project workflow.
- **Connected graph:** Given a project contains tasks and dependencies, when the dependency graph is opened, then all tasks appear as nodes and all dependencies appear as directed edges.
- **Independent tasks:** Given a project contains tasks with no dependencies, when the dependency graph is opened, then all tasks are displayed as nodes with no edges.

---

### EPIC-03 – Schedule Intelligence (`Should`)

#### US-08 – Calculate Critical Path (`Should`, Issue #11)
> As a project manager, I want to identify the critical path so that I can determine which tasks directly affect the earliest project completion date.
- **Dependent tasks:** Given a project has tasks with valid durations and dependencies, when critical path analysis runs, then the system calculates `ES`, `EF`, `LS`, `LF`, and `Slack` for every task, highlights critical tasks (`Slack = 0`), and displays the estimated project duration.
- **Independent tasks:** Given a project contains independent tasks, when critical path analysis runs, then the system identifies the longest task duration as the critical path and reports the estimated completion time.

#### US-09 – Detect Bottlenecks (`Must`, Issue #12)
> As a project manager, I want to detect overloaded team members and risky tasks so that I can reduce project delays.
- **Overloaded member:** Given assigned tasks and configured workload limits per team member, when a member's assigned workload exceeds their limit and bottleneck analysis runs, then the system identifies the overloaded member and explains the workload issue.
- **No bottlenecks:** Given all team members are within their workload limits, when bottleneck analysis runs, then the system reports no workload bottlenecks.

#### US-10 – Simulate Task Delays (`Should`, Issue #13)
> As a project manager, I want to simulate task delays so that I can estimate their impact on project completion.
- **Valid simulation:** Given a valid schedule, when a non-negative delay (e.g., `+3` days) is applied to a task and simulated, then the system recalculates the schedule, displays the change in estimated completion time vs. the original finish, and preserves the saved baseline schedule.
- **Invalid delay:** Given a valid schedule, when a negative delay is entered, then the simulation is rejected and a validation error is displayed.

---

### EPIC-04 – Smart Recommendations & Reporting (`Should`)

#### US-11 – Recommend Task Reassignment (`Should`, Issue #15)
> As a project manager, I want the system to recommend task reassignment so that I can reduce workload bottlenecks and potentially shorten the project schedule.
- **Beneficial reassignment:** Given an overloaded team member and another member with available capacity, when reassignment recommendations are requested, then the system suggests a feasible reassignment, explains the expected workload or schedule benefit, and lets the manager accept or reject it.
- **No beneficial reassignment:** Given no feasible reassignment improves workload balance or schedule, then the system reports that no beneficial reassignment was found and leaves existing assignments unchanged.

#### US-12 – Generate Project Reports (`Must`, Issue #16)
> As a project manager, I want to generate a project status report so that I can review the schedule, critical tasks, and workload risks in one place.
- **Populated project:** Given a project contains tasks and scheduling data, when a status report is requested, then it includes estimated completion time, the critical path, detected workload bottlenecks, and task assignments.
- **Empty project:** Given a project contains no tasks, when a status report is requested, then the system displays a clear empty-project message instead of misleading scheduling figures.

### EPIC-05 – Early Warning & Forecasting (`Should`)
See [docs/ENHANCEMENTS.md](docs/ENHANCEMENTS.md) for scenarios. Stories: `US-13` Gantt timeline, `US-14` real calendar dates, `US-15` near-critical tasks, `US-16` actual vs planned early warning, `US-17` success chance (Monte Carlo), `US-18` risk score and export.

## 8. Constraints and Assumptions
- The MVP is scoped for a university software engineering course demonstration.
- CPM calculations assume integer/numeric task durations (in days) and a valid Directed Acyclic Graph (DAG).
- Task reassignment recommendations are rule-based heuristics (not a global mathematical optimizer) and are only applied if the manager explicitly accepts them.

## 9. Out of Scope for the Initial MVP
- Real-time chat, notifications, and video calls.
- Third-party integrations (Jira, Trello, Asana, Slack).
- Fully automated silent reassignment without manager confirmation.
- Deep-learning/ML-based duration forecasting (the success chance uses plain statistics, not machine learning).
