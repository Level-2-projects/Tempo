# Tempo - UI/UX Design Specification

## 1. Design Overview
Tempo uses a modern SaaS dashboard interface designed to make project scheduling, dependency tracking, workload bottleneck detection, and delay-risk analysis immediately understandable.

## 2. Visual Identity
Matches the running app (`app/static/style.css`); full token list in [FIGMA_SPEC.md](FIGMA_SPEC.md).
- **Background:** near-black green (`#050D0B`) with a soft teal glow
- **Surface / Cards:** translucent white (3.5%) with subtle borders (white 10%)
- **Primary Accent:** Teal (`#2DD4BF`), gradient `#22D3EE` to `#34D399` for progress
- **Critical / Alert:** Coral Red (`#F87171`) for the Critical Path and overloaded members
- **Success / Warning:** Green (`#34D399`) for Completed, Amber (`#FBBF24`) for Near-critical and warnings
- **Text:** `#F4FBF8` and muted `#8FA6A0`
- **Font:** Manrope (Cairo for Arabic). English and Arabic (RTL) interface.
- **Style:** dark, minimal, desktop-first, with a floating bottom navigation

## 3. Navigation Structure
- **Navigation (floating bar):**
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
- Tempo logo and tagline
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
The screens described above represent the unified UI/UX specification for Tempo. Update [FIGMA_LINK.md](FIGMA_LINK.md) and [WIREFRAMES.md](../../WIREFRAMES.md) once the Figma prototype URL is published.
