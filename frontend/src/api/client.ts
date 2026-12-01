import type { Answers, DemoCase, Knowledge, StepResponse } from '@/types'

const API_URL: string = import.meta.env.VITE_API_URL ?? 'http://127.0.0.1:8000'

export class ApiError extends Error {
  constructor(message: string) {
    super(message)
    this.name = 'ApiError'
  }
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  let response: Response
  try {
    response = await fetch(`${API_URL}${path}`, init)
  } catch {
    throw new ApiError(
      `Cannot reach the expert system server at ${API_URL}. Is the backend running?`,
    )
  }
  if (!response.ok) {
    throw new ApiError(await describeFailure(response))
  }
  return (await response.json()) as T
}

async function describeFailure(response: Response): Promise<string> {
  try {
    const body = (await response.json()) as { detail?: unknown }
    if (typeof body.detail === 'string') return body.detail
  } catch {
    // fall through to the generic message
  }
  return `The server returned an error (${response.status}).`
}

export function consultStep(answers: Answers): Promise<StepResponse> {
  return request<StepResponse>('/api/consult/step', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ answers }),
  })
}

export function fetchDemoCases(): Promise<DemoCase[]> {
  return request<DemoCase[]>('/api/demo-cases')
}

export function fetchKnowledge(): Promise<Knowledge> {
  return request<Knowledge>('/api/knowledge')
}
