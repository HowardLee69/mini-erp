import { useQuery } from '@tanstack/react-query'
import { getOrders } from '../api/orders'
import { getCustomers } from '../api/customers'
import { Loading } from '../components/Loading'
import { ErrorBox } from '../components/ErrorBox'

export function OrdersPage() {
  const ordersQuery = useQuery({ queryKey: ['orders'], queryFn: getOrders })
  const customersQuery = useQuery({ queryKey: ['customers'], queryFn: getCustomers })

  const isLoading = ordersQuery.isLoading || customersQuery.isLoading
  const isError = ordersQuery.isError || customersQuery.isError

  const customerNameById = new Map(
    (customersQuery.data ?? []).map((customer) => [customer.id, customer.name]),
  )

  return (
    <div>
      <h2>Orders</h2>

      {isLoading && <Loading />}
      {isError && <ErrorBox message="Failed to load orders." />}

      {ordersQuery.data && (
        <table>
          <thead>
            <tr>
              <th>ID</th>
              <th>Customer</th>
              <th>Status</th>
              <th>Total</th>
            </tr>
          </thead>
          <tbody>
            {ordersQuery.data.map((order) => (
              <tr key={order.id}>
                <td>{order.id}</td>
                <td>{customerNameById.get(order.customer_id) ?? `#${order.customer_id}`}</td>
                <td>
                  <span className={`status status-${order.status}`}>{order.status}</span>
                </td>
                <td>{order.total_amount}</td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </div>
  )
}
