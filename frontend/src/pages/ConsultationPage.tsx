import { Loader2, TriangleAlert } from 'lucide-react'
import { QuestionCard } from '@/components/QuestionCard'
import { Stepper, type StageId } from '@/components/Stepper'
import { Button } from '@/components/ui/button'
import type { Consultation } from '@/hooks/useConsultation'
import { ResultsPage } from '@/pages/ResultsPage'

type Props = {
  consultation: Consultation
  onRestart: () => void
}

function ErrorBanner({ message, onRetry }: { message: string; onRetry: () => void }) {
  return (
    <div
      role="alert"
      className="flex items-start gap-3 rounded-lg border border-destructive/40 bg-destructive/10 px-4 py-3 text-sm text-destructive"
    >
      <TriangleAlert className="mt-0.5 size-4 shrink-0" aria-hidden />
      <div className="grid flex-1 gap-2">
        <p>{message}</p>
        <div>
          <Button size="sm" variant="outline" onClick={onRetry}>
            Try again
          </Button>
        </div>
      </div>
    </div>
  )
}

export function ConsultationPage({ consultation, onRestart }: Props) {
  const { step, loading, error, answers, answeredCount } = consultation

  if (step?.status === 'complete' && step.result) {
    return (
      <ResultsPage
        result={step.result}
        onBack={consultation.back}
        onRestart={onRestart}
        busy={loading}
      />
    )
  }

  const question = step?.question ?? null
  const stage: StageId = question?.stage ?? 'context'

  return (
    <div className="mx-auto grid max-w-3xl gap-6 px-6 py-8">
      <Stepper current={stage} />
      {error && <ErrorBanner message={error} onRetry={consultation.retry} />}
      {question ? (
        <QuestionCard
          key={question.id}
          question={question}
          initial={answers[question.id]}
          questionNumber={answeredCount + 1}
          canGoBack={answeredCount > 0}
          busy={loading}
          onSubmit={(value) => consultation.submit(question.id, value)}
          onBack={consultation.back}
        />
      ) : (
        !error && (
          <div className="flex items-center justify-center gap-2 py-16 text-muted-foreground" role="status">
            <Loader2 className="size-5 animate-spin" aria-hidden />
            Contacting the expert system…
          </div>
        )
      )}
    </div>
  )
}
