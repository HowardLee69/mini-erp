import { get } from './client'
import type { Order } from '../types/order'

export function getOrders() {
  return get<Order[]>('/orders')
}
