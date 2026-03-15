import uuid
from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.browser.session import get_page
from app.db.models.platform_account import PlatformAccount
from app.domain.entities import RawThread
from app.jobs.queue import enqueue_job
from app.services.ingest_service import upsert_chat_from_thread
from app.services.platform_service import get_adapter
from app.utils.logging import get_logger

logger = get_logger(__name__)


async def handle_scan_platform(
    session: AsyncSession, platform: str
) -> dict:
    adapter = get_adapter(platform)

    # Get or create platform account
    result = await session.execute(
        select(PlatformAccount).where(PlatformAccount.platform == platform)
    )
    account = result.scalar_one_or_none()
    if not account:
        account = PlatformAccount(
            id=uuid.uuid4(),
            platform=platform,
            browser_profile_path=f"/app/browser-profiles/{platform}",
            is_active=True,
            session_status="unknown",
            created_at=datetime.now(timezone.utc),
            updated_at=datetime.now(timezone.utc),
        )
        session.add(account)
        await session.flush()

    page = await get_page(platform)

    # Healthcheck
    health = await adapter.healthcheck(page)
    if not health.is_logged_in:
        account.session_status = "expired"
        account.last_failed_scan_at = datetime.now(timezone.utc)
        await session.flush()
        logger.warning("Platform %s session expired", platform)
        return {"status": "session_expired", "threads": 0}

    account.session_status = "active"

    # List threads
    threads = await adapter.list_chat_threads(page)
    logger.info("Found %d threads on %s", len(threads), platform)

    chats_upserted = 0
    for thread in threads:
        chat = await upsert_chat_from_thread(
            session, account.id, platform, thread
        )
        chats_upserted += 1

        if thread.unread:
            # Read full thread detail
            detail = await adapter.read_thread(page, thread.external_thread_id)
            if detail.messages:
                from app.services.ingest_service import upsert_messages

                new_msgs = await upsert_messages(session, chat.id, detail.messages)
                if new_msgs:
                    await enqueue_job(
                        session,
                        "recompute_state",
                        entity_type="chat",
                        entity_id=chat.id,
                    )
                    await enqueue_job(
                        session,
                        "refresh_summary",
                        entity_type="chat",
                        entity_id=chat.id,
                    )
                    await enqueue_job(
                        session,
                        "generate_drafts",
                        entity_type="chat",
                        entity_id=chat.id,
                    )

    account.last_successful_scan_at = datetime.now(timezone.utc)
    account.updated_at = datetime.now(timezone.utc)
    await session.commit()

    return {"status": "ok", "threads": len(threads), "upserted": chats_upserted}
