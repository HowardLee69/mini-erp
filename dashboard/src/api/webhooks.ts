import { post } from './client'
import type { PaymentWebhookInput, PaymentWebhookResult } from '../types/payment'

export function simulatePayment(data: PaymentWebhookInput) {
  return post<PaymentWebhookResult>('/webhooks/payment', data)
}
