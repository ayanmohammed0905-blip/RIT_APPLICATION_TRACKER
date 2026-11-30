"""Tests for split production deployment configuration (CORS, SMTP resilience, uploads dir)."""

import logging
from pathlib import Path

import pytest

from app.core.config import Settings, get_settings
from app.services.email_service import send_email


def test_cors_origins_parses_comma_separated_and_default(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """CORS_ORIGINS defaults to localhost:5173 and parses comma-separated production URLs."""
    monkeypatch.delenv("CORS_ORIGINS", raising=False)
    monkeypatch.delenv("BACKEND_CORS_ORIGINS", raising=False)

    default_settings = Settings(_env_file=None)  # type: ignore[call-arg]
    assert default_settings.cors_origins_list == ["http://localhost:5173"]

    prod_settings = Settings(
        _env_file=None,  # type: ignore[call-arg]
        CORS_ORIGINS="https://rti-tracker.vercel.app, http://localhost:5173 ",
    )
    assert prod_settings.cors_origins_list == [
        "https://rti-tracker.vercel.app",
        "http://localhost:5173",
    ]


@pytest.mark.anyio
async def test_send_email_logs_warning_when_smtp_unavailable(
    monkeypatch: pytest.MonkeyPatch,
    caplog: pytest.LogCaptureFixture,
) -> None:
    """Email failures or unconfigured SMTP_HOST log warnings and return False without raising."""
    settings = get_settings()
    monkeypatch.setattr(settings, "SMTP_HOST", "")

    with caplog.at_level(logging.WARNING):
        ok = await send_email("citizen@example.com", "Subject", "Body")
    assert ok is False
    assert "SMTP_HOST is not configured" in caplog.text

    monkeypatch.setattr(settings, "SMTP_HOST", "unreachable-smtp.invalid")

    async def failing_send(*_args, **_kwargs):
        raise OSError("Connection refused")

    monkeypatch.setattr("app.services.email_service.aiosmtplib.send", failing_send)

    with caplog.at_level(logging.WARNING):
        ok_after_err = await send_email("citizen@example.com", "Subject", "Body")
    assert ok_after_err is False
    assert "Failed to send email" in caplog.text


def test_lifespan_creates_upload_directory(client) -> None:
    """FastAPI startup lifespan creates the configured UPLOAD_DIR directory."""
    settings = get_settings()
    assert Path(settings.UPLOAD_DIR).is_dir()
