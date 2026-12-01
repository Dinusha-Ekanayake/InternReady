import { formatCf } from '@/lib/format'
import type { TraceEntry } from '@/types'

type Props = { trace: TraceEntry[] }

/** Every rule that fired, in firing order: the full explanation of the run. */
export function TraceTab({ trace }: Props) {
  return (
    <section aria-labelledby="trace-heading" className="grid gap-4">
      <div>
        <h3 id="trace-heading" className="font-heading text-xl font-medium">
          Reasoning trace
        </h3>
        <p className="max-w-3xl text-sm text-muted-foreground">
          When several rules match at once they form the conflict set. The rule with the highest{' '}
          <span className="font-mono">salience</span> fires first: known facts, then follow-up
          questions, then confirmed gaps, suspected gaps, recommendations, heuristics and finally
          alternative plans.
        </p>
      </div>
      <ol className="grid gap-0">
        {trace.map((entry) => (
          <li key={entry.step} className="grid grid-cols-[2.5rem_1fr] gap-3">
            <div className="flex flex-col items-center">
              <span className="flex size-8 items-center justify-center rounded-full border bg-card font-mono text-xs">
                {entry.step}
              </span>
              <span className="w-px flex-1 bg-border" aria-hidden />
            </div>
            <div className="mb-3 grid gap-1.5 rounded-lg border bg-card px-4 py-3">
              <p className="flex flex-wrap items-center gap-2 text-sm">
                <span className="rounded bg-primary px-1.5 py-0.5 font-mono text-xs text-primary-foreground">
                  {entry.rule_id}
                </span>
                <span className="text-muted-foreground">{entry.module}</span>
                <span className="font-mono text-xs text-muted-foreground">salience {entry.salience}</span>
                {entry.cf !== null && (
                  <span className="font-mono text-xs text-muted-foreground">CF {formatCf(entry.cf)}</span>
                )}
              </p>
              {entry.matched.length > 0 && (
                <p className="text-xs text-muted-foreground">
                  <span className="font-medium">Matched:</span> {entry.matched.join(' · ')}
                </p>
              )}
              <p className="text-sm">{entry.conclusion}</p>
            </div>
          </li>
        ))}
      </ol>
    </section>
  )
}
