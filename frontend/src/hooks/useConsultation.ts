import { useCallback, useRef, useState } from 'react'
import { consultStep } from '@/api/client'
import type { AnswerValue, Answers, DemoCase, StepResponse } from '@/types'

interface Attempt {
  answers: Answers
  order: string[]
}

export interface Consultation {
  answers: Answers
  answeredCount: number
  step: StepResponse | null
  loading: boolean
  error: string | null
  start: () => void
  submit: (questionId: string, value: AnswerValue) => void
  back: () => void
  loadCase: (demo: DemoCase) => void
  retry: () => void
  reset: () => void
}

/**
 * Drives the stateless consultation: every action re-sends all answers so far
 * and shows whatever the server asks for next.
 */
export function useConsultation(): Consultation {
  const [answers, setAnswers] = useState<Answers>({})
  const [order, setOrder] = useState<string[]>([])
  const [step, setStep] = useState<StepResponse | null>(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const requestId = useRef(0)
  const lastAttempt = useRef<Attempt>({ answers: {}, order: [] })

  const run = useCallback(async (attempt: Attempt) => {
    const id = ++requestId.current
    lastAttempt.current = attempt
    setLoading(true)
    setError(null)
    try {
      const response = await consultStep(attempt.answers)
      if (id !== requestId.current) return
      setAnswers(attempt.answers)
      setOrder(attempt.order)
      setStep(response)
    } catch (failure) {
      if (id !== requestId.current) return
      setError(failure instanceof Error ? failure.message : 'Something went wrong.')
    } finally {
      if (id === requestId.current) setLoading(false)
    }
  }, [])

  const start = useCallback(() => {
    void run({ answers: {}, order: [] })
  }, [run])

  const submit = useCallback(
    (questionId: string, value: AnswerValue) => {
      void run({
        answers: { ...answers, [questionId]: value },
        order: [...order.filter((id) => id !== questionId), questionId],
      })
    },
    [answers, order, run],
  )

  const back = useCallback(() => {
    const last = order.at(-1)
    if (last === undefined) return
    const remaining = Object.fromEntries(Object.entries(answers).filter(([id]) => id !== last))
    void run({ answers: remaining, order: order.slice(0, -1) })
  }, [answers, order, run])

  const loadCase = useCallback(
    (demo: DemoCase) => {
      void run({ answers: demo.answers, order: Object.keys(demo.answers) })
    },
    [run],
  )

  const retry = useCallback(() => {
    void run(lastAttempt.current)
  }, [run])

  const reset = useCallback(() => {
    requestId.current += 1
    lastAttempt.current = { answers: {}, order: [] }
    setAnswers({})
    setOrder([])
    setStep(null)
    setError(null)
    setLoading(false)
  }, [])

  return {
    answers,
    answeredCount: order.length,
    step,
    loading,
    error,
    start,
    submit,
    back,
    loadCase,
    retry,
    reset,
  }
}
