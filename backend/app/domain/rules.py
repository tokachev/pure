import re

from app.domain.states import ChatState

MEETING_KEYWORDS = re.compile(
    r"\b(meet|meetup|coffee|drink|dinner|lunch|date|tonight|tomorrow|weekend|"
    r"saturday|sunday|friday|where\s+are\s+you|which\s+area|come\s+over|"
    r"let'?s\s+go|my\s+place|your\s+place|address|location)\b",
    re.IGNORECASE,
)

UNSAFE_KEYWORDS = re.compile(
    r"\b(money|pay|venmo|cashapp|zelle|bitcoin|crypto|invest|scam|"
    r"onlyfans|premium|subscribe|gift\s+card)\b",
    re.IGNORECASE,
)

QUESTION_PATTERN = re.compile(r"\?")

EMOJI_ONLY_PATTERN = re.compile(
    r"^[\U0001F600-\U0001F64F\U0001F300-\U0001F5FF\U0001F680-\U0001F6FF"
    r"\U0001F1E0-\U0001F1FF\U00002702-\U000027B0\U0000FE00-\U0000FE0F"
    r"\U0000200D\s]+$"
)


def apply_deterministic_rules(
    last_message_text: str | None,
    last_sender_role: str | None,
    message_count: int,
    current_state: str,
    is_ignored: bool,
) -> tuple[str | None, str]:
    """Apply deterministic rules to determine chat state.

    Returns (new_state, rule_source) or (None, "") if no rule matched.
    """
    if is_ignored:
        return ChatState.IGNORED, "rule:manual_ignore"

    if not last_message_text:
        if message_count == 0:
            return ChatState.NEW_MATCH, "rule:no_messages"
        return None, ""

    if UNSAFE_KEYWORDS.search(last_message_text):
        return ChatState.UNSAFE_TOPIC, "rule:unsafe_keywords"

    if MEETING_KEYWORDS.search(last_message_text) and last_sender_role == "them":
        return ChatState.MEETING_DISCUSSION, "rule:meeting_keywords"

    if last_sender_role == "them":
        if EMOJI_ONLY_PATTERN.match(last_message_text.strip()):
            return ChatState.LOW_PRIORITY, "rule:emoji_only"
        return ChatState.AWAITING_MY_REPLY, "rule:last_sender_them"

    if last_sender_role == "me":
        return ChatState.AWAITING_THEIR_REPLY, "rule:last_sender_me"

    return None, ""


def has_direct_question(text: str | None) -> bool:
    if not text:
        return False
    return bool(QUESTION_PATTERN.search(text))


def estimate_message_effort(text: str | None) -> float:
    if not text:
        return 0.0
    word_count = len(text.split())
    return min(1.0, word_count / 20)
