export interface NLQueryResult {
  status: 'ok' | 'failed'
  // only set for single-row single-column answers; multi-row queries rely on `rows`
  answer: string | null
  sql: string
  rows: Record<string, unknown>[] | null
  reason: string | null
}
