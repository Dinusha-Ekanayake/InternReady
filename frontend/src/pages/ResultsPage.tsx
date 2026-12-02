import { ArrowLeft, Clock, RotateCcw } from 'lucide-react'
import { AlternativesTab } from '@/components/results/AlternativesTab'
import { DiagnosisTab } from '@/components/results/DiagnosisTab'
import { EsFeaturesPanel } from '@/components/results/EsFeaturesPanel'
import { PlanTable } from '@/components/results/PlanTable'
import { RecommendationCard } from '@/components/results/RecommendationCard'
import { Schedule } from '@/components/results/Schedule'
import { SummaryStrip } from '@/components/results/SummaryStrip'
import { TraceTab } from '@/components/results/TraceTab'
import { Stepper } from '@/components/Stepper'
import { Button } from '@/components/ui/button'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs'
import type { ConsultationResult } from '@/types'

type Props = {
  result: ConsultationResult
  busy: boolean
  onBack: () => void
  onRestart: () => void
}

const TRIGGER_CLASS = 'h-9 flex-none px-4 text-sm'

function RecommendationsTab({ result }: { result: ConsultationResult }) {
  const { plan, extra_time, deferred, no_major_gaps } = result
  return (
    <div className="grid gap-6 lg:grid-cols-[minmax(0,1fr)_22rem] lg:items-start">
      <div className="grid gap-4">
        {no_major_gaps && (
          <p className="rounded-lg border-l-4 border-strong bg-strong-soft px-4 py-3 text-sm text-strong">
            No major gaps were found, so the system recommends only light revision rather than
            inventing problems.
          </p>
        )}
        {plan.map((item, index) => (
          <RecommendationCard key={item.activity_id} item={item} featured={index === 0} />
        ))}
        {extra_time.length > 0 && (
          <section aria-labelledby="extra-heading" className="grid gap-3">
            <h3 id="extra-heading" className="flex items-center gap-2 font-heading text-lg font-medium">
              <Clock className="size-4 text-muted-foreground" aria-hidden />
              If you have more time
            </h3>
            {extra_time.map((item) => (
              <RecommendationCard key={item.activity_id} item={item} />
            ))}
          </section>
        )}
        {deferred.length > 0 && (
          <section aria-labelledby="deferred-heading" className="grid gap-2">
            <h3 id="deferred-heading" className="font-heading text-lg font-medium">
              Deliberately not recommended now
            </h3>
            {deferred.map((item) => (
              <p
                key={item.activity_id}
                className="rounded-lg border border-suspected/40 bg-suspected-soft px-4 py-3 text-sm text-suspected"
              >
                <span className="mr-2 rounded border border-suspected/40 bg-card px-1.5 py-0.5 font-mono text-xs">
                  {item.rule_id}
                </span>
                <strong>{item.title}</strong>: {item.reason}
              </p>
            ))}
          </section>
        )}
      </div>
      <aside className="lg:sticky lg:top-4">
        <EsFeaturesPanel result={result} />
      </aside>
    </div>
  )
}

function ScheduleTab({ result }: { result: ConsultationResult }) {
  return (
    <div className="grid gap-6 lg:grid-cols-[minmax(0,1fr)_17rem] lg:items-start">
      <PlanTable items={result.plan} caption="Prioritised preparation plan" />
      <Schedule schedule={result.schedule} hoursPerDay={result.summary.hours_per_day} />
    </div>
  )
}

export function ResultsPage({ result, busy, onBack, onRestart }: Props) {
  const infoCount =
    result.alternative_plans.length + result.assumptions.length + result.not_considered.length

  return (
    <div className="mx-auto grid max-w-7xl gap-5 px-6 py-6">
      <Stepper current="results" />
      <div className="flex flex-wrap items-end justify-between gap-3">
        <div>
          <h1 className="text-3xl font-semibold">Expert recommendations</h1>
          <p className="text-sm text-muted-foreground">
            Preparation advice, not a hiring prediction.
          </p>
        </div>
        <div className="flex gap-2">
          <Button variant="ghost" size="lg" onClick={onBack} disabled={busy}>
            <ArrowLeft aria-hidden /> Change last answer
          </Button>
          <Button variant="outline" size="lg" onClick={onRestart}>
            <RotateCcw aria-hidden /> Start over
          </Button>
        </div>
      </div>
      <SummaryStrip result={result} />
      <Tabs defaultValue="advice" className="gap-5">
        <TabsList variant="line" className="h-auto w-full justify-start border-b">
          <TabsTrigger value="advice" className={TRIGGER_CLASS}>
            Recommendations ({result.plan.length})
          </TabsTrigger>
          <TabsTrigger value="diagnosis" className={TRIGGER_CLASS}>
            Diagnosis ({result.gaps.length})
          </TabsTrigger>
          <TabsTrigger value="alternatives" className={TRIGGER_CLASS}>
            Alternatives and missing information ({infoCount})
          </TabsTrigger>
          <TabsTrigger value="schedule" className={TRIGGER_CLASS}>
            Study schedule
          </TabsTrigger>
          <TabsTrigger value="trace" className={TRIGGER_CLASS}>
            Rules fired ({result.trace.length})
          </TabsTrigger>
        </TabsList>
        <TabsContent value="advice">
          <RecommendationsTab result={result} />
        </TabsContent>
        <TabsContent value="diagnosis">
          <DiagnosisTab result={result} />
        </TabsContent>
        <TabsContent value="alternatives">
          <AlternativesTab result={result} />
        </TabsContent>
        <TabsContent value="schedule">
          <ScheduleTab result={result} />
        </TabsContent>
        <TabsContent value="trace">
          <TraceTab trace={result.trace} />
        </TabsContent>
      </Tabs>
    </div>
  )
}
