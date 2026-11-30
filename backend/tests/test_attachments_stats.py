"""Tests for file attachments, Mailpit email notifications, SLA overdue tracking, and stats."""

from datetime import datetime, timedelta, timezone
from unittest.mock import AsyncMock

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.models.application import Application, ApplicationStatus
from app.models.department import Department
from app.models.user import User

API_PREFIX = get_settings().API_V1_PREFIX


def _auth_header(client: TestClient, email: str, password: str) -> dict[str, str]:
    resp = client.post(
        f"{API_PREFIX}/auth/login",
        json={"email": email, "password": password},
    )
    assert resp.status_code == 200
    return {"Authorization": f"Bearer {resp.json()['access_token']}"}


def _create_app(client: TestClient, headers: dict[str, str], department_id: int, title: str) -> dict:
    resp = client.post(
        f"{API_PREFIX}/applications",
        headers=headers,
        json={
            "title": title,
            "description": "Detailed RTI request description for testing attachments and SLA.",
            "department_id": department_id,
        },
    )
    assert resp.status_code == 201
    return resp.json()


def test_upload_list_download_attachment_and_access_control(
    client: TestClient,
    sample_department: Department,
    citizen_user: User,
    other_citizen_user: User,
    officer_user: User,
) -> None:
    """Citizen can upload/list/download PDF; unsupported/oversized rejected; other citizen gets 403."""
    c1_headers = _auth_header(client, citizen_user.email, "Citizen@1234")
    c2_headers = _auth_header(client, other_citizen_user.email, "Citizen@1234")
    officer_headers = _auth_header(client, officer_user.email, "Officer@1234")

    app_data = _create_app(client, c1_headers, sample_department.id, "PDF Evidence Application")
    app_id = app_data["id"]

    # 1. Upload valid PDF
    pdf_bytes = b"%PDF-1.4\n%Mock RTI attachment\n%%EOF"
    upload_resp = client.post(
        f"{API_PREFIX}/applications/{app_id}/attachments",
        headers=c1_headers,
        files={"file": ("supporting_doc.pdf", pdf_bytes, "application/pdf")},
    )
    assert upload_resp.status_code == 201
    att = upload_resp.json()
    assert att["original_filename"] == "supporting_doc.pdf"
    assert att["content_type"] == "application/pdf"
    assert att["file_size"] == len(pdf_bytes)
    assert "stored_path" not in att

    # 2. Reject unsupported file type (.exe / text/plain)
    bad_type = client.post(
        f"{API_PREFIX}/applications/{app_id}/attachments",
        headers=c1_headers,
        files={"file": ("malware.exe", b"MZ...", "application/octet-stream")},
    )
    assert bad_type.status_code == 400

    # 3. Reject oversized file (> 10 MB)
    oversized_bytes = b"a" * (10 * 1024 * 1024 + 1)
    too_large = client.post(
        f"{API_PREFIX}/applications/{app_id}/attachments",
        headers=c1_headers,
        files={"file": ("huge.pdf", oversized_bytes, "application/pdf")},
    )
    assert too_large.status_code == 413

    # 4. List attachments as owner and department officer
    list_c1 = client.get(f"{API_PREFIX}/applications/{app_id}/attachments", headers=c1_headers)
    assert list_c1.status_code == 200
    assert len(list_c1.json()) == 1

    list_officer = client.get(f"{API_PREFIX}/applications/{app_id}/attachments", headers=officer_headers)
    assert list_officer.status_code == 200
    assert len(list_officer.json()) == 1

    # 5. Download attachment as owner -> 200 with original bytes & filename
    dl_resp = client.get(
        f"{API_PREFIX}/attachments/{att['id']}/download",
        headers=c1_headers,
    )
    assert dl_resp.status_code == 200
    assert dl_resp.content == pdf_bytes
    assert "supporting_doc.pdf" in dl_resp.headers.get("content-disposition", "")

    # 6. Access control: unrelated citizen blocked (403)
    dl_c2 = client.get(
        f"{API_PREFIX}/attachments/{att['id']}/download",
        headers=c2_headers,
    )
    assert dl_c2.status_code == 403


def test_overdue_calculation_and_stats_summary(
    client: TestClient,
    db_session: Session,
    sample_department: Department,
    admin_user: User,
    officer_user: User,
    citizen_user: User,
    other_citizen_user: User,
) -> None:
    """Overdue flags, overdue_only filter, and role-scoped GET /stats/summary counts work accurately."""
    c1_headers = _auth_header(client, citizen_user.email, "Citizen@1234")
    c2_headers = _auth_header(client, other_citizen_user.email, "Citizen@1234")
    admin_headers = _auth_header(client, admin_user.email, "Admin@1234")
    officer_headers = _auth_header(client, officer_user.email, "Officer@1234")

    app1 = _create_app(client, c1_headers, sample_department.id, "On-time Citizen 1 App")
    app2 = _create_app(client, c1_headers, sample_department.id, "Overdue Citizen 1 App")
    app3 = _create_app(client, c2_headers, sample_department.id, "Closed Citizen 2 App")

    # Make app2 past due in DB (3 days ago) and keep status='submitted' -> overdue
    db_app2 = db_session.get(Application, app2["id"])
    assert db_app2 is not None
    db_app2.due_date = datetime.now(timezone.utc) - timedelta(days=3)

    # Make app3 past due BUT status='closed' -> NOT overdue
    db_app3 = db_session.get(Application, app3["id"])
    assert db_app3 is not None
    db_app3.due_date = datetime.now(timezone.utc) - timedelta(days=5)
    db_app3.status = ApplicationStatus.CLOSED
    db_session.commit()

    # Check overdue_only=true filter as admin
    overdue_resp = client.get(
        f"{API_PREFIX}/applications?overdue_only=true",
        headers=admin_headers,
    )
    assert overdue_resp.status_code == 200
    overdue_items = overdue_resp.json()["items"]
    assert len(overdue_items) == 1
    assert overdue_items[0]["id"] == app2["id"]
    assert overdue_items[0]["is_overdue"] is True
    assert overdue_items[0]["days_remaining"] < 0

    # Check Citizen 1 stats summary (only app1 and app2)
    c1_stats = client.get(f"{API_PREFIX}/stats/summary", headers=c1_headers)
    assert c1_stats.status_code == 200
    assert c1_stats.json() == {
        "total": 2,
        "submitted": 2,
        "assigned": 0,
        "under_review": 0,
        "info_requested": 0,
        "approved": 0,
        "rejected": 0,
        "closed": 0,
        "overdue": 1,
    }

    # Assign app1 to officer and verify officer + admin stats
    client.patch(
        f"{API_PREFIX}/applications/{app1['id']}/assign",
        headers=admin_headers,
        json={"officer_id": officer_user.id},
    )

    officer_stats = client.get(f"{API_PREFIX}/stats/summary", headers=officer_headers)
    assert officer_stats.status_code == 200
    # Officer sees assigned app1 + unassigned submitted app2 (app3 is closed & unassigned -> wait: unassigned in dept includes app3!)
    assert officer_stats.json()["assigned"] == 1
    assert officer_stats.json()["overdue"] == 1

    admin_stats = client.get(f"{API_PREFIX}/stats/summary", headers=admin_headers)
    assert admin_stats.status_code == 200
    assert admin_stats.json() == {
        "total": 3,
        "submitted": 1,
        "assigned": 1,
        "under_review": 0,
        "info_requested": 0,
        "approved": 0,
        "rejected": 0,
        "closed": 1,
        "overdue": 1,
    }


def test_email_notifications_triggered_with_mocked_smtp(
    client: TestClient,
    sample_department: Department,
    admin_user: User,
    officer_user: User,
    citizen_user: User,
    mock_smtp_and_uploads: AsyncMock,
) -> None:
    """Mocked SMTP is invoked on application submission, officer assignment, and status update."""
    c_headers = _auth_header(client, citizen_user.email, "Citizen@1234")
    admin_headers = _auth_header(client, admin_user.email, "Admin@1234")
    officer_headers = _auth_header(client, officer_user.email, "Officer@1234")

    app_data = _create_app(client, c_headers, sample_department.id, "Email Trigger Check")
    assert mock_smtp_and_uploads.await_count == 1

    client.patch(
        f"{API_PREFIX}/applications/{app_data['id']}/assign",
        headers=admin_headers,
        json={"officer_id": officer_user.id},
    )
    assert mock_smtp_and_uploads.await_count == 2

    client.patch(
        f"{API_PREFIX}/applications/{app_data['id']}/status",
        headers=officer_headers,
        json={"status": "under_review", "remarks": "Reviewing records."},
    )
    assert mock_smtp_and_uploads.await_count == 3
