import { useQuery } from '@tanstack/react-query'
import { Link } from 'react-router-dom'
import { getCustomers } from '../api/customers'
import { getOrders } from '../api/orders'
import { getProducts } from '../api/products'

export function HomePage() {
  const customersQuery = useQuery({ queryKey: ['customers'], queryFn: getCustomers })
  const ordersQuery = useQuery({ queryKey: ['orders'], queryFn: getOrders })
  const productsQuery = useQuery({ queryKey: ['products'], queryFn: getProducts })

  return (
    <div>
      <h2>Welcome</h2>
      <p>Pick a resource from the sidebar to get started.</p>
      <div className="home-cards">
        <Link to="/customers" className="home-card">
          <span className="home-card-count">{customersQuery.data?.length ?? '—'}</span>
          <span className="home-card-label">Customers</span>
        </Link>
        <Link to="/orders" className="home-card">
          <span className="home-card-count">{ordersQuery.data?.length ?? '—'}</span>
          <span className="home-card-label">Orders</span>
        </Link>
        <Link to="/products" className="home-card">
          <span className="home-card-count">{productsQuery.data?.length ?? '—'}</span>
          <span className="home-card-label">Products</span>
        </Link>
      </div>
    </div>
  )
}
