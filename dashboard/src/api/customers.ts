import { get, post } from './client'
import type { Customer, CustomerCreate } from '../types/customer'

export function getCustomers() {
  return get<Customer[]>('/customers')
}

export function createCustomer(data: CustomerCreate) {
  return post<Customer>('/customers', data)
}
