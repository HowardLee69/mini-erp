import { useState, type FormEvent } from 'react'
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { createProduct, getProducts } from '../api/products'
import { ApiError, formatErrorDetail } from '../api/client'
import { Loading } from '../components/Loading'
import { ErrorBox } from '../components/ErrorBox'

export function ProductsPage() {
  const queryClient = useQueryClient()
  const {
    data: products,
    isLoading,
    isError,
  } = useQuery({ queryKey: ['products'], queryFn: getProducts })

  const [sku, setSku] = useState('')
  const [name, setName] = useState('')
  const [listPrice, setListPrice] = useState('')
  const [currentStock, setCurrentStock] = useState('0')

  const mutation = useMutation({
    mutationFn: createProduct,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['products'] })
      setSku('')
      setName('')
      setListPrice('')
      setCurrentStock('0')
    },
  })

  function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    mutation.mutate({
      sku,
      name,
      list_price: listPrice,
      current_stock: Number(currentStock),
    })
  }

  const errorMessages =
    mutation.error instanceof ApiError ? formatErrorDetail(mutation.error.body) : []

  return (
    <div>
      <h2>Products</h2>

      {isLoading && <Loading />}
      {isError && <ErrorBox message="Failed to load products." />}

      {products && (
        <table>
          <thead>
            <tr>
              <th>SKU</th>
              <th>Name</th>
              <th>Price</th>
              <th>Stock</th>
            </tr>
          </thead>
          <tbody>
            {products.map((product) => (
              <tr key={product.id}>
                <td>{product.sku}</td>
                <td>{product.name}</td>
                <td>{product.list_price}</td>
                <td>{product.current_stock}</td>
              </tr>
            ))}
          </tbody>
        </table>
      )}

      <h3>Add product</h3>
      <form onSubmit={handleSubmit}>
        <label>
          SKU
          <input value={sku} onChange={(event) => setSku(event.target.value)} required />
        </label>
        <label>
          Name
          <input value={name} onChange={(event) => setName(event.target.value)} required />
        </label>
        <label>
          List price
          <input
            type="number"
            step="0.01"
            min="0"
            value={listPrice}
            onChange={(event) => setListPrice(event.target.value)}
            required
          />
        </label>
        <label>
          Current stock
          <input
            type="number"
            min="0"
            value={currentStock}
            onChange={(event) => setCurrentStock(event.target.value)}
            required
          />
        </label>
        <button type="submit" disabled={mutation.isPending}>
          {mutation.isPending ? 'Saving…' : 'Add'}
        </button>
        {mutation.isError && errorMessages.length === 0 && (
          <ErrorBox message="Failed to create product." />
        )}
        {errorMessages.length > 0 && (
          <ul className="field-errors">
            {errorMessages.map((msg, index) => (
              <li key={index}>{msg}</li>
            ))}
          </ul>
        )}
      </form>
    </div>
  )
}
