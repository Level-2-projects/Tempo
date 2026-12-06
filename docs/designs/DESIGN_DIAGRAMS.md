# Tempo – Software Design Diagrams

The diagrams below describe the MVP architecture and behavioral flows for **Tempo**, synchronized with `REQUIREMENTS.md` (`EPIC-01` – `EPIC-05`). They use standard Mermaid syntax so GitHub renders them natively.

## 1. Use Case Diagram

```mermaid
flowchart LR
    PM["Project Manager"]
    TM["Team Member"]

    subgraph FG["Tempo System"]
      UC1(("Log In"))
      UC2(("Create Project"))
      UC3(("Manage Tasks - Add/Edit/Delete"))
      UC4(("Assign Tasks"))
      UC5(("Define & Validate Dependencies"))
      UC6(("Visualize Dependency Graph"))
      UC7(("Calculate Critical Path - CPM"))
      UC8(("Detect Workload Bottlenecks"))
      UC9(("Simulate Task Delay"))
      UC10(("Recommend Task Reassignment"))
      UC11(("Generate Project Report"))
      UC12(("Update Task Status"))
      UC13(("View Gantt Timeline and Success Chance"))
      UC14(("Move Tasks on Kanban Board"))
      UC15(("Manage Team and Workload Limits"))
      UC16(("Export CSV / Print Report"))
      UC17(("Switch Language EN / AR"))
    end

    PM --> UC1
    PM --> UC2
    PM --> UC3
    PM --> UC4
    PM --> UC5
    PM --> UC6
    PM --> UC7
    PM --> UC8
    PM --> UC9
    PM --> UC10
    PM --> UC11
    PM --> UC13
    PM --> UC15
    PM --> UC16

    TM --> UC1
    TM --> UC6
    TM --> UC12
    TM --> UC14
    TM --> UC17
    PM --> UC14
```

## 2. Class Diagram

Entities mirror the SQLite tables; the analysis classes are the pure-Python services in `app/services/` (no Flask inside).

```mermaid
classDiagram
    class User {
      +int id
      +string name
      +string email
      +string password_hash
    }

    class Project {
      +int id
      +string name
      +string description
      +date start_date
      +date deadline
      +string weekend
      +int owner_id
    }

    class Member {
      +int project_id
      +int user_id
      +string role
      +int workload_limit
    }

    class Task {
      +int id
      +string title
      +string description
      +int duration
      +int optimistic
      +int pessimistic
      +string priority
      +string status
      +int progress
      +int actual_duration
      +int assignee_id
    }

    class Dependency {
      +int id
      +int predecessor_id
      +int successor_id
    }

    class CPM {
      <<service>>
      +compute(tasks, deps) schedule
      +has_cycle(deps) bool
      +near_threshold int
    }

    class Workdays {
      <<service>>
      +to_date(start, day_index, weekend) date
    }

    class Bottleneck {
      <<service>>
      +member_loads(tasks) dict
      +remaining_work(task) float
    }

    class Simulation {
      <<service>>
      +simulate(task_id, extra_days) result
    }

    class MonteCarlo {
      <<service>>
      +run(tasks, deps, runs=1000) P50_P80_P90_chance
    }

    class Risk {
      <<service>>
      +score(task) int
      +early_warning(plan, forecast) banner
    }

    class Reassign {
      <<service>>
      +recommend(tasks, limits, slack, names) list
    }

    User "1" --> "0..*" Project : owns
    Project "1" --> "1..*" Member : has
    User "1" --> "0..*" Member : joins as
    Project "1" --> "0..*" Task : contains
    User "0..1" --> "0..*" Task : assigned to
    Task "1" --> "0..*" Dependency : predecessor / successor
    Project ..> CPM : analyzed by
    CPM ..> Workdays : real dates
    Project ..> Bottleneck : checked by
    Project ..> Simulation : what-if
    Project ..> MonteCarlo : success chance
    Task ..> Risk : scored by
    Bottleneck ..> Reassign : feeds
```

## 3. Database Entity-Relationship Diagram (SQLite)

Matches `app/schema.sql`. Delay simulations are never stored (they run in memory).

```mermaid
erDiagram
    USERS ||--o{ PROJECTS : "owns"
    USERS ||--o{ MEMBERS : "joins"
    PROJECTS ||--o{ MEMBERS : "has"
    USERS ||--o{ TASKS : "assigned_to"
    PROJECTS ||--o{ TASKS : "has"
    PROJECTS ||--o{ DEPENDENCIES : "contains"
    TASKS ||--o{ DEPENDENCIES : "predecessor"
    TASKS ||--o{ DEPENDENCIES : "successor"

    USERS {
        INTEGER id PK
        TEXT name
        TEXT email UK
        TEXT password_hash
    }

    PROJECTS {
        INTEGER id PK
        TEXT name
        TEXT description
        TEXT start_date
        TEXT deadline
        TEXT weekend
        INTEGER owner_id FK
        TEXT created_at
    }

    MEMBERS {
        INTEGER project_id PK, FK
        INTEGER user_id PK, FK
        TEXT role
        INTEGER workload_limit
    }

    TASKS {
        INTEGER id PK
        INTEGER project_id FK
        INTEGER assignee_id FK
        TEXT title
        TEXT description
        INTEGER duration
        INTEGER optimistic
        INTEGER pessimistic
        TEXT priority
        TEXT status
        INTEGER progress
        INTEGER actual_duration
    }

    DEPENDENCIES {
        INTEGER id PK
        INTEGER project_id FK
        INTEGER predecessor_id FK
        INTEGER successor_id FK
    }
```

## 3b. Architecture Diagram

```mermaid
flowchart LR
    Browser["Browser<br/>HTML5 + CSS3 + JavaScript<br/>charts.js, board.js, motion.js"]
    subgraph Flask["Flask app (app/)"]
      Routes["auth.py + views.py<br/>routes / controllers"]
      I18N["i18n.py<br/>EN / AR translation"]
      Services["services/<br/>cpm, workdays, bottleneck, simulation,<br/>montecarlo, risk, reassign"]
      DB["db.py"]
    end
    SQLite[("SQLite<br/>instance/*.sqlite")]
    Browser -- "HTTP form / fetch" --> Routes
    Routes --> Services
    Routes --> DB
    DB --> SQLite
    Routes -- "Jinja HTML" --> I18N --> Browser
```

## 3c. Sequence Diagram - Drag a Card on the Board

```mermaid
sequenceDiagram
    actor U as Team Member
    participant B as board.js
    participant V as views.py (/tasks/id/move)
    participant D as SQLite
    U->>B: Drag card to "In Progress"
    B->>V: POST new status
    V->>V: Check login, membership, own-task permission
    alt allowed
      V->>D: UPDATE tasks SET status
      V-->>B: 200 OK
      B-->>U: Card stays in new column
    else not allowed
      V-->>B: 403 / 404
      B-->>U: Card returns to old column
    end
```

## 4. Activity Diagram – CPM Schedule & Bottleneck Analysis

```mermaid
flowchart TD
    A(["Start"]) --> B["Load project tasks and dependencies"]
    B --> C{"Project has tasks?"}
    C -- No --> D["Display empty-project state"]
    D --> Z(["End"])
    C -- Yes --> E{"DAG valid - no cycles?"}
    E -- No --> F["Show circular dependency error"]
    F --> Z
    E -- Yes --> G["Run topological sort"]
    G --> H["Forward pass: compute ES and EF"]
    H --> I["Backward pass: compute LS, LF, and Slack"]
    I --> J["Mark tasks with Slack == 0 as Critical"]
    J --> K["Sum active durations per assignee"]
    K --> L{"Any assignee load > workload_limit?"}
    L -- Yes --> M["Flag overloaded members and risky tasks"]
    L -- No --> N["Report balanced workload"]
    M --> O["Render Critical Path, Graph, and Bottlenecks"]
    N --> O
    O --> Z
```

## 5. Activity Diagram – Delay Simulation

```mermaid
flowchart TD
    A(["Start"]) --> B["Select project"]
    B --> C["Load tasks and dependencies"]
    C --> D{"Dependency graph valid?"}
    D -- No --> E["Show validation error"]
    E --> Z(["End"])
    D -- Yes --> F["Calculate original CPM schedule"]
    F --> G["Select task and enter hypothetical delay"]
    G --> H{"Delay >= 0?"}
    H -- No --> I["Show validation error: negative delay rejected"]
    I --> G
    H -- Yes --> J["Temporarily add delay to task duration in memory"]
    J --> K["Recalculate CPM schedule"]
    K --> L["Compare original vs. simulated finish"]
    L --> M["Display impact and optional reassignment recommendation"]
    M --> N["Discard temporary simulation changes"]
    N --> Z
```

## 6. State Diagram – Task Lifecycle

```mermaid
stateDiagram-v2
    [*] --> ToDo
    ToDo --> InProgress: Start task
    InProgress --> Blocked: Dependency or issue blocks work
    Blocked --> InProgress: Blocker resolved
    InProgress --> Completed: Finish task
    ToDo --> Cancelled: Cancel task
    InProgress --> Cancelled: Cancel task
    Completed --> [*]
    Cancelled --> [*]
```

## 7. Design Notes
- A project contains zero or more tasks; an empty project gracefully displays an empty state instead of misleading schedule metrics.
- Dependencies connect tasks within the same project and are validated using cycle detection (DFS / Kahn's algorithm) before saving.
- Independent tasks (no dependencies) are supported in CPM; project duration equals the longest task duration.
- Delay simulations execute in memory and never overwrite the saved baseline plan.
- Workload limits belong to the project membership (`members`), so one person can have different limits per project.
- The forecast uses each task's revised duration when set; the plan uses expected durations only. The difference is the slip.
- Reassignment recommendations require explicit Project Manager confirmation before updating `assignee_id`.
