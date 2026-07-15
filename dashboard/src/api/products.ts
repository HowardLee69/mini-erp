import { get, post } from './client'
import type { Product, ProductCreate } from '../types/product'

export function getProducts() {
  return get<Product[]>('/products')
}

export function createProduct(data: ProductCreate) {
  return post<Product>('/products', data)
}
