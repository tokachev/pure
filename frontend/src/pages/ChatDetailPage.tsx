import { useEffect, useState } from 'react'
import { useParams } from 'react-router-dom'
import { ChatDetail, api } from '../api/client'
import StateBadge from '../components/StateBadge'
import DraftCard from '../components/DraftCard'

function ChatDetailPage() {
  const { chatId } = useParams<{ chatId: string }>()
  const [chat, setChat] = useState<ChatDetail | null>(null)
  const [loading, setLoading] = useState(true)

  const fetchChat = async () => {
    if (!chatId) return
    setLoading(true)
    try {
      const data = await api.getChatDetail(chatId)
      setChat(data)
    } catch (err) {
      console.error('Failed to fetch chat:', err)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    fetchChat()
  }, [chatId])

  if (loading) return <p className="text-gray-500">Loading...</p>
  if (!chat) return <p className="text-gray-500">Chat not found.</p>

  return (
    <div className="max-w-4xl mx-auto space-y-6">
      {/* Header */}
      <div className="bg-white rounded-lg border p-4">
        <div className="flex items-center justify-between">
          <div>
            <h2 className="text-lg font-semibold">
              {chat.match_name || 'Unknown'}
              {chat.match_age ? `, ${chat.match_age}` : ''}
            </h2>
            <p className="text-sm text-gray-500">
              {chat.platform} &middot; {chat.city || 'Unknown location'}
            </p>
            {chat.bio && <p className="text-sm text-gray-600 mt-1">{chat.bio}</p>}
          </div>
          <div className="flex items-center gap-3">
            <StateBadge state={chat.current_state} />
            <button
              onClick={async () => {
                chat.is_ignored
                  ? await api.unignoreChat(chat.id)
                  : await api.ignoreChat(chat.id)
                fetchChat()
              }}
              className="px-3 py-1 text-xs bg-gray-100 rounded hover:bg-gray-200"
            >
              {chat.is_ignored ? 'Unignore' : 'Ignore'}
            </button>
            <button
              onClick={async () => {
                await api.generateDrafts(chat.id)
              }}
              className="px-3 py-1 text-xs bg-blue-50 text-blue-700 rounded hover:bg-blue-100"
            >
              Generate Drafts
            </button>
            <button
              onClick={async () => {
                await api.refreshSummary(chat.id)
              }}
              className="px-3 py-1 text-xs bg-green-50 text-green-700 rounded hover:bg-green-100"
            >
              Refresh Summary
            </button>
          </div>
        </div>
      </div>

      <div className="grid grid-cols-3 gap-6">
        {/* Messages */}
        <div className="col-span-2 bg-white rounded-lg border p-4">
          <h3 className="font-medium mb-3">Messages</h3>
          <div className="space-y-2 max-h-96 overflow-y-auto">
            {chat.messages.map((msg) => (
              <div
                key={msg.id}
                className={`p-2 rounded text-sm ${
                  msg.sender_role === 'me'
                    ? 'bg-blue-50 ml-8 text-right'
                    : 'bg-gray-50 mr-8'
                }`}
              >
                <p>{msg.message_text}</p>
                <p className="text-xs text-gray-400 mt-1">
                  {msg.sent_at ? new Date(msg.sent_at).toLocaleString() : ''}
                </p>
              </div>
            ))}
          </div>
        </div>

        {/* Sidebar */}
        <div className="space-y-4">
          {/* Summary */}
          {chat.summary && (
            <div className="bg-white rounded-lg border p-4">
              <h3 className="font-medium mb-2">Summary</h3>
              <p className="text-sm text-gray-700">{chat.summary.summary_text}</p>
              {chat.summary.facts && chat.summary.facts.length > 0 && (
                <div className="mt-2">
                  <p className="text-xs font-medium text-gray-500">Facts</p>
                  <ul className="text-xs text-gray-600 list-disc ml-4">
                    {chat.summary.facts.map((f, i) => (
                      <li key={i}>{f}</li>
                    ))}
                  </ul>
                </div>
              )}
              {chat.summary.tone_guess && (
                <p className="text-xs text-gray-500 mt-2">Tone: {chat.summary.tone_guess}</p>
              )}
            </div>
          )}

          {/* Memory */}
          {chat.memory && (
            <div className="bg-white rounded-lg border p-4">
              <h3 className="font-medium mb-2">Memory</h3>
              <pre className="text-xs text-gray-600 whitespace-pre-wrap">
                {JSON.stringify(chat.memory.memory_json, null, 2)}
              </pre>
            </div>
          )}
        </div>
      </div>

      {/* Drafts */}
      {chat.drafts.length > 0 && (
        <div>
          <h3 className="font-medium mb-3">Suggested Replies</h3>
          <div className="grid grid-cols-3 gap-4">
            {chat.drafts.map((draft) => (
              <DraftCard
                key={draft.id}
                draft={draft}
                chatId={chat.id}
                onDismiss={fetchChat}
              />
            ))}
          </div>
        </div>
      )}
    </div>
  )
}

export default ChatDetailPage
