import uuid
from datetime import datetime, timedelta, timezone

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.db.models.chat import Chat
from app.db.models.chat_memory import ChatMemory
from app.db.models.draft import Draft
from app.db.models.message import Message
from app.db.models.user_style_profile import UserStyleProfile
from app.domain.states import ChatState
from app.llm.base import LLMProvider
from app.llm.prompts.draft_prompt import build_draft_prompt
from app.utils.logging import get_logger

logger = get_logger(__name__)

DRAFTABLE_STATES = {
    ChatState.AWAITING_MY_REPLY,
    ChatState.NEW_MATCH,
}


async def generate_drafts(
    session: AsyncSession,
    chat_id: uuid.UUID,
    llm: LLMProvider,
    model: str | None = None,
) -> list[Draft]:
    result = await session.execute(select(Chat).where(Chat.id == chat_id))
    chat = result.scalar_one_or_none()
    if not chat:
        return []

    if chat.is_ignored:
        return []
    if chat.current_state not in DRAFTABLE_STATES:
        return []

    # Check for existing fresh drafts
    fresh_result = await session.execute(
        select(Draft).where(
            Draft.chat_id == chat_id,
            Draft.status == "ready",
            Draft.created_at > datetime.now(timezone.utc) - timedelta(hours=2),
        )
    )
    if fresh_result.scalars().first():
        logger.debug("Fresh drafts exist for chat %s, skipping", chat_id)
        return []

    # Load recent messages
    msg_result = await session.execute(
        select(Message)
        .where(Message.chat_id == chat_id)
        .order_by(Message.sent_at.desc().nullslast())
        .limit(15)
    )
    messages = list(reversed(msg_result.scalars().all()))
    if not messages:
        return []

    messages_text = "\n".join(
        f"{'Me' if m.sender_role == 'me' else 'Them'}: {m.message_text}"
        for m in messages
        if m.message_text
    )

    # Load memory
    mem_result = await session.execute(
        select(ChatMemory).where(ChatMemory.chat_id == chat_id)
    )
    memory_row = mem_result.scalar_one_or_none()
    memory = memory_row.memory_json if memory_row else None

    # Load style profile
    style_result = await session.execute(
        select(UserStyleProfile).where(UserStyleProfile.is_default.is_(True)).limit(1)
    )
    style_row = style_result.scalar_one_or_none()
    style_rules = style_row.style_rules if style_row else None

    prompt = build_draft_prompt(
        messages_text, memory, style_rules, max_length=settings.draft_max_length
    )
    result_json = await llm.generate_json(prompt, model=model, temperature=0.7)

    if not result_json or "drafts" not in result_json:
        logger.warning("LLM returned invalid drafts for chat %s", chat_id)
        return []

    now = datetime.now(timezone.utc)
    last_msg = messages[-1] if messages else None
    drafts: list[Draft] = []

    for d in result_json["drafts"][:settings.draft_variants]:
        text = d.get("text", "").strip()
        if not text:
            continue
        if len(text) > settings.draft_max_length * 2:
            text = text[: settings.draft_max_length]

        draft = Draft(
            id=uuid.uuid4(),
            chat_id=chat_id,
            draft_type=d.get("type", "neutral"),
            body_text=text,
            model_name=model or settings.model_draft,
            prompt_version="v1",
            confidence=d.get("confidence"),
            status="ready",
            generated_from_message_id=last_msg.id if last_msg else None,
            created_at=now,
            expires_at=now + timedelta(hours=24),
        )
        session.add(draft)
        drafts.append(draft)

    if drafts:
        chat.current_state = ChatState.DRAFT_READY
        chat.updated_at = now
        await session.flush()
        logger.info("Generated %d drafts for chat %s", len(drafts), chat_id)

    return drafts
