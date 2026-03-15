const API_BASE = import.meta.env.VITE_API_BASE_URL || ''

async function request<T>(path: string, options?: RequestInit): Promise<T> {
  const res = await fetch(`${API_BASE}${path}`, {
    headers: { 'Content-Type': 'application/json' },
    ...options,
  })
  if (!res.ok) {
    throw new Error(`API error: ${res.status} ${res.statusText}`)
  }
  return res.json()
}

export interface ChatListItem {
  id: string
  platform: string
  match_name: string | null
  match_age: number | null
  current_state: string
  priority_score: number | null
  needs_human: boolean
  last_message_at: string | null
  summary: string | null
}

export interface ChatListResponse {
  items: ChatListItem[]
  total: number
}

export interface Message {
  id: string
  sender_role: string
  message_text: string | null
  message_type: string
  sent_at: string | null
  created_at: string
}

export interface Draft {
  id: string
  draft_type: string
  body_text: string
  model_name: string | null
  confidence: number | null
  status: string
  created_at: string
}

export interface ChatDetail {
  id: string
  platform: string
  match_name: string | null
  match_age: number | null
  city: string | null
  bio: string | null
  current_state: string
  priority_score: number | null
  needs_human: boolean
  is_ignored: boolean
  last_message_at: string | null
  messages: Message[]
  summary: { summary_text: string; facts: string[]; tone_guess: string } | null
  memory: { memory_json: Record<string, unknown> } | null
  drafts: Draft[]
  state_history: { from_state: string; to_state: string; reason: string; created_at: string }[]
}

export interface SystemStatus {
  db: string
  llm: string
  platforms: { platform: string; session_status: string; is_active: boolean }[]
  queue_depth: number
}

export const api = {
  getChats: (params?: Record<string, string>) => {
    const qs = params ? '?' + new URLSearchParams(params).toString() : ''
    return request<ChatListResponse>(`/api/chats${qs}`)
  },
  getChatDetail: (id: string) => request<ChatDetail>(`/api/chats/${id}`),
  ignoreChat: (id: string) => request<void>(`/api/chats/${id}/ignore`, { method: 'POST' }),
  unignoreChat: (id: string) => request<void>(`/api/chats/${id}/unignore`, { method: 'POST' }),
  snoozeChat: (id: string, until: string) =>
    request<void>(`/api/chats/${id}/snooze`, {
      method: 'POST',
      body: JSON.stringify({ until }),
    }),
  generateDrafts: (id: string) =>
    request<void>(`/api/chats/${id}/generate-drafts`, { method: 'POST' }),
  refreshSummary: (id: string) =>
    request<void>(`/api/chats/${id}/refresh-summary`, { method: 'POST' }),
  dismissDraft: (chatId: string, draftId: string) =>
    request<void>(`/api/chats/${chatId}/drafts/${draftId}/dismiss`, { method: 'POST' }),
  getSystemStatus: () => request<SystemStatus>('/api/system/status'),
  rescanPlatform: (platform: string) =>
    request<void>(`/api/platforms/${platform}/rescan`, { method: 'POST' }),
}
