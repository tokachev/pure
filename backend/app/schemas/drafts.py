import uuid
from datetime import datetime

from pydantic import BaseModel


class DraftOut(BaseModel):
    id: uuid.UUID
    draft_type: str
    body_text: str
    model_name: str | None
    confidence: float | None
    status: str
    created_at: datetime

    class Config:
        from_attributes = True


class DraftListResponse(BaseModel):
    items: list[DraftOut]
