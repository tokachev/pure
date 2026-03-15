import { Draft, api } from '../api/client'

interface DraftCardProps {
  draft: Draft
  chatId: string
  onDismiss?: () => void
}

function DraftCard({ draft, chatId, onDismiss }: DraftCardProps) {
  const handleCopy = () => {
    navigator.clipboard.writeText(draft.body_text)
  }

  const handleDismiss = async () => {
    await api.dismissDraft(chatId, draft.id)
    onDismiss?.()
  }

  return (
    <div className="border border-gray-200 rounded-lg p-4 bg-white">
      <div className="flex items-center justify-between mb-2">
        <span className="text-xs font-medium text-gray-500 uppercase">{draft.draft_type}</span>
        {draft.confidence && (
          <span className="text-xs text-gray-400">
            {Math.round(draft.confidence * 100)}% confidence
          </span>
        )}
      </div>
      <p className="text-sm text-gray-800 mb-3">{draft.body_text}</p>
      <div className="flex gap-2">
        <button
          onClick={handleCopy}
          className="px-3 py-1 text-xs bg-blue-50 text-blue-700 rounded hover:bg-blue-100"
        >
          Copy
        </button>
        <button
          onClick={handleDismiss}
          className="px-3 py-1 text-xs bg-gray-50 text-gray-600 rounded hover:bg-gray-100"
        >
          Dismiss
        </button>
      </div>
    </div>
  )
}

export default DraftCard
