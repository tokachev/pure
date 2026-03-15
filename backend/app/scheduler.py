import asyncio
import random

from apscheduler.schedulers.asyncio import AsyncIOScheduler

from app.config import settings
from app.db.session import async_session_factory
from app.jobs.queue import enqueue_job
from app.utils.logging import get_logger, setup_logging

logger = get_logger(__name__)


async def schedule_scan(platform: str) -> None:
    jitter = random.uniform(10, 30)
    await asyncio.sleep(jitter)

    async with async_session_factory() as session:
        await enqueue_job(session, "scan_platform", payload={"platform": platform})
        await session.commit()
    logger.info("Scheduled scan for %s", platform)


async def schedule_notifications() -> None:
    async with async_session_factory() as session:
        await enqueue_job(session, "dispatch_notifications")
        await session.commit()


async def schedule_cleanup() -> None:
    async with async_session_factory() as session:
        await enqueue_job(session, "cleanup")
        await session.commit()


def main() -> None:
    setup_logging()
    logger.info("Scheduler started")

    scheduler = AsyncIOScheduler()

    scheduler.add_job(
        lambda: asyncio.ensure_future(schedule_scan("pure")),
        "interval",
        seconds=settings.scan_interval_pure_seconds,
        id="scan_pure",
    )

    scheduler.add_job(
        lambda: asyncio.ensure_future(schedule_scan("tinder")),
        "interval",
        seconds=settings.scan_interval_tinder_seconds,
        id="scan_tinder",
    )

    scheduler.add_job(
        lambda: asyncio.ensure_future(schedule_notifications()),
        "interval",
        seconds=settings.followup_interval_seconds,
        id="dispatch_notifications",
    )

    scheduler.add_job(
        lambda: asyncio.ensure_future(schedule_cleanup()),
        "interval",
        seconds=settings.cleanup_interval_seconds,
        id="cleanup",
    )

    scheduler.start()

    loop = asyncio.new_event_loop()
    try:
        loop.run_forever()
    except KeyboardInterrupt:
        scheduler.shutdown()
    finally:
        loop.close()


if __name__ == "__main__":
    main()
