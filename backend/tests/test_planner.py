import pytest

from engine.planner import (
    Candidate,
    build_plan,
    group_into_days,
    order_with_prerequisites,
    priority_score,
)


def candidate(activity_id, hours, importance=1.0, confidence=0.8, boost=1.0):
    return Candidate(
        activity_id=activity_id,
        hours=hours,
        importance=importance,
        confidence=confidence,
        boost=boost,
    )


def test_priority_is_product_of_factors():
    assert priority_score(0.8, 0.5, 1.0, 1.0) == pytest.approx(0.4)


def test_priority_is_reduced_when_activity_does_not_fit():
    fits = priority_score(1.0, 0.8, 1.0, 1.0)
    too_long = priority_score(1.0, 0.8, 0.5, 1.0)
    assert too_long == pytest.approx(fits / 2)


def test_boost_raises_priority():
    assert priority_score(1.0, 0.5, 1.0, 1.5) == pytest.approx(0.75)


def test_prerequisite_is_moved_before_dependent():
    order = order_with_prerequisites(("b", "a", "c"), (("a", "b"),))
    assert order.index("a") < order.index("b")


def test_prerequisite_edges_for_missing_activities_are_ignored():
    assert order_with_prerequisites(("a", "b"), (("x", "b"),)) == ("a", "b")


def test_cyclic_prerequisites_terminate():
    order = order_with_prerequisites(("a", "b"), (("a", "b"), ("b", "a")))
    assert set(order) == {"a", "b"}


def test_plan_orders_by_priority_then_enforces_prerequisites():
    candidates = [
        candidate("revise", 3, confidence=0.85),
        candidate("review", 1.5, confidence=0.85),
        candidate("walkthrough", 2, confidence=0.9),
    ]
    edges = (("revise", "review"), ("revise", "walkthrough"))
    plan = build_plan(candidates, edges, total_hours=10)
    ids = [item.activity_id for item in plan.scheduled]
    assert ids.index("revise") < ids.index("review")
    assert ids.index("revise") < ids.index("walkthrough")


def test_plan_fits_activities_into_budget():
    candidates = [
        candidate("a", 3, confidence=0.9),
        candidate("b", 3, confidence=0.8),
        candidate("c", 3, confidence=0.7),
    ]
    plan = build_plan(candidates, (), total_hours=6)
    assert [i.activity_id for i in plan.scheduled] == ["a", "b"]
    assert [i.activity_id for i in plan.extra] == ["c"]


def test_smaller_lower_priority_item_can_still_fit():
    candidates = [
        candidate("big", 5, confidence=0.9),
        candidate("huge", 8, confidence=0.8),
        candidate("small", 1, confidence=0.5),
    ]
    plan = build_plan(candidates, (), total_hours=6)
    assert [i.activity_id for i in plan.scheduled] == ["big", "small"]
    assert [i.activity_id for i in plan.extra] == ["huge"]


def test_dependent_goes_to_extra_when_its_prerequisite_does_not_fit():
    candidates = [
        candidate("foundation", 6, confidence=0.9),
        candidate("advanced", 1, confidence=0.8),
    ]
    plan = build_plan(candidates, (("foundation", "advanced"),), total_hours=4)
    assert plan.scheduled == ()
    assert {i.activity_id for i in plan.extra} == {"foundation", "advanced"}


def test_ranks_are_sequential_from_one():
    plan = build_plan([candidate("a", 1), candidate("b", 1)], (), total_hours=5)
    assert [i.rank for i in plan.scheduled] == [1, 2]


def test_empty_candidates_give_empty_plan():
    plan = build_plan([], (), total_hours=5)
    assert plan.scheduled == () and plan.extra == ()


def test_days_split_activity_across_days():
    days = group_into_days([("a", 3.0), ("b", 1.0)], hours_per_day=2.0)
    assert [d.hours for d in days] == [2.0, 2.0]
    assert [(s.activity_id, s.hours) for s in days[0].slots] == [("a", 2.0)]
    assert [(s.activity_id, s.hours) for s in days[1].slots] == [("a", 1.0), ("b", 1.0)]
    first_part = days[0].slots[0]
    assert (first_part.part, first_part.parts) == (1, 2)


def test_days_keep_whole_activity_when_it_fits():
    days = group_into_days([("a", 1.5), ("b", 1.5)], hours_per_day=3.0)
    assert len(days) == 1
    assert all(s.parts == 1 for s in days[0].slots)


def test_no_activities_means_no_days():
    assert group_into_days([], hours_per_day=2.0) == ()
