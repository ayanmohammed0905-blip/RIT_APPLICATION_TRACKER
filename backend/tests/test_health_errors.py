"""Tests for /health probes and global JSON exception sanitization."""

from collections.abc import Generator

from fastapi import APIRouter
from fastapi.testclient import TestClient

from app.core.database import get_db
from app.main import app


def test_health_endpoint_ok(client: TestClient) -> None:
    """Both /health and /api/v1/health return status ok and database connected."""
    for path in ("/health", "/api/v1/health"):
        resp = client.get(path)
        assert resp.status_code == 200
        data = resp.json()
        assert data["status"] == "ok"
        assert data["database"] == "connected"


def test_health_endpoint_db_failure() -> None:
    """When DB query fails, /health returns 503 with database disconnected."""

    class BrokenSession:
        def execute(self, *_args, **_kwargs):
            raise RuntimeError("DB connection refused")

    def override_broken_db() -> Generator[BrokenSession, None, None]:
        yield BrokenSession()

    app.dependency_overrides[get_db] = override_broken_db
    try:
        with TestClient(app) as broken_client:
            resp = broken_client.get("/health")
            assert resp.status_code == 503
            data = resp.json()
            assert data["status"] == "degraded"
            assert data["database"] == "disconnected"
    finally:
        app.dependency_overrides.clear()


def test_unhandled_exception_returns_clean_json_without_traceback() -> None:
    """Unhandled exceptions return sanitized 500 JSON with no stack trace leaked."""
    boom_router = APIRouter()

    @boom_router.get("/__test_boom")
    def trigger_boom() -> None:
        raise RuntimeError("secret-internal-failure-details")

    app.include_router(boom_router)
    try:
        with TestClient(app, raise_server_exceptions=False) as safe_client:
            resp = safe_client.get("/__test_boom")
            assert resp.status_code == 500
            body = resp.json()
            assert body == {
                "detail": "An internal server error occurred.",
                "error": "internal_server_error",
            }
            assert "secret-internal-failure-details" not in resp.text
            assert "Traceback" not in resp.text
    finally:
        app.routes[:] = [
            route for route in app.routes if getattr(route, "path", None) != "/__test_boom"
        ]
