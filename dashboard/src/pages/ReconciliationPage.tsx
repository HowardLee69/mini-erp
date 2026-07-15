import { useQuery } from '@tanstack/react-query'
import { getReconciliationRecords } from '../api/reconciliation'
import { Loading } from '../components/Loading'
import { ErrorBox } from '../components/ErrorBox'

export function ReconciliationPage() {
  const { data: records, isLoading, isError } = useQuery({
    queryKey: ['reconciliation'],
    queryFn: getReconciliationRecords,
  })

  return (
    <div>
      <h2>Reconciliation</h2>
      <p className="page-note">
        週期對帳結果檢視——對帳是離線 batch job(<code>python -m app.jobs.reconcile</code>),不是
        付款即時反映。要看到最新結果,需要重新跑一次那個 job。
      </p>

      {isLoading && <Loading />}
      {isError && <ErrorBox message="Failed to load reconciliation records." />}

      {records && records.length === 0 && <p>No data.</p>}

      {records && records.length > 0 && (
        <table>
          <thead>
            <tr>
              <th>ID</th>
              <th>Order</th>
              <th>Payment</th>
              <th>Expected</th>
              <th>Actual</th>
              <th>Status</th>
              <th>Checked at</th>
            </tr>
          </thead>
          <tbody>
            {records.map((record) => (
              <tr key={record.id}>
                <td>{record.id}</td>
                <td>{record.order_id ?? '—'}</td>
                <td>{record.payment_id ?? '—'}</td>
                <td>{record.expected_amount ?? '—'}</td>
                <td>{record.actual_amount ?? '—'}</td>
                <td>
                  <span className={`status status-${record.diff_status}`}>
                    {record.diff_status}
                  </span>
                </td>
                <td>{record.checked_at}</td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </div>
  )
}
