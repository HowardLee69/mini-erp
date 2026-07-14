import { get } from './client'
import type { Product } from '../types/product'

export function getProducts() {
  return get<Product[]>('/products')
}
