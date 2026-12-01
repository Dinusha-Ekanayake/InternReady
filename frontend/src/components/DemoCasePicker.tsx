import { useState } from 'react'
import { FlaskConical } from 'lucide-react'
import { Popover, PopoverContent, PopoverTrigger } from '@/components/ui/popover'
import { buttonVariants } from '@/components/ui/button'
import { cn } from '@/lib/utils'
import type { DemoCase } from '@/types'

type Props = {
  cases: DemoCase[]
  onSelect: (demo: DemoCase) => void
}

/** Loads a ready-made answer set and jumps straight to its results. */
export function DemoCasePicker({ cases, onSelect }: Props) {
  const [open, setOpen] = useState(false)

  function choose(demo: DemoCase) {
    setOpen(false)
    onSelect(demo)
  }

  return (
    <Popover open={open} onOpenChange={setOpen}>
      <PopoverTrigger
        className={cn(buttonVariants({ variant: 'outline', size: 'lg' }), 'gap-2')}
        disabled={cases.length === 0}
      >
        <FlaskConical aria-hidden /> Load demo case
      </PopoverTrigger>
      <PopoverContent align="end" className="w-[26rem] gap-1 p-2">
        <p className="px-2 pt-1 pb-2 text-xs text-muted-foreground">
          Pre-filled consultations that each show different expert system behaviour.
        </p>
        {cases.map((demo) => (
          <button
            key={demo.id}
            type="button"
            onClick={() => choose(demo)}
            className="grid gap-1 rounded-md px-2 py-2 text-left hover:bg-accent focus-visible:bg-accent"
          >
            <span className="flex items-center gap-2">
              <span className="rounded bg-primary px-1.5 py-0.5 font-mono text-xs text-primary-foreground">
                {demo.id}
              </span>
              <span className="text-sm font-medium">{demo.title}</span>
            </span>
            <span className="text-xs text-muted-foreground">{demo.description}</span>
            <span className="flex flex-wrap gap-1">
              {demo.shows.map((feature) => (
                <span
                  key={feature}
                  className="rounded-full bg-secondary px-2 py-0.5 text-[0.7rem] text-secondary-foreground"
                >
                  {feature}
                </span>
              ))}
            </span>
          </button>
        ))}
      </PopoverContent>
    </Popover>
  )
}
