import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { ChatListItem, api } from '../api/client'
import StateBadge from '../components/StateBadge'

const FILTERS = [
  { label: 'All', value: '' },
  { label: 'Needs Human', value: 'needs_human' },
  { label: 'Awaiting My Reply', value: 'awaiting_my_reply' },
  { label: 'Draft Ready', value: 'draft_ready' },
  { label: 'Stale', value: 'stale' },
]

function InboxPage() {
  const [chats, setChats] = useState<ChatListItem[]>([])
  const [total, setTotal] = useState(0)
  const [filter, setFilter] = useState('')
  const [loading, setLoading] = useState(true)

  const fetchChats = async () => {
    setLoading(true)
    try {
      const params: Record<string, string> = {}
      if (filter === 'needs_human') {
        params.needs_human = 'true'
      } else if (filter) {
        params.state = filter
      }
      const data = await api.getChats(params)
      setChats(data.items)
      setTotal(data.total)
    } catch (err) {
      console.error('Failed to fetch chats:', err)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    fetchChats()
  }, [filter])

  return (
    <div>
      <div className="flex items-center justify-between mb-4">
        <h2 className="text-lg font-semibold">Inbox ({total})</h2>
        <div className="flex gap-2">
          {FILTERS.map((f) => (
            <button
              key={f.value}
              onClick={() => setFilter(f.value)}
              className={`px-3 py-1 rounded text-sm ${
                filter === f.value
                  ? 'bg-blue-100 text-blue-700 font-medium'
                  : 'bg-gray-100 text-gray-600 hover:bg-gray-200'
              }`}
            >
              {f.label}
            </button>
          ))}
        </div>
      </div>

      {loading ? (
        <p className="text-gray-500">Loading...</p>
      ) : chats.length === 0 ? (
        <p className="text-gray-500">No chats found.</p>
      ) : (
        <div className="bg-white rounded-lg border border-gray-200 overflow-hidden">
          <table className="w-full text-sm">
            <thead className="bg-gray-50 border-b">
              <tr>
                <th className="text-left px-4 py-2 font-medium text-gray-600">Platform</th>
                <th className="text-left px-4 py-2 font-medium text-gray-600">Name</th>
                <th className="text-left px-4 py-2 font-medium text-gray-600">State</th>
                <th className="text-left px-4 py-2 font-medium text-gray-600">Priority</th>
                <th className="text-left px-4 py-2 font-medium text-gray-600">Last Message</th>
                <th className="text-left px-4 py-2 font-medium text-gray-600">Summary</th>
              </tr>
            </thead>
            <tbody>
              {chats.map((chat) => (
                <tr key={chat.id} className="border-b hover:bg-gray-50">
                  <td className="px-4 py-3 text-gray-500">{chat.platform}</td>
                  <td className="px-4 py-3">
                    <Link to={`/chat/${chat.id}`} className="text-blue-600 hover:underline font-medium">
                      {chat.match_name || 'Unknown'}
                      {chat.match_age ? `, ${chat.match_age}` : ''}
                    </Link>
                  </td>
                  <td className="px-4 py-3">
                    <StateBadge state={chat.current_state} />
                  </td>
                  <td className="px-4 py-3 text-gray-600">
                    {chat.priority_score != null ? chat.priority_score.toFixed(2) : '-'}
                  </td>
                  <td className="px-4 py-3 text-gray-500 text-xs">
                    {chat.last_message_at
                      ? new Date(chat.last_message_at).toLocaleString()
                      : '-'}
                  </td>
                  <td className="px-4 py-3 text-gray-500 text-xs max-w-xs truncate">
                    {chat.summary || '-'}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  )
}

export default InboxPage
