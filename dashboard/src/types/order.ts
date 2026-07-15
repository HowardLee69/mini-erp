export interface Order {
  id: number
  customer_id: number
  status: string
  // Decimal serialized by Pydantic as a string, e.g. "840.00"
  total_amount: string
  custom: boolean
  created_at: string
}

export interface OrderItemCreate {
  product_id: number
  qty: number
}

export interface OrderCreate {
  customer_id: number
  items: OrderItemCreate[]
  custom: boolean
}
