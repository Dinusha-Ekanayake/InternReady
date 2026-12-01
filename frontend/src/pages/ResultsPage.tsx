import { ArrowLeft, Clock, RotateCcw } from 'lucide-react'
import { AlternativesTab } from '@/components/results/AlternativesTab'
import { DiagnosisTab } from '@/components/results/DiagnosisTab'
import { PlanTable } from '@/components/results/PlanTable'
import { Schedule } from '@/components/results/Schedule'
import { SummaryStrip } from '@/components/results/SummaryStrip'
import { TraceTab } from '@/components/results/TraceTab'
import { Stepper } from '@/components/Stepper'
import { Button } from '@/components/ui/button'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs'
import { formatHours } from '@/lib/format'
import type { ConsultationResult } from '@/types'

type Props = {
  result: ConsultationResult
  busy: boolean
  onBack: () => void
  onRestart: () => void
}

const TRIGGER_CLASS = 'h-9 flex-none px-4 text-sm'

function PlanTab({ result }: { result: ConsultationResult }) {
  const { plan, extra_time, deferred, schedule, summary, no_major_gaps } = result
  return (
    <div className="grid gap-6 lg:grid-cols-[minmax(0,1fr)_17rem] lg:items-start">
      <div className="grid gap-6">
        {no_major_gaps && (
          <p className="rounded-lg border-l-4 border-strong bg-strong-soft px-4 py-3 text-sm text-strong">
            No major gaps were found, so the system recommends only light revision rather than
            inventing problems.
          </p>
        )}
        <PlanTable items={plan} caption="Prioritised preparation plan" />
        {extra_time.length > 0 && (
          <section aria-labelledby="extra-heading" className="grid gap-2">
            <h3 id="extra-heading" className="flex items-center gap-2 font-heading text-lg font-medium">
              <Clock className="size-4 text-muted-foreground" aria-hidden />
              If you have extra time
            </h3>
            <p className="text-sm text-muted-foreground">
              These did not fit your time budget but are worth doing if more time appears.
            </p>
            <PlanTable items={extra_time} caption="Activities that did not fit the time budget" showDays={false} />
          </section>
        )}
        {deferred.length > 0 && (
          <section aria-labelledby="deferred-heading" className="grid gap-2">
            <h3 id="deferred-heading" className="font-heading text-lg font-medium">
              Deferred on purpose
            </h3>
            <ul className="grid gap-2">
              {deferred.map((item) => (
                <li key={item.activity_id} className="rounded-lg border border-suspected/40 bg-suspected-soft px-4 py-3 text-sm text-suspected">
                  <span className="mr-2 rounded border border-suspected/40 bg-card px-1.5 py-0.5 font-mono text-xs">
                    {item.rule_id}
                  </span>
                  <strong>{item.title}</strong>: {item.reason}
                </li>
              ))}
            </ul>
          </section>
        )}
      </div>
      <aside className="lg:sticky lg:top-4">
        <Schedule schedule={schedule} hoursPerDay={summary.hours_per_day} />
        <p className="mt-2 px-1 text-xs text-muted-foreground">
          The plan uses a representative value from each range you chose ({summary.days} days,{' '}
          {formatHours(summary.hours_per_day)} per day).
        </p>
      </aside>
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
          <h1 className="text-3xl font-semibold">Your preparation plan</h1>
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
      <Tabs defaultValue="plan" className="gap-5">
        <TabsList variant="line" className="h-auto w-full justify-start border-b">
          <TabsTrigger value="plan" className={TRIGGER_CLASS}>
            Plan ({result.plan.length})
          </TabsTrigger>
          <TabsTrigger value="diagnosis" className={TRIGGER_CLASS}>
            Diagnosis ({result.gaps.length})
          </TabsTrigger>
          <TabsTrigger value="alternatives" className={TRIGGER_CLASS}>
            Alternatives and missing information ({infoCount})
          </TabsTrigger>
          <TabsTrigger value="trace" className={TRIGGER_CLASS}>
            Reasoning trace ({result.trace.length})
          </TabsTrigger>
        </TabsList>
        <TabsContent value="plan">
          <PlanTab result={result} />
        </TabsContent>
        <TabsContent value="diagnosis">
          <DiagnosisTab result={result} />
        </TabsContent>
        <TabsContent value="alternatives">
          <AlternativesTab result={result} />
        </TabsContent>
        <TabsContent value="trace">
          <TraceTab trace={result.trace} />
        </TabsContent>
      </Tabs>
    </div>
  )
}
