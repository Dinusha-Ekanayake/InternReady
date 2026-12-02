import type { ReactNode } from 'react'
import { formatHours, TIME_STATUS_LABEL } from '@/lib/format'
import type { ConsultationResult } from '@/types'

function Fact({ label, children }: { label: string; children: ReactNode }) {
  return (
    <div className="grid gap-0.5">
      <dt className="text-xs tracking-wide text-muted-foreground uppercase">{label}</dt>
      <dd className="text-sm font-medium">{children}</dd>
    </div>
  )
}

type Props = { result: ConsultationResult }

export function SummaryStrip({ result }: Props) {
  const { summary, gaps, plan } = result
  const actedOn = gaps.filter((gap) => gap.acted_on).length
  return (
    <dl className="grid grid-cols-2 gap-x-6 gap-y-3 rounded-xl border bg-card px-5 py-4 md:grid-cols-5">
      <Fact label="Role">{summary.role_title}</Fact>
      <Fact label="Time budget">
        {summary.days} days × {formatHours(summary.hours_per_day)} ={' '}
        <span className="font-mono">{formatHours(summary.total_hours)}</span>
        <span className="block text-xs font-normal text-muted-foreground">
          {TIME_STATUS_LABEL[summary.time_status]}
        </span>
      </Fact>
      <Fact label="Interview parts">
        {summary.format_known ? summary.components.join(', ') : 'Format not confirmed'}
      </Fact>
      <Fact label="Gaps to act on">
        {actedOn} of {gaps.length} found
      </Fact>
      <Fact label="Recommendations">
        {plan.length} {plan.length === 1 ? 'activity' : 'activities'}
      </Fact>
    </dl>
  )
}
