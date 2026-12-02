"""Explanation facility: the reasoning trace and readable fact descriptions."""

from dataclasses import dataclass
from typing import Any

from engine.facts import (
    Answer,
    AskQuestion,
    Deferred,
    FormatUnknown,
    Gap,
    Recommendation,
    TimeStatus,
)
from knowledge.loader import KnowledgeBase


@dataclass(frozen=True)
class TraceEntry:
    """One rule firing, in firing order."""

    step: int
    rule_id: str
    module: str
    salience: int
    matched: tuple[str, ...]
    conclusion: str
    cf: float | None
    subject: str | None


def format_cf(cf: float) -> str:
    return f"{cf:.2f}"


def _answer_text(kb: KnowledgeBase, fact: Answer) -> str:
    qid = fact["qid"]
    value = fact["value"]
    question = kb.questions[qid]
    if question["type"] == "number":
        return f"{qid} = {value:g} {question['unit']}"
    if value == "unsure":
        return f"{qid} = not sure"
    selected = list(value) if isinstance(value, (list, tuple)) else [value]
    labels = ", ".join(kb.option_label(qid, item) for item in selected)
    text = f"{qid} = {labels}"
    if fact.get("correct") is True:
        text += " (correct)"
    elif fact.get("correct") is False:
        text += " (incorrect)"
    if fact.get("assumed"):
        text += " (assumed)"
    return text


def describe_fact(kb: KnowledgeBase, fact: Any) -> str | None:
    """A short human-readable description, or None for internal facts."""
    if isinstance(fact, Answer):
        return _answer_text(kb, fact)
    if isinstance(fact, Gap):
        title = kb.gaps[fact["name"]]["title"]
        return f"gap '{title}' (CF {format_cf(fact['cf'])})"
    if isinstance(fact, Recommendation):
        return f"recommended '{kb.activities[fact['activity']]['title']}'"
    if isinstance(fact, Deferred):
        return f"deferred '{kb.activities[fact['activity']]['title']}'"
    if isinstance(fact, TimeStatus):
        return f"time status = {fact['status']} ({fact['total_hours']:g} h in total)"
    if isinstance(fact, FormatUnknown):
        return "interview format is unknown"
    if isinstance(fact, AskQuestion):
        return f"follow-up wanted: {fact['qid']}"
    return None
