from fastapi import APIRouter, Depends
from sqlalchemy import func, select, text
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models.job import Job
from app.db.models.platform_account import PlatformAccount
from app.db.session import get_session
from app.llm.ollama_provider import OllamaProvider
from app.schemas.platform import PlatformStatusOut, SystemStatusOut

router = APIRouter(prefix="/api/system", tags=["system"])


@router.get("/status", response_model=SystemStatusOut)
async def get_system_status(session: AsyncSession = Depends(get_session)):
    # Check DB
    try:
        await session.execute(text("SELECT 1"))
        db_status = "ok"
    except Exception:
        db_status = "error"

    # Check LLM
    llm = OllamaProvider()
    llm_available = await llm.is_available()
    llm_status = "ok" if llm_available else "unavailable"

    # Platform statuses
    result = await session.execute(select(PlatformAccount))
    accounts = result.scalars().all()
    platforms = [
        PlatformStatusOut(
            platform=a.platform,
            session_status=a.session_status,
            is_active=a.is_active,
            last_successful_scan=(
                a.last_successful_scan_at.isoformat()
                if a.last_successful_scan_at
                else None
            ),
        )
        for a in accounts
    ]

    # Queue depth
    queue_result = await session.execute(
        select(func.count()).where(Job.status == "queued")
    )
    queue_depth = queue_result.scalar() or 0

    return SystemStatusOut(
        db=db_status,
        llm=llm_status,
        platforms=platforms,
        queue_depth=queue_depth,
    )
