"""KB-5 Prioritisation rules: mentor heuristics that defer, order and boost advice."""

import compat  # noqa: F401  (must precede any experta import)
from experta import MATCH, NOT, TEST, P

from engine.certainty import ACTION_THRESHOLD
from engine.facts import Answer, Deferred, Gap, Recommendation, TimeStatus
from engine.rule_dsl import kb_rule
from knowledge.loader import load_knowledge_base
from knowledge.salience import SAL_PRIORITISE

PROJECT_GAPS = ("project_ownership", "project_explanation")
WALKTHROUGH_BOOST = 1.25
_KB = load_knowledge_base()


def _is_prerequisite(first: str, second: str) -> bool:
    return second in _KB.activities[first]["prerequisite_of"]


def _expects_project_discussion(components) -> bool:
    return "project" in components or "unknown" in components


class PrioritisationRules:
    @kb_rule(
        "P-01",
        TimeStatus(status="short"),
        Recommendation(activity="build_small_project"),
        salience=SAL_PRIORITISE,
    )
    def defer_new_project_when_short_of_time(self):
        self.defer(
            "P-01", "build_small_project",
            "With only a few days left there is not enough time to build and learn "
            "from a new project.",
        )

    @kb_rule(
        "P-02",
        Recommendation(activity=MATCH.first),
        Recommendation(activity=MATCH.second),
        TEST(_is_prerequisite),
        salience=SAL_PRIORITISE,
    )
    def foundations_before_advanced(self, first, second):
        self.order_before("P-02", first, second)

    @kb_rule(
        "P-03",
        Gap(name=P(lambda name: name in PROJECT_GAPS), cf=P(lambda cf: cf >= ACTION_THRESHOLD)),
        Answer(qid="C2", value=P(_expects_project_discussion)),
        salience=SAL_PRIORITISE,
    )
    def interviewers_probe_the_project(self):
        self.boost("P-03", "project_walkthrough", WALKTHROUGH_BOOST)

    @kb_rule("P-04", TimeStatus(), NOT(Recommendation()), salience=SAL_PRIORITISE)
    def do_not_invent_gaps(self):
        self.recommend("P-04", "light_revision", None, 1.0)

    @kb_rule(
        "P-05",
        Deferred(activity="build_small_project"),
        Gap(name="no_relevant_project", cf=MATCH.cf),
        salience=SAL_PRIORITISE,
    )
    def present_coursework_instead(self, cf):
        self.recommend("P-05", "pick_coursework_project", "no_relevant_project", cf)
        self.recommend("P-05", "project_walkthrough", "no_relevant_project", cf)
