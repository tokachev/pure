import uuid
from datetime import datetime

from pydantic import BaseModel


class NotificationOut(BaseModel):
    id: uuid.UUID
    chat_id: uuid.UUID | None
    channel: str
    notification_type: str
    title: str
    body: str
    status: str
    sent_at: datetime | None
    created_at: datetime

    class Config:
        from_attributes = True
