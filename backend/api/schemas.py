"""Pydantic request/response models (mirrored by ``frontend/src/types.ts``)."""

from typing import Literal

from pydantic import BaseModel, Field

AnswerValue = int | float | str | list[str]


class ConsultStepRequest(BaseModel):
    answers: dict[str, AnswerValue] = Field(
        default_factory=dict,
        description="All answers so far, keyed by question id.",
    )


class OptionOut(BaseModel):
    id: str
    label: str
    hint: str = ""


class QuestionOut(BaseModel):
    id: str
    stage: Literal["context", "evidence", "diagnostic"]
    type: Literal["single", "multi", "number"]
    text: str
    options: list[OptionOut]
    min: float | None = None
    max: float | None = None
    step: float | None = None
    unit: str | None = None
    is_follow_up: bool
    skippable: bool
    why_asking: str


class SummaryOut(BaseModel):
    role: str
    role_title: str
    time_status: Literal["short", "medium", "long"]
    days: float
    hours_per_day: float
    total_hours: float
    format_known: bool
    components: list[str]
    follow_ups_asked: list[str]


class AreaStatusOut(BaseModel):
    area: str
    title: str
    status: Literal["needs_attention", "weak_signal", "no_gap_found", "not_in_interview"]
    importance: float
    gaps: list[str]


class ContributionOut(BaseModel):
    rule_id: str
    cf: float
    evidence: list[str]
    premises: list[str]
    counted: bool
    superseded_by: str | None


class GapOut(BaseModel):
    name: str
    title: str
    area: str
    cf: float
    status: Literal["strong", "suspected", "insufficient"]
    label: str
    acted_on: bool
    contributions: list[ContributionOut]


class WhyStepOut(BaseModel):
    kind: str
    rule_id: str | None
    text: str


class PlanItemOut(BaseModel):
    rank: int
    activity_id: str
    title: str
    description: str
    area: str
    hours: float
    priority: float
    importance: float
    confidence: float
    confidence_label: str
    confidence_status: Literal["strong", "suspected", "insufficient"]
    boost: float
    addresses: list[str]
    reason: str
    alternative: str
    scheduled: bool
    days: list[int]
    why: list[WhyStepOut]


class DeferredOut(BaseModel):
    activity_id: str
    title: str
    rule_id: str
    reason: str


class SlotOut(BaseModel):
    activity_id: str
    title: str
    hours: float
    part: int
    parts: int


class DayOut(BaseModel):
    day: int
    hours: float
    slots: list[SlotOut]


class ScenarioOut(BaseModel):
    condition: str
    actions: list[str]


class AlternativePlanOut(BaseModel):
    rule_id: str
    title: str
    scenarios: list[ScenarioOut]


class AssumptionOut(BaseModel):
    rule_id: str
    question_id: str
    value: str
    label: str
    cf: float
    reason: str
    conditional_advice: list[str]


class NotConsideredOut(BaseModel):
    rule_id: str
    question_id: str
    affected_rule: str
    reason: str


class PracticeOut(BaseModel):
    gap: str
    title: str
    questions: list[str]


class TraceEntryOut(BaseModel):
    step: int
    rule_id: str
    module: str
    salience: int
    matched: list[str]
    conclusion: str
    cf: float | None
    subject: str | None


class ResultOut(BaseModel):
    summary: SummaryOut
    area_status: list[AreaStatusOut]
    gaps: list[GapOut]
    plan: list[PlanItemOut]
    extra_time: list[PlanItemOut]
    deferred: list[DeferredOut]
    schedule: list[DayOut]
    alternative_plans: list[AlternativePlanOut]
    assumptions: list[AssumptionOut]
    not_considered: list[NotConsideredOut]
    practice_questions: list[PracticeOut]
    no_major_gaps: bool
    trace: list[TraceEntryOut]


class StepResponse(BaseModel):
    status: Literal["need_input", "complete"]
    question: QuestionOut | None = None
    result: ResultOut | None = None


class DemoCaseOut(BaseModel):
    id: str
    title: str
    description: str
    shows: list[str]
    answers: dict[str, AnswerValue]


class RuleDocOut(BaseModel):
    id: str
    module: str
    salience: int
    cf: float | None
    evidence: list[str]
    plain_english: str
    reason: str | None
    rationale: str
    weight_status: str
    source: str
    review_status: str


class ActivityOut(BaseModel):
    id: str
    title: str
    description: str
    area: str
    est_hours: float
    addresses: list[str]
    prerequisite_of: list[str]
    alternative: str


class GapFrameOut(BaseModel):
    id: str
    title: str
    area: str


class QuestionSummaryOut(BaseModel):
    id: str
    stage: str
    kind: str
    role: str | None
    text: str


class KnowledgeOut(BaseModel):
    rules: list[RuleDocOut]
    activities: list[ActivityOut]
    gaps: list[GapFrameOut]
    questions: list[QuestionSummaryOut]
    areas: dict[str, str]
