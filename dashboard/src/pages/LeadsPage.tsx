import { useState, type FormEvent } from 'react'
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { createLead, getLeads, convertLead } from '../api/leads'
import type { Lead } from '../types/lead'
import { Loading } from '../components/Loading'
import { ErrorBox } from '../components/ErrorBox'

function LeadRow({ lead, onConverted }: { lead: Lead; onConverted: () => void }) {
  const [type, setType] = useState<'individual' | 'company'>('individual')
  const mutation = useMutation({
    mutationFn: () => convertLead(lead.id, { type }),
    onSuccess: onConverted,
  })

  const converted = lead.converted_customer_id !== null

  return (
    <tr>
      <td>{lead.id}</td>
      <td>{lead.name}</td>
      <td>{lead.source ?? '—'}</td>
      <td>{lead.status}</td>
      <td>{lead.created_at}</td>
      <td>
        {converted ? (
          <span className="notice-success">已轉換 → customer #{lead.converted_customer_id}</span>
        ) : (
          <div className="inline-actions">
            <select
              value={type}
              onChange={(event) => setType(event.target.value as 'individual' | 'company')}
            >
              <option value="individual">individual</option>
              <option value="company">company</option>
            </select>
            <button type="button" onClick={() => mutation.mutate()} disabled={mutation.isPending}>
              {mutation.isPending ? '轉換中…' : '轉換'}
            </button>
          </div>
        )}
        {mutation.isError && <ErrorBox message="轉換失敗(可能已被轉換過)。" />}
      </td>
    </tr>
  )
}

export function LeadsPage() {
  const queryClient = useQueryClient()
  const { data: leads, isLoading, isError } = useQuery({ queryKey: ['leads'], queryFn: getLeads })

  const [name, setName] = useState('')
  const [source, setSource] = useState('')

  const createMutation = useMutation({
    mutationFn: createLead,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['leads'] })
      setName('')
      setSource('')
    },
  })

  function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    createMutation.mutate({ name, source })
  }

  function handleConverted() {
    queryClient.invalidateQueries({ queryKey: ['leads'] })
    queryClient.invalidateQueries({ queryKey: ['customers'] })
  }

  return (
    <div>
      <h2>Leads</h2>

      {isLoading && <Loading />}
      {isError && <ErrorBox message="Failed to load leads." />}

      {leads && (
        <table>
          <thead>
            <tr>
              <th>ID</th>
              <th>Name</th>
              <th>Source</th>
              <th>Status</th>
              <th>Created</th>
              <th>Convert</th>
            </tr>
          </thead>
          <tbody>
            {leads.map((lead) => (
              <LeadRow key={lead.id} lead={lead} onConverted={handleConverted} />
            ))}
          </tbody>
        </table>
      )}

      <h3>Add lead</h3>
      <form onSubmit={handleSubmit}>
        <label>
          Name
          <input value={name} onChange={(event) => setName(event.target.value)} required />
        </label>
        <label>
          Source (optional)
          <input value={source} onChange={(event) => setSource(event.target.value)} />
        </label>
        <button type="submit" disabled={createMutation.isPending}>
          {createMutation.isPending ? 'Adding…' : 'Add lead'}
        </button>
        {createMutation.isError && <ErrorBox message="Failed to create lead." />}
      </form>
    </div>
  )
}
