export interface ProductionBatch {
  id: number
  order_id: number | null
  product_id: number
  quantity: number
  formula_version: string
  status: string
  batch_date: string
}
