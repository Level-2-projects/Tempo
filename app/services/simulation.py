"""What-if delays: recompute the schedule in memory; the saved plan is never touched."""
from .cpm import compute_schedule


def simulate_delays(durations, deps, delays):
    """delays: {task_id: extra_days}. Several tasks can be delayed at once."""
    for tid, d in delays.items():
        if tid not in durations:
            raise ValueError("That task doesn't exist in this project.")
        if not isinstance(d, int) or isinstance(d, bool) or d < 0:
            raise ValueError("Delay must be a whole number of days, 0 or more.")
    base = compute_schedule(durations, deps)
    shifted = dict(durations)
    for tid, d in delays.items():
        shifted[tid] += d
    sim = compute_schedule(shifted, deps)
    impact = sim["duration"] - base["duration"]
    return {
        "original_finish": base["duration"],
        "simulated_finish": sim["duration"],
        "impact_days": impact,
        "absorbed": impact == 0 and any(d > 0 for d in delays.values()),
        "newly_critical": [t for t, v in sim["tasks"].items()
                           if v["critical"] and not base["tasks"][t]["critical"]],
        "schedule": sim,
    }
