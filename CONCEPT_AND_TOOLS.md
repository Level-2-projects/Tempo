# FlowGuard – Concept and Tools

## 1. Project Concept
FlowGuard is a lightweight project planning, schedule-risk analysis, and workload monitoring system for small teams.

## 2. Problem
Teams often lose time because tasks are not clearly organized, dependencies are overlooked, team members become overloaded, and the impact of a delayed task is not immediately visible. A delay in one critical task may cascade through dependent tasks and push back the final delivery date.

## 3. Solution
FlowGuard lets a team:
- Authenticate and organize projects broken down into tasks with durations, priorities, and assignees.
- Define dependencies between tasks with automatic cycle detection and visualize the workflow as a graph.
- Calculate the Critical Path using the Critical Path Method (CPM).
- Detect workload bottlenecks when team members exceed configured workload limits.
- Simulate a hypothetical delay and compare the expected project finish before and after the delay.
- Review advisory task-reassignment recommendations and generate a consolidated project status report.

## 4. Target Audience
- University student teams working on course or graduation projects.
- Small teams coordinating short-term projects.
- Team leaders who need a clear view of task dependencies, workload bottlenecks, and schedule risks.

## 5. Core Technical Idea
The project represents tasks and dependencies as a Directed Acyclic Graph (DAG). CPM is used to calculate:
- **ES:** Earliest Start
- **EF:** Earliest Finish
- **LS:** Latest Start
- **LF:** Latest Finish
- **Slack / Float:** Allowable delay (`LS - ES` or `LF - EF`) without delaying the project

Tasks with zero total slack (`Slack == 0`) are considered **critical**.

A delay simulation temporarily adjusts a task's duration, recalculates the CPM schedule, and compares the simulated completion time with the original baseline. The saved project plan remains unchanged.

## 6. Proposed Tech Stack

| Layer | Technology | Purpose |
|---|---|---|
| Frontend | HTML5 | Page structure |
| Styling | CSS3 | Layout and visual design |
| Client-side behavior | JavaScript | Interactions, dependency graph rendering, and dynamic updates |
| Backend | Python | Application and scheduling logic |
| Web framework | Flask | Routes, session handling, and server-side rendering / APIs |
| Database | SQLite | Store users, projects, tasks, and dependencies |
| Algorithm | CPM + DAG traversal | Cycle detection, schedule calculation, and bottleneck analysis |
| Design | Figma | Wireframes and UI mockups |
| Testing | pytest | Unit and integration testing |
| Version control | Git + GitHub | Source control, issues, and collaboration |

**Note:** This is the proposed stack for the planned MVP. Update this document if the team adopts different technologies during implementation.

## 7. Development Tools
- **Visual Studio Code:** Code editing.
- **Git & GitHub:** Version control, issue tracking, and collaboration.
- **Figma:** Interface design and interactive prototyping.
- **Mermaid:** Diagrams embedded directly in Markdown documentation.

## 8. MVP Deliverables
1. User login and project/task CRUD with priority and validation.
2. Dependency management with cycle validation and DAG visualization.
3. CPM schedule calculation and critical-path display.
4. Workload bottleneck detection based on team member limits.
5. Delay simulation with before/after finish comparison.
6. Advisory task-reassignment recommendations and project status reports.
