import { useQuery } from '@tanstack/react-query'
import { getProducts } from '../api/products'
import { Loading } from '../components/Loading'
import { ErrorBox } from '../components/ErrorBox'

export function ProductsPage() {
  const { data: products, isLoading, isError } = useQuery({
    queryKey: ['products'],
    queryFn: getProducts,
  })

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
    </div>
  )
}
