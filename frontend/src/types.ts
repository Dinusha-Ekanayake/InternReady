// Mirrors backend/api/schemas.py. Keep the two in sync.

export type AnswerValue = string | number | string[]
export type Answers = Record<string, AnswerValue>

export type EvidenceStatus = 'strong' | 'suspected' | 'insufficient'
export type Stage = 'context' | 'evidence' | 'diagnostic'

export interface Option {
  id: string
  label: string
  hint: string
}

export interface Question {
  id: string
  stage: Stage
  type: 'single' | 'multi' | 'number'
  text: string
  options: Option[]
  min: number | null
  max: number | null
  step: number | null
  unit: string | null
  is_follow_up: boolean
  skippable: boolean
  why_asking: string
}

export interface Summary {
  role: string
  role_title: string
  time_status: 'short' | 'medium' | 'long'
  days: number
  hours_per_day: number
  total_hours: number
  format_known: boolean
  components: string[]
  follow_ups_asked: string[]
}

export interface AreaStatus {
  area: string
  title: string
  status: 'needs_attention' | 'weak_signal' | 'no_gap_found' | 'not_in_interview'
  importance: number
  gaps: string[]
}

export interface Contribution {
  rule_id: string
  cf: number
  evidence: string[]
  premises: string[]
  counted: boolean
  superseded_by: string | null
}

export interface Gap {
  name: string
  title: string
  area: string
  cf: number
  status: EvidenceStatus
  label: string
  acted_on: boolean
  contributions: Contribution[]
}

export interface WhyStep {
  kind: string
  rule_id: string | null
  text: string
}

export interface PlanItem {
  rank: number
  activity_id: string
  title: string
  description: string
  area: string
  hours: number
  priority: number
  importance: number
  confidence: number
  confidence_label: string
  confidence_status: EvidenceStatus
  boost: number
  addresses: string[]
  reason: string
  alternative: string
  scheduled: boolean
  days: number[]
  why: WhyStep[]
}

export interface Deferred {
  activity_id: string
  title: string
  rule_id: string
  reason: string
}

export interface Slot {
  activity_id: string
  title: string
  hours: number
  part: number
  parts: number
}

export interface Day {
  day: number
  hours: number
  slots: Slot[]
}

export interface Scenario {
  condition: string
  actions: string[]
}

export interface AlternativePlan {
  rule_id: string
  title: string
  scenarios: Scenario[]
}

export interface Assumption {
  rule_id: string
  question_id: string
  value: string
  label: string
  cf: number
  reason: string
  conditional_advice: string[]
}

export interface NotConsidered {
  rule_id: string
  question_id: string
  affected_rule: string
  reason: string
}

export interface Practice {
  gap: string
  title: string
  questions: string[]
}

export interface TraceEntry {
  step: number
  rule_id: string
  module: string
  salience: number
  matched: string[]
  conclusion: string
  cf: number | null
  subject: string | null
}

export interface ConsultationResult {
  summary: Summary
  area_status: AreaStatus[]
  gaps: Gap[]
  plan: PlanItem[]
  extra_time: PlanItem[]
  deferred: Deferred[]
  schedule: Day[]
  alternative_plans: AlternativePlan[]
  assumptions: Assumption[]
  not_considered: NotConsidered[]
  practice_questions: Practice[]
  no_major_gaps: boolean
  trace: TraceEntry[]
}

export interface StepResponse {
  status: 'need_input' | 'complete'
  question: Question | null
  result: ConsultationResult | null
}

export interface DemoCase {
  id: string
  title: string
  description: string
  shows: string[]
  answers: Answers
}

export interface RuleDoc {
  id: string
  module: string
  salience: number
  cf: number | null
  evidence: string[]
  plain_english: string
  reason: string | null
  rationale: string
  weight_status: string
  source: string
  review_status: string
}

export interface ActivityFrame {
  id: string
  title: string
  description: string
  area: string
  est_hours: number
  addresses: string[]
  prerequisite_of: string[]
  alternative: string
}

export interface GapFrame {
  id: string
  title: string
  area: string
}

export interface QuestionSummary {
  id: string
  stage: string
  kind: string
  role: string | null
  text: string
}

export interface Knowledge {
  rules: RuleDoc[]
  activities: ActivityFrame[]
  gaps: GapFrame[]
  questions: QuestionSummary[]
  areas: Record<string, string>
}
