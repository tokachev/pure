const stateColors: Record<string, string> = {
  new_match: 'bg-green-100 text-green-800',
  awaiting_my_reply: 'bg-red-100 text-red-800',
  awaiting_their_reply: 'bg-yellow-100 text-yellow-800',
  need_human: 'bg-purple-100 text-purple-800',
  draft_ready: 'bg-blue-100 text-blue-800',
  stale: 'bg-gray-100 text-gray-600',
  low_priority: 'bg-gray-100 text-gray-500',
  archived: 'bg-gray-100 text-gray-400',
  ignored: 'bg-gray-100 text-gray-400',
  meeting_discussion: 'bg-orange-100 text-orange-800',
  unsafe_topic: 'bg-red-200 text-red-900',
}

function StateBadge({ state }: { state: string }) {
  const color = stateColors[state] || 'bg-gray-100 text-gray-600'
  return (
    <span className={`inline-block px-2 py-0.5 rounded text-xs font-medium ${color}`}>
      {state.replace(/_/g, ' ')}
    </span>
  )
}

export default StateBadge
