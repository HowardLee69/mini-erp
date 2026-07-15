import { get, post } from './client'
import type { Lead, LeadConvert, LeadCreate } from '../types/lead'
import type { Customer } from '../types/customer'

export function getLeads() {
  return get<Lead[]>('/leads')
}

export function createLead(data: LeadCreate) {
  const body: LeadCreate = { name: data.name }
  if (data.source && data.source.trim() !== '') body.source = data.source
  return post<Lead>('/leads', body)
}

export function convertLead(id: number, data: LeadConvert) {
  return post<Customer>(`/leads/${id}/convert`, data)
}
