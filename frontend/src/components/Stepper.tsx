import { Check } from 'lucide-react'
import { cn } from '@/lib/utils'

const STAGES = [
  { id: 'context', label: 'Context' },
  { id: 'evidence', label: 'Evidence' },
  { id: 'diagnostic', label: 'Diagnostics' },
  { id: 'results', label: 'Results' },
] as const

export type StageId = (typeof STAGES)[number]['id']

type Props = { current: StageId }

export function Stepper({ current }: Props) {
  const currentIndex = STAGES.findIndex((stage) => stage.id === current)
  return (
    <nav aria-label="Consultation progress">
      <ol className="flex items-center gap-2">
        {STAGES.map((stage, index) => {
          const done = index < currentIndex
          const active = index === currentIndex
          return (
            <li
              key={stage.id}
              className="flex flex-1 items-center gap-2"
              aria-current={active ? 'step' : undefined}
            >
              <span
                className={cn(
                  'flex size-7 shrink-0 items-center justify-center rounded-full border text-xs font-medium',
                  done && 'border-primary bg-primary text-primary-foreground',
                  active && 'border-primary bg-accent text-accent-foreground',
                  !done && !active && 'border-input bg-card text-muted-foreground',
                )}
              >
                {done ? <Check className="size-4" aria-hidden /> : index + 1}
              </span>
              <span
                className={cn(
                  'text-sm',
                  active ? 'font-medium text-foreground' : 'text-muted-foreground',
                )}
              >
                {stage.label}
              </span>
              {index < STAGES.length - 1 && (
                <span
                  className={cn('h-px flex-1', done ? 'bg-primary' : 'bg-border')}
                  aria-hidden
                />
              )}
            </li>
          )
        })}
      </ol>
    </nav>
  )
}
