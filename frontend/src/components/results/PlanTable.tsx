import { Fragment, useState } from 'react'
import { ChevronDown } from 'lucide-react'
import { ConfidenceBadge } from '@/components/ConfidenceBadge'
import { WhyChain } from '@/components/results/WhyChain'
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '@/components/ui/table'
import { formatCf, formatHours } from '@/lib/format'
import { cn } from '@/lib/utils'
import type { PlanItem } from '@/types'

type Props = {
  items: PlanItem[]
  caption: string
  showDays?: boolean
}

function dayRange(days: number[]): string {
  if (days.length === 0) return ''
  const first = days[0]
  const last = days[days.length - 1]
  return first === last ? `Day ${first}` : `Days ${first}–${last}`
}

/** Ranked plan: priority and confidence are separate columns on purpose. */
export function PlanTable({ items, caption, showDays = true }: Props) {
  const [openId, setOpenId] = useState<string | null>(null)

  return (
    <div className="overflow-hidden rounded-xl border bg-card">
      <Table>
        <caption className="sr-only">{caption}</caption>
        <TableHeader>
          <TableRow className="bg-muted/60 hover:bg-muted/60">
            <TableHead className="w-10 text-center">#</TableHead>
            <TableHead>Activity</TableHead>
            <TableHead className="w-20">Priority</TableHead>
            <TableHead className="w-16">Hours</TableHead>
            <TableHead className="w-52">Confidence</TableHead>
            <TableHead className="w-20 text-right">Why?</TableHead>
          </TableRow>
        </TableHeader>
        <TableBody>
          {items.map((item) => {
            const open = openId === item.activity_id
            return (
              <Fragment key={item.activity_id}>
                <TableRow className={cn(open && 'bg-accent/40')}>
                  <TableCell className="text-center align-top">
                    <span className="inline-flex size-7 items-center justify-center rounded-full bg-primary font-mono text-xs text-primary-foreground">
                      {item.rank}
                    </span>
                  </TableCell>
                  <TableCell className="align-top whitespace-normal">
                    <p className="font-heading text-base leading-snug font-medium">{item.title}</p>
                    <p className="mt-0.5 text-sm text-muted-foreground">{item.description}</p>
                    {item.addresses.length > 0 && (
                      <p className="mt-1 text-xs text-muted-foreground">
                        Addresses: {item.addresses.join(' · ')}
                      </p>
                    )}
                    {showDays && item.days.length > 0 && (
                      <p className="mt-1 font-mono text-xs text-primary">{dayRange(item.days)}</p>
                    )}
                  </TableCell>
                  <TableCell className="align-top font-mono text-sm">{formatCf(item.priority)}</TableCell>
                  <TableCell className="align-top font-mono text-sm">{formatHours(item.hours)}</TableCell>
                  <TableCell className="align-top">
                    <ConfidenceBadge
                      cf={item.confidence}
                      status={item.confidence_status}
                      label={item.confidence_label}
                    />
                  </TableCell>
                  <TableCell className="text-right align-top">
                    <button
                      type="button"
                      aria-expanded={open}
                      aria-controls={`why-${item.activity_id}`}
                      onClick={() => setOpenId(open ? null : item.activity_id)}
                      className="inline-flex items-center gap-1 rounded-md px-2 py-1 text-sm font-medium text-primary hover:bg-accent"
                    >
                      Why?
                      <ChevronDown
                        className={cn('size-4 transition-transform', open && 'rotate-180')}
                        aria-hidden
                      />
                    </button>
                  </TableCell>
                </TableRow>
                {open && (
                  <TableRow className="bg-accent/40 hover:bg-accent/40">
                    <TableCell />
                    <TableCell colSpan={5} id={`why-${item.activity_id}`} className="pb-4 whitespace-normal">
                      <WhyChain steps={item.why} />
                    </TableCell>
                  </TableRow>
                )}
              </Fragment>
            )
          })}
        </TableBody>
      </Table>
    </div>
  )
}
