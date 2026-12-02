"""The InternReady inference engine and the stateless consultation entry point."""

import threading
from typing import Any

import compat  # noqa: F401  (must precede any experta import)

from engine.base import EngineBase
from engine.certainty import EVIDENCE_CF_UNSURE
from engine.facts import Answer
from engine.questions import (
    Answers,
    applicable_answers,
    next_base_question,
    question_payload,
    validate_answers,
)
from engine.result import build_result
from knowledge.loader import KnowledgeBase, load_knowledge_base
from knowledge.rules_alternative import AlternativeRules
from knowledge.rules_context import ContextRules
from knowledge.rules_diagnostic import DiagnosticRules
from knowledge.rules_missing import MissingInformationRules
from knowledge.rules_priority import PrioritisationRules
from knowledge.rules_recommend import RecommendationRules

# Experta stores the running engine on the shared rule objects, so only one
# consultation may run at a time.
_ENGINE_LOCK = threading.Lock()
UNSURE_OPTION = "unsure"


class InternReadyEngine(
    ContextRules,
    DiagnosticRules,
    MissingInformationRules,
    RecommendationRules,
    PrioritisationRules,
    AlternativeRules,
    EngineBase,
):
    """Forward-chaining engine: answers -> gaps -> activities -> prioritised plan."""


def build_answer_facts(kb: KnowledgeBase, answers: Answers) -> list[Answer]:
    facts = []
    for question_id, question in kb.questions.items():
        if question_id not in answers:
            continue
        value = answers[question_id]
        is_mcq = question["kind"] == "mcq"
        unsure = is_mcq and value == UNSURE_OPTION
        facts.append(
            Answer(
                qid=question_id,
                value=tuple(value) if isinstance(value, (list, tuple)) else value,
                cf=EVIDENCE_CF_UNSURE if unsure else question["evidence_cf"],
                correct=(value == question["correct"]) if is_mcq else None,
                topic=question.get("topic"),
                step=question.get("step"),
                assumed=False,
                via=None,
            )
        )
    return facts


def _need_input(kb: KnowledgeBase, question_id: str, why: str | None = None) -> dict:
    return {"status": "need_input", "question": question_payload(kb, question_id, why)}


def run_engine(kb: KnowledgeBase, answers: Answers) -> InternReadyEngine:
    engine = InternReadyEngine(kb)
    engine.reset()
    for fact in build_answer_facts(kb, answers):
        engine.declare(fact)
    engine.run()
    return engine


def run_consultation(answers: Answers, kb: KnowledgeBase | None = None) -> dict[str, Any]:
    """Run the engine on all answers so far.

    Returns either the next question to ask (``need_input``) or the final
    result (``complete``). Raises ``InvalidAnswer`` for malformed answers.
    """
    kb = kb or load_knowledge_base()
    validate_answers(kb, answers)
    usable = applicable_answers(kb, answers)
    with _ENGINE_LOCK:
        engine = run_engine(kb, usable)
        pending = next(iter(engine.asked.items()), None)
        if pending is not None:
            return _need_input(kb, pending[0], pending[1])
        base = next_base_question(kb, usable)
        if base is not None:
            return _need_input(kb, base)
        return {"status": "complete", "result": build_result(engine, usable)}
