import uuid

from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.llm.ollama_provider import OllamaProvider
from app.services.draft_service import generate_drafts
from app.utils.logging import get_logger

logger = get_logger(__name__)


async def handle_generate_drafts(
    session: AsyncSession, chat_id: uuid.UUID
) -> int:
    llm = OllamaProvider()
    if not await llm.is_available():
        logger.warning("LLM unavailable, skipping drafts for chat %s", chat_id)
        return 0

    drafts = await generate_drafts(
        session, chat_id, llm, model=settings.model_draft
    )
    await session.commit()
    return len(drafts)
