"""KB-1 Context rules: derive what is known about time, format and role."""

import compat  # noqa: F401  (must precede any experta import)
from experta import MATCH, TEST, P

from engine.facts import Answer, FormatRelevance, FormatUnknown, RoleRelevance, TimeStatus
from engine.rule_dsl import kb_rule
from knowledge.salience import SAL_CONTEXT


class ContextRules:
    @kb_rule(
        "CTX-01",
        Answer(qid="C3", value=MATCH.days),
        Answer(qid="C4", value=MATCH.hours),
        salience=SAL_CONTEXT,
    )
    def derive_time_status(self, days, hours):
        n_days = self.kb.planning_value("C3", days)
        per_day = self.kb.planning_value("C4", hours)
        total = round(n_days * per_day, 2)
        time_status = self.kb.option("C3", days)["time_status"]
        self.declare(
            TimeStatus(status=time_status, days=n_days, hours_per_day=per_day, total_hours=total)
        )
        self.annotate(
            f"time status is {time_status}: about {n_days:g} days x {per_day:g} h = {total:g} h"
        )

    @kb_rule(
        "CTX-02",
        Answer(qid="C2", value=P(lambda value: "unknown" in value)),
        salience=SAL_CONTEXT,
    )
    def format_is_unknown(self):
        self.declare(FormatUnknown())
        weight = self.kb.format_relevance["unknown"]
        for area in self.kb.areas:
            self.declare(FormatRelevance(area=area, value=weight))
        self.annotate(f"interview format unknown: every area gets format relevance {weight}")

    @kb_rule(
        "CTX-03",
        Answer(qid="C2", value=MATCH.components),
        TEST(lambda components: "unknown" not in components),
        salience=SAL_CONTEXT,
    )
    def format_is_known(self, components):
        included = {self.kb.component_area[c] for c in components}
        for area in self.kb.areas:
            key = "included" if area in included else "not_included"
            self.declare(FormatRelevance(area=area, value=self.kb.format_relevance[key]))
        names = ", ".join(sorted(self.kb.areas[a]["title"] for a in included))
        self.annotate(f"known interview parts cover: {names}")

    @kb_rule("CTX-04", Answer(qid="C1", value=MATCH.role), salience=SAL_CONTEXT)
    def role_relevance(self, role):
        for area, weight in self.kb.roles[role]["area_relevance"].items():
            self.declare(RoleRelevance(area=area, value=weight))
        self.annotate(f"looked up area relevance for the {self.kb.roles[role]['title']} role")
