import uuid

from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.llm.ollama_provider import OllamaProvider
from app.services.summary_service import refresh_summary
from app.utils.logging import get_logger

logger = get_logger(__name__)


async def handle_refresh_summary(
    session: AsyncSession, chat_id: uuid.UUID
) -> bool:
    llm = OllamaProvider()
    if not await llm.is_available():
        logger.warning("LLM unavailable, skipping summary for chat %s", chat_id)
        return False

    summary = await refresh_summary(
        session, chat_id, llm, model=settings.model_summary
    )
    await session.commit()
    return summary is not None
