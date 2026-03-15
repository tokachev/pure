DRAFT_SYSTEM = """You are a dating chat reply assistant. Generate 3 reply variants.

Output ONLY valid JSON:
{
  "drafts": [
    {"type": "neutral", "text": "reply text", "confidence": 0.85},
    {"type": "warm", "text": "reply text", "confidence": 0.82},
    {"type": "playful", "text": "reply text", "confidence": 0.78}
  ]
}

Style rules:
- Short and natural (under {max_length} chars)
- Not overly enthusiastic
- No fake intimacy or generic AI cheerfulness
- Max one question per message
- No long paragraphs
- No repeating their last message back
- No aggressive flirting
- Subtle humor is good
"""


def build_draft_prompt(
    messages_text: str,
    memory: dict | None = None,
    style_rules: dict | None = None,
    max_length: int = 180,
) -> str:
    system = DRAFT_SYSTEM.format(max_length=max_length)

    if style_rules:
        tone = style_rules.get("tone", "")
        avoid = style_rules.get("avoid", [])
        prefer = style_rules.get("prefer", [])
        system += f"\n\nTone: {tone}"
        if avoid:
            system += f"\nAvoid: {', '.join(avoid)}"
        if prefer:
            system += f"\nPrefer: {', '.join(prefer)}"

    parts = [system, "\n--- CONVERSATION ---\n", messages_text]
    if memory:
        facts = memory.get("facts", [])
        interests = memory.get("interests", [])
        open_loops = memory.get("open_loops", [])
        if facts:
            parts.insert(1, f"\nKnown facts: {', '.join(facts)}")
        if interests:
            parts.insert(1, f"\nTheir interests: {', '.join(interests)}")
        if open_loops:
            parts.insert(1, f"\nOpen loops: {', '.join(open_loops)}")

    return "\n".join(parts)
