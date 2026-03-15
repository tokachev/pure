from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models.chat import Chat
from app.db.models.chat_summary import ChatSummary
from app.services.notification_service import dispatch_notification
from app.utils.logging import get_logger

logger = get_logger(__name__)


async def handle_dispatch_notifications(session: AsyncSession) -> int:
    # Find chats needing human attention
    result = await session.execute(
        select(Chat).where(
            Chat.needs_human.is_(True),
            Chat.is_ignored.is_(False),
            Chat.is_archived.is_(False),
        )
    )
    chats = result.scalars().all()
    sent = 0

    for chat in chats:
        summary_result = await session.execute(
            select(ChatSummary).where(
                ChatSummary.chat_id == chat.id,
                ChatSummary.is_current.is_(True),
            )
        )
        summary = summary_result.scalar_one_or_none()
        summary_text = summary.summary_text if summary else "No summary available"

        title = f"[{chat.platform}] {chat.match_name or 'Unknown'}"
        body = f"State: {chat.current_state}\n{summary_text}"

        await dispatch_notification(
            session,
            chat_id=chat.id,
            notification_type="needs_human",
            title=title,
            body=body,
        )
        chat.needs_human = False
        sent += 1

    if sent:
        await session.commit()
        logger.info("Dispatched %d notifications", sent)

    return sent
