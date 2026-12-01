import { CalendarDays } from 'lucide-react'
import { formatHours } from '@/lib/format'
import type { Day } from '@/types'

type Props = { schedule: Day[]; hoursPerDay: number }

export function Schedule({ schedule, hoursPerDay }: Props) {
  if (schedule.length === 0) return null
  return (
    <section className="rounded-xl border bg-card p-4" aria-labelledby="schedule-heading">
      <h3 id="schedule-heading" className="flex items-center gap-2 font-heading text-lg font-medium">
        <CalendarDays className="size-4 text-primary" aria-hidden />
        Day-by-day plan
      </h3>
      <p className="mb-3 text-xs text-muted-foreground">
        Fitted to about {formatHours(hoursPerDay)} per day.
      </p>
      <ol className="grid gap-3">
        {schedule.map((day) => (
          <li key={day.day} className="grid gap-1 border-l-2 border-primary/40 pl-3">
            <p className="text-sm font-medium">
              Day {day.day}
              <span className="ml-2 font-mono text-xs font-normal text-muted-foreground">
                {formatHours(day.hours)}
              </span>
            </p>
            <ul className="grid gap-0.5 text-sm">
              {day.slots.map((slot) => (
                <li key={`${slot.activity_id}-${slot.part}`}>
                  {slot.title}
                  <span className="ml-1 font-mono text-xs text-muted-foreground">
                    {formatHours(slot.hours)}
                    {slot.parts > 1 && ` · part ${slot.part}/${slot.parts}`}
                  </span>
                </li>
              ))}
            </ul>
          </li>
        ))}
      </ol>
    </section>
  )
}
