"""Prioritisation and time fitting (the 'propose-and-revise' step).

Pure functions. Conflict resolution decides *which rule fires*; this module
decides the *display order* of the advice and fits it to the time budget.
"""

from dataclasses import dataclass

_EPSILON = 1e-9
_DOES_NOT_FIT_FACTOR = 0.5


@dataclass(frozen=True)
class Candidate:
    activity_id: str
    hours: float
    importance: float
    confidence: float
    boost: float = 1.0


@dataclass(frozen=True)
class RankedItem:
    rank: int
    activity_id: str
    hours: float
    priority: float
    importance: float
    confidence: float
    boost: float
    urgency_fit: float


@dataclass(frozen=True)
class Plan:
    scheduled: tuple[RankedItem, ...]
    extra: tuple[RankedItem, ...]


@dataclass(frozen=True)
class DaySlot:
    activity_id: str
    hours: float
    part: int
    parts: int


@dataclass(frozen=True)
class Day:
    day: int
    slots: tuple[DaySlot, ...]
    hours: float


def priority_score(
    importance: float, confidence: float, urgency_fit: float, boost: float = 1.0
) -> float:
    """priority = importance x confidence x urgency_fit (x heuristic boost)."""
    return round(importance * boost * confidence * urgency_fit, 4)


def order_with_prerequisites(
    ordered_ids: tuple[str, ...], edges: tuple[tuple[str, str], ...]
) -> tuple[str, ...]:
    """Move each prerequisite in front of the activity that depends on it."""
    order = list(ordered_ids)
    relevant = [(a, b) for a, b in edges if a in order and b in order]
    for _ in range(len(order) * len(order) + 1):
        moved = False
        for first, second in relevant:
            first_at, second_at = order.index(first), order.index(second)
            if first_at > second_at:
                order.pop(first_at)
                order.insert(second_at, first)
                moved = True
        if not moved:
            break
    return tuple(order)


def _rank_candidates(
    candidates: list[Candidate], total_hours: float
) -> list[tuple[Candidate, float, float]]:
    ranked = []
    for item in candidates:
        fit = 1.0 if item.hours <= total_hours + _EPSILON else _DOES_NOT_FIT_FACTOR
        score = priority_score(item.importance, item.confidence, fit, item.boost)
        ranked.append((item, fit, score))
    ranked.sort(key=lambda row: (-row[2], row[0].activity_id))
    return ranked


def _to_item(rank: int, row: tuple[Candidate, float, float]) -> RankedItem:
    item, fit, score = row
    return RankedItem(
        rank=rank,
        activity_id=item.activity_id,
        hours=item.hours,
        priority=score,
        importance=item.importance,
        confidence=item.confidence,
        boost=item.boost,
        urgency_fit=fit,
    )


def build_plan(
    candidates: list[Candidate],
    prerequisite_edges: tuple[tuple[str, str], ...],
    total_hours: float,
) -> Plan:
    """Rank, order by prerequisites, then fit into the hour budget.

    An activity whose prerequisite did not fit is also left for 'extra time',
    because advanced preparation should not come before its foundation.
    """
    rows = {row[0].activity_id: row for row in _rank_candidates(candidates, total_hours)}
    by_priority = tuple(sorted(rows, key=lambda a: (-rows[a][2], a)))
    ordered = order_with_prerequisites(by_priority, prerequisite_edges)

    scheduled: list[RankedItem] = []
    extra: list[RankedItem] = []
    left_out: set[str] = set()
    remaining = total_hours

    for activity_id in ordered:
        row = rows[activity_id]
        blocked = any(
            first in left_out and second == activity_id
            for first, second in prerequisite_edges
        )
        if not blocked and row[0].hours <= remaining + _EPSILON:
            remaining -= row[0].hours
            scheduled.append(_to_item(len(scheduled) + 1, row))
        else:
            left_out.add(activity_id)
            extra.append(_to_item(len(extra) + 1, row))

    return Plan(scheduled=tuple(scheduled), extra=tuple(extra))


def group_into_days(
    activities: list[tuple[str, float]], hours_per_day: float
) -> tuple[Day, ...]:
    """Lay the ordered activities out day by day, splitting long ones."""
    pieces: list[tuple[str, float]] = []
    day_left = hours_per_day
    for activity_id, hours in activities:
        remaining = hours
        while remaining > _EPSILON:
            if day_left <= _EPSILON:
                day_left = hours_per_day
            take = min(remaining, day_left)
            pieces.append((activity_id, round(take, 2)))
            remaining -= take
            day_left -= take

    return _assemble_days(pieces, hours_per_day)


def _assemble_days(
    pieces: list[tuple[str, float]], hours_per_day: float
) -> tuple[Day, ...]:
    parts_total: dict[str, int] = {}
    for activity_id, _ in pieces:
        parts_total[activity_id] = parts_total.get(activity_id, 0) + 1

    days: list[Day] = []
    part_counter: dict[str, int] = {}
    slots: list[DaySlot] = []
    used = 0.0
    for activity_id, hours in pieces:
        if used + hours > hours_per_day + _EPSILON:
            days.append(Day(len(days) + 1, tuple(slots), round(used, 2)))
            slots, used = [], 0.0
        part_counter[activity_id] = part_counter.get(activity_id, 0) + 1
        slots.append(
            DaySlot(activity_id, hours, part_counter[activity_id], parts_total[activity_id])
        )
        used += hours
    if slots:
        days.append(Day(len(days) + 1, tuple(slots), round(used, 2)))
    return tuple(days)
