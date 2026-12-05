# FlowGuard – Software Design Diagrams

The diagrams below describe the MVP architecture and behavioral flows for **FlowGuard**, synchronized with `REQUIREMENTS.md` (`EPIC-01` – `EPIC-04`). They use standard Mermaid syntax so GitHub renders them natively.

## 1. Use Case Diagram

```mermaid
flowchart LR
    PM["Project Manager"]
    TM["Team Member"]

    subgraph FG["FlowGuard System"]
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

    TM --> UC1
    TM --> UC6
    TM --> UC12
```

## 2. Class Diagram

```mermaid
classDiagram
    class User {
      +int id
      +string name
      +string email
      +string password_hash
      +string role
      +int workload_limit
      +authenticate(password) bool
    }

    class Project {
      +int id
      +string name
      +string description
      +date start_date
      +int owner_id
      +create()
      +update()
      +get_progress() float
    }

    class Task {
      +int id
      +string title
      +string description
      +int duration
      +string priority
      +string status
      +int project_id
      +int assignee_id
      +int es
      +int ef
      +int ls
      +int lf
      +int slack
      +bool is_critical
      +update_details()
      +update_status(new_status)
    }

    class Dependency {
      +int id
      +int project_id
      +int predecessor_id
      +int successor_id
      +creates_cycle() bool
    }

    class ScheduleAnalysis {
      +int project_id
      +int total_duration
      +list~Task~ critical_path
      +calculate_cpm()
      +get_dependency_graph()
    }

    class BottleneckDetector {
      +int project_id
      +detect_overloaded_members() list
      +calculate_member_load(user_id) int
    }

    class DelaySimulation {
      +int id
      +int task_id
      +int delay_duration
      +int original_finish
      +int simulated_finish
      +int impact_days
      +simulate()
    }

    class ReassignmentRecommendation {
      +int task_id
      +int from_user_id
      +int to_user_id
      +string reason
      +recommend(project_id) list
      +apply()
    }

    class ProjectReport {
      +int project_id
      +int estimated_completion
      +list critical_path
      +list bottlenecks
      +list assignments
      +generate()
    }

    User "1" --> "0..*" Project : owns
    Project "1" --> "0..*" Task : contains
    User "0..1" --> "0..*" Task : assigned to
    Task "1" --> "0..*" Dependency : predecessor / successor
    Project "1" --> "1" ScheduleAnalysis : analyzed by
    Project "1" --> "1" BottleneckDetector : checked by
    Task "1" --> "0..*" DelaySimulation : tested in
    Project "1" --> "0..*" ReassignmentRecommendation : suggests
    Project "1" --> "0..*" ProjectReport : exports
```

## 3. Database Entity-Relationship Diagram (SQLite)

```mermaid
erDiagram
    USERS ||--o{ PROJECTS : "owns"
    USERS ||--o{ TASKS : "assigned_to"
    PROJECTS ||--o{ TASKS : "has"
    PROJECTS ||--o{ DEPENDENCIES : "contains"
    TASKS ||--o{ DEPENDENCIES : "predecessor"
    TASKS ||--o{ DEPENDENCIES : "successor"
    TASKS ||--o{ DELAY_SIMULATIONS : "simulated_for"

    USERS {
        INTEGER id PK
        TEXT name
        TEXT email UK
        TEXT password_hash
        TEXT role
        INTEGER workload_limit
    }

    PROJECTS {
        INTEGER id PK
        TEXT name
        TEXT description
        TEXT start_date
        INTEGER owner_id FK
        TEXT created_at
    }

    TASKS {
        INTEGER id PK
        INTEGER project_id FK
        INTEGER assignee_id FK
        TEXT title
        TEXT description
        INTEGER duration
        TEXT priority
        TEXT status
    }

    DEPENDENCIES {
        INTEGER id PK
        INTEGER project_id FK
        INTEGER predecessor_id FK
        INTEGER successor_id FK
    }

    DELAY_SIMULATIONS {
        INTEGER id PK
        INTEGER task_id FK
        INTEGER delay_duration
        INTEGER original_finish
        INTEGER simulated_finish
        TEXT created_at
    }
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
- Reassignment recommendations require explicit Project Manager confirmation before updating `assignee_id`.
