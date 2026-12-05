# FlowGuard – UI/UX Wireframes

## Figma
**Figma file:** `ADD_YOUR_FIGMA_FILE_URL_HERE`

Replace the placeholder above (and in [FIGMA_LINK.md](docs/ui-ux/FIGMA_LINK.md)) with the actual Figma share link after creating the design. Set link permission to **Anyone with the link – can view** so the instructor and team can open it.

## Design Direction
- **Layout:** Desktop-first SaaS web dashboard with persistent left sidebar navigation.
- **Theme:** Dark Navy primary background (`#0F172A`), Slate cards (`#1E293B`), Electric Blue primary accent (`#3B82F6`).
- **Status Badges:** `To Do` (Slate), `In Progress` (Amber), `Blocked` (Orange/Red), `Completed` (Emerald), `Critical` (Coral Red).
- **Focus:** Clarity of dependencies, CPM metrics, workload bottlenecks, and before/after delay comparison.

## Screens to Create in Figma

1. **Login (`US-01`):** FlowGuard branding, email/password inputs, validation message, Sign In button.
2. **Dashboard (`US-02`, `US-09`):** Project selector, KPI cards (Total Tasks, Completed, Critical Tasks, Bottlenecks), progress bar, workload alerts, and critical tasks summary.
3. **Tasks Management & Task Details (`US-03` – `US-06`):** Filterable task table (Title, Assignee, Duration, Priority, Status, Dependencies), Add/Edit/Delete actions, and dependency selector with cycle warning.
4. **Schedule Analysis (`US-07`, `US-08`):** Visual Dependency Graph (DAG) + CPM table (`ES`, `EF`, `LS`, `LF`, `Slack`) with critical path highlighted.
5. **Delay Simulator & Recommendations (`US-10`, `US-11`):** Task selector, delay input, Run Simulation button, Original vs. Simulated Finish comparison, and Accept/Reject reassignment suggestions.
6. **Project Reports (`US-12`):** Printable/exportable summary of completion time, critical path, bottlenecks, and assignments (with empty-project state).

## Low-Fidelity Layout Sketches

### Dashboard
```text
+-----------------------------------------------------------------------+
| FlowGuard                         [ Project: Capstone v ]   [ User ]  |
+---------------+-------------------------------------------------------+
| > Dashboard   | Project Overview                      [+ New Project] |
|   Projects    | +-----------+ +-----------+ +-----------+ +---------+ |
|   Tasks       | | Total: 12 | | Done: 5   | | Critical:3| | Alerts:1| |
|   Schedule    | +-----------+ +-----------+ +-----------+ +---------+ |
|   Simulator   |                                                       |
|   Reports     | Progress  [##############............]  42%           |
|               |                                                       |
|               | Critical Path Tasks      | Workload Bottlenecks       |
|               | - T1: DB Schema (3d)     | ! Hussien: 14d / 10d limit |
|               | - T3: CPM Engine (5d)    |   -> Suggest reassignment  |
|               | - T6: UI Integration(4d) |                            |
+---------------+-------------------------------------------------------+
```

### Schedule Analysis (Dependency Graph & CPM)
```text
+-----------------------------------------------------------------------+
| FlowGuard / Schedule Analysis                    Estimated Finish: 12d|
+---------------+-------------------------------------------------------+
|   Dashboard   | Dependency Graph (DAG)         [ * Critical Path ]    |
|   Projects    |   [T1: DB (3d)]* ---> [T3: CPM (5d)]* ---> [T6: UI]*  |
|   Tasks       |         \                                             |
| > Schedule    |          +----------> [T2: Auth (2d)]                 |
|   Simulator   |                                                       |
|   Reports     | CPM Schedule Table                                    |
|               | Task      | Dur | ES | EF | LS | LF | Slack | Crit?   |
|               | T1: DB    |  3  |  0 |  3 |  0 |  3 |   0   | YES     |
|               | T2: Auth  |  2  |  3 |  5 |  6 |  8 |   3   | NO      |
|               | T3: CPM   |  5  |  3 |  8 |  3 |  8 |   0   | YES     |
+---------------+-------------------------------------------------------+
```

### Delay Simulator & Reassignment Recommendations
```text
+-----------------------------------------------------------------------+
| FlowGuard / Delay Simulator                                           |
+---------------+-------------------------------------------------------+
|   Dashboard   | Select Task: [ T3: CPM Engine      v ]                |
|   Tasks       | Delay Duration (days): [  3  ]     [ Run Simulation ] |
|   Schedule    |                                                       |
| > Simulator   | +-------------------------+ +-----------------------+ |
|   Reports     | | Original Project Finish | | Simulated Finish      | |
|               | | Day 12                  | | Day 15 (+3 days)      | |
|               | +-------------------------+ +-----------------------+ |
|               |                                                       |
|               | Reassignment Recommendation (Advisory)                |
|               | Move "T4: Testing" from Hussien (14d) -> Abdelaziz(5d)|
|               | Expected benefit: Removes overload & saves 2 days.    |
|               |                         [ Accept ]   [ Reject ]       |
+---------------+-------------------------------------------------------+
```

## Prototype Checklist
- [ ] Create all six screens using the Dark Navy & Electric Blue palette.
- [ ] Link Login → Dashboard → Tasks → Task Details.
- [ ] Link Dashboard → Schedule Analysis → Delay Simulator → Project Reports.
- [ ] Add realistic sample tasks, CPM timings, and a workload bottleneck state.
- [ ] Paste the public Figma view link into this document and [FIGMA_LINK.md](docs/ui-ux/FIGMA_LINK.md).
