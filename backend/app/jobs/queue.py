import uuid
from datetime import datetime, timezone

from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models.job import Job
from app.utils.logging import get_logger

logger = get_logger(__name__)


async def enqueue_job(
    session: AsyncSession,
    job_type: str,
    entity_type: str | None = None,
    entity_id: uuid.UUID | None = None,
    payload: dict | None = None,
    scheduled_at: datetime | None = None,
) -> Job:
    job = Job(
        id=uuid.uuid4(),
        job_type=job_type,
        entity_type=entity_type,
        entity_id=entity_id,
        payload=payload,
        status="queued",
        scheduled_at=scheduled_at or datetime.now(timezone.utc),
        created_at=datetime.now(timezone.utc),
    )
    session.add(job)
    await session.flush()
    logger.info("Enqueued job: type=%s entity=%s", job_type, entity_id)
    return job


async def claim_next_job(session: AsyncSession, job_type: str) -> Job | None:
    now = datetime.now(timezone.utc)
    result = await session.execute(
        select(Job)
        .where(
            Job.job_type == job_type,
            Job.status == "queued",
            Job.scheduled_at <= now,
        )
        .order_by(Job.scheduled_at.asc())
        .limit(1)
        .with_for_update(skip_locked=True)
    )
    job = result.scalar_one_or_none()
    if job:
        job.status = "running"
        job.started_at = now
        job.attempt_count += 1
        await session.flush()
    return job


async def complete_job(session: AsyncSession, job_id: uuid.UUID) -> None:
    await session.execute(
        update(Job)
        .where(Job.id == job_id)
        .values(status="completed", finished_at=datetime.now(timezone.utc))
    )


async def fail_job(
    session: AsyncSession, job_id: uuid.UUID, error: str
) -> None:
    await session.execute(
        update(Job)
        .where(Job.id == job_id)
        .values(
            status="failed",
            last_error=error,
            finished_at=datetime.now(timezone.utc),
        )
    )
