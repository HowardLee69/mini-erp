import { useState, type FormEvent } from 'react'
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import {
  createSupplier,
  createSupplierBatch,
  getSupplierBatches,
  getSuppliers,
} from '../api/suppliers'
import { Loading } from '../components/Loading'
import { ErrorBox } from '../components/ErrorBox'

export function SuppliersPage() {
  const queryClient = useQueryClient()
  const suppliersQuery = useQuery({ queryKey: ['suppliers'], queryFn: getSuppliers })
  const batchesQuery = useQuery({ queryKey: ['supplier-batches'], queryFn: getSupplierBatches })

  const [supplierName, setSupplierName] = useState('')
  const [supplierContact, setSupplierContact] = useState('')
  const supplierMutation = useMutation({
    mutationFn: createSupplier,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['suppliers'] })
      setSupplierName('')
      setSupplierContact('')
    },
  })

  const [batchSupplierId, setBatchSupplierId] = useState('')
  const [materialName, setMaterialName] = useState('')
  const [batchNo, setBatchNo] = useState('')
  const [receivedDate, setReceivedDate] = useState('')
  const batchMutation = useMutation({
    mutationFn: createSupplierBatch,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['supplier-batches'] })
      setMaterialName('')
      setBatchNo('')
      setReceivedDate('')
    },
  })

  const supplierNameById = new Map(
    (suppliersQuery.data ?? []).map((supplier) => [supplier.id, supplier.name]),
  )

  function handleSupplierSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    const body = supplierContact
      ? { name: supplierName, contact_info: supplierContact }
      : { name: supplierName }
    supplierMutation.mutate(body)
  }

  function handleBatchSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    batchMutation.mutate({
      supplier_id: Number(batchSupplierId),
      material_name: materialName,
      batch_no: batchNo,
      received_date: receivedDate,
    })
  }

  return (
    <div>
      <h2>Suppliers</h2>

      {suppliersQuery.isLoading && <Loading />}
      {suppliersQuery.isError && <ErrorBox message="Failed to load suppliers." />}
      {suppliersQuery.data && (
        <table>
          <thead>
            <tr>
              <th>ID</th>
              <th>Name</th>
              <th>Contact</th>
            </tr>
          </thead>
          <tbody>
            {suppliersQuery.data.map((supplier) => (
              <tr key={supplier.id}>
                <td>{supplier.id}</td>
                <td>{supplier.name}</td>
                <td>{supplier.contact_info ?? '—'}</td>
              </tr>
            ))}
          </tbody>
        </table>
      )}

      <h3>Add supplier</h3>
      <form onSubmit={handleSupplierSubmit}>
        <label>
          Name
          <input
            value={supplierName}
            onChange={(event) => setSupplierName(event.target.value)}
            required
          />
        </label>
        <label>
          Contact (optional)
          <input
            value={supplierContact}
            onChange={(event) => setSupplierContact(event.target.value)}
          />
        </label>
        <button type="submit" disabled={supplierMutation.isPending}>
          {supplierMutation.isPending ? 'Saving…' : 'Add supplier'}
        </button>
        {supplierMutation.isError && <ErrorBox message="Failed to create supplier." />}
      </form>

      <div className="section-divider">
        <h2>Supplier batches</h2>

        {batchesQuery.isLoading && <Loading />}
        {batchesQuery.isError && <ErrorBox message="Failed to load supplier batches." />}
        {batchesQuery.data && (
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
              {batchesQuery.data.map((batch) => (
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

        <h3>Add supplier batch</h3>
        <form onSubmit={handleBatchSubmit}>
          <label>
            Supplier
            <select
              value={batchSupplierId}
              onChange={(event) => setBatchSupplierId(event.target.value)}
              required
            >
              <option value="">Select a supplier…</option>
              {(suppliersQuery.data ?? []).map((supplier) => (
                <option key={supplier.id} value={supplier.id}>
                  {supplier.name}
                </option>
              ))}
            </select>
          </label>
          <label>
            Material name
            <input
              value={materialName}
              onChange={(event) => setMaterialName(event.target.value)}
              required
            />
          </label>
          <label>
            Batch no
            <input value={batchNo} onChange={(event) => setBatchNo(event.target.value)} required />
          </label>
          <label>
            Received date
            <input
              type="date"
              value={receivedDate}
              onChange={(event) => setReceivedDate(event.target.value)}
              required
            />
          </label>
          <button type="submit" disabled={batchMutation.isPending}>
            {batchMutation.isPending ? 'Saving…' : 'Add batch'}
          </button>
          {batchMutation.isError && <ErrorBox message="Failed to create supplier batch." />}
        </form>
      </div>
    </div>
  )
}
