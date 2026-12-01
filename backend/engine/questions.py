"""Question manager: validation, question sequencing and question payloads.

The system leads the consultation. This module decides which *base* question
comes next; follow-up questions are requested by rules (see the knowledge
modules) and take priority over the base sequence.
"""

from typing import Any

from knowledge.loader import KnowledgeBase

Answers = dict[str, Any]
ROLE_QUESTION = "C1"

# Multi-select options that cannot be combined with any other option.
EXCLUSIVE_OPTIONS = frozenset({"unknown", "none"})


class InvalidAnswer(ValueError):
    """Raised when an answer payload does not match the question definitions."""


def _selected(value: Any) -> list[str]:
    return list(value) if isinstance(value, (list, tuple)) else [value]


def validate_answers(kb: KnowledgeBase, answers: Answers) -> None:
    for question_id, value in answers.items():
        question = kb.questions.get(question_id)
        if question is None:
            raise InvalidAnswer(f"Unknown question id: {question_id}")
        if question["type"] == "multi" and not isinstance(value, (list, tuple)):
            raise InvalidAnswer(f"{question_id} expects a list of option ids")
        if question["type"] == "single" and isinstance(value, (list, tuple)):
            raise InvalidAnswer(f"{question_id} expects a single option id")
        valid = set(kb.option_ids(question_id))
        invalid = [item for item in _selected(value) if item not in valid]
        if invalid or (question["type"] == "multi" and not value):
            raise InvalidAnswer(f"Invalid option for {question_id}: {value!r}")
        if question["type"] == "multi":
            _validate_multi(question_id, list(value))


def _validate_multi(question_id: str, selected: list[str]) -> None:
    if len(selected) != len(set(selected)):
        raise InvalidAnswer(f"{question_id} contains a repeated option")
    exclusive = EXCLUSIVE_OPTIONS.intersection(selected)
    if exclusive and len(selected) > 1:
        raise InvalidAnswer(
            f"{question_id}: '{next(iter(exclusive))}' cannot be combined with other options"
        )


def applies(kb: KnowledgeBase, question_id: str, answers: Answers) -> bool:
    """Whether a question is relevant given the answers so far."""
    question = kb.questions[question_id]
    role = answers.get(ROLE_QUESTION)
    if question["role"] is not None and question["role"] != role:
        return False
    required = question.get("requires")
    return required is None or answers.get(required["qid"]) == required["value"]


def applicable_answers(kb: KnowledgeBase, answers: Answers) -> Answers:
    """Drop answers to questions that do not apply (e.g. the other role's MCQs)."""
    return {k: v for k, v in answers.items() if applies(kb, k, answers)}


def next_base_question(kb: KnowledgeBase, answers: Answers) -> str | None:
    """The next unanswered base question that applies, in the defined order."""
    for question_id in kb.base_question_ids:
        if question_id in answers:
            continue
        if applies(kb, question_id, answers):
            return question_id
    return None


def question_payload(kb: KnowledgeBase, question_id: str, why_asking: str | None = None) -> dict:
    question = kb.questions[question_id]
    return {
        "id": question_id,
        "stage": question["stage"],
        "type": question["type"],
        "text": question["text"],
        "options": [{"id": o["id"], "label": o["label"]} for o in question["options"]],
        "is_follow_up": bool(question.get("follow_up")),
        "skippable": "skip" in kb.option_ids(question_id),
        "why_asking": why_asking or question["why_asking"],
    }
