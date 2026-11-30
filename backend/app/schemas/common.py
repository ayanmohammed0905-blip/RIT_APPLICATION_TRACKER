"""Shared Pydantic base classes and utility response schemas."""

from pydantic import BaseModel, ConfigDict


class ORMBaseSchema(BaseModel):
    """Base schema configured for SQLAlchemy ORM attribute serialization."""

    model_config = ConfigDict(from_attributes=True)


class MessageResponse(BaseModel):
    """Generic message response payload."""

    message: str


class HealthResponse(BaseModel):
    """Service healthcheck response payload."""

    status: str
    database: str
    app_name: str
    environment: str
