import uuid
from datetime import datetime, timezone

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models.chat import Chat
from app.db.models.chat_state_transition import ChatStateTransition
from app.db.models.message import Message
from app.domain.rules import apply_deterministic_rules
from app.domain.states import ChatState
from app.llm.base import LLMProvider
from app.llm.prompts.classify_prompt import build_classify_prompt
from app.utils.logging import get_logger

logger = get_logger(__name__)


async def recompute_chat_state(
    session: AsyncSession,
    chat_id: uuid.UUID,
    llm: LLMProvider | None = None,
) -> str:
    result = await session.execute(select(Chat).where(Chat.id == chat_id))
    chat = result.scalar_one_or_none()
    if not chat:
        raise ValueError(f"Chat {chat_id} not found")

    # Get last message
    msg_result = await session.execute(
        select(Message)
        .where(Message.chat_id == chat_id)
        .order_by(Message.sent_at.desc().nullslast())
        .limit(1)
    )
    last_msg = msg_result.scalar_one_or_none()

    # Count messages
    count_result = await session.execute(
        select(func.count()).where(Message.chat_id == chat_id)
    )
    message_count = count_result.scalar() or 0

    last_text = last_msg.message_text if last_msg else None
    last_sender = last_msg.sender_role if last_msg else None

    # Apply deterministic rules first
    new_state, rule_source = apply_deterministic_rules(
        last_text, last_sender, message_count, chat.current_state, chat.is_ignored
    )

    # If deterministic rules didn't match, try LLM
    if new_state is None and llm and last_text:
        try:
            recent_msgs = await session.execute(
                select(Message)
                .where(Message.chat_id == chat_id)
                .order_by(Message.sent_at.desc().nullslast())
                .limit(10)
            )
            messages = list(reversed(recent_msgs.scalars().all()))
            messages_text = "\n".join(
                f"{'Me' if m.sender_role == 'me' else 'Them'}: {m.message_text}"
                for m in messages
                if m.message_text
            )

            prompt = build_classify_prompt(messages_text)
            result_json = await llm.generate_json(prompt, temperature=0.2)

            if result_json and "state" in result_json:
                new_state = result_json["state"]
                rule_source = f"llm:classify (confidence={result_json.get('confidence', 0)})"
                if result_json.get("needs_reply"):
                    chat.needs_human = True
        except Exception:
            logger.exception("LLM classification failed for chat %s", chat_id)

    if new_state is None:
        return chat.current_state

    old_state = chat.current_state
    if new_state != old_state:
        chat.current_state = new_state
        chat.updated_at = datetime.now(timezone.utc)

        if new_state in (ChatState.NEED_HUMAN, ChatState.MEETING_DISCUSSION, ChatState.UNSAFE_TOPIC):
            chat.needs_human = True

        transition = ChatStateTransition(
            id=uuid.uuid4(),
            chat_id=chat_id,
            from_state=old_state,
            to_state=new_state,
            reason=rule_source,
            rule_source=rule_source,
            created_at=datetime.now(timezone.utc),
        )
        session.add(transition)
        await session.flush()

        logger.info(
            "Chat %s state: %s -> %s (%s)", chat_id, old_state, new_state, rule_source
        )

    return new_state
