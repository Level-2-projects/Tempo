# FlowGuard

**Smart Project Planning and Delay Prevention System**

FlowGuard helps small project teams plan work, understand task dependencies, identify schedule-critical tasks and workload bottlenecks, simulate the impact of delays, and generate actionable project status reports.

## Project Documents
- [Concept and Tools](CONCEPT_AND_TOOLS.md)
- [Project Requirements (SRS)](REQUIREMENTS.md)
- [Project Development Plan](docs/PROJECT_PLAN.md)
- [Software Design Diagrams](docs/designs/DESIGN_DIAGRAMS.md)
- [UI/UX Design Specification](docs/ui-ux/UI_UX.md)
- [UI/UX Wireframes](WIREFRAMES.md)
- [Figma Prototype Link](docs/ui-ux/FIGMA_LINK.md)
- [Testing Plan](docs/TESTING.md)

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

## Current Status
This repository currently contains the project documentation, requirements, design diagrams, wireframes, and testing plan. Application implementation is tracked via the repository's GitHub Issues (`EPIC-01` through `EPIC-04`).

## Team
- John Youssef
- Hussien Antar
- Abdelaziz Kholif

## Project Structure

```text
FlowGuard/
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
