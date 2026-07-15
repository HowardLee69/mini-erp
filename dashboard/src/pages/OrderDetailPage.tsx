import { useParams, Link } from 'react-router-dom'
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { getOrder } from '../api/orders'
import { getCustomers } from '../api/customers'
import { simulatePayment } from '../api/webhooks'
import { Loading } from '../components/Loading'
import { ErrorBox } from '../components/ErrorBox'

export function OrderDetailPage() {
  const { id } = useParams<{ id: string }>()
  const orderId = Number(id)
  const queryClient = useQueryClient()

  const orderQuery = useQuery({
    queryKey: ['orders', orderId],
    queryFn: () => getOrder(orderId),
  })
  const customersQuery = useQuery({ queryKey: ['customers'], queryFn: getCustomers })

  const mutation = useMutation({
    mutationFn: simulatePayment,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['orders'] })
    },
  })

  function handlePay() {
    if (!orderQuery.data) return
    mutation.mutate({
      // Fixed per order id (not random) so clicking twice demonstrates the
      // webhook's idempotency — the second call is expected to come back "duplicate".
      gateway_txn_id: `demo-pay-${orderId}`,
      order_id: orderId,
      amount: orderQuery.data.total_amount,
      method: 'credit_card',
      paid_at: new Date().toISOString(),
    })
  }

  if (orderQuery.isLoading) return <Loading />
  if (orderQuery.isError || !orderQuery.data) {
    return <ErrorBox message="Failed to load order." />
  }

  const order = orderQuery.data
  const customerName =
    customersQuery.data?.find((customer) => customer.id === order.customer_id)?.name ??
    `#${order.customer_id}`

  return (
    <div>
      <p>
        <Link to="/orders">← Back to orders</Link>
      </p>
      <h2>Order #{order.id}</h2>
      <dl className="detail-list">
        <dt>Customer</dt>
        <dd>{customerName}</dd>
        <dt>Status</dt>
        <dd>
          <span className={`status status-${order.status}`}>{order.status}</span>
        </dd>
        <dt>Total</dt>
        <dd>{order.total_amount}</dd>
        <dt>Custom</dt>
        <dd>{order.custom ? 'Yes' : 'No'}</dd>
        <dt>Created</dt>
        <dd>{order.created_at}</dd>
      </dl>

      <button type="button" onClick={handlePay} disabled={mutation.isPending}>
        {mutation.isPending ? 'Processing…' : '模擬收到付款'}
      </button>

      {mutation.data && (
        <p className={mutation.data.status === 'duplicate' ? 'notice-warning' : 'notice-success'}>
          {mutation.data.status === 'duplicate' ? '重複、未再入帳' : '付款已入帳'}
        </p>
      )}
      {mutation.isError && <ErrorBox message="Payment simulation failed." />}
    </div>
  )
}
