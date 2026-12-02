import { CircleCheck, CircleDashed } from 'lucide-react'
import { cn } from '@/lib/utils'
import type { ConsultationResult } from '@/types'

type Feature = {
  name: string
  slide: string
  shown: boolean
  detail: string
}

function plural(count: number, word: string): string {
  return `${count} ${word}${count === 1 ? '' : 's'}`
}

/** The lecture's essential ES characteristics, and what this consultation did for each. */
function featuresOf(result: ConsultationResult): Feature[] {
  const { summary, gaps, plan, trace } = result
  const fired = new Set(trace.map((entry) => entry.rule_id))
  const heuristics = [...fired].filter((rule) => rule.startsWith('P-'))
  const saliences = new Set(trace.map((entry) => entry.salience))
  const missing = result.assumptions.length + result.not_considered.length
  const alternatives = result.alternative_plans.length

  return [
    {
      name: 'Operates in a narrow domain',
      slide: 'S64',
      shown: true,
      detail: `Internship interview preparation for the ${summary.role_title} role only.`,
    },
    {
      name: 'Dominates in asking questions',
      slide: 'S64, S66',
      shown: true,
      detail:
        summary.follow_ups_asked.length > 0
          ? `The system led the consultation and asked ${plural(summary.follow_ups_asked.length, 'follow-up question')} (${summary.follow_ups_asked.join(', ')}).`
          : 'The system led the consultation; no follow-up was needed because no answer raised a doubt.',
    },
    {
      name: 'Handles incomplete information (ask / assume / ignore)',
      slide: 'S72',
      shown: missing > 0 || summary.follow_ups_asked.includes('E1b'),
      detail:
        missing > 0
          ? `${plural(result.assumptions.length, 'assumption')} made, ${plural(result.not_considered.length, 'rule')} set aside for missing answers.`
          : 'Every question was answered, so nothing had to be assumed or ignored.',
    },
    {
      name: 'Alternative solutions',
      slide: 'S66, S70',
      shown: true,
      detail: `Every recommendation lists an alternative way to do it${alternatives > 0 ? `, plus ${plural(alternatives, 'alternative plan')}` : ''}.`,
    },
    {
      name: 'Multiple solutions',
      slide: 'S66',
      shown: plan.length > 1,
      detail: `${plural(plan.length, 'recommendation')} for ${plural(gaps.filter((g) => g.acted_on).length, 'gap')}.`,
    },
    {
      name: 'Level of assurance (certainty factors)',
      slide: 'S65, S70',
      shown: true,
      detail: 'Each conclusion carries a certainty factor and a label (Strong, Suspected or Insufficient).',
    },
    {
      name: 'Recommendations rather than exact answers',
      slide: 'S65',
      shown: true,
      detail: 'The system advises what to prepare first; it never predicts passing or failing.',
    },
    {
      name: 'Heuristics and experience over theory',
      slide: 'S65',
      shown: heuristics.length > 0,
      detail:
        heuristics.length > 0
          ? `Mentor heuristics applied: ${heuristics.join(', ')}.`
          : 'No mentor heuristic was needed for these answers.',
    },
    {
      name: 'Explanations',
      slide: 'S65',
      shown: true,
      detail: 'Each recommendation shows why, and the reasoning trace lists every rule that fired.',
    },
    {
      name: 'Conflict set and conflict resolution',
      slide: 'S70, S71, S87',
      shown: saliences.size > 1,
      detail: `Matching rules were fired in salience order across ${plural(saliences.size, 'priority level')}.`,
    },
    {
      name: 'Forward chaining',
      slide: 'S93, S111',
      shown: true,
      detail: `${plural(trace.length, 'rule firing')}: answers → gaps → activities → prioritised advice.`,
    },
  ]
}

type Props = { result: ConsultationResult }

export function EsFeaturesPanel({ result }: Props) {
  return (
    <section aria-labelledby="features-heading" className="rounded-xl border bg-card p-4">
      <h3 id="features-heading" className="font-heading text-lg font-medium">
        Expert system features in this consultation
      </h3>
      <p className="mb-3 text-xs text-muted-foreground">
        The essential characteristics from the lecture, and what the system did for each.
      </p>
      <ul className="grid gap-2.5">
        {featuresOf(result).map((feature) => (
          <li key={feature.name} className="flex gap-2 text-sm">
            {feature.shown ? (
              <CircleCheck className="mt-0.5 size-4 shrink-0 text-strong" aria-label="Shown" />
            ) : (
              <CircleDashed className="mt-0.5 size-4 shrink-0 text-muted-foreground" aria-label="Not needed here" />
            )}
            <span>
              <span className={cn('font-medium', !feature.shown && 'text-muted-foreground')}>
                {feature.name}
              </span>
              <span className="ml-1.5 font-mono text-[0.7rem] text-muted-foreground">{feature.slide}</span>
              <span className="block text-muted-foreground">{feature.detail}</span>
            </span>
          </li>
        ))}
      </ul>
    </section>
  )
}
