import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { getReconciliationRecords } from '../api/reconciliation'
import { getIntegrationLogs, retryIntegrationLog } from '../api/integrationLogs'
import { Loading } from '../components/Loading'
import { ErrorBox } from '../components/ErrorBox'

export function ReconciliationPage() {
  const queryClient = useQueryClient()

  const { data: records, isLoading, isError } = useQuery({
    queryKey: ['reconciliation'],
    queryFn: getReconciliationRecords,
  })

  const logsQuery = useQuery({ queryKey: ['integration-logs'], queryFn: getIntegrationLogs })
  const retryMutation = useMutation({
    mutationFn: retryIntegrationLog,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['integration-logs'] })
    },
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

      <div className="section-divider">
        <h2>Integration logs</h2>

        {logsQuery.isLoading && <Loading />}
        {logsQuery.isError && <ErrorBox message="Failed to load integration logs." />}

        {logsQuery.data && (
          <table>
            <thead>
              <tr>
                <th>ID</th>
                <th>Source</th>
                <th>Action</th>
                <th>Target</th>
                <th>Status</th>
                <th>Retries</th>
                <th>Error</th>
                <th></th>
              </tr>
            </thead>
            <tbody>
              {logsQuery.data.map((log) => (
                <tr key={log.id}>
                  <td>{log.id}</td>
                  <td>
                    {log.source_type} #{log.source_id}
                  </td>
                  <td>{log.action_type}</td>
                  <td>
                    {log.target_type ? `${log.target_type} #${log.target_id ?? '—'}` : '—'}
                  </td>
                  <td>
                    <span className={`status status-${log.status}`}>{log.status}</span>
                  </td>
                  <td>{log.retry_count}</td>
                  <td>{log.error ?? '—'}</td>
                  <td>
                    {log.status === 'failed' && (
                      <button
                        type="button"
                        onClick={() => retryMutation.mutate(log.id)}
                        disabled={retryMutation.isPending}
                      >
                        {retryMutation.isPending ? 'Retrying…' : 'Retry'}
                      </button>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
        {retryMutation.isError && <ErrorBox message="Retry failed." />}
      </div>
    </div>
  )
}
