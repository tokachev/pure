from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models.platform_account import PlatformAccount
from app.db.session import get_session
from app.jobs.queue import enqueue_job
from app.services.platform_service import list_platforms

router = APIRouter(prefix="/api/platforms", tags=["platforms"])


@router.get("")
async def get_platforms(session: AsyncSession = Depends(get_session)):
    platforms = list_platforms()
    result = []
    for p in platforms:
        account_result = await session.execute(
            select(PlatformAccount).where(PlatformAccount.platform == p)
        )
        account = account_result.scalar_one_or_none()
        result.append({
            "platform": p,
            "session_status": account.session_status if account else "unknown",
            "is_active": account.is_active if account else False,
            "last_successful_scan": (
                account.last_successful_scan_at.isoformat()
                if account and account.last_successful_scan_at
                else None
            ),
        })
    return result


@router.post("/{platform}/rescan")
async def rescan_platform(
    platform: str,
    session: AsyncSession = Depends(get_session),
):
    await enqueue_job(session, "scan_platform", payload={"platform": platform})
    await session.commit()
    return {"status": "queued"}
