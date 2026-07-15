export interface PaymentWebhookInput {
  gateway_txn_id: string
  order_id: number
  amount: string
  method: string
  paid_at: string
}

export interface PaymentWebhookResult {
  status: 'ok' | 'duplicate'
}
