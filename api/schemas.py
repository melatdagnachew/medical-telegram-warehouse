from pydantic import BaseModel
from datetime import datetime


class MessageResponse(BaseModel):
    message_id: int
    channel_name: str
    message_date: datetime
    message_text: str
    views: int | None
    forwards: int | None

    class Config:
        from_attributes = True
