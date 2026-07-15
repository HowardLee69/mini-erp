import { get, post } from './client'
import type { IntegrationLog } from '../types/integrationLog'

export function getIntegrationLogs() {
  return get<IntegrationLog[]>('/integration-logs')
}

export function retryIntegrationLog(id: number) {
  return post<IntegrationLog>(`/integration-logs/${id}/retry`, {})
}
