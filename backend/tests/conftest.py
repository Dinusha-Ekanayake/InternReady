import random
from typing import Any

import pytest

import compat  # noqa: F401
from engine.engine import run_consultation
from engine.questions import applies
from knowledge.loader import KnowledgeBase, load_knowledge_base

MAX_STEPS = 80


@pytest.fixture(scope="session")
def kb() -> KnowledgeBase:
    return load_knowledge_base()


@pytest.fixture(scope="session")
def demo_cases(kb: KnowledgeBase) -> dict[str, dict]:
    return {case["id"]: case for case in kb.demo_cases}


def result_of(answers: dict[str, Any]) -> dict:
    """Run a consultation that must be complete and return its result."""
    response = run_consultation(answers)
    assert response["status"] == "complete", response
    return response["result"]


def gap_cfs(result: dict) -> dict[str, float]:
    return {g["name"]: g["cf"] for g in result["gaps"]}


def plan_ids(result: dict) -> list[str]:
    return [item["activity_id"] for item in result["plan"]]


def walk(full_answers: dict[str, Any]) -> tuple[list[str], dict]:
    """Simulate the UI: answer whatever is asked, in order, from ``full_answers``.

    Returns the ids of the questions asked and the final response.
    """
    answers: dict[str, Any] = {}
    asked: list[str] = []
    for _ in range(MAX_STEPS):
        response = run_consultation(answers)
        if response["status"] == "complete":
            return asked, response
        question_id = response["question"]["id"]
        asked.append(question_id)
        answers[question_id] = full_answers[question_id]
    raise AssertionError("consultation did not finish")


def random_answer(kb: KnowledgeBase, question_id: str, rng: random.Random) -> Any:
    question = kb.questions[question_id]
    if question["type"] == "number":
        steps = int(round((question["max"] - question["min"]) / question["increment"]))
        return question["min"] + question["increment"] * rng.randint(0, steps)
    options = [o["id"] for o in question["options"]]
    if question["type"] == "single":
        return rng.choice(options)
    exclusive = "unknown" if "unknown" in options else "none"
    others = [o for o in options if o != exclusive]
    if rng.random() < 0.3:
        return [exclusive]
    return rng.sample(others, rng.randint(1, len(others)))


def random_complete_answers(kb: KnowledgeBase, rng: random.Random) -> dict[str, Any]:
    """A random answer to every question that applies (follow-ups included)."""
    answers: dict[str, Any] = {}
    for question_id in kb.questions:
        if applies(kb, question_id, answers):
            answers[question_id] = random_answer(kb, question_id, rng)
    return answers


def random_result(kb: KnowledgeBase, rng: random.Random) -> dict:
    return result_of(random_complete_answers(kb, rng))


def random_consultation(kb: KnowledgeBase, rng: random.Random) -> dict:
    answers: dict[str, Any] = {}
    for _ in range(MAX_STEPS):
        response = run_consultation(answers)
        if response["status"] == "complete":
            return response["result"]
        question_id = response["question"]["id"]
        answers[question_id] = random_answer(kb, question_id, rng)
    raise AssertionError("random consultation did not finish")
