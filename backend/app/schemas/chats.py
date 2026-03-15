import uuid
from datetime import datetime

from pydantic import BaseModel


class ChatListItem(BaseModel):
    id: uuid.UUID
    platform: str
    match_name: str | None
    match_age: int | None
    current_state: str
    priority_score: float | None
    needs_human: bool
    last_message_at: datetime | None
    summary: str | None = None

    class Config:
        from_attributes = True


class ChatListResponse(BaseModel):
    items: list[ChatListItem]
    total: int


class MessageOut(BaseModel):
    id: uuid.UUID
    sender_role: str
    message_text: str | None
    message_type: str
    sent_at: datetime | None
    created_at: datetime

    class Config:
        from_attributes = True


class SummaryOut(BaseModel):
    id: uuid.UUID
    summary_version: int
    summary_text: str
    facts: list | None
    open_loops: list | None
    risk_flags: list | None
    tone_guess: str | None
    created_at: datetime

    class Config:
        from_attributes = True


class MemoryOut(BaseModel):
    memory_json: dict
    updated_at: datetime

    class Config:
        from_attributes = True


class StateTransitionOut(BaseModel):
    id: uuid.UUID
    from_state: str | None
    to_state: str
    reason: str | None
    rule_source: str
    created_at: datetime

    class Config:
        from_attributes = True


class ChatDetailResponse(BaseModel):
    id: uuid.UUID
    platform: str
    match_name: str | None
    match_age: int | None
    city: str | None
    bio: str | None
    current_state: str
    priority_score: float | None
    compatibility_score: float | None
    urgency_score: float | None
    needs_human: bool
    is_ignored: bool
    snoozed_until: datetime | None
    last_message_at: datetime | None
    created_at: datetime
    messages: list[MessageOut]
    summary: SummaryOut | None
    memory: MemoryOut | None
    state_history: list[StateTransitionOut]
    drafts: list["DraftOut"]

    class Config:
        from_attributes = True


class SnoozeRequest(BaseModel):
    until: datetime


# Forward ref
from app.schemas.drafts import DraftOut  # noqa: E402

ChatDetailResponse.model_rebuild()
