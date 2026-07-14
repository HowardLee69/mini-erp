export interface Order {
  id: number
  customer_id: number
  status: string
  // Decimal serialized by Pydantic as a string, e.g. "840.00"
  total_amount: string
  custom: boolean
  created_at: string
}
