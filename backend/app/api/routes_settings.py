import uuid
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models.user_style_profile import UserStyleProfile
from app.db.session import get_session

router = APIRouter(prefix="/api/settings", tags=["settings"])


class StyleProfileIn(BaseModel):
    profile_name: str
    style_rules: dict
    banned_patterns: list[str] | None = None
    examples: list[dict] | None = None
    is_default: bool = True


class StyleProfileOut(BaseModel):
    id: uuid.UUID
    profile_name: str
    style_rules: dict
    banned_patterns: dict | None
    examples: dict | None
    is_default: bool
    created_at: datetime

    class Config:
        from_attributes = True


@router.get("/style-profiles")
async def get_style_profiles(session: AsyncSession = Depends(get_session)):
    result = await session.execute(select(UserStyleProfile))
    profiles = result.scalars().all()
    return [StyleProfileOut.model_validate(p) for p in profiles]


@router.post("/style-profiles")
async def create_style_profile(
    body: StyleProfileIn,
    session: AsyncSession = Depends(get_session),
):
    if body.is_default:
        # Unset other defaults
        result = await session.execute(
            select(UserStyleProfile).where(UserStyleProfile.is_default.is_(True))
        )
        for p in result.scalars().all():
            p.is_default = False

    now = datetime.now(timezone.utc)
    profile = UserStyleProfile(
        id=uuid.uuid4(),
        profile_name=body.profile_name,
        style_rules=body.style_rules,
        banned_patterns=body.banned_patterns,
        examples=body.examples,
        is_default=body.is_default,
        created_at=now,
        updated_at=now,
    )
    session.add(profile)
    await session.commit()
    return StyleProfileOut.model_validate(profile)
