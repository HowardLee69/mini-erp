import { get, post } from './client'
import type { Supplier, SupplierBatch, SupplierBatchCreate, SupplierCreate } from '../types/supplier'

export function getSuppliers() {
  return get<Supplier[]>('/suppliers')
}

export function createSupplier(data: SupplierCreate) {
  return post<Supplier>('/suppliers', data)
}

export function getSupplierBatches() {
  return get<SupplierBatch[]>('/supplier-batches')
}

export function createSupplierBatch(data: SupplierBatchCreate) {
  return post<SupplierBatch>('/supplier-batches', data)
}
