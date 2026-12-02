"""Builds the JSON-ready consultation result from the engine's final state."""

from dataclasses import asdict
from typing import Any

from engine.base import EngineBase
from engine.certainty import ACTION_THRESHOLD, aggregate, label, status
from engine.facts import FormatRelevance, FormatUnknown, RoleRelevance, TimeStatus
from engine.planner import Candidate, build_plan, group_into_days
from engine.why import build_plan_why, summarise_reason
from knowledge.loader import KnowledgeBase


def _facts_of(engine: EngineBase, fact_type: type) -> list[Any]:
    return [f for f in engine.facts.values() if isinstance(f, fact_type)]


def _relevance(engine: EngineBase) -> dict[str, dict[str, float]]:
    role = {f["area"]: f["value"] for f in _facts_of(engine, RoleRelevance)}
    fmt = {f["area"]: f["value"] for f in _facts_of(engine, FormatRelevance)}
    return {
        area: {"role": role.get(area, 1.0), "format": fmt.get(area, 1.0)}
        for area in engine.kb.areas
    }


def _summary(engine: EngineBase, answers: dict) -> dict:
    kb = engine.kb
    time_fact = _facts_of(engine, TimeStatus)[0]
    components = [kb.option_label("C2", c) for c in answers["C2"]]
    return {
        "role": answers["C1"],
        "role_title": kb.roles[answers["C1"]]["title"],
        "time_status": time_fact["status"],
        "days": time_fact["days"],
        "hours_per_day": time_fact["hours_per_day"],
        "total_hours": time_fact["total_hours"],
        "format_known": not _facts_of(engine, FormatUnknown),
        "components": components,
        "follow_ups_asked": [q for q in answers if kb.questions[q].get("follow_up")],
    }


def _gap_entries(engine: EngineBase) -> list[dict]:
    kb = engine.kb
    entries = []
    for gap, contributions in engine.contributions.items():
        result = aggregate(contributions)
        superseded = {c.rule_id: by for c, by in result.superseded}
        entries.append(
            {
                "name": gap,
                "title": kb.gaps[gap]["title"],
                "area": kb.gaps[gap]["area"],
                "cf": result.cf,
                "status": status(result.cf),
                "label": label(result.cf),
                "acted_on": result.cf >= ACTION_THRESHOLD,
                "contributions": [
                    {
                        "rule_id": c.rule_id,
                        "cf": c.cf,
                        "evidence": list(c.evidence),
                        "premises": list(c.premises),
                        "counted": c.rule_id not in superseded,
                        "superseded_by": superseded.get(c.rule_id),
                    }
                    for c in sorted(contributions, key=lambda c: (-c.cf, c.rule_id))
                ],
            }
        )
    return sorted(entries, key=lambda e: (-e["cf"], e["name"]))


def _area_status(
    gaps: list[dict], relevance: dict, kb: KnowledgeBase, components: list[str]
) -> list[dict]:
    areas = []
    for area, info in kb.areas.items():
        in_area = [g for g in gaps if g["area"] == area]
        if any(g["acted_on"] for g in in_area):
            state = "needs_attention"
        elif in_area:
            state = "weak_signal"
        elif not kb.area_in_interview(area, components):
            state = "not_in_interview"
        else:
            state = "no_gap_found"
        areas.append(
            {
                "area": area,
                "title": info["title"],
                "status": state,
                "importance": round(relevance[area]["role"] * relevance[area]["format"], 2),
                "gaps": [g["name"] for g in in_area],
            }
        )
    return areas


def _candidates(engine: EngineBase, relevance: dict) -> list[Candidate]:
    candidates = []
    for activity, record in engine.recommendations.items():
        if activity in engine.deferrals:
            continue
        info = engine.kb.activities[activity]
        rel = relevance[info["area"]]
        candidates.append(
            Candidate(
                activity_id=activity,
                hours=float(info["est_hours"]),
                importance=round(rel["role"] * rel["format"], 4),
                confidence=record.cf,
                boost=engine.boosts.get(activity, (1.0, ""))[0],
            )
        )
    return candidates


def _plan_entry(
    engine: EngineBase, item: Any, scheduled: bool, days: dict, precedes: list
) -> dict:
    kb = engine.kb
    record = engine.recommendations[item.activity_id]
    info = kb.activities[item.activity_id]
    return {
        "rank": item.rank,
        "activity_id": item.activity_id,
        "title": info["title"],
        "description": info["description"],
        "area": info["area"],
        "hours": item.hours,
        "priority": item.priority,
        "importance": item.importance,
        "confidence": item.confidence,
        "confidence_label": label(item.confidence),
        "confidence_status": status(item.confidence),
        "boost": item.boost,
        "addresses": [kb.gaps[g]["title"] for g in record.gaps],
        "reason": summarise_reason(kb, record, engine.contributions, engine.boosts),
        "alternative": info.get("alternative", ""),
        "scheduled": scheduled,
        "days": days.get(item.activity_id, []),
        "why": build_plan_why(
            kb, record, item, engine.contributions, precedes, engine.boosts
        ),
    }


def _schedule(plan_scheduled: tuple, hours_per_day: float, kb: KnowledgeBase) -> tuple[list, dict]:
    days = group_into_days([(i.activity_id, i.hours) for i in plan_scheduled], hours_per_day)
    day_map: dict[str, list[int]] = {}
    schedule = []
    for day in days:
        schedule.append(
            {
                "day": day.day,
                "hours": day.hours,
                "slots": [
                    {
                        "activity_id": s.activity_id,
                        "title": kb.activities[s.activity_id]["title"],
                        "hours": s.hours,
                        "part": s.part,
                        "parts": s.parts,
                    }
                    for s in day.slots
                ],
            }
        )
        for slot in day.slots:
            day_map.setdefault(slot.activity_id, []).append(day.day)
    return schedule, day_map


def _practice_questions(gaps: list[dict], kb: KnowledgeBase) -> list[dict]:
    return [
        {"gap": g["name"], "title": g["title"], "questions": kb.gaps[g["name"]]["practice_questions"]}
        for g in gaps
        if g["acted_on"]
    ]


def build_result(engine: EngineBase, answers: dict) -> dict:
    kb = engine.kb
    relevance = _relevance(engine)
    summary = _summary(engine, answers)
    gaps = _gap_entries(engine)
    precedes = [e for e in engine.precedes if e[0] not in engine.deferrals and e[1] not in engine.deferrals]
    edges = tuple((first, second) for first, second, _ in precedes)
    plan = build_plan(_candidates(engine, relevance), edges, summary["total_hours"])
    schedule, day_map = _schedule(plan.scheduled, summary["hours_per_day"], kb)
    deferred = [
        {"activity_id": a, "title": kb.activities[a]["title"], "rule_id": rule, "reason": reason}
        for a, (rule, reason) in engine.deferrals.items()
    ]
    return {
        "summary": summary,
        "area_status": _area_status(gaps, relevance, kb, list(answers["C2"])),
        "gaps": gaps,
        "plan": [_plan_entry(engine, i, True, day_map, precedes) for i in plan.scheduled],
        "extra_time": [_plan_entry(engine, i, False, {}, precedes) for i in plan.extra],
        "deferred": deferred,
        "schedule": schedule,
        "alternative_plans": engine.alternatives,
        "assumptions": engine.assumptions,
        "not_considered": engine.not_considered,
        "practice_questions": _practice_questions(gaps, kb),
        "no_major_gaps": "light_revision" in engine.recommendations,
        "trace": [asdict(entry) for entry in engine.trace],
    }
