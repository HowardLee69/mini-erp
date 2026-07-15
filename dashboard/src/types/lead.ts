export interface Lead {
  id: number
  name: string
  source: string | null
  status: string
  converted_customer_id: number | null
  created_at: string
}

export interface LeadCreate {
  name: string
  source?: string
}

export interface LeadConvert {
  type: 'company' | 'individual'
}
