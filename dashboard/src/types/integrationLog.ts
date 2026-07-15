export interface IntegrationLog {
  id: number
  source_type: string
  source_id: number
  action_type: string
  target_type: string | null
  target_id: number | null
  status: string
  retry_count: number
  error: string | null
  created_at: string
  last_attempted_at: string | null
}
