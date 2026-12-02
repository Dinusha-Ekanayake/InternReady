"""Shared machinery for the Experta engine: CF handling, trace and helpers.

The rule modules in ``knowledge/`` call these helpers from their right-hand
sides, so the *domain* knowledge stays separate from the *problem-solving*
mechanics (the ES philosophy on lecture slide 59).
"""

from dataclasses import dataclass, replace
from typing import Any

import compat  # noqa: F401  (must precede any experta import)
from experta import KnowledgeEngine

from engine.certainty import Contribution, aggregate, rule_cf, status
from engine.explanation import TraceEntry, describe_fact, format_cf
from engine.facts import Answer, AskQuestion, Deferred, Gap, Recommendation
from knowledge.loader import KnowledgeBase


@dataclass(frozen=True)
class RecommendationRecord:
    activity: str
    gaps: tuple[str, ...]
    cf: float
    rule_ids: tuple[str, ...]


def _unique(items: tuple[str, ...]) -> tuple[str, ...]:
    return tuple(dict.fromkeys(items))


class EngineBase(KnowledgeEngine):
    """Working memory helpers and bookkeeping used by every rule module."""

    def __init__(self, kb: KnowledgeBase) -> None:
        super().__init__()
        self.kb = kb
        self.trace: list[TraceEntry] = []
        self.contributions: dict[str, list[Contribution]] = {}
        self.recommendations: dict[str, RecommendationRecord] = {}
        self.assumptions: list[dict] = []
        self.not_considered: list[dict] = []
        self.alternatives: list[dict] = []
        self.precedes: list[tuple[str, str, str]] = []
        self.boosts: dict[str, tuple[float, str]] = {}
        self.deferrals: dict[str, tuple[str, str]] = {}
        self.asked: dict[str, str] = {}
        self._gap_facts: dict[str, Any] = {}
        self._recommendation_facts: dict[str, Any] = {}
        self._activation: Any = None

    def reset(self, **kwargs: Any) -> None:
        super().reset(**kwargs)
        next_activation = self.agenda.get_next

        def remember_activation() -> Any:
            self._activation = next_activation()
            return self._activation

        self.agenda.get_next = remember_activation

    # ---- reasoning trace -------------------------------------------------

    def begin_firing(self, rule_id: str, salience: int) -> None:
        facts = self._activation.facts if self._activation is not None else ()
        matched = tuple(t for t in (describe_fact(self.kb, f) for f in facts) if t)
        module = self.kb.rule_docs[rule_id]["module"]
        entry = TraceEntry(
            len(self.trace) + 1, rule_id, module, salience, matched, "", None, None
        )
        self.trace.append(entry)

    def annotate(self, conclusion: str, cf: float | None = None, subject: str | None = None) -> None:
        """Record what the current rule concluded; several actions are joined."""
        current = self.trace[-1]
        joined = f"{current.conclusion}; {conclusion}" if current.conclusion else conclusion
        self.trace[-1] = replace(current, conclusion=joined, cf=cf, subject=subject)

    # ---- diagnostic evidence ---------------------------------------------

    def contribute(self, rule_id: str, gap: str, premises: list[Answer]) -> None:
        """Add one rule's support for a gap and refresh the gap's total CF."""
        strength = self.kb.rule_cf(rule_id)
        cf = rule_cf(strength, [p["cf"] for p in premises])
        contribution = Contribution(
            rule_id=rule_id,
            cf=cf,
            evidence=tuple(p["qid"] for p in premises),
            premises=tuple(describe_fact(self.kb, p) or "" for p in premises),
        )
        self.contributions.setdefault(gap, []).append(contribution)
        result = aggregate(self.contributions[gap])
        self._replace_gap_fact(gap, result.cf)
        title = self.kb.gaps[gap]["title"]
        counted = next((by for c, by in result.superseded if c is contribution), None)
        if counted is None:
            note = f"support {format_cf(cf)} for '{title}'; total CF now {format_cf(result.cf)}"
        else:
            note = (f"support {format_cf(cf)} for '{title}' uses the same evidence as "
                    f"{counted}, so it is not counted twice (total CF stays {format_cf(result.cf)})")
        self.annotate(note, cf=result.cf, subject=gap)

    def _replace_gap_fact(self, gap: str, total: float) -> None:
        previous = self._gap_facts.get(gap)
        if previous is not None:
            self.retract(previous)
        self._gap_facts[gap] = self.declare(
            Gap(name=gap, area=self.kb.gaps[gap]["area"], cf=total, status=status(total))
        )

    # ---- missing information ----------------------------------------------

    def ask(self, rule_id: str, question_id: str, why: str) -> None:
        if question_id in self.asked:
            return
        self.asked[question_id] = why
        self.declare(AskQuestion(qid=question_id))
        self.annotate(f"ask follow-up question {question_id}", subject=question_id)

    def resolve(self, rule_id: str, question_id: str, value: str, via: str) -> None:
        self.declare(Answer(qid=question_id, value=value, cf=1.0, correct=None,
                            topic=None, step=None, assumed=False, via=via))
        label = self.kb.option_label(question_id, value)
        self.annotate(f"{question_id} resolved from {via}: {label}", subject=question_id)

    def assume(
        self,
        rule_id: str,
        question_id: str,
        value: str,
        cf: float,
        reason: str,
        conditional_advice: tuple[str, ...] = (),
    ) -> None:
        self.declare(Answer(qid=question_id, value=value, cf=cf, correct=None,
                            topic=None, step=None, assumed=True, via=None))
        label = self.kb.option_label(question_id, value)
        self.assumptions.append(
            {"rule_id": rule_id, "question_id": question_id, "value": value,
             "label": label, "cf": cf, "reason": reason,
             "conditional_advice": list(conditional_advice)}
        )
        self.annotate(f"assumed {question_id} = {label} (evidence CF {format_cf(cf)})",
                      cf=cf, subject=question_id)

    def ignore(self, rule_id: str, question_id: str, affected_rule: str) -> None:
        text = self.kb.questions[question_id]["text"]
        reason = (f"You skipped “{text}”, so rule {affected_rule}, which needs "
                  f"that answer, was not used.")
        self.not_considered.append(
            {"rule_id": rule_id, "question_id": question_id,
             "affected_rule": affected_rule, "reason": reason}
        )
        self.annotate(f"ignored {affected_rule} (no answer for {question_id})",
                      subject=question_id)

    # ---- recommendations and priorities ------------------------------------

    def recommend(self, rule_id: str, activity: str, gap: str | None, cf: float) -> None:
        previous = self.recommendations.get(activity)
        record = RecommendationRecord(
            activity=activity,
            gaps=_unique((previous.gaps if previous else ()) + ((gap,) if gap else ())),
            cf=max(cf, previous.cf if previous else 0.0),
            rule_ids=_unique((previous.rule_ids if previous else ()) + (rule_id,)),
        )
        self.recommendations[activity] = record
        if activity in self._recommendation_facts:
            self.retract(self._recommendation_facts[activity])
        self._recommendation_facts[activity] = self.declare(
            Recommendation(activity=activity, cf=record.cf,
                           area=self.kb.activities[activity]["area"])
        )
        title = self.kb.activities[activity]["title"]
        self.annotate(f"recommend '{title}'", cf=record.cf, subject=activity)

    def defer(self, rule_id: str, activity: str, reason: str) -> None:
        if activity in self.deferrals:
            return
        self.deferrals[activity] = (rule_id, reason)
        self.declare(Deferred(activity=activity, rule=rule_id))
        self.annotate(f"defer '{self.kb.activities[activity]['title']}'", subject=activity)

    def order_before(self, rule_id: str, first: str, second: str) -> None:
        edge = (first, second, rule_id)
        if edge not in self.precedes:
            self.precedes.append(edge)
        self.annotate(
            f"'{self.kb.activities[first]['title']}' comes before "
            f"'{self.kb.activities[second]['title']}'",
            subject=second,
        )

    def boost(self, rule_id: str, activity: str, factor: float) -> None:
        self.boosts[activity] = (factor, rule_id)
        self.annotate(
            f"raise priority of '{self.kb.activities[activity]['title']}' (x{factor})",
            subject=activity,
        )

    def offer_alternative(self, rule_id: str, title: str, scenarios: list[dict]) -> None:
        self.alternatives.append({"rule_id": rule_id, "title": title, "scenarios": scenarios})
        self.annotate(f"offer alternative plan: {title}")
