import uuid

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_session
from app.schemas.chats import (
    ChatDetailResponse,
    ChatListItem,
    ChatListResponse,
    MemoryOut,
    MessageOut,
    SnoozeRequest,
    StateTransitionOut,
    SummaryOut,
)
from app.schemas.drafts import DraftOut
from app.services.chat_service import (
    get_active_drafts,
    get_chat_detail,
    get_current_summary,
    list_chats,
    mark_chat_ignored,
    snooze_chat,
)

router = APIRouter(prefix="/api/chats", tags=["chats"])


@router.get("", response_model=ChatListResponse)
async def get_chats(
    platform: str | None = None,
    state: str | None = None,
    needs_human: bool | None = None,
    limit: int = Query(default=50, le=200),
    offset: int = Query(default=0, ge=0),
    sort: str = Query(default="priority"),
    session: AsyncSession = Depends(get_session),
):
    chats, total = await list_chats(
        session,
        platform=platform,
        state=state,
        needs_human=needs_human,
        limit=limit,
        offset=offset,
        sort=sort,
    )

    items = []
    for chat in chats:
        summary = await get_current_summary(session, chat.id)
        items.append(
            ChatListItem(
                id=chat.id,
                platform=chat.platform,
                match_name=chat.match_name,
                match_age=chat.match_age,
                current_state=chat.current_state,
                priority_score=float(chat.priority_score) if chat.priority_score else None,
                needs_human=chat.needs_human,
                last_message_at=chat.last_message_at,
                summary=summary.summary_text if summary else None,
            )
        )

    return ChatListResponse(items=items, total=total)


@router.get("/{chat_id}", response_model=ChatDetailResponse)
async def get_chat(
    chat_id: uuid.UUID,
    session: AsyncSession = Depends(get_session),
):
    chat = await get_chat_detail(session, chat_id)
    if not chat:
        raise HTTPException(status_code=404, detail="Chat not found")

    current_summary = None
    for s in chat.summaries:
        if s.is_current:
            current_summary = SummaryOut.model_validate(s)
            break

    memory_out = None
    if chat.memory:
        memory_out = MemoryOut.model_validate(chat.memory)

    return ChatDetailResponse(
        id=chat.id,
        platform=chat.platform,
        match_name=chat.match_name,
        match_age=chat.match_age,
        city=chat.city,
        bio=chat.bio,
        current_state=chat.current_state,
        priority_score=float(chat.priority_score) if chat.priority_score else None,
        compatibility_score=float(chat.compatibility_score) if chat.compatibility_score else None,
        urgency_score=float(chat.urgency_score) if chat.urgency_score else None,
        needs_human=chat.needs_human,
        is_ignored=chat.is_ignored,
        snoozed_until=chat.snoozed_until,
        last_message_at=chat.last_message_at,
        created_at=chat.created_at,
        messages=[MessageOut.model_validate(m) for m in sorted(chat.messages, key=lambda m: m.sent_at or m.created_at)],
        summary=current_summary,
        memory=memory_out,
        state_history=[StateTransitionOut.model_validate(t) for t in chat.state_transitions],
        drafts=[DraftOut.model_validate(d) for d in chat.drafts if d.status == "ready"],
    )


@router.post("/{chat_id}/ignore")
async def ignore_chat(
    chat_id: uuid.UUID,
    session: AsyncSession = Depends(get_session),
):
    await mark_chat_ignored(session, chat_id, ignored=True)
    await session.commit()
    return {"status": "ok"}


@router.post("/{chat_id}/unignore")
async def unignore_chat(
    chat_id: uuid.UUID,
    session: AsyncSession = Depends(get_session),
):
    await mark_chat_ignored(session, chat_id, ignored=False)
    await session.commit()
    return {"status": "ok"}


@router.post("/{chat_id}/snooze")
async def snooze(
    chat_id: uuid.UUID,
    body: SnoozeRequest,
    session: AsyncSession = Depends(get_session),
):
    await snooze_chat(session, chat_id, body.until)
    await session.commit()
    return {"status": "ok"}


@router.post("/{chat_id}/generate-drafts")
async def trigger_generate_drafts(
    chat_id: uuid.UUID,
    session: AsyncSession = Depends(get_session),
):
    from app.jobs.queue import enqueue_job

    await enqueue_job(session, "generate_drafts", entity_type="chat", entity_id=chat_id)
    await session.commit()
    return {"status": "queued"}


@router.post("/{chat_id}/refresh-summary")
async def trigger_refresh_summary(
    chat_id: uuid.UUID,
    session: AsyncSession = Depends(get_session),
):
    from app.jobs.queue import enqueue_job

    await enqueue_job(session, "refresh_summary", entity_type="chat", entity_id=chat_id)
    await session.commit()
    return {"status": "queued"}
