import { useParams, Link } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'
import { getCustomer } from '../api/customers'
import { Loading } from '../components/Loading'
import { ErrorBox } from '../components/ErrorBox'

export function CustomerDetailPage() {
  const { id } = useParams<{ id: string }>()
  const customerId = Number(id)

  const {
    data: customer,
    isLoading,
    isError,
  } = useQuery({
    queryKey: ['customers', customerId],
    queryFn: () => getCustomer(customerId),
  })

  if (isLoading) return <Loading />
  if (isError || !customer) return <ErrorBox message="Failed to load customer." />

  return (
    <div>
      <p>
        <Link to="/customers">← Back to customers</Link>
      </p>
      <h2>{customer.name}</h2>
      <dl className="detail-list">
        <dt>ID</dt>
        <dd>{customer.id}</dd>
        <dt>Type</dt>
        <dd>{customer.type}</dd>
        <dt>Contact</dt>
        <dd>{customer.contact_info ?? '—'}</dd>
        <dt>Created</dt>
        <dd>{customer.created_at}</dd>
      </dl>
    </div>
  )
}
