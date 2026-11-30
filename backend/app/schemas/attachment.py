"""Pydantic schemas for file attachments."""

from datetime import datetime

from app.schemas.common import ORMBaseSchema


class AttachmentRead(ORMBaseSchema):
    """Public attachment metadata (never exposes internal server stored_path)."""

    id: int
    application_id: int
    original_filename: str
    content_type: str
    file_size: int
    uploaded_by: int
    created_at: datetime
