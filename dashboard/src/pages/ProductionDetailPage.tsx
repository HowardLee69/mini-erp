import { useParams, Link } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'
import { getProductionBatchTraceability } from '../api/production'
import { getSuppliers } from '../api/suppliers'
import { Loading } from '../components/Loading'
import { ErrorBox } from '../components/ErrorBox'

export function ProductionDetailPage() {
  const { id } = useParams<{ id: string }>()
  const batchId = Number(id)

  const {
    data: supplierBatches,
    isLoading,
    isError,
  } = useQuery({
    queryKey: ['production', batchId, 'supplier-batches'],
    queryFn: () => getProductionBatchTraceability(batchId),
  })
  const suppliersQuery = useQuery({ queryKey: ['suppliers'], queryFn: getSuppliers })
  const supplierNameById = new Map(
    (suppliersQuery.data ?? []).map((supplier) => [supplier.id, supplier.name]),
  )

  return (
    <div>
      <p>
        <Link to="/production">← Back to production</Link>
      </p>
      <h2>Production batch #{batchId} — supplier batch traceability</h2>

      {isLoading && <Loading />}
      {isError && <ErrorBox message="Failed to load traceability." />}
      {supplierBatches && supplierBatches.length === 0 && <p>No supplier batches linked.</p>}

      {supplierBatches && supplierBatches.length > 0 && (
        <table>
          <thead>
            <tr>
              <th>ID</th>
              <th>Supplier</th>
              <th>Material</th>
              <th>Batch no</th>
              <th>Received</th>
            </tr>
          </thead>
          <tbody>
            {supplierBatches.map((batch) => (
              <tr key={batch.id}>
                <td>{batch.id}</td>
                <td>{supplierNameById.get(batch.supplier_id) ?? `#${batch.supplier_id}`}</td>
                <td>{batch.material_name}</td>
                <td>{batch.batch_no}</td>
                <td>{batch.received_date}</td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </div>
  )
}
