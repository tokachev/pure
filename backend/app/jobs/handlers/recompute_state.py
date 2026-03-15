import uuid

from sqlalchemy.ext.asyncio import AsyncSession

from app.llm.ollama_provider import OllamaProvider
from app.services.state_service import recompute_chat_state
from app.utils.logging import get_logger

logger = get_logger(__name__)


async def handle_recompute_state(
    session: AsyncSession, chat_id: uuid.UUID
) -> str:
    llm = OllamaProvider()
    available = await llm.is_available()
    new_state = await recompute_chat_state(
        session, chat_id, llm=llm if available else None
    )
    await session.commit()
    return new_state
