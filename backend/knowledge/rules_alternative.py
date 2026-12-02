"""KB-6 Alternative-plan rules: conditional plans for an unknown interview format."""

import compat  # noqa: F401  (must precede any experta import)
from experta import MATCH, P

from engine.facts import Answer, FormatUnknown, TimeStatus
from engine.rule_dsl import kb_rule
from knowledge.salience import SAL_ALTERNATIVE

CODING_SHIFT_FRACTION = 0.4
MINIMUM_PLAN_DAYS = 3


class AlternativeRules:
    @kb_rule(
        "ALT-01",
        Answer(qid="C1", value="se"),
        FormatUnknown(),
        TimeStatus(total_hours=MATCH.total),
        salience=SAL_ALTERNATIVE,
    )
    def plan_b_for_software_engineering(self, total):
        shifted = round(total * CODING_SHIFT_FRACTION, 1)
        self.offer_alternative(
            "ALT-01",
            "Plan B: the interview format is not confirmed yet",
            [
                {
                    "condition": "If you learn that there is a coding round",
                    "actions": [
                        f"Move about {CODING_SHIFT_FRACTION:.0%} of your time (about {shifted:g} h) to daily coding practice.",
                        "Say the time complexity of each solution out loud while you code.",
                    ],
                },
                {
                    "condition": "If there is only technical Q&A and a project discussion",
                    "actions": [
                        "Keep the main plan as it is.",
                        "Use any spare time to rehearse explaining your project.",
                    ],
                },
            ],
        )

    @kb_rule(
        "ALT-02",
        Answer(qid="C1", value="aiml"),
        FormatUnknown(),
        salience=SAL_ALTERNATIVE,
    )
    def plan_b_for_ai_ml(self):
        self.offer_alternative(
            "ALT-02",
            "Plan B: the interview format is not confirmed yet",
            [
                {
                    "condition": "If you learn that there is a technical Q&A round",
                    "actions": [
                        "Do the machine-learning fundamentals revision first "
                        "(evaluation, overfitting, metrics).",
                        "Prepare short spoken answers, not just notes.",
                    ],
                },
                {
                    "condition": "If there is only a project discussion",
                    "actions": [
                        "Move spare hours to your project walkthrough.",
                        "Review the evaluation choices you made in your project.",
                    ],
                },
            ],
        )

    @kb_rule(
        "ALT-03",
        TimeStatus(days=P(lambda days: days <= MINIMUM_PLAN_DAYS)),
        salience=SAL_ALTERNATIVE,
    )
    def minimum_plan_when_time_is_very_short(self):
        self.offer_alternative(
            "ALT-03",
            "Minimum plan if time runs out",
            [
                {
                    "condition": "If you cannot finish the whole plan",
                    "actions": [
                        "Do only the first two recommendations properly.",
                        "Rehearse your answers out loud once, ideally with someone listening.",
                    ],
                },
            ],
        )
