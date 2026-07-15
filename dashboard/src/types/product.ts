export interface Product {
  id: number
  sku: string
  name: string
  // Decimal serialized by Pydantic as a string, e.g. "12.50"
  list_price: string
  current_stock: number
}

export interface ProductCreate {
  sku: string
  name: string
  // sent as a numeric string ("12.50") — Pydantic's Decimal field accepts it.
  list_price: string
  current_stock: number
}
