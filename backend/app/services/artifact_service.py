import uuid
from datetime import datetime, timezone
from pathlib import Path

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models.artifact import Artifact
from app.utils.logging import get_logger

logger = get_logger(__name__)


async def register_artifact(
    session: AsyncSession,
    artifact_type: str,
    file_path: str,
    platform: str | None = None,
    chat_id: uuid.UUID | None = None,
    expires_at: datetime | None = None,
    metadata: dict | None = None,
) -> Artifact:
    artifact = Artifact(
        id=uuid.uuid4(),
        artifact_type=artifact_type,
        platform=platform,
        chat_id=chat_id,
        file_path=file_path,
        metadata_=metadata,
        expires_at=expires_at,
        created_at=datetime.now(timezone.utc),
    )
    session.add(artifact)
    await session.flush()
    return artifact


async def cleanup_expired_artifacts(session: AsyncSession) -> int:
    now = datetime.now(timezone.utc)
    result = await session.execute(
        select(Artifact).where(
            Artifact.expires_at.isnot(None),
            Artifact.expires_at < now,
        )
    )
    artifacts = result.scalars().all()
    deleted = 0

    for artifact in artifacts:
        path = Path(artifact.file_path)
        if path.exists():
            try:
                path.unlink()
                deleted += 1
            except OSError:
                logger.exception("Failed to delete artifact file: %s", path)
        await session.delete(artifact)

    if deleted:
        await session.flush()
        logger.info("Cleaned up %d expired artifacts", deleted)

    return deleted
