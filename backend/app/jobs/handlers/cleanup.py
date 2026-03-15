from datetime import datetime, timedelta, timezone

from sqlalchemy import delete
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models.draft import Draft
from app.db.models.job import Job
from app.services.artifact_service import cleanup_expired_artifacts
from app.utils.logging import get_logger

logger = get_logger(__name__)


async def handle_cleanup(session: AsyncSession) -> dict:
    now = datetime.now(timezone.utc)
    results = {}

    # Cleanup expired artifacts
    results["artifacts"] = await cleanup_expired_artifacts(session)

    # Cleanup expired drafts
    draft_result = await session.execute(
        delete(Draft).where(
            Draft.expires_at.isnot(None),
            Draft.expires_at < now,
        )
    )
    results["drafts"] = draft_result.rowcount

    # Cleanup old completed/failed jobs (older than 7 days)
    cutoff = now - timedelta(days=7)
    job_result = await session.execute(
        delete(Job).where(
            Job.status.in_(["completed", "failed"]),
            Job.finished_at < cutoff,
        )
    )
    results["jobs"] = job_result.rowcount

    await session.commit()
    logger.info("Cleanup results: %s", results)
    return results
