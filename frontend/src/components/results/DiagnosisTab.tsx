import { ConfidenceBadge, CfBar } from '@/components/ConfidenceBadge'
import { Collapsible, CollapsibleContent, CollapsibleTrigger } from '@/components/ui/collapsible'
import { ChevronDown } from 'lucide-react'
import { AREA_STATUS_LABEL, AREA_STATUS_STYLE, formatCf } from '@/lib/format'
import { cn } from '@/lib/utils'
import type { AreaStatus, ConsultationResult, Gap, Practice } from '@/types'

function AreaCard({ area }: { area: AreaStatus }) {
  return (
    <li className="grid gap-2 rounded-xl border bg-card p-4">
      <p className="font-heading text-base leading-tight font-medium">{area.title}</p>
      <span
        className={cn(
          'w-fit rounded-full px-2.5 py-1 text-xs font-medium',
          AREA_STATUS_STYLE[area.status],
        )}
      >
        {AREA_STATUS_LABEL[area.status]}
      </span>
      <p className="text-xs text-muted-foreground">
        Importance for this interview:{' '}
        <span className="font-mono">{formatCf(area.importance)}</span>
      </p>
    </li>
  )
}

function GapCard({ gap }: { gap: Gap }) {
  return (
    <li className="grid gap-3 rounded-xl border bg-card p-4">
      <div className="flex flex-wrap items-start justify-between gap-2">
        <div>
          <p className="font-heading text-lg leading-snug font-medium">{gap.title}</p>
          {!gap.acted_on && (
            <p className="text-xs text-muted-foreground">
              Not acted on: evidence is too weak to recommend anything yet.
            </p>
          )}
        </div>
        <ConfidenceBadge cf={gap.cf} status={gap.status} label={gap.label} />
      </div>
      <CfBar cf={gap.cf} status={gap.status} />
      <ul className="grid gap-1.5 text-sm" aria-label="Evidence for this gap">
        {gap.contributions.map((contribution) => (
          <li
            key={contribution.rule_id}
            className={cn('flex flex-wrap items-baseline gap-x-2', !contribution.counted && 'text-muted-foreground')}
          >
            <span className="rounded border bg-background px-1.5 py-0.5 font-mono text-xs">
              {contribution.rule_id}
            </span>
            <span className="font-mono text-xs">+{formatCf(contribution.cf)}</span>
            <span className={cn(!contribution.counted && 'line-through decoration-muted-foreground/60')}>
              {contribution.premises.join('; ')}
            </span>
            {!contribution.counted && (
              <span className="text-xs italic">
                same evidence as {contribution.superseded_by}, not counted twice
              </span>
            )}
          </li>
        ))}
      </ul>
    </li>
  )
}

function PracticeList({ practice }: { practice: Practice[] }) {
  if (practice.length === 0) return null
  return (
    <section aria-labelledby="practice-heading" className="grid gap-3">
      <div>
        <h3 id="practice-heading" className="font-heading text-xl font-medium">
          Practice questions
        </h3>
        <p className="text-sm text-muted-foreground">
          Examples to rehearse, not predictions of what you will be asked.
        </p>
      </div>
      <div className="grid gap-2 md:grid-cols-2">
        {practice.map((item) => (
          <Collapsible key={item.gap} className="rounded-lg border bg-card px-4 py-2">
            <CollapsibleTrigger className="group flex w-full items-center justify-between gap-2 py-1 text-left text-sm font-medium">
              {item.title}
              <ChevronDown
                className="size-4 shrink-0 transition-transform group-data-[panel-open]:rotate-180"
                aria-hidden
              />
            </CollapsibleTrigger>
            <CollapsibleContent>
              <ul className="list-disc space-y-1 py-2 pl-5 text-sm text-muted-foreground">
                {item.questions.map((question) => (
                  <li key={question}>{question}</li>
                ))}
              </ul>
            </CollapsibleContent>
          </Collapsible>
        ))}
      </div>
    </section>
  )
}

type Props = { result: ConsultationResult }

export function DiagnosisTab({ result }: Props) {
  return (
    <div className="grid gap-6">
      <section aria-labelledby="areas-heading" className="grid gap-3">
        <h3 id="areas-heading" className="font-heading text-xl font-medium">
          Preparation areas
        </h3>
        <ul className="grid gap-3 md:grid-cols-4">
          {result.area_status.map((area) => (
            <AreaCard key={area.area} area={area} />
          ))}
        </ul>
      </section>
      <section aria-labelledby="gaps-heading" className="grid gap-3">
        <div>
          <h3 id="gaps-heading" className="font-heading text-xl font-medium">
            Gaps and the evidence behind them
          </h3>
          <p className="text-sm text-muted-foreground">
            Confidence is heuristic support for a gap, not a probability. Independent evidence adds
            up; the same answer is never counted twice.
          </p>
        </div>
        {result.gaps.length === 0 ? (
          <p className="rounded-lg border bg-card px-4 py-3 text-sm">
            No gaps were found, so none were invented.
          </p>
        ) : (
          <ul className="grid gap-3 lg:grid-cols-2">
            {result.gaps.map((gap) => (
              <GapCard key={gap.name} gap={gap} />
            ))}
          </ul>
        )}
      </section>
      <PracticeList practice={result.practice_questions} />
    </div>
  )
}
