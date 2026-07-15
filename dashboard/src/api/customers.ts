import { get, post } from './client'
import type { Customer, CustomerCreate } from '../types/customer'

export function getCustomers() {
  return get<Customer[]>('/customers')
}

export function getCustomer(id: number) {
  return get<Customer>(`/customers/${id}`)
}

export function createCustomer(data: CustomerCreate) {
  // Pydantic's plain `str` accepts "" as valid, so a blank name would silently
  // create a garbage record instead of hitting real validation. Omitting the key
  // entirely makes the backend reject it as "field required" (422), which is the
  // error path the UI is built to parse and display.
  const body: Partial<CustomerCreate> = { type: data.type, contact_info: data.contact_info }
  if (data.name.trim() !== '') body.name = data.name
  return post<Customer>('/customers', body)
}
