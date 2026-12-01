import { ArrowRight, GitBranch, MessageCircleQuestion, ShieldCheck } from 'lucide-react'
import { Button } from '@/components/ui/button'

type Props = {
  onStart: () => void
  onOpenKnowledge: () => void
}

const POINTS = [
  {
    icon: MessageCircleQuestion,
    title: 'It asks, you answer',
    text: 'The system leads the conversation. A wrong answer triggers a follow-up question to tell a real gap from a slip.',
  },
  {
    icon: ShieldCheck,
    title: 'Every conclusion has a confidence',
    text: 'Certainty factors show how strongly the evidence supports each gap, and where the evidence is only assumed.',
  },
  {
    icon: GitBranch,
    title: 'Every piece of advice explains itself',
    text: 'See exactly which rules fired, in which order, and why one activity outranks another.',
  },
]

export function WelcomePage({ onStart, onOpenKnowledge }: Props) {
  return (
    <div className="mx-auto grid max-w-7xl gap-10 px-6 py-12 lg:grid-cols-[1.15fr_1fr] lg:items-center">
      <section className="grid gap-6">
        <p className="font-mono text-xs tracking-widest text-muted-foreground uppercase">
          Internship interview preparation expert system
        </p>
        <h1 className="text-5xl leading-[1.08] font-semibold text-balance">
          What should you prepare first, and why?
        </h1>
        <p className="max-w-xl text-lg text-muted-foreground">
          Tell InternReady about your interview and your preparation so far. It plays the part of an
          experienced technical interviewer: it investigates your gaps, ranks what matters most for
          the time you have left, and explains every recommendation.
        </p>
        <div className="flex flex-wrap items-center gap-3">
          <Button size="lg" className="h-11 px-5 text-base" onClick={onStart}>
            Start consultation <ArrowRight aria-hidden />
          </Button>
          <Button variant="ghost" size="lg" className="h-11 px-4 text-base" onClick={onOpenKnowledge}>
            Browse the knowledge base
          </Button>
        </div>
        <p className="max-w-xl rounded-lg border-l-4 border-suspected bg-suspected-soft px-4 py-3 text-sm text-suspected">
          Preparation advice, not a hiring prediction. Confidence values show how strongly the
          evidence supports a gap. They are not the chance of passing or failing an interview.
        </p>
      </section>
      <ul className="grid gap-3">
        {POINTS.map((point) => (
          <li key={point.title} className="flex gap-4 rounded-xl border bg-card p-5">
            <span className="flex size-10 shrink-0 items-center justify-center rounded-lg bg-accent text-accent-foreground">
              <point.icon className="size-5" aria-hidden />
            </span>
            <span>
              <span className="block font-heading text-lg font-medium">{point.title}</span>
              <span className="block text-sm text-muted-foreground">{point.text}</span>
            </span>
          </li>
        ))}
      </ul>
    </div>
  )
}
