import uuid
from datetime import datetime, timezone

import httpx
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.db.models.notification import Notification
from app.utils.logging import get_logger

logger = get_logger(__name__)


async def send_telegram(title: str, body: str) -> bool:
    if not settings.telegram_bot_token or not settings.telegram_chat_id:
        logger.debug("Telegram not configured, skipping notification")
        return False

    text = f"*{title}*\n{body}"
    url = f"https://api.telegram.org/bot{settings.telegram_bot_token}/sendMessage"

    try:
        async with httpx.AsyncClient(timeout=10) as client:
            resp = await client.post(
                url,
                json={
                    "chat_id": settings.telegram_chat_id,
                    "text": text,
                    "parse_mode": "Markdown",
                },
            )
            resp.raise_for_status()
            return True
    except Exception:
        logger.exception("Failed to send Telegram notification")
        return False


async def dispatch_notification(
    session: AsyncSession,
    chat_id: uuid.UUID | None,
    notification_type: str,
    title: str,
    body: str,
    channel: str = "telegram",
    payload: dict | None = None,
) -> Notification:
    now = datetime.now(timezone.utc)

    notification = Notification(
        id=uuid.uuid4(),
        chat_id=chat_id,
        channel=channel,
        notification_type=notification_type,
        title=title,
        body=body,
        payload=payload,
        status="pending",
        created_at=now,
    )
    session.add(notification)

    sent = False
    if channel == "telegram":
        sent = await send_telegram(title, body)

    notification.status = "sent" if sent else "failed"
    notification.sent_at = now if sent else None

    await session.flush()
    return notification
