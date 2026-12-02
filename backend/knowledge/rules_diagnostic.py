"""KB-2 Diagnostic rules: answers -> suspected / confirmed preparation gaps.

Cover-and-differentiate (MOLE, lecture slide 126): a wrong answer only makes a
gap *suspected*; a follow-up question differentiates a real gap from a slip.
"""

import compat  # noqa: F401  (must precede any experta import)
from experta import AS, MATCH, NOT, P

from engine.explanation import format_cf
from engine.facts import Answer
from engine.rule_dsl import kb_rule
from knowledge.salience import SAL_ASK, SAL_CONFIRMED, SAL_SUSPECTED


def _includes(option: str):
    return P(lambda value: option in value)


def _one_of(*options: str):
    return P(lambda value: value in options)


class DiagnosticRules:
    @kb_rule(
        "D-01",
        Answer(qid=MATCH.question, topic=MATCH.topic, step="base", correct=False),
        NOT(Answer(topic=MATCH.topic, step="followup")),
        salience=SAL_ASK,
    )
    def ask_follow_up(self, question, topic):
        follow_up = self.kb.followup_of(question)
        provisional = format_cf(self.kb.rule_cf("D-03"))
        why = (
            f"{self.kb.questions[follow_up]['why_asking']} "
            f"(Current support for a gap: CF {provisional}, Suspected.)"
        )
        self.ask("D-01", follow_up, why)

    @kb_rule(
        "D-02",
        AS.base << Answer(topic=MATCH.topic, step="base", correct=False),
        AS.follow << Answer(topic=MATCH.topic, step="followup", correct=False),
        salience=SAL_CONFIRMED,
    )
    def confirmed_gap(self, base, follow, topic):
        self.contribute("D-02", self.kb.topics[topic]["gap"], [base, follow])

    @kb_rule(
        "D-03",
        AS.base << Answer(topic=MATCH.topic, step="base", correct=False),
        NOT(Answer(topic=MATCH.topic, step="followup", correct=True)),
        salience=SAL_SUSPECTED,
    )
    def suspected_gap(self, base, topic):
        self.contribute("D-03", self.kb.topics[topic]["gap"], [base])

    @kb_rule(
        "D-04",
        AS.base << Answer(topic=MATCH.topic, step="base", correct=False),
        AS.follow << Answer(topic=MATCH.topic, step="followup", correct=True),
        salience=SAL_SUSPECTED,
    )
    def mixed_evidence(self, base, follow, topic):
        self.contribute("D-04", self.kb.topics[topic]["gap"], [base, follow])

    @kb_rule("D-05", AS.a << Answer(qid="E1", value=_one_of("none", "occasional")),
             salience=SAL_SUSPECTED)
    def little_coding_practice(self, a):
        self.contribute("D-05", "coding_practice", [a])

    @kb_rule("D-06", AS.a << Answer(qid="E2", value="no"), salience=SAL_SUSPECTED)
    def no_project(self, a):
        self.contribute("D-06", "no_relevant_project", [a])

    @kb_rule(
        "D-07",
        AS.a << Answer(qid="E3", value="docs_testing"),
        AS.b << Answer(qid="E4", value=_one_of("partly", "no")),
        salience=SAL_SUSPECTED,
    )
    def unclear_ownership(self, a, b):
        self.contribute("D-07", "project_ownership", [a, b])

    @kb_rule("D-08", AS.a << Answer(qid="E4", value=_one_of("partly", "no")),
             salience=SAL_SUSPECTED)
    def cannot_explain_project(self, a):
        self.contribute("D-08", "project_explanation", [a])

    @kb_rule("D-09", AS.a << Answer(qid="E5", value=_includes("coding")),
             salience=SAL_SUSPECTED)
    def feedback_on_coding(self, a):
        self.contribute("D-09", "coding_practice", [a])

    @kb_rule("D-10", AS.a << Answer(qid="E5", value=_includes("project")),
             salience=SAL_SUSPECTED)
    def feedback_on_project(self, a):
        self.contribute("D-10", "project_explanation", [a])

    @kb_rule("D-11", AS.a << Answer(qid="E5", value=_includes("communication")),
             salience=SAL_SUSPECTED)
    def feedback_on_communication(self, a):
        self.contribute("D-11", "communication", [a])

    @kb_rule("D-12", AS.a << Answer(qid="E6", value="low"), salience=SAL_SUSPECTED)
    def low_communication_confidence(self, a):
        self.contribute("D-12", "communication", [a])

    @kb_rule("D-13", AS.a << Answer(qid="E7", value="no"), salience=SAL_SUSPECTED)
    def behavioural_not_prepared(self, a):
        self.contribute("D-13", "behavioural_prep", [a])
