import uuid
from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models.chat import Chat
from app.db.models.message import Message
from app.domain.entities import RawMessage, RawThread, RawThreadDetail
from app.utils.hashing import content_hash
from app.utils.logging import get_logger

logger = get_logger(__name__)


async def upsert_chat_from_thread(
    session: AsyncSession,
    platform_account_id: uuid.UUID,
    platform: str,
    thread: RawThread,
) -> Chat:
    result = await session.execute(
        select(Chat).where(
            Chat.platform_account_id == platform_account_id,
            Chat.external_thread_id == thread.external_thread_id,
        )
    )
    chat = result.scalar_one_or_none()

    now = datetime.now(timezone.utc)

    if chat is None:
        chat = Chat(
            id=uuid.uuid4(),
            platform_account_id=platform_account_id,
            platform=platform,
            external_thread_id=thread.external_thread_id,
            match_name=thread.match_name,
            match_age=thread.match_age,
            last_message_at=thread.last_message_at,
            last_scanned_at=now,
            created_at=now,
            updated_at=now,
        )
        session.add(chat)
        logger.info(
            "New chat created: platform=%s thread=%s name=%s",
            platform,
            thread.external_thread_id,
            thread.match_name,
        )
    else:
        chat.match_name = thread.match_name or chat.match_name
        if thread.last_message_at:
            chat.last_message_at = thread.last_message_at
        chat.last_scanned_at = now
        chat.updated_at = now

    await session.flush()
    return chat


async def upsert_messages(
    session: AsyncSession,
    chat_id: uuid.UUID,
    raw_messages: list[RawMessage],
) -> list[Message]:
    new_messages: list[Message] = []
    now = datetime.now(timezone.utc)

    for raw in raw_messages:
        c_hash = content_hash(
            raw.text,
            raw.sender_role,
            raw.sent_at.isoformat() if raw.sent_at else None,
        )

        result = await session.execute(
            select(Message).where(
                Message.chat_id == chat_id,
                Message.content_hash == c_hash,
            )
        )
        existing = result.scalar_one_or_none()
        if existing:
            continue

        msg = Message(
            id=uuid.uuid4(),
            chat_id=chat_id,
            external_message_id=raw.external_message_id,
            sender_role=raw.sender_role,
            message_text=raw.text,
            message_type=raw.message_type,
            sent_at=raw.sent_at,
            extracted_at=now,
            content_hash=c_hash,
            created_at=now,
        )
        session.add(msg)
        new_messages.append(msg)

    if new_messages:
        await session.flush()
        logger.info(
            "Upserted %d new messages for chat %s", len(new_messages), chat_id
        )

    return new_messages


async def ingest_thread_detail(
    session: AsyncSession,
    platform_account_id: uuid.UUID,
    platform: str,
    thread: RawThread,
    detail: RawThreadDetail,
) -> tuple[Chat, list[Message]]:
    chat = await upsert_chat_from_thread(
        session, platform_account_id, platform, thread
    )
    new_messages = await upsert_messages(session, chat.id, detail.messages)

    if new_messages:
        last_msg = max(new_messages, key=lambda m: m.sent_at or m.created_at)
        chat.last_message_at = last_msg.sent_at or last_msg.created_at
        if last_msg.sender_role == "them":
            chat.last_incoming_at = last_msg.sent_at or last_msg.created_at
        else:
            chat.last_outgoing_at = last_msg.sent_at or last_msg.created_at
        chat.updated_at = datetime.now(timezone.utc)

    return chat, new_messages
