"""KB-3 Missing-information rules: ask, then assume, or ignore (lecture slide 72)."""

import compat  # noqa: F401  (must precede any experta import)
from experta import MATCH, NOT, TEST

from engine.certainty import EVIDENCE_CF_ASSUMED
from engine.facts import Answer
from engine.rule_dsl import kb_rule
from knowledge.salience import SAL_ASK, SAL_ASSUME_IGNORE

ASSUMED_CODING_PRACTICE = "occasional"

# Skippable questions whose dependent rule is simply not used when skipped.
IGNORABLE_QUESTIONS = {"E3": "D-07", "E4": "D-08", "E6": "D-12"}


class MissingInformationRules:
    @kb_rule(
        "MI-01",
        Answer(qid="E1", value="skip"),
        NOT(Answer(qid="E1b")),
        salience=SAL_ASK,
    )
    def ask_concrete_coding_question(self):
        self.ask("MI-01", "E1b", self.kb.questions["E1b"]["why_asking"])

    @kb_rule(
        "MI-02",
        Answer(qid="E1", value="skip"),
        Answer(qid="E1b", value=MATCH.answer),
        TEST(lambda answer: answer != "skip"),
        salience=SAL_ASK,
    )
    def resolve_from_follow_up(self, answer):
        mapped = self.kb.questions["E1b"]["maps_to"]["E1"][answer]
        self.resolve("MI-02", "E1", mapped, via="E1b")

    @kb_rule(
        "MI-03",
        Answer(qid="E1", value="skip"),
        Answer(qid="E1b", value="skip"),
        salience=SAL_ASSUME_IGNORE,
    )
    def assume_coding_practice(self):
        cf = min(self.kb.rule_cf("MI-03"), EVIDENCE_CF_ASSUMED)
        self.assume(
            "MI-03", "E1", ASSUMED_CODING_PRACTICE, cf,
            "Coding practice stayed unknown after the follow-up question.",
        )

    @kb_rule(
        "MI-04",
        Answer(qid=MATCH.question, value="skip"),
        TEST(lambda question: question in IGNORABLE_QUESTIONS),
        salience=SAL_ASSUME_IGNORE,
    )
    def ignore_skipped_answer(self, question):
        self.ignore("MI-04", question, IGNORABLE_QUESTIONS[question])
