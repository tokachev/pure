import asyncio

from app.db.session import async_session_factory
from app.jobs.handlers.cleanup import handle_cleanup
from app.jobs.handlers.dispatch_notifications import handle_dispatch_notifications
from app.jobs.handlers.generate_drafts import handle_generate_drafts
from app.jobs.handlers.recompute_state import handle_recompute_state
from app.jobs.handlers.refresh_summary import handle_refresh_summary
from app.jobs.handlers.scan_platform import handle_scan_platform
from app.jobs.queue import claim_next_job, complete_job, fail_job
from app.utils.logging import get_logger, setup_logging

logger = get_logger(__name__)

JOB_TYPES = [
    "scan_platform",
    "recompute_state",
    "refresh_summary",
    "generate_drafts",
    "dispatch_notifications",
    "cleanup",
]


async def process_job(job) -> None:
    async with async_session_factory() as session:
        try:
            if job.job_type == "scan_platform":
                platform = (job.payload or {}).get("platform", "pure")
                await handle_scan_platform(session, platform)

            elif job.job_type == "recompute_state":
                if job.entity_id:
                    await handle_recompute_state(session, job.entity_id)

            elif job.job_type == "refresh_summary":
                if job.entity_id:
                    await handle_refresh_summary(session, job.entity_id)

            elif job.job_type == "generate_drafts":
                if job.entity_id:
                    await handle_generate_drafts(session, job.entity_id)

            elif job.job_type == "dispatch_notifications":
                await handle_dispatch_notifications(session)

            elif job.job_type == "cleanup":
                await handle_cleanup(session)

            await complete_job(session, job.id)
            await session.commit()
            logger.info("Job %s completed: %s", job.id, job.job_type)

        except Exception as e:
            logger.exception("Job %s failed: %s", job.id, job.job_type)
            await session.rollback()
            async with async_session_factory() as err_session:
                await fail_job(err_session, job.id, str(e))
                await err_session.commit()


async def worker_loop() -> None:
    setup_logging()
    logger.info("Worker started")

    while True:
        processed = False
        for job_type in JOB_TYPES:
            async with async_session_factory() as session:
                job = await claim_next_job(session, job_type)
                if job:
                    await session.commit()
                    await process_job(job)
                    processed = True

        if not processed:
            await asyncio.sleep(2)


def main() -> None:
    asyncio.run(worker_loop())


if __name__ == "__main__":
    main()
