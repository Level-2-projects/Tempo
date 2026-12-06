# Tempo - Enhancements (EPIC-05: Early Warning & Forecasting)

The MVP answers "what is the plan?". EPIC-05 answers "is the plan still true, and what will break it?".

| Story | Feature | Where it lives |
|---|---|---|
| US-13 | Gantt timeline (critical = red, near-critical = amber, dashed slack, progress, deadline line) | `app/static/charts.js`, `schedule.html` |
| US-14 | Real dates that skip days off | `services/workdays.py` |
| US-15 | Near-critical tasks (slack 1 to 2 days) | `services/cpm.py` (`near_threshold`) |
| US-16 | Actual vs planned: revised days + progress feed the forecast; banner warns | `views.analyze`, `services/risk.py` (`early_warning`) |
| US-17 | Success chance by simulation (best / expected / worst per task) | `services/montecarlo.py` |
| US-18 | Task risk score, CSV export, printable report | `services/risk.py`, `report.html` |

## Scenarios
- **US-13** Given a project with tasks, when the Schedule page opens, then each task is a bar positioned by its earliest start, with slack drawn as a dashed extension and a deadline marker when a deadline exists.
- **US-14** Given a start date and days off, when dates are shown, then no task starts or finishes on a day off.
- **US-15** Given a task with 1 or 2 days of slack, when the schedule is calculated, then it is marked near-critical.
- **US-16** Given a task that is taking longer, when the manager (or the assignee) enters a revised duration, then the forecast moves, the banner shows the slip, and the original plan stays visible for comparison.
- **US-17** Given best and worst case estimates (or the 20% / 50% default), when the page loads, then 1,000 runs produce P50/P80/P90 finish days and the chance of meeting the deadline.
- **US-18** Given a populated project, when the report is opened, then it lists the critical path, bottlenecks, assignments with dates and risk, and can be printed or downloaded as CSV.

## How the numbers work
- **Forecast** = CPM using each task's revised duration if set, otherwise its expected duration. **Plan** = CPM using expected durations only. The difference is the slip.
- **Success chance**: each run draws every task duration from a triangular distribution (best, expected, worst), runs the forward pass, and records the finish. The chance is the share of runs finishing within the deadline. The seed is the project id, so numbers don't jitter on refresh.
- **Risk score (0-100)**: slack (up to 40) + priority (up to 20) + owner overloaded or missing (up to 20) + number of tasks waiting on it (up to 20) + blocked (10), capped at 100. High >= 60, Medium >= 35.
- **Workload** = remaining days (duration x unfinished share) per person, compared with their per-project limit.

## Design decisions to mention in the report
- Workload limit moved from `User` to the project membership, so one person can have different limits per project.
- Cancelled tasks leave the schedule; their dependency rows stay in the database.
- Delay simulations are never saved (they run in memory), so `DELAY_SIMULATIONS` is not needed in the ERD.
- Team members can only change status, progress and revised days on their own tasks.

## Ideas for later
Skills tags for smarter reassignment, Start-to-Start / Finish-to-Finish dependencies, e-mail alerts, and learning each member's estimation bias from finished tasks.
