import type { ReactNode } from 'react'
import { cn } from '@/lib/utils'

export type View = 'welcome' | 'consult' | 'knowledge'

type Props = {
  view: View
  onNavigate: (view: View) => void
  actions: ReactNode
}

const NAV: { id: View; label: string }[] = [
  { id: 'consult', label: 'Consultation' },
  { id: 'knowledge', label: 'Knowledge base' },
]

export function AppHeader({ view, onNavigate, actions }: Props) {
  return (
    <header className="border-b bg-card/80 backdrop-blur">
      <div className="mx-auto flex h-16 max-w-7xl items-center justify-between gap-4 px-6">
        <div className="flex items-center gap-8">
          <button
            type="button"
            onClick={() => onNavigate('welcome')}
            className="flex items-center gap-2.5 rounded-md text-left"
            aria-label="InternReady home"
          >
            <img src="/favicon.svg" alt="" className="size-8" />
            <span className="font-heading text-xl font-semibold tracking-tight">InternReady</span>
          </button>
          <nav aria-label="Main" className="flex gap-1">
            {NAV.map((item) => (
              <button
                key={item.id}
                type="button"
                onClick={() => onNavigate(item.id)}
                aria-current={view === item.id ? 'page' : undefined}
                className={cn(
                  'rounded-md px-3 py-2 text-sm font-medium transition-colors',
                  view === item.id
                    ? 'bg-accent text-accent-foreground'
                    : 'text-muted-foreground hover:bg-muted hover:text-foreground',
                )}
              >
                {item.label}
              </button>
            ))}
          </nav>
        </div>
        {actions}
      </div>
    </header>
  )
}
