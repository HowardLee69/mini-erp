export interface ReconciliationRecord {
  id: number
  payment_id: number | null
  order_id: number | null
  expected_amount: string | null
  actual_amount: string | null
  diff_status: 'matched' | 'underpaid' | 'overpaid' | 'orphan_payment' | 'unpaid_order'
  checked_at: string
}
