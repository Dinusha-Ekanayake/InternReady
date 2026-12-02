"""'Why?' explanations: the chain of rules and evidence behind one recommendation."""

from engine.base import RecommendationRecord
from engine.certainty import Contribution, aggregate, label
from engine.explanation import format_cf
from engine.planner import RankedItem
from knowledge.loader import KnowledgeBase

Step = dict[str, str | None]


def _step(kind: str, text: str, rule_id: str | None = None) -> Step:
    return {"kind": kind, "rule_id": rule_id, "text": text}


def _evidence_steps(kb: KnowledgeBase, gap: str, contributions: list[Contribution]) -> list[Step]:
    title = kb.gaps[gap]["title"]
    result = aggregate(contributions)
    steps = [
        _step(
            "evidence",
            f"Evidence: {'; '.join(c.premises)}. Support for '{title}': CF {format_cf(c.cf)}.",
            c.rule_id,
        )
        for c in result.accepted
    ]
    steps.extend(
        _step(
            "guard",
            f"Rule {c.rule_id} also matched but used the same evidence as {by}, "
            f"so it was not counted twice.",
            c.rule_id,
        )
        for c, by in result.superseded
    )
    steps.append(
        _step(
            "gap",
            f"Combined support for '{title}': CF {format_cf(result.cf)} "
            f"({label(result.cf)}).",
        )
    )
    return steps


def _heuristic_steps(
    kb: KnowledgeBase,
    activity: str,
    precedes: list[tuple[str, str, str]],
    boosts: dict[str, tuple[float, str]],
) -> list[Step]:
    steps: list[Step] = []
    for first, second, rule_id in precedes:
        if second == activity:
            steps.append(
                _step("order", f"'{kb.activities[first]['title']}' is a prerequisite, "
                               f"so it is scheduled before this.", rule_id)
            )
    if activity in boosts:
        factor, rule_id = boosts[activity]
        steps.append(
            _step("boost", f"Interviewers almost always probe the project, so its "
                           f"priority is raised (x{factor}).", rule_id)
        )
    return steps


def build_plan_why(
    kb: KnowledgeBase,
    record: RecommendationRecord,
    item: RankedItem,
    contributions: dict[str, list[Contribution]],
    precedes: list[tuple[str, str, str]],
    boosts: dict[str, tuple[float, str]],
) -> list[Step]:
    steps: list[Step] = []
    for gap in record.gaps:
        steps.extend(_evidence_steps(kb, gap, contributions[gap]))
    if not record.gaps:
        steps.append(
            _step("gap", "No gap reached the 'Suspected' level, so no gap was invented.")
        )
    for rule_id in record.rule_ids:
        steps.append(_step("recommend", kb.rule_docs[rule_id]["plain_english"], rule_id))
    steps.extend(_heuristic_steps(kb, record.activity, precedes, boosts))
    steps.append(
        _step(
            "priority",
            f"Priority {item.priority:.2f} = importance {item.importance:.2f} x confidence "
            f"{item.confidence:.2f} x time fit {item.urgency_fit:.1f}"
            + (f" x boost {item.boost:g}" if item.boost != 1.0 else "")
            + ".",
        )
    )
    return steps


def summarise_reason(
    kb: KnowledgeBase,
    record: RecommendationRecord,
    contributions: dict[str, list[Contribution]],
    boosts: dict[str, tuple[float, str]],
) -> str:
    """A short plain-English 'because ...' built from the rules that fired."""
    clauses: list[str] = []
    for gap in record.gaps:
        for contribution in aggregate(contributions.get(gap, [])).accepted:
            template = kb.rule_docs[contribution.rule_id].get("reason")
            if template:
                clauses.append(template.format(topic=kb.gaps[gap]["title"]))
    for rule_id in record.rule_ids:
        if rule_id.startswith(("R-02", "P-")) and kb.rule_docs[rule_id].get("reason"):
            clauses.append(kb.rule_docs[rule_id]["reason"])
    if record.activity in boosts:
        clauses.append(kb.rule_docs[boosts[record.activity][1]]["reason"])
    unique = list(dict.fromkeys(clauses))
    if not unique:
        return ""
    sentence = "; ".join(unique)
    return f"Because {sentence}."
