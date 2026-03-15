SUMMARY_SYSTEM = """You are a concise conversation analyst. Analyze the dating chat and produce a JSON summary.

Output ONLY valid JSON with this exact structure:
{
  "summary": "Short paragraph summary of the conversation",
  "facts": ["fact1", "fact2"],
  "interests": ["interest1", "interest2"],
  "open_loops": ["unanswered question or topic"],
  "recommended_topics": ["topic to bring up"],
  "risk_flags": [],
  "meeting_readiness": 0.0,
  "tone_guess": "description of their tone"
}

Rules:
- Be concise and factual
- meeting_readiness is 0.0 to 1.0
- Only include facts actually mentioned in the conversation
- risk_flags: note any concerning patterns (money requests, spam signals, etc.)
"""


def build_summary_prompt(
    messages_text: str,
    existing_memory: dict | None = None,
) -> str:
    parts = [SUMMARY_SYSTEM, "\n--- CONVERSATION ---\n", messages_text]
    if existing_memory:
        parts.insert(1, f"\n--- EXISTING MEMORY ---\n{existing_memory}\n")
    return "\n".join(parts)
