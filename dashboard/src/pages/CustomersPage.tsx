import { useState, type FormEvent } from 'react'
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { createCustomer, getCustomers } from '../api/customers'
import { ApiError } from '../api/client'
import { Loading } from '../components/Loading'
import { ErrorBox } from '../components/ErrorBox'

interface FieldError {
  field: string
  msg: string
}

function parseFieldErrors(body: unknown): FieldError[] {
  const detail = (body as { detail?: unknown } | null)?.detail
  if (!Array.isArray(detail)) return []
  return detail.map((entry: { loc: unknown[]; msg: string }) => ({
    field: String(entry.loc[entry.loc.length - 1]),
    msg: entry.msg,
  }))
}

export function CustomersPage() {
  const queryClient = useQueryClient()
  const {
    data: customers,
    isLoading,
    isError,
  } = useQuery({ queryKey: ['customers'], queryFn: getCustomers })

  const [type, setType] = useState('individual')
  const [name, setName] = useState('')

  const mutation = useMutation({
    mutationFn: createCustomer,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['customers'] })
      setName('')
    },
  })

  function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    mutation.mutate({ type, name })
  }

  const fieldErrors =
    mutation.error instanceof ApiError && mutation.error.status === 422
      ? parseFieldErrors(mutation.error.body)
      : []

  return (
    <div>
      <h2>Customers</h2>

      {isLoading && <Loading />}
      {isError && <ErrorBox message="Failed to load customers." />}

      {customers && (
        <table>
          <thead>
            <tr>
              <th>ID</th>
              <th>Type</th>
              <th>Name</th>
              <th>Contact</th>
            </tr>
          </thead>
          <tbody>
            {customers.map((customer) => (
              <tr key={customer.id}>
                <td>{customer.id}</td>
                <td>{customer.type}</td>
                <td>{customer.name}</td>
                <td>{customer.contact_info ?? '—'}</td>
              </tr>
            ))}
          </tbody>
        </table>
      )}

      <h3>Add customer</h3>
      <form onSubmit={handleSubmit}>
        <label>
          Type
          <select value={type} onChange={(event) => setType(event.target.value)}>
            <option value="individual">individual</option>
            <option value="company">company</option>
          </select>
        </label>
        <label>
          Name
          <input value={name} onChange={(event) => setName(event.target.value)} />
        </label>
        <button type="submit" disabled={mutation.isPending}>
          {mutation.isPending ? 'Saving…' : 'Add'}
        </button>
        {fieldErrors.length > 0 && (
          <ul className="field-errors">
            {fieldErrors.map((err) => (
              <li key={err.field}>
                {err.field}: {err.msg}
              </li>
            ))}
          </ul>
        )}
      </form>
    </div>
  )
}
