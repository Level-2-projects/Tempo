"""Turn working-day offsets into real calendar dates, skipping weekends."""

from datetime import timedelta

DAY_INDEX = {"mon": 0, "tue": 1, "wed": 2, "thu": 3, "fri": 4, "sat": 5, "sun": 6}
WEEKEND_CHOICES = {"fri,sat": "Friday and Saturday", "sat,sun": "Saturday and Sunday", "": "Work every day"}


def parse_weekend(text):
    return tuple(DAY_INDEX[p] for p in (text or "").split(",") if p in DAY_INDEX)


def next_workday(d, weekend):
    while d.weekday() in weekend:
        d += timedelta(days=1)
    return d


def workday_date(start, index, weekend=(4, 5)):
    """Date of the index-th working day (0 = first working day on/after start)."""
    d = next_workday(start, weekend)
    while index > 0:
        d += timedelta(days=1)
        if d.weekday() not in weekend:
            index -= 1
    return d


def workdays_between(start, end, weekend=(4, 5)):
    """Number of working days in [start, end], both inclusive."""
    count, d = 0, start
    while d <= end:
        if d.weekday() not in weekend:
            count += 1
        d += timedelta(days=1)
    return count
