import { useState, type FormEvent } from 'react'
import { useMutation } from '@tanstack/react-query'
import { askAi } from '../api/ai'
import { ErrorBox } from '../components/ErrorBox'

function RowsTable({ rows }: { rows: Record<string, unknown>[] | null }) {
  if (!rows || rows.length === 0) {
    return <p>No data.</p>
  }
  const columns = Object.keys(rows[0])
  return (
    <table>
      <thead>
        <tr>
          {columns.map((col) => (
            <th key={col}>{col}</th>
          ))}
        </tr>
      </thead>
      <tbody>
        {rows.map((row, index) => (
          <tr key={index}>
            {columns.map((col) => (
              <td key={col}>{row[col] === null ? '—' : String(row[col])}</td>
            ))}
          </tr>
        ))}
      </tbody>
    </table>
  )
}

export function AskPage() {
  const [question, setQuestion] = useState('')
  const mutation = useMutation({ mutationFn: askAi })

  function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    mutation.mutate(question)
  }

  const result = mutation.data

  return (
    <div>
      <h2>Ask AI</h2>
      <form onSubmit={handleSubmit}>
        <label>
          Question
          <input value={question} onChange={(event) => setQuestion(event.target.value)} />
        </label>
        <button type="submit" disabled={mutation.isPending || question.trim() === ''}>
          {mutation.isPending ? 'Asking…' : 'Ask'}
        </button>
      </form>

      {mutation.isError && <ErrorBox message="Request failed. Try again." />}

      {result &&
        (result.status === 'failed' ? (
          <ErrorBox message={result.reason ?? 'Query failed.'} />
        ) : (
          <div className="ask-result">
            {result.answer !== null && <p className="answer">{result.answer}</p>}
            <details>
              <summary>SQL</summary>
              <pre>{result.sql}</pre>
            </details>
            <RowsTable rows={result.rows} />
          </div>
        ))}
    </div>
  )
}
