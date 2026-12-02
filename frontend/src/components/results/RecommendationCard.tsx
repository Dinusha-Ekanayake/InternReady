import { ChevronDown, Repeat2 } from 'lucide-react'
import { ConfidenceBadge } from '@/components/ConfidenceBadge'
import { WhyChain } from '@/components/results/WhyChain'
import { Collapsible, CollapsibleContent, CollapsibleTrigger } from '@/components/ui/collapsible'
import { formatCf, formatHours } from '@/lib/format'
import { cn } from '@/lib/utils'
import type { PlanItem } from '@/types'

type Props = {
  item: PlanItem
  featured?: boolean
}

/** One piece of expert advice: what to do, why, how sure, and another way to do it. */
export function RecommendationCard({ item, featured = false }: Props) {
  return (
    <article
      className={cn(
        'grid gap-3 rounded-xl border bg-card p-5',
        featured && 'border-primary/50 ring-1 ring-primary/20',
      )}
    >
      <header className="flex flex-wrap items-start justify-between gap-3">
        <div className="flex items-start gap-3">
          <span className="mt-0.5 flex size-8 shrink-0 items-center justify-center rounded-full bg-primary font-mono text-sm text-primary-foreground">
            {item.rank}
          </span>
          <div>
            {featured && (
              <p className="text-xs font-medium tracking-wide text-primary uppercase">
                Prepare this first
              </p>
            )}
            <h3 className="font-heading text-xl leading-snug font-medium">{item.title}</h3>
            <p className="text-sm text-muted-foreground">{item.description}</p>
          </div>
        </div>
        <div className="flex flex-col items-end gap-1">
          <ConfidenceBadge
            cf={item.confidence}
            status={item.confidence_status}
            label={item.confidence_label}
          />
          <span className="font-mono text-xs text-muted-foreground">
            priority {formatCf(item.priority)} · {formatHours(item.hours)}
          </span>
        </div>
      </header>

      {item.reason && (
        <p className="rounded-lg bg-accent/60 px-3 py-2 text-sm">
          <span className="font-medium text-accent-foreground">Why: </span>
          {item.reason.replace(/^Because /, 'because ')}
        </p>
      )}

      {item.alternative && (
        <p className="flex gap-2 text-sm text-muted-foreground">
          <Repeat2 className="mt-0.5 size-4 shrink-0 text-primary" aria-hidden />
          <span>
            <span className="font-medium text-foreground">Alternative: </span>
            {item.alternative}
          </span>
        </p>
      )}

      <Collapsible>
        <CollapsibleTrigger className="group inline-flex items-center gap-1 rounded-md px-1 py-0.5 text-sm font-medium text-primary hover:bg-accent">
          Show the rules behind this
          <ChevronDown
            className="size-4 transition-transform group-data-[panel-open]:rotate-180"
            aria-hidden
          />
        </CollapsibleTrigger>
        <CollapsibleContent>
          <div className="pt-3">
            <WhyChain steps={item.why} />
          </div>
        </CollapsibleContent>
      </Collapsible>
    </article>
  )
}
