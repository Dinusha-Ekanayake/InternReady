"""Fact types held in the inference engine's working memory."""

import compat  # noqa: F401  (must precede any experta import)
from experta import Fact


class Answer(Fact):
    """A user answer (or an assumed/resolved one).

    Fields: qid, value, cf (evidence confidence), correct (MCQs only),
    topic and step (diagnostic questions), assumed, via.
    """


class TimeStatus(Fact):
    """Fields: status (short|medium|long), days, hours_per_day, total_hours."""


class FormatUnknown(Fact):
    """The interview format is not known."""


class RoleRelevance(Fact):
    """Fields: area, value. How relevant an area is for the target role."""


class FormatRelevance(Fact):
    """Fields: area, value. How relevant an area is given the known format."""


class Gap(Fact):
    """A preparation gap. Fields: name, area, cf, status."""


class Recommendation(Fact):
    """A recommended activity. Fields: activity, cf, area."""


class Deferred(Fact):
    """An activity postponed by a heuristic. Fields: activity, rule."""


class AskQuestion(Fact):
    """A follow-up question the system wants to ask. Fields: qid."""
