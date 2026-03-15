import uuid
from datetime import datetime, timezone

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.db.models.chat import Chat
from app.db.models.chat_summary import ChatSummary
from app.db.models.draft import Draft
from app.db.models.message import Message
from app.utils.logging import get_logger

logger = get_logger(__name__)


async def list_chats(
    session: AsyncSession,
    platform: str | None = None,
    state: str | None = None,
    needs_human: bool | None = None,
    limit: int = 50,
    offset: int = 0,
    sort: str = "priority",
) -> tuple[list[Chat], int]:
    query = select(Chat)
    count_query = select(func.count()).select_from(Chat)

    if platform:
        query = query.where(Chat.platform == platform)
        count_query = count_query.where(Chat.platform == platform)
    if state:
        query = query.where(Chat.current_state == state)
        count_query = count_query.where(Chat.current_state == state)
    if needs_human is not None:
        query = query.where(Chat.needs_human == needs_human)
        count_query = count_query.where(Chat.needs_human == needs_human)

    query = query.where(Chat.is_archived.is_(False))
    count_query = count_query.where(Chat.is_archived.is_(False))

    if sort == "priority":
        query = query.order_by(Chat.priority_score.desc().nullslast())
    elif sort == "recent":
        query = query.order_by(Chat.last_message_at.desc().nullslast())

    query = query.offset(offset).limit(limit)

    result = await session.execute(query)
    chats = list(result.scalars().all())

    total_result = await session.execute(count_query)
    total = total_result.scalar() or 0

    return chats, total


async def get_chat_detail(
    session: AsyncSession, chat_id: uuid.UUID
) -> Chat | None:
    result = await session.execute(
        select(Chat)
        .where(Chat.id == chat_id)
        .options(
            selectinload(Chat.messages),
            selectinload(Chat.summaries),
            selectinload(Chat.memory),
            selectinload(Chat.state_transitions),
            selectinload(Chat.drafts),
        )
    )
    return result.scalar_one_or_none()


async def get_chat_messages(
    session: AsyncSession, chat_id: uuid.UUID, limit: int = 50
) -> list[Message]:
    result = await session.execute(
        select(Message)
        .where(Message.chat_id == chat_id)
        .order_by(Message.sent_at.desc().nullslast())
        .limit(limit)
    )
    return list(reversed(result.scalars().all()))


async def get_current_summary(
    session: AsyncSession, chat_id: uuid.UUID
) -> ChatSummary | None:
    result = await session.execute(
        select(ChatSummary).where(
            ChatSummary.chat_id == chat_id, ChatSummary.is_current.is_(True)
        )
    )
    return result.scalar_one_or_none()


async def get_active_drafts(
    session: AsyncSession, chat_id: uuid.UUID
) -> list[Draft]:
    result = await session.execute(
        select(Draft)
        .where(Draft.chat_id == chat_id, Draft.status == "ready")
        .order_by(Draft.created_at.desc())
    )
    return list(result.scalars().all())


async def mark_chat_ignored(
    session: AsyncSession, chat_id: uuid.UUID, ignored: bool = True
) -> None:
    result = await session.execute(select(Chat).where(Chat.id == chat_id))
    chat = result.scalar_one_or_none()
    if chat:
        chat.is_ignored = ignored
        chat.updated_at = datetime.now(timezone.utc)


async def snooze_chat(
    session: AsyncSession, chat_id: uuid.UUID, until: datetime
) -> None:
    result = await session.execute(select(Chat).where(Chat.id == chat_id))
    chat = result.scalar_one_or_none()
    if chat:
        chat.snoozed_until = until
        chat.updated_at = datetime.now(timezone.utc)
