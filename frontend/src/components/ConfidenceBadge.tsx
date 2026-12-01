import { cn } from '@/lib/utils'
import { EVIDENCE_BAR_STYLES, EVIDENCE_STYLES, formatCf } from '@/lib/format'
import type { EvidenceStatus } from '@/types'

type BadgeProps = {
  cf: number
  status: EvidenceStatus
  label: string
  className?: string
}

/** Evidence strength: words + number + colour, never colour alone. */
export function ConfidenceBadge({ cf, status, label, className }: BadgeProps) {
  return (
    <span
      className={cn(
        'inline-flex items-center gap-1.5 rounded-full px-2.5 py-1 text-xs font-medium whitespace-nowrap',
        EVIDENCE_STYLES[status],
        className,
      )}
    >
      {label}
      <span className="font-mono text-[0.72rem]">CF {formatCf(cf)}</span>
    </span>
  )
}

type BarProps = { cf: number; status: EvidenceStatus }

/** A bar with ticks at the 'Suspected' (0.4) and 'Strong' (0.7) thresholds. */
export function CfBar({ cf, status }: BarProps) {
  return (
    <div
      className="relative h-2 w-full rounded-full bg-muted"
      role="meter"
      aria-valuemin={0}
      aria-valuemax={1}
      aria-valuenow={cf}
      aria-label={`Certainty factor ${formatCf(cf)}`}
    >
      <div
        className={cn('h-full rounded-full', EVIDENCE_BAR_STYLES[status])}
        style={{ width: `${Math.round(cf * 100)}%` }}
      />
      <span className="absolute top-0 left-[40%] h-full w-px bg-foreground/30" aria-hidden />
      <span className="absolute top-0 left-[70%] h-full w-px bg-foreground/30" aria-hidden />
    </div>
  )
}
