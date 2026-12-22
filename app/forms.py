"""Form validation, away from the routes.

Every rule that decides whether a submitted form is acceptable lives here, so a
route reads as "validate, save, redirect" and the rules can be tested without a
browser. Each function returns ``(values, None)`` or ``(None, message)``.
"""

from datetime import date

from .constants import (
    COMPLETED,
    DEFAULT_PRIORITY,
    DEFAULT_WORKLOAD_LIMIT,
    MAX_SKILL_NAME,
    PRIORITIES,
    STATUSES,
    TO_DO,
)
from .services.workdays import WEEKEND_CHOICES


def project_values(f):
    """Validate a new-project form."""
    name = f.get("name", "").strip()
    start = f.get("start_date") or date.today().isoformat()
    deadline = f.get("deadline") or None
    weekend = f.get("weekend", "fri,sat")
    error = None
    try:
        start_d = date.fromisoformat(start)
        deadline_d = date.fromisoformat(deadline) if deadline else None
    except ValueError:
        error = "Enter the dates in a valid format."
    if error is None and not name:
        error = "Give the project a name."
    elif error is None and weekend not in WEEKEND_CHOICES:
        error = "Pick one of the weekend options."
    elif error is None and deadline_d and deadline_d < start_d:
        error = "The deadline can't be before the start date."
    if error:
        return None, error
    return {
        "name": name,
        "description": f.get("description", "").strip(),
        "start_date": start_d.isoformat(),
        "weekend": weekend,
        "deadline": deadline_d.isoformat() if deadline_d else None,
    }, None


def workload_limit(raw, default=DEFAULT_WORKLOAD_LIMIT):
    """One rule, one place: the limit is a whole number of days, 1 or more."""
    raw = (raw or "").strip()
    try:
        limit = int(raw) if raw else default
        if limit < 1:
            raise ValueError
    except ValueError:
        raise ValueError("Workload limit must be a whole number of days, 1 or more.") from None
    return limit


def _number(f, key, minimum, message, optional=False):
    raw = f.get(key, "").strip()
    if raw == "":
        if optional:
            return None
        raise ValueError(message) from None
    try:
        n = int(raw)
    except ValueError:
        raise ValueError(message) from None
    if n < minimum:
        raise ValueError(message) from None
    return n


def parse_task_form(f, member_ids):
    """Validate a task form."""
    try:
        title = f.get("title", "").strip()
        if not title:
            raise ValueError("Give the task a title.")
        duration = _number(f, "duration", 1, "Duration must be a whole number of days, 1 or more.")
        optimistic = _number(f, "optimistic", 1, "Best case must be a whole number of days, 1 or more.", True)
        pessimistic = _number(
            f, "pessimistic", 1, "Worst case must be a whole number of days, 1 or more.", True
        )
        if optimistic and optimistic > duration:
            raise ValueError("Best case can't be longer than the expected duration.")
        if pessimistic and pessimistic < duration:
            raise ValueError("Worst case can't be shorter than the expected duration.")
        progress = _number(f, "progress", 0, "Progress must be a number from 0 to 100.", True) or 0
        if progress > 100:
            raise ValueError("Progress must be a number from 0 to 100.")
        actual = _number(
            f, "actual_duration", 1, "Revised duration must be a whole number of days, 1 or more.", True
        )
        skill = " ".join(f.get("skill", "").split())
        if len(skill) > MAX_SKILL_NAME:
            raise ValueError(f"A skill name can be at most {MAX_SKILL_NAME} characters.")
        priority, status = f.get("priority", DEFAULT_PRIORITY), f.get("status", TO_DO)
        if priority not in PRIORITIES:
            raise ValueError("Pick a priority: Low, Medium or High.")
        if status not in STATUSES:
            raise ValueError("Pick a valid status.")
        raw_assignee = f.get("assignee_id", "").strip()
        try:
            assignee = int(raw_assignee) if raw_assignee else None
        except ValueError:
            raise ValueError("Pick an assignee from the team list.") from None
        if assignee is not None and assignee not in member_ids:
            raise ValueError("Pick an assignee from the team list.")
    except ValueError as e:
        return None, str(e)
    if status == COMPLETED:
        progress = 100
    return {
        "title": title,
        "description": f.get("description", "").strip(),
        "duration": duration,
        "optimistic": optimistic,
        "pessimistic": pessimistic,
        "priority": priority,
        "status": status,
        "assignee_id": assignee,
        "progress": progress,
        "actual_duration": actual,
        "skill": skill,
    }, None
