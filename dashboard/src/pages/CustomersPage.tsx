import { useState, type FormEvent } from 'react'
import { Link } from 'react-router-dom'
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { createCustomer, getCustomers } from '../api/customers'
import { ApiError, formatErrorDetail } from '../api/client'
import { Loading } from '../components/Loading'
import { ErrorBox } from '../components/ErrorBox'

export function CustomersPage() {
  const queryClient = useQueryClient()
  const {
    data: customers,
    isLoading,
    isError,
  } = useQuery({ queryKey: ['customers'], queryFn: getCustomers })

  const [type, setType] = useState('individual')
  const [name, setName] = useState('')
  const [contactInfo, setContactInfo] = useState('')

  const mutation = useMutation({
    mutationFn: createCustomer,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['customers'] })
      setName('')
      setContactInfo('')
    },
  })

  function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    mutation.mutate({ type, name, contact_info: contactInfo.trim() || undefined })
  }

  const fieldErrors =
    mutation.error instanceof ApiError && mutation.error.status === 422
      ? formatErrorDetail(mutation.error.body)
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
                <td>
                  <Link to={`/customers/${customer.id}`}>{customer.name}</Link>
                </td>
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
        <label>
          Contact
          <input
            value={contactInfo}
            onChange={(event) => setContactInfo(event.target.value)}
            placeholder="phone / email"
          />
        </label>
        <button type="submit" disabled={mutation.isPending}>
          {mutation.isPending ? 'Saving…' : 'Add'}
        </button>
        {fieldErrors.length > 0 && (
          <ul className="field-errors">
            {fieldErrors.map((msg, index) => (
              <li key={index}>{msg}</li>
            ))}
          </ul>
        )}
      </form>
    </div>
  )
}
