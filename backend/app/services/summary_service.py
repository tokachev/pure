import uuid
from datetime import datetime, timezone

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models.chat_memory import ChatMemory
from app.db.models.chat_summary import ChatSummary
from app.db.models.message import Message
from app.llm.base import LLMProvider
from app.llm.prompts.summary_prompt import build_summary_prompt
from app.utils.logging import get_logger

logger = get_logger(__name__)


async def refresh_summary(
    session: AsyncSession,
    chat_id: uuid.UUID,
    llm: LLMProvider,
    model: str | None = None,
) -> ChatSummary | None:
    # Load recent messages
    msg_result = await session.execute(
        select(Message)
        .where(Message.chat_id == chat_id)
        .order_by(Message.sent_at.asc().nullslast())
        .limit(50)
    )
    messages = msg_result.scalars().all()
    if not messages:
        return None

    messages_text = "\n".join(
        f"{'Me' if m.sender_role == 'me' else 'Them'}: {m.message_text}"
        for m in messages
        if m.message_text
    )

    # Load existing memory
    mem_result = await session.execute(
        select(ChatMemory).where(ChatMemory.chat_id == chat_id)
    )
    memory = mem_result.scalar_one_or_none()
    existing_memory = memory.memory_json if memory else None

    prompt = build_summary_prompt(messages_text, existing_memory)
    result = await llm.generate_json(prompt, model=model, temperature=0.3)

    if not result or "summary" not in result:
        logger.warning("LLM returned invalid summary for chat %s", chat_id)
        return None

    # Get next version
    ver_result = await session.execute(
        select(func.coalesce(func.max(ChatSummary.summary_version), 0)).where(
            ChatSummary.chat_id == chat_id
        )
    )
    next_version = (ver_result.scalar() or 0) + 1

    # Mark old summaries as not current
    old_summaries = await session.execute(
        select(ChatSummary).where(
            ChatSummary.chat_id == chat_id, ChatSummary.is_current.is_(True)
        )
    )
    for s in old_summaries.scalars().all():
        s.is_current = False

    now = datetime.now(timezone.utc)
    summary = ChatSummary(
        id=uuid.uuid4(),
        chat_id=chat_id,
        summary_version=next_version,
        summary_text=result["summary"],
        facts=result.get("facts"),
        open_loops=result.get("open_loops"),
        risk_flags=result.get("risk_flags"),
        tone_guess=result.get("tone_guess"),
        llm_model=model,
        source_message_count=len(messages),
        created_at=now,
        is_current=True,
    )
    session.add(summary)

    # Update memory
    memory_data = {
        "facts": result.get("facts", []),
        "interests": result.get("interests", []),
        "open_loops": result.get("open_loops", []),
        "recommended_topics": result.get("recommended_topics", []),
        "risk_flags": result.get("risk_flags", []),
        "meeting_readiness": result.get("meeting_readiness", 0),
    }

    if memory:
        memory.memory_json = memory_data
        memory.updated_from_summary_id = summary.id
        memory.updated_at = now
    else:
        memory = ChatMemory(
            chat_id=chat_id,
            memory_json=memory_data,
            updated_from_summary_id=summary.id,
            updated_at=now,
        )
        session.add(memory)

    await session.flush()
    logger.info("Summary v%d created for chat %s", next_version, chat_id)
    return summary
