import uuid

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models.draft import Draft
from app.db.session import get_session
from app.schemas.drafts import DraftListResponse, DraftOut
from app.services.chat_service import get_active_drafts

router = APIRouter(prefix="/api/chats", tags=["drafts"])


@router.get("/{chat_id}/drafts", response_model=DraftListResponse)
async def get_drafts(
    chat_id: uuid.UUID,
    session: AsyncSession = Depends(get_session),
):
    drafts = await get_active_drafts(session, chat_id)
    return DraftListResponse(
        items=[DraftOut.model_validate(d) for d in drafts]
    )


@router.post("/{chat_id}/drafts/{draft_id}/dismiss")
async def dismiss_draft(
    chat_id: uuid.UUID,
    draft_id: uuid.UUID,
    session: AsyncSession = Depends(get_session),
):
    result = await session.execute(
        select(Draft).where(Draft.id == draft_id, Draft.chat_id == chat_id)
    )
    draft = result.scalar_one_or_none()
    if not draft:
        raise HTTPException(status_code=404, detail="Draft not found")
    draft.status = "dismissed"
    await session.commit()
    return {"status": "ok"}
