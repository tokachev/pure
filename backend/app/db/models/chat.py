import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import (
    Boolean,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    Numeric,
    Text,
    UniqueConstraint,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class Chat(Base):
    __tablename__ = "chats"
    __table_args__ = (
        UniqueConstraint("platform_account_id", "external_thread_id"),
        Index("idx_chats_state", "current_state"),
        Index("idx_chats_priority", "priority_score", postgresql_using="btree"),
        Index("idx_chats_last_message", "last_message_at"),
        Index("idx_chats_needs_human", "needs_human"),
    )

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    platform_account_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("platform_accounts.id"), nullable=False
    )
    platform: Mapped[str] = mapped_column(Text, nullable=False)
    external_thread_id: Mapped[str] = mapped_column(Text, nullable=False)
    match_name: Mapped[str | None] = mapped_column(Text)
    match_age: Mapped[int | None] = mapped_column(Integer)
    city: Mapped[str | None] = mapped_column(Text)
    bio: Mapped[str | None] = mapped_column(Text)
    profile_snapshot: Mapped[dict | None] = mapped_column(JSONB)
    current_state: Mapped[str] = mapped_column(Text, nullable=False, default="new_match")
    priority_score: Mapped[Decimal | None] = mapped_column(Numeric(6, 3))
    compatibility_score: Mapped[Decimal | None] = mapped_column(Numeric(6, 3))
    urgency_score: Mapped[Decimal | None] = mapped_column(Numeric(6, 3))
    needs_human: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    last_message_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    last_incoming_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    last_outgoing_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    last_scanned_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    is_archived: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    is_ignored: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    snoozed_until: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=datetime.utcnow
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow
    )

    platform_account: Mapped["PlatformAccount"] = relationship(back_populates="chats")  # noqa: F821
    messages: Mapped[list["Message"]] = relationship(back_populates="chat", cascade="all, delete-orphan")  # noqa: F821
    summaries: Mapped[list["ChatSummary"]] = relationship(back_populates="chat", cascade="all, delete-orphan")  # noqa: F821
    memory: Mapped["ChatMemory | None"] = relationship(back_populates="chat", cascade="all, delete-orphan")  # noqa: F821
    state_transitions: Mapped[list["ChatStateTransition"]] = relationship(back_populates="chat", cascade="all, delete-orphan")  # noqa: F821
    drafts: Mapped[list["Draft"]] = relationship(back_populates="chat", cascade="all, delete-orphan")  # noqa: F821
    notifications: Mapped[list["Notification"]] = relationship(back_populates="chat")  # noqa: F821
    artifacts: Mapped[list["Artifact"]] = relationship(back_populates="chat", cascade="all, delete-orphan")  # noqa: F821
