import type { EvidenceStatus } from '@/types'

/** Same thresholds as the backend certainty module (engine/certainty.py). */
const STRONG_THRESHOLD = 0.7
const SUSPECTED_THRESHOLD = 0.4

export function status(cf: number): EvidenceStatus {
  if (cf >= STRONG_THRESHOLD) return 'strong'
  if (cf >= SUSPECTED_THRESHOLD) return 'suspected'
  return 'insufficient'
}
