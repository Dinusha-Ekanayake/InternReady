import { useState, type FormEvent } from 'react'
import { ArrowLeft, ArrowRight, ChevronDown, CornerDownRight, Loader2 } from 'lucide-react'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardFooter, CardHeader } from '@/components/ui/card'
import { Checkbox } from '@/components/ui/checkbox'
import { Collapsible, CollapsibleContent, CollapsibleTrigger } from '@/components/ui/collapsible'
import { RadioGroup, RadioGroupItem } from '@/components/ui/radio-group'
import { cn } from '@/lib/utils'
import type { AnswerValue, Option, Question } from '@/types'

/** Choosing one of these clears every other choice in a multi-select question. */
const EXCLUSIVE_OPTIONS = new Set(['unknown', 'none'])

type Props = {
  question: Question
  initial?: AnswerValue
  questionNumber: number
  canGoBack: boolean
  busy: boolean
  onSubmit: (value: AnswerValue) => void
  onBack: () => void
}

const ROW_STYLE =
  'flex items-start gap-3 rounded-lg border bg-card px-4 py-3 text-base transition-colors ' +
  'hover:border-primary/60 has-[[data-checked]]:border-primary has-[[data-checked]]:bg-accent'

function toggleMulti(current: string[], id: string, checked: boolean): string[] {
  if (!checked) return current.filter((item) => item !== id)
  if (EXCLUSIVE_OPTIONS.has(id)) return [id]
  return [...current.filter((item) => !EXCLUSIVE_OPTIONS.has(item)), id]
}

function WhyAsking({ question }: { question: Question }) {
  return (
    <Collapsible defaultOpen={question.is_follow_up} className="rounded-lg bg-muted/70 px-4 py-2">
      <CollapsibleTrigger className="group flex w-full items-center justify-between gap-2 py-1 text-left text-sm font-medium text-primary">
        Why are you asking this?
        <ChevronDown
          className="size-4 transition-transform group-data-[panel-open]:rotate-180"
          aria-hidden
        />
      </CollapsibleTrigger>
      <CollapsibleContent>
        <p className="pt-1 pb-2 text-sm text-muted-foreground">{question.why_asking}</p>
      </CollapsibleContent>
    </Collapsible>
  )
}

function SingleChoice(props: {
  options: Option[]
  value: string
  onChange: (value: string) => void
}) {
  return (
    <RadioGroup value={props.value} onValueChange={(next) => props.onChange(String(next))}>
      {props.options.map((option) => (
        <label key={option.id} className={ROW_STYLE}>
          <RadioGroupItem value={option.id} className="mt-1" />
          <span>{option.label}</span>
        </label>
      ))}
    </RadioGroup>
  )
}

function MultiChoice(props: {
  options: Option[]
  value: string[]
  onChange: (value: string[]) => void
}) {
  return (
    <div className="grid gap-2" role="group">
      {props.options.map((option) => (
        <label key={option.id} className={ROW_STYLE}>
          <Checkbox
            className="mt-1"
            checked={props.value.includes(option.id)}
            onCheckedChange={(checked) =>
              props.onChange(toggleMulti(props.value, option.id, checked))
            }
          />
          <span>{option.label}</span>
        </label>
      ))}
    </div>
  )
}

export function QuestionCard({
  question,
  initial,
  questionNumber,
  canGoBack,
  busy,
  onSubmit,
  onBack,
}: Props) {
  const [single, setSingle] = useState<string>(typeof initial === 'string' ? initial : '')
  const [multi, setMulti] = useState<string[]>(Array.isArray(initial) ? initial : [])
  const hasAnswer = question.type === 'single' ? single !== '' : multi.length > 0

  function handleSubmit(event: FormEvent) {
    event.preventDefault()
    if (hasAnswer && !busy) onSubmit(question.type === 'single' ? single : multi)
  }

  return (
    <form onSubmit={handleSubmit} aria-busy={busy}>
      <Card className={cn('gap-5 py-6', busy && 'opacity-80')}>
        <CardHeader className="gap-2 px-6">
          <div className="flex items-center gap-2 text-sm text-muted-foreground">
            <span>Question {questionNumber}</span>
            {question.is_follow_up && (
              <span className="inline-flex items-center gap-1 rounded-full bg-suspected-soft px-2.5 py-0.5 text-xs font-medium text-suspected">
                <CornerDownRight className="size-3.5" aria-hidden />
                Follow-up question
              </span>
            )}
          </div>
          <h2 className="text-2xl leading-snug font-medium">{question.text}</h2>
        </CardHeader>
        <CardContent className="grid gap-4 px-6">
          {question.type === 'single' ? (
            <SingleChoice options={question.options} value={single} onChange={setSingle} />
          ) : (
            <MultiChoice options={question.options} value={multi} onChange={setMulti} />
          )}
          <WhyAsking question={question} />
        </CardContent>
        <CardFooter className="justify-between gap-3 border-0 bg-transparent px-6">
          <Button type="button" variant="ghost" size="lg" onClick={onBack} disabled={!canGoBack || busy}>
            <ArrowLeft aria-hidden /> Back
          </Button>
          <Button type="submit" size="lg" disabled={!hasAnswer || busy}>
            {busy ? <Loader2 className="animate-spin" aria-hidden /> : null}
            {busy ? 'Thinking…' : 'Continue'}
            {!busy && <ArrowRight aria-hidden />}
          </Button>
        </CardFooter>
      </Card>
    </form>
  )
}
