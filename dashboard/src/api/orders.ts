import { get, post } from './client'
import type { Order, OrderCreate } from '../types/order'

export function getOrders() {
  return get<Order[]>('/orders')
}

export function getOrder(id: number) {
  return get<Order>(`/orders/${id}`)
}

export function createOrder(data: OrderCreate) {
  return post<Order>('/orders', data)
}
