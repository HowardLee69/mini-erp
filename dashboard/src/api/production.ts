import { get } from './client'
import type { ProductionBatch } from '../types/production'
import type { SupplierBatch } from '../types/supplier'

export function getProductionBatches() {
  return get<ProductionBatch[]>('/production-batches')
}

export function getProductionBatchTraceability(id: number) {
  return get<SupplierBatch[]>(`/production-batches/${id}/supplier-batches`)
}
