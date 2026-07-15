export interface Supplier {
  id: number
  name: string
  contact_info: string | null
}

export interface SupplierBatch {
  id: number
  supplier_id: number
  material_name: string
  batch_no: string
  received_date: string
}

export interface SupplierCreate {
  name: string
  contact_info?: string
}

export interface SupplierBatchCreate {
  supplier_id: number
  material_name: string
  batch_no: string
  received_date: string
}
