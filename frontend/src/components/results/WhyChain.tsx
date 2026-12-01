import { cn } from '@/lib/utils'
import type { WhyStep } from '@/types'

const KIND_LABEL: Record<string, string> = {
  evidence: 'Evidence',
  guard: 'Not double-counted',
  gap: 'Conclusion',
  recommend: 'Rule',
  order: 'Ordering',
  boost: 'Heuristic',
  priority: 'Ranking',
}

const KIND_STYLE: Record<string, string> = {
  evidence: 'bg-accent text-accent-foreground',
  guard: 'bg-weak-soft text-weak',
  gap: 'bg-strong-soft text-strong',
  recommend: 'bg-secondary text-secondary-foreground',
  order: 'bg-secondary text-secondary-foreground',
  boost: 'bg-suspected-soft text-suspected',
  priority: 'bg-muted text-muted-foreground',
}

type Props = { steps: WhyStep[] }

/** The chain of evidence and rules behind one recommendation. */
export function WhyChain({ steps }: Props) {
  return (
    <ol className="grid gap-2" aria-label="Why this was recommended">
      {steps.map((step, index) => (
        <li key={`${step.kind}-${index}`} className="grid grid-cols-[7.5rem_1fr] items-start gap-3 text-sm">
          <span
            className={cn(
              'rounded-md px-2 py-1 text-center text-xs font-medium',
              KIND_STYLE[step.kind] ?? 'bg-muted text-muted-foreground',
            )}
          >
            {KIND_LABEL[step.kind] ?? step.kind}
          </span>
          <span className="pt-0.5">
            {step.rule_id && (
              <span className="mr-2 rounded border bg-card px-1.5 py-0.5 font-mono text-xs">
                {step.rule_id}
              </span>
            )}
            {step.text}
          </span>
        </li>
      ))}
    </ol>
  )
}
