from pydantic import BaseModel


class PlatformStatusOut(BaseModel):
    platform: str
    session_status: str
    is_active: bool
    last_successful_scan: str | None = None


class SystemStatusOut(BaseModel):
    db: str
    llm: str
    platforms: list[PlatformStatusOut]
    queue_depth: int
