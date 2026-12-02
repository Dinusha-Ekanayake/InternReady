import type { AreaStatus, EvidenceStatus } from '@/types'

export const formatCf = (cf: number): string => cf.toFixed(2)

export const formatHours = (hours: number): string =>
  `${Number.isInteger(hours) ? hours : hours.toFixed(1)} h`

export const EVIDENCE_STYLES: Record<EvidenceStatus, string> = {
  strong: 'bg-strong-soft text-strong',
  suspected: 'bg-suspected-soft text-suspected',
  insufficient: 'bg-weak-soft text-weak',
}

export const EVIDENCE_BAR_STYLES: Record<EvidenceStatus, string> = {
  strong: 'bg-strong',
  suspected: 'bg-suspected',
  insufficient: 'bg-weak',
}

export const AREA_STATUS_LABEL: Record<AreaStatus['status'], string> = {
  needs_attention: 'Needs attention',
  weak_signal: 'Weak signal only',
  no_gap_found: 'No gap found',
  not_in_interview: 'Not part of this interview',
}

export const AREA_STATUS_STYLE: Record<AreaStatus['status'], string> = {
  needs_attention: 'bg-suspected-soft text-suspected',
  weak_signal: 'bg-weak-soft text-weak',
  no_gap_found: 'bg-strong-soft text-strong',
  not_in_interview: 'bg-muted text-muted-foreground',
}

export const TIME_STATUS_LABEL = {
  short: 'Short deadline',
  medium: 'Medium deadline',
  long: 'Comfortable deadline',
} as const
