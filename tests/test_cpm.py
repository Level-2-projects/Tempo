from datetime import date

import pytest
from app.services import bottleneck, montecarlo, reassign, risk, simulation
from app.services.cpm import CycleError, compute_schedule, would_create_cycle
from app.services.workdays import workday_date, workdays_between

# A(3) -> C(5) -> D(4);  A -> B(2) -> D        (same numbers as the wireframes)
DUR = {"A": 3, "B": 2, "C": 5, "D": 4}
DEPS = [("A", "B"), ("A", "C"), ("C", "D"), ("B", "D")]


def test_tc13_cpm_values_and_critical_path():
    s = compute_schedule(DUR, DEPS)
    assert s["duration"] == 12
    assert s["critical_path"] == ["A", "C", "D"]
    b = s["tasks"]["B"]
    assert (b["es"], b["ef"], b["ls"], b["lf"], b["slack"]) == (3, 5, 6, 8, 3)
    assert not b["critical"]


def test_tc14_independent_tasks_finish_equals_longest():
    s = compute_schedule({"x": 2, "y": 7, "z": 4}, [])
    assert s["duration"] == 7 and s["critical_path"] == ["y"]


def test_empty_project():
    assert compute_schedule({}, [])["duration"] == 0


def test_near_critical_flag():
    s = compute_schedule({"A": 3, "B": 2, "C": 5, "D": 4}, DEPS, near_threshold=3)
    assert s["tasks"]["B"]["near"] and not s["tasks"]["A"]["near"]


def test_tc11_cycle_detection():
    assert would_create_cycle([("A", "B"), ("B", "C")], "C", "A")  # A -> B -> C -> A
    assert would_create_cycle([], "A", "A")  # self dependency
    assert would_create_cycle([("A", "B")], "A", "C") is None
    with pytest.raises(CycleError):
        compute_schedule({"A": 1, "B": 1}, [("A", "B"), ("B", "A")])


def test_tc17_delay_simulation():
    assert simulation.simulate_delays(DUR, DEPS, {"C": 3})["simulated_finish"] == 15
    r = simulation.simulate_delays(DUR, DEPS, {"B": 3})  # fits inside B's 3 days of slack
    assert r["impact_days"] == 0 and r["absorbed"]
    r = simulation.simulate_delays(DUR, DEPS, {"B": 4})
    assert r["impact_days"] == 1 and "B" in r["newly_critical"]
    assert DUR["C"] == 5  # baseline untouched


@pytest.mark.parametrize("bad", [-1, 1.5, -0.5])
def test_tc18_invalid_delay_rejected(bad):
    """A delay must be a whole number of days and never negative."""
    with pytest.raises(ValueError):
        simulation.simulate_delays(DUR, DEPS, {"C": bad})


@pytest.mark.parametrize("delay, impact", [(0, 0), (1, 1), (3, 3), (10, 10)])
def test_delay_impact_on_the_critical_path(delay, impact):
    """C is critical: every day added to it moves the finish by the same number of days."""
    r = simulation.simulate_delays(DUR, DEPS, {"C": delay})
    assert r["impact_days"] == impact
    assert r["simulated_finish"] == 12 + impact


@pytest.mark.parametrize("delay, absorbed", [(1, True), (3, True), (4, False)])
def test_slack_absorbs_a_delay_up_to_its_size(delay, absorbed):
    """B has 3 days of slack, so 3 days are absorbed and 4 are not."""
    assert simulation.simulate_delays(DUR, DEPS, {"B": delay})["absorbed"] is absorbed


def test_real_dates_skip_weekend():
    sunday = date(2026, 12, 6)  # Egypt: Friday and Saturday off
    assert workday_date(sunday, 0) == date(2026, 12, 6)
    assert workday_date(sunday, 4) == date(2026, 12, 10)  # Thursday
    assert workday_date(sunday, 5) == date(2026, 12, 13)  # next Sunday
    assert workdays_between(sunday, date(2026, 12, 13)) == 6


def _mc_tasks(fixed):
    return [
        {"id": k, "duration": v, "optimistic": None, "pessimistic": None, "fixed": fixed}
        for k, v in DUR.items()
    ]


def test_montecarlo_no_uncertainty_matches_cpm():
    r = montecarlo.run(_mc_tasks(True), DEPS, runs=200, seed=1, deadline_day=12)
    assert r["min"] == r["max"] == 12 and r["on_time_chance"] == 1.0
    assert montecarlo.run(_mc_tasks(True), DEPS, runs=50, seed=1, deadline_day=11)["on_time_chance"] == 0.0
    assert r["criticality"]["B"] == 0.0 and r["criticality"]["C"] == 1.0


def test_montecarlo_uncertain_is_ordered_and_reproducible():
    r1 = montecarlo.run(_mc_tasks(False), DEPS, runs=500, seed=7, deadline_day=12)
    r2 = montecarlo.run(_mc_tasks(False), DEPS, runs=500, seed=7, deadline_day=12)
    assert r1 == r2
    assert r1["min"] <= r1["p50"] <= r1["p80"] <= r1["p90"] <= r1["max"]
    assert 0.0 < r1["on_time_chance"] < 1.0  # a tight deadline is genuinely uncertain
    assert sum(b["count"] for b in r1["histogram"]) == 500


def _task(i, title, dur, who, status="To Do", progress=0):
    return {
        "id": i,
        "title": title,
        "duration": dur,
        "assignee_id": who,
        "status": status,
        "progress": progress,
        "actual_duration": None,
        "priority": "Medium",
    }


def test_tc15_tc16_bottlenecks():
    tasks = [_task(1, "a", 8, 10), _task(2, "b", 6, 10), _task(3, "c", 5, 20)]
    over = bottleneck.detect(tasks, {10: 10, 20: 10})
    assert [(o["user_id"], o["excess"]) for o in over] == [(10, 4.0)]
    assert bottleneck.detect(tasks, {10: 20, 20: 10}) == []
    done = [_task(1, "a", 8, 10, status="Completed"), _task(2, "b", 6, 10)]
    assert bottleneck.detect(done, {10: 10}) == []  # finished work doesn't count


def test_tc19_reassignment():
    tasks = [_task(1, "a", 8, 10), _task(2, "b", 4, 10), _task(3, "c", 5, 20)]
    recs = reassign.recommend(tasks, {10: 10, 20: 10}, {1: 0, 2: 4, 3: 0}, {10: "Hussien", 20: "Abdelaziz"})
    assert len(recs) == 1 and recs[0]["task_id"] == 2 and recs[0]["to_id"] == 20  # most slack moves first
    full = [_task(1, "a", 8, 10), _task(2, "b", 6, 10), _task(3, "c", 10, 20)]
    assert reassign.recommend(full, {10: 10, 20: 10}, {}, {10: "H", 20: "A"}) == []


def test_risk_and_early_warning():
    s = compute_schedule(DUR, DEPS)
    tasks = [{"id": k, "status": "To Do", "priority": "High", "assignee_id": None} for k in DUR]
    sc = risk.score_tasks(tasks, s, DEPS, {}, {})
    assert sc["A"]["score"] > sc["B"]["score"]  # critical + many dependents beats the one with slack
    assert risk.early_warning(12, 12, 20, 0.95, [])["level"] == "ok"
    assert risk.early_warning(12, 14, 20, 0.9, ["C"])["level"] == "warn"
    assert risk.early_warning(12, 22, 20, 0.1, ["C"])["level"] == "danger"
