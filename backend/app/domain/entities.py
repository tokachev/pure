from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class RawThread:
    external_thread_id: str
    match_name: str | None = None
    match_age: int | None = None
    last_message_preview: str | None = None
    last_message_at: datetime | None = None
    unread: bool = False


@dataclass
class RawMessage:
    text: str
    sender_role: str  # "me" or "them"
    sent_at: datetime | None = None
    message_type: str = "text"
    external_message_id: str | None = None


@dataclass
class RawThreadDetail:
    external_thread_id: str
    messages: list[RawMessage] = field(default_factory=list)


@dataclass
class RawProfile:
    name: str | None = None
    age: int | None = None
    bio: str | None = None
    city: str | None = None
    photos: list[str] = field(default_factory=list)
    extra: dict | None = None


@dataclass
class PlatformHealth:
    is_logged_in: bool
    session_valid: bool
    error: str | None = None


@dataclass
class ConversationWindow:
    messages: list[RawMessage]
    summary_text: str | None = None
    memory: dict | None = None
    match_name: str | None = None


@dataclass
class DraftBundle:
    drafts: list[dict]
    model_name: str | None = None
    prompt_version: str | None = None


@dataclass
class ClassificationResult:
    state: str
    confidence: float
    reason: str
    needs_reply: bool = False
    risk_flags: list[str] = field(default_factory=list)


@dataclass
class SummaryResult:
    summary: str
    facts: list[str] = field(default_factory=list)
    interests: list[str] = field(default_factory=list)
    open_loops: list[str] = field(default_factory=list)
    recommended_topics: list[str] = field(default_factory=list)
    risk_flags: list[str] = field(default_factory=list)
    meeting_readiness: float = 0.0
    tone_guess: str = ""
