"""KB-4 Recommendation rules: gaps -> preparation activities (forward chaining)."""

import compat  # noqa: F401  (must precede any experta import)
from experta import MATCH, TEST

from engine.certainty import ACTION_THRESHOLD
from engine.facts import Answer, Gap
from engine.rule_dsl import kb_rule
from knowledge.salience import SAL_RECOMMEND

PROJECT_EVALUATION_ACTIVITY = "review_own_project_evaluation"


def _is_actionable(cf: float) -> bool:
    return cf >= ACTION_THRESHOLD


class RecommendationRules:
    @kb_rule(
        "R-01",
        Gap(name=MATCH.gap, cf=MATCH.cf),
        TEST(_is_actionable),
        salience=SAL_RECOMMEND,
    )
    def recommend_for_gap(self, gap, cf):
        for activity_id, activity in self.kb.activities.items():
            if gap in activity["addresses"]:
                self.recommend("R-01", activity_id, gap, cf)

    @kb_rule(
        "R-02",
        Answer(qid="C1", value="aiml"),
        Answer(qid="E2", value="yes"),
        Gap(name="ml_evaluation", cf=MATCH.cf),
        TEST(_is_actionable),
        salience=SAL_RECOMMEND,
    )
    def link_evaluation_gap_to_project(self, cf):
        self.recommend("R-02", PROJECT_EVALUATION_ACTIVITY, "ml_evaluation", cf)
