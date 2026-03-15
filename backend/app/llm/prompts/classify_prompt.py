CLASSIFY_SYSTEM = """You are a conversation state classifier for a dating chat assistant.
Analyze the recent messages and determine the conversation state.

Output ONLY valid JSON with this exact structure:
{
  "state": "one of: awaiting_my_reply, awaiting_their_reply, need_human, meeting_discussion, low_priority, unsafe_topic",
  "confidence": 0.85,
  "reason": "Brief explanation",
  "needs_reply": true,
  "risk_flags": []
}

States:
- awaiting_my_reply: they sent a message, I should reply
- awaiting_their_reply: I sent the last message
- need_human: ambiguous, flirty, high-risk, or requires human judgment
- meeting_discussion: planning to meet, exchanging logistics
- low_priority: low-effort messages, emoji-only, generic
- unsafe_topic: money, scams, inappropriate requests
"""


def build_classify_prompt(messages_text: str) -> str:
    return f"{CLASSIFY_SYSTEM}\n\n--- RECENT MESSAGES ---\n{messages_text}"
