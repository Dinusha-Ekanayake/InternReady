import type { ReactNode } from 'react'
import { ConfidenceBadge } from '@/components/ConfidenceBadge'
import { status } from '@/lib/cf'
import type { ConsultationResult } from '@/types'

function Section(props: { id: string; title: string; hint: string; children: ReactNode }) {
  return (
    <section aria-labelledby={props.id} className="grid gap-3">
      <div>
        <h3 id={props.id} className="font-heading text-xl font-medium">
          {props.title}
        </h3>
        <p className="text-sm text-muted-foreground">{props.hint}</p>
      </div>
      {props.children}
    </section>
  )
}

function Empty({ children }: { children: ReactNode }) {
  return <p className="rounded-lg border border-dashed bg-card/60 px-4 py-3 text-sm text-muted-foreground">{children}</p>
}

type Props = { result: ConsultationResult }

export function AlternativesTab({ result }: Props) {
  const { alternative_plans, assumptions, not_considered } = result
  return (
    <div className="grid gap-8">
      <Section
        id="alt-heading"
        title="Alternative plans"
        hint="When an important fact is still unknown, the system offers a conditional Plan B."
      >
        {alternative_plans.length === 0 ? (
          <Empty>No alternative plan was needed: the interview format is known.</Empty>
        ) : (
          alternative_plans.map((plan) => (
            <article key={plan.rule_id} className="grid gap-3 rounded-xl border bg-card p-4">
              <p className="flex items-center gap-2 font-heading text-lg font-medium">
                {plan.title}
                <span className="rounded border bg-background px-1.5 py-0.5 font-mono text-xs font-normal">
                  {plan.rule_id}
                </span>
              </p>
              <div className="grid gap-3 md:grid-cols-2">
                {plan.scenarios.map((scenario) => (
                  <div key={scenario.condition} className="rounded-lg bg-accent/60 p-3">
                    <p className="mb-1 text-sm font-medium text-accent-foreground">{scenario.condition}</p>
                    <ul className="list-disc space-y-1 pl-5 text-sm">
                      {scenario.actions.map((action) => (
                        <li key={action}>{action}</li>
                      ))}
                    </ul>
                  </div>
                ))}
              </div>
            </article>
          ))
        )}
      </Section>

      <Section
        id="assume-heading"
        title="Assumptions made"
        hint="When asking did not help, the system may assume a value, always labelled and with lower confidence."
      >
        {assumptions.length === 0 ? (
          <Empty>Nothing was assumed.</Empty>
        ) : (
          <ul className="grid gap-2">
            {assumptions.map((item) => (
              <li key={item.question_id} className="flex flex-wrap items-center gap-2 rounded-lg border bg-card px-4 py-3 text-sm">
                <span className="rounded border bg-background px-1.5 py-0.5 font-mono text-xs">{item.rule_id}</span>
                <span>
                  Assumed <strong>{item.label}</strong> for {item.question_id}.
                </span>
                <ConfidenceBadge cf={item.cf} status={status(item.cf)} label="Assumed" />
                <span className="text-muted-foreground">{item.reason}</span>
                {item.conditional_advice.length > 0 && (
                  <ul className="mt-1 w-full list-disc space-y-0.5 pl-5 text-muted-foreground">
                    {item.conditional_advice.map((advice) => (
                      <li key={advice}>{advice}</li>
                    ))}
                  </ul>
                )}
              </li>
            ))}
          </ul>
        )}
      </Section>

      <Section
        id="ignore-heading"
        title="Not considered"
        hint="Rules that needed an answer you skipped were left out rather than guessed."
      >
        {not_considered.length === 0 ? (
          <Empty>Every rule had the answers it needed.</Empty>
        ) : (
          <ul className="grid gap-2">
            {not_considered.map((item) => (
              <li key={item.question_id} className="flex flex-wrap items-center gap-2 rounded-lg border bg-card px-4 py-3 text-sm">
                <span className="rounded border bg-background px-1.5 py-0.5 font-mono text-xs">{item.affected_rule}</span>
                <span>{item.reason}</span>
              </li>
            ))}
          </ul>
        )}
      </Section>
    </div>
  )
}
