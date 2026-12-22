# Tempo - Project Development Plan

## Phase 1: Requirements Analysis (Completed)
- Define the project problem and target users.
- Define functional and non-functional requirements (`docs/requirements.md`).
- Synchronize `EPIC-01` – `EPIC-04` and `US-01` – `US-12` with GitHub Issues.

## Phase 2: System Design (Documentation Complete — Figma Prototype Pending)
- [x] Use Case Diagram (`DESIGN_DIAGRAMS.md`)
- [x] Class Diagram (`DESIGN_DIAGRAMS.md`)
- [x] Database ERD for SQLite (`DESIGN_DIAGRAMS.md`)
- [x] Activity Diagrams for CPM/Bottlenecks & Delay Simulation (`DESIGN_DIAGRAMS.md`)
- [x] State Diagram for Task Lifecycle (`DESIGN_DIAGRAMS.md`)
- [x] UI/UX Specification & Wireframes (`UI_UX.md`, `WIREFRAMES.md`)
- [x] Create Figma Design System & 6 App Screens (`FIGMA_LINK.md`)
- [ ] Wire interactive click-through Prototype noodles in Figma and set sharing to Anyone with link

## Phase 3: Development (EPIC-01 to EPIC-05 first version implemented)
- Set up Flask app structure, `requirements.txt`, and SQLite database schema.
- Implement user authentication and project/task CRUD (`EPIC-01`).
- Implement dependency validation (cycle detection) and DAG visualization (`EPIC-02`).
- Implement CPM engine, bottleneck detector, and delay simulator (`EPIC-03`).
- Implement reassignment recommendations and project status reports (`EPIC-04`).
- Build the dark teal frontend screens (English / Arabic).

## Phase 4: Testing
- Write `pytest` unit and integration tests covering `TC-01` – `TC-20` (`TESTING.md`).
- Perform manual UI and workflow testing across all screens.
- Fix identified issues and document test results.

## Phase 5: Delivery
- Finalize documentation and close completed GitHub Issues.
- Review code quality and repository structure.
- Prepare final college project demonstration.

## Next steps
- Review the code as a team and split it into pull requests (see [GIT_WORKFLOW.md](GIT_WORKFLOW.md)).
- Replace the placeholder secret key, add skills tags for reassignment, and polish the Figma prototype so it matches the built UI.
- Record test results and prepare the demo with `python seed.py`.
