export interface Customer {
  id: number
  type: string
  name: string
  contact_info: string | null
  created_at: string
}

export interface CustomerCreate {
  type: string
  name: string
  contact_info?: string
}
