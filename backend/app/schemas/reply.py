"""Pydantic schemas for RTI application replies."""

from datetime import datetime

from pydantic import BaseModel, Field

from app.models.reply import ReplyType
from app.schemas.common import ORMBaseSchema


class ReplyCreate(BaseModel):
    """Payload to post a reply or clarification on an RTI application."""

    reply_type: ReplyType = ReplyType.FINAL
    content: str = Field(..., min_length=1)
    attachment_url: str | None = Field(default=None, max_length=500)
    is_public: bool = True


class ReplyRead(ORMBaseSchema):
    """Serialized reply record."""

    id: int
    application_id: int
    author_id: int
    reply_type: ReplyType
    content: str
    attachment_url: str | None
    is_public: bool
    created_at: datetime
    updated_at: datetime
