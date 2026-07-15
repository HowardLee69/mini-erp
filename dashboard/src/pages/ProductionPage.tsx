import { useQuery } from '@tanstack/react-query'
import { Link } from 'react-router-dom'
import { getProductionBatches } from '../api/production'
import { Loading } from '../components/Loading'
import { ErrorBox } from '../components/ErrorBox'

export function ProductionPage() {
  const { data: batches, isLoading, isError } = useQuery({
    queryKey: ['production'],
    queryFn: getProductionBatches,
  })

  return (
    <div>
      <h2>Production</h2>

      {isLoading && <Loading />}
      {isError && <ErrorBox message="Failed to load production batches." />}

      {batches && (
        <table>
          <thead>
            <tr>
              <th>ID</th>
              <th>Order</th>
              <th>Product</th>
              <th>Qty</th>
              <th>Formula</th>
              <th>Status</th>
              <th>Batch date</th>
            </tr>
          </thead>
          <tbody>
            {batches.map((batch) => (
              <tr key={batch.id}>
                <td>
                  <Link to={`/production/${batch.id}`}>#{batch.id}</Link>
                </td>
                <td>{batch.order_id ?? '—'}</td>
                <td>{batch.product_id}</td>
                <td>{batch.quantity}</td>
                <td>{batch.formula_version}</td>
                <td>{batch.status}</td>
                <td>{batch.batch_date}</td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </div>
  )
}
