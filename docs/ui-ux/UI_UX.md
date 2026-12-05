# FlowGuard - UI/UX Design Specification

## 1. Design Overview
FlowGuard uses a modern SaaS dashboard interface designed to make project scheduling, dependency tracking, workload bottleneck detection, and delay-risk analysis immediately understandable.

## 2. Visual Identity
- **Primary Background:** Dark Navy (`#0F172A`)
- **Surface / Cards:** Slate Navy (`#1E293B`) with subtle borders (`#334155`)
- **Primary Accent:** Electric Blue (`#3B82F6`)
- **Critical / Alert Accent:** Coral Red (`#EF4444`) for Critical Path & Overloaded Bottlenecks
- **Success / Warning:** Emerald (`#10B981`) for Completed, Amber (`#F59E0B`) for In Progress / Warnings
- **Text:** Crisp White (`#F8FAFC`) and Muted Slate (`#94A3B8`)
- **Style:** Modern, clean, minimal, desktop-first responsive SaaS layout

## 3. Navigation Structure
- **Sidebar Navigation:**
  - Dashboard
  - Projects
  - Tasks & Dependencies
  - Schedule Analysis (CPM & Graph)
  - Delay Simulator
  - Project Reports
  - Logout / Profile

## 4. Main Screens

### Screen 1: Login (`US-01`)
**Purpose:** Authenticate registered users before accessing projects.
- FlowGuard logo and tagline
- Email and password inputs
- Clear inline error banner on invalid credentials
- Sign In button

### Screen 2: Dashboard (`US-02`, `US-09`)
**Purpose:** Give the Project Manager a quick health overview of the selected project.
- Project switcher & "+ New Project" button
- KPI summary cards: Total Tasks, Completed, Critical Tasks, Overloaded Members
- Overall progress bar
- Workload Bottlenecks alert panel (highlighting members over their `workload_limit`)
- Critical tasks & upcoming tasks quick list

### Screen 3: Tasks Management & Task Details (`US-03` – `US-06`)
**Purpose:** Organize project tasks, priorities, assignees, and dependencies.
- Tasks table/board with filters (Status, Priority, Assignee)
- Columns: Title, Assignee, Duration (days), Priority (`Low` / `Medium` / `High`), Status (`To Do`, `In Progress`, `Blocked`, `Completed`, `Cancelled`), Dependencies
- "+ Add Task" button and Edit / Delete (with confirmation modal) actions
- Task Details / Dependency Editor with cycle-validation feedback

### Screen 4: Schedule Analysis (`US-07`, `US-08`)
**Purpose:** Visualize the DAG dependency graph and display CPM scheduling results.
- Interactive Dependency Graph (nodes = tasks, directed edges = dependencies; independent tasks shown cleanly without edges)
- Critical Path highlighted in Coral Red / Electric Blue badge
- CPM Table showing `ES`, `EF`, `LS`, `LF`, `Slack`, and `Is Critical`
- Estimated project duration badge

### Screen 5: Delay Simulator & Recommendations (`US-10`, `US-11`)
**Purpose:** Test hypothetical delays without modifying the baseline plan and review reassignment suggestions.
- Task selector dropdown + Delay duration input (non-negative validation)
- "Run Simulation" button
- Comparison cards: Original Project Finish vs. Simulated Project Finish + Delay Impact summary
- Advisory Reassignment Recommendations panel (shows overloaded -> available member suggestion with Accept / Reject buttons)

### Screen 6: Project Reports (`US-12`)
**Purpose:** Consolidate schedule, critical path, workload risks, and assignments into one shareable view.
- Estimated completion time
- Critical path summary
- Detected workload bottlenecks
- Full task assignment breakdown
- Clean empty-project state message when no tasks exist

## 5. UX Guidelines
- Keep sidebar navigation consistent across all authenticated screens.
- Highlight critical tasks (`Slack == 0`) and overloaded team members visually.
- Validate all inputs inline with clear, human-readable error messages.
- Require explicit confirmation before deleting tasks or applying reassignment recommendations.
- Handle empty states gracefully (no tasks, no dependencies, no bottlenecks).

## 6. Prototype Status
The screens described above represent the unified UI/UX specification for FlowGuard. Update [FIGMA_LINK.md](FIGMA_LINK.md) and [WIREFRAMES.md](../../WIREFRAMES.md) once the Figma prototype URL is published.
