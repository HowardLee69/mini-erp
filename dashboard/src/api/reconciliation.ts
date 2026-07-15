import { get } from './client'
import type { ReconciliationRecord } from '../types/reconciliation'

export function getReconciliationRecords() {
  return get<ReconciliationRecord[]>('/reconciliation-records')
}
