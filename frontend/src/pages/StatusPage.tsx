import { useEffect, useState } from 'react'
import { SystemStatus, api } from '../api/client'

function StatusPage() {
  const [status, setStatus] = useState<SystemStatus | null>(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    api
      .getSystemStatus()
      .then(setStatus)
      .catch(console.error)
      .finally(() => setLoading(false))
  }, [])

  if (loading) return <p className="text-gray-500">Loading...</p>
  if (!status) return <p className="text-red-500">Failed to load status.</p>

  return (
    <div className="max-w-2xl mx-auto space-y-6">
      <h2 className="text-lg font-semibold">System Status</h2>

      <div className="bg-white rounded-lg border p-4 space-y-3">
        <div className="flex justify-between text-sm">
          <span className="text-gray-600">Database</span>
          <span className={status.db === 'ok' ? 'text-green-600' : 'text-red-600'}>
            {status.db}
          </span>
        </div>
        <div className="flex justify-between text-sm">
          <span className="text-gray-600">LLM</span>
          <span className={status.llm === 'ok' ? 'text-green-600' : 'text-yellow-600'}>
            {status.llm}
          </span>
        </div>
        <div className="flex justify-between text-sm">
          <span className="text-gray-600">Job Queue</span>
          <span className="text-gray-800">{status.queue_depth} pending</span>
        </div>
      </div>

      <div className="bg-white rounded-lg border p-4">
        <h3 className="font-medium mb-3">Platforms</h3>
        {status.platforms.length === 0 ? (
          <p className="text-sm text-gray-500">No platforms configured yet.</p>
        ) : (
          <div className="space-y-2">
            {status.platforms.map((p) => (
              <div key={p.platform} className="flex items-center justify-between text-sm">
                <span className="font-medium">{p.platform}</span>
                <div className="flex items-center gap-3">
                  <span
                    className={
                      p.session_status === 'active' ? 'text-green-600' : 'text-yellow-600'
                    }
                  >
                    {p.session_status}
                  </span>
                  <button
                    onClick={() => api.rescanPlatform(p.platform)}
                    className="px-2 py-1 text-xs bg-gray-100 rounded hover:bg-gray-200"
                  >
                    Rescan
                  </button>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  )
}

export default StatusPage
