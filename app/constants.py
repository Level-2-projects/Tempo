"""Values the whole app agrees on.

Every bare number or repeated string that carries a rule lives here once, so a
change is made in one place instead of forty.
"""

# Task vocabulary -------------------------------------------------------------
TO_DO = "To Do"
IN_PROGRESS = "In Progress"
BLOCKED = "Blocked"
COMPLETED = "Completed"
CANCELLED = "Cancelled"

STATUSES = (TO_DO, IN_PROGRESS, BLOCKED, COMPLETED, CANCELLED)
BOARD_COLUMNS = (TO_DO, IN_PROGRESS, BLOCKED, COMPLETED)
ACTIVE_STATUSES = (COMPLETED, CANCELLED)  # work that leaves the schedule
PRIORITIES = ("Low", "Medium", "High")
DEFAULT_PRIORITY = "Medium"

# Schedule analysis -----------------------------------------------------------
NEAR_CRITICAL_DAYS = 2  # slack of 1-2 days is "near critical"
SIMULATION_RUNS = 1000  # Monte Carlo runs per page load
CHART_EXTRA_DAYS = 400  # room on the Gantt for a far deadline
CHART_TOP_RISKS = 5
CHART_TOP_CRITICALITY = 6

# Input limits ----------------------------------------------------------------
MAX_SKILL_NAME = 40
DEFAULT_WORKLOAD_LIMIT = 10
POINTS_MIN = -50
POINTS_MAX = 50
ERROR_TEXT_MAX = 300  # characters of an SMTP error kept in the log
PROGRESS_STEP = 25  # one click on "update progress"
REOPEN_PROGRESS = 90  # a reopened task is not done any more
