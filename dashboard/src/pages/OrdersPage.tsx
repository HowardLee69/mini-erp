import { useRef, useState, type FormEvent } from 'react'
import { Link } from 'react-router-dom'
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { getOrders, createOrder } from '../api/orders'
import { getCustomers } from '../api/customers'
import { getProducts } from '../api/products'
import { ApiError, formatErrorDetail } from '../api/client'
import { Loading } from '../components/Loading'
import { ErrorBox } from '../components/ErrorBox'
import type { Customer } from '../types/customer'
import type { Product } from '../types/product'

interface OrderLine {
  key: number
  productId: string
  qty: string
}

function NewOrderForm({ customers, products }: { customers: Customer[]; products: Product[] }) {
  const queryClient = useQueryClient()
  const nextLineKey = useRef(1)
  const [customerId, setCustomerId] = useState('')
  const [lines, setLines] = useState<OrderLine[]>([{ key: 0, productId: '', qty: '1' }])
  const [custom, setCustom] = useState(false)

  const mutation = useMutation({
    mutationFn: createOrder,
    onSuccess: (order) => {
      queryClient.invalidateQueries({ queryKey: ['orders'] })
      queryClient.invalidateQueries({ queryKey: ['products'] })
      if (order.custom) {
        queryClient.invalidateQueries({ queryKey: ['production'] })
        queryClient.invalidateQueries({ queryKey: ['integration-logs'] })
      }
      setCustomerId('')
      setLines([{ key: nextLineKey.current++, productId: '', qty: '1' }])
      setCustom(false)
    },
  })

  function updateLine(key: number, patch: Partial<OrderLine>) {
    setLines((prev) => prev.map((line) => (line.key === key ? { ...line, ...patch } : line)))
  }

  function addLine() {
    setLines((prev) => [...prev, { key: nextLineKey.current++, productId: '', qty: '1' }])
  }

  function removeLine(key: number) {
    setLines((prev) => prev.filter((line) => line.key !== key))
  }

  function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    mutation.mutate({
      customer_id: Number(customerId),
      custom,
      items: lines
        .filter((line) => line.productId !== '')
        .map((line) => ({ product_id: Number(line.productId), qty: Number(line.qty) })),
    })
  }

  const errorMessages =
    mutation.error instanceof ApiError
      ? mutation.error.status === 409
        ? ['庫存不足']
        : mutation.error.status === 422
          ? formatErrorDetail(mutation.error.body)
          : []
      : []

  return (
    <form onSubmit={handleSubmit}>
      <label>
        Customer
        <select
          value={customerId}
          onChange={(event) => setCustomerId(event.target.value)}
          required
        >
          <option value="">Select a customer…</option>
          {customers.map((customer) => (
            <option key={customer.id} value={customer.id}>
              {customer.name}
            </option>
          ))}
        </select>
      </label>

      <div className="order-lines">
        {lines.map((line) => (
          <div className="order-line" key={line.key}>
            <select
              value={line.productId}
              onChange={(event) => updateLine(line.key, { productId: event.target.value })}
              required
            >
              <option value="">Select a product…</option>
              {products.map((product) => (
                <option key={product.id} value={product.id}>
                  {product.name}
                </option>
              ))}
            </select>
            <input
              type="number"
              min="1"
              value={line.qty}
              onChange={(event) => updateLine(line.key, { qty: event.target.value })}
              required
            />
            <button
              type="button"
              onClick={() => removeLine(line.key)}
              disabled={lines.length === 1}
            >
              Remove
            </button>
          </div>
        ))}
        <button type="button" onClick={addLine}>
          + Add item
        </button>
      </div>

      <label className="checkbox-label">
        <input
          type="checkbox"
          checked={custom}
          onChange={(event) => setCustom(event.target.checked)}
        />
        Custom order
      </label>

      <button type="submit" disabled={mutation.isPending}>
        {mutation.isPending ? 'Placing…' : 'Place order'}
      </button>

      {errorMessages.length > 0 && (
        <ul className="field-errors">
          {errorMessages.map((msg, index) => (
            <li key={index}>{msg}</li>
          ))}
        </ul>
      )}
    </form>
  )
}

export function OrdersPage() {
  const ordersQuery = useQuery({ queryKey: ['orders'], queryFn: getOrders })
  const customersQuery = useQuery({ queryKey: ['customers'], queryFn: getCustomers })
  const productsQuery = useQuery({ queryKey: ['products'], queryFn: getProducts })

  const isLoading = ordersQuery.isLoading || customersQuery.isLoading || productsQuery.isLoading
  const isError = ordersQuery.isError || customersQuery.isError || productsQuery.isError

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
                <td>
                  <Link to={`/orders/${order.id}`}>#{order.id}</Link>
                </td>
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

      <h3>Place order</h3>
      {customersQuery.data && productsQuery.data && (
        <NewOrderForm customers={customersQuery.data} products={productsQuery.data} />
      )}
    </div>
  )
}
