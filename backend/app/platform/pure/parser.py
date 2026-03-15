from datetime import datetime, timezone

from playwright.async_api import ElementHandle

from app.domain.entities import RawMessage, RawThread
from app.platform.pure import selectors
from app.utils.logging import get_logger

logger = get_logger(__name__)


async def parse_thread_item(element: ElementHandle) -> RawThread | None:
    try:
        name_el = await element.query_selector(selectors.CHAT_ITEM_NAME)
        name = await name_el.inner_text() if name_el else None

        preview_el = await element.query_selector(selectors.CHAT_ITEM_PREVIEW)
        preview = await preview_el.inner_text() if preview_el else None

        unread_el = await element.query_selector(selectors.CHAT_ITEM_UNREAD)
        unread = unread_el is not None

        thread_id = await element.get_attribute("data-thread-id")
        if not thread_id:
            thread_id = await element.get_attribute("data-id")
        if not thread_id:
            thread_id = name or ""

        return RawThread(
            external_thread_id=thread_id,
            match_name=name,
            last_message_preview=preview,
            unread=unread,
        )
    except Exception:
        logger.exception("Failed to parse thread item")
        return None


async def parse_message_element(
    element: ElementHandle, is_mine: bool
) -> RawMessage | None:
    try:
        text_el = await element.query_selector(selectors.MESSAGE_TEXT)
        text = await text_el.inner_text() if text_el else ""

        time_el = await element.query_selector(selectors.MESSAGE_TIME)
        time_text = await time_el.inner_text() if time_el else None

        sent_at = None
        if time_text:
            try:
                sent_at = datetime.fromisoformat(time_text)
            except ValueError:
                sent_at = datetime.now(timezone.utc)

        return RawMessage(
            text=text,
            sender_role="me" if is_mine else "them",
            sent_at=sent_at,
        )
    except Exception:
        logger.exception("Failed to parse message element")
        return None
