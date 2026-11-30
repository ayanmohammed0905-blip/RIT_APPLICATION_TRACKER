"""Tests for departments, RTI filing, role isolation, assignment, status transitions, and timeline."""

import re
from datetime import datetime, timedelta

from fastapi.testclient import TestClient

from app.core.config import get_settings
from app.models.department import Department
from app.models.user import User

API_PREFIX = get_settings().API_V1_PREFIX


def _auth_header(client: TestClient, email: str, password: str) -> dict[str, str]:
    resp = client.post(
        f"{API_PREFIX}/auth/login",
        json={"email": email, "password": password},
    )
    assert resp.status_code == 200
    token = resp.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def test_list_departments_public(
    client: TestClient,
    sample_department: Department,
    secondary_department: Department,
) -> None:
    """GET /departments is public and returns all active departments."""
    resp = client.get(f"{API_PREFIX}/departments")
    assert resp.status_code == 200
    data = resp.json()
    assert len(data) == 2
    codes = {item["code"] for item in data}
    assert codes == {"FIN", "EDU"}
    assert {"id", "name", "code", "description"}.issubset(data[0].keys())


def test_citizen_files_application_and_due_date(
    client: TestClient,
    sample_department: Department,
    citizen_user: User,
) -> None:
    """Citizen filing generates RTI-YYYY-XXXXX, 30-day (or 48h urgent) due_date, and initial history."""
    headers = _auth_header(client, citizen_user.email, "Citizen@1234")

    resp = client.post(
        f"{API_PREFIX}/applications",
        headers=headers,
        json={
            "title": "Public Road Maintenance Budget 2026",
            "description": "Please provide itemized expenditure for Ward 12 road maintenance.",
            "department_id": sample_department.id,
            "applicant_address": "14 MG Road, Bengaluru",
            "is_bpl": False,
        },
    )
    assert resp.status_code == 201
    data = resp.json()
    assert re.match(r"^RTI-\d{4}-\d{5}$", data["reference_number"])
    assert data["status"] == "submitted"
    assert data["is_overdue"] is False
    assert data["days_remaining"] == 30

    filed_on = datetime.fromisoformat(data["filed_on"])
    due_date = datetime.fromisoformat(data["due_date"])
    assert due_date - filed_on == timedelta(days=30)

    # Verify urgent/life-and-liberty filing gets a 48-hour due date
    urgent_resp = client.post(
        f"{API_PREFIX}/applications",
        headers=headers,
        json={
            "title": "Urgent Hospital Oxygen Records",
            "description": "Emergency request under life and liberty clause for ICU records.",
            "department_id": sample_department.id,
            "is_urgent": True,
        },
    )
    assert urgent_resp.status_code == 201
    urgent = urgent_resp.json()
    u_filed = datetime.fromisoformat(urgent["filed_on"])
    u_due = datetime.fromisoformat(urgent["due_date"])
    assert u_due - u_filed == timedelta(hours=48)


def test_citizen_isolation_on_applications(
    client: TestClient,
    sample_department: Department,
    citizen_user: User,
    other_citizen_user: User,
) -> None:
    """A citizen cannot see another citizen's RTI in list or detail endpoints."""
    c1_headers = _auth_header(client, citizen_user.email, "Citizen@1234")
    c2_headers = _auth_header(client, other_citizen_user.email, "Citizen@1234")

    create_resp = client.post(
        f"{API_PREFIX}/applications",
        headers=c1_headers,
        json={
            "title": "Scholarship Disbursement List",
            "description": "Details of post-matric scholarship disbursements in 2025.",
            "department_id": sample_department.id,
        },
    )
    app_id = create_resp.json()["id"]

    # Citizen 2 sees 0 items in GET /applications
    list_c2 = client.get(f"{API_PREFIX}/applications", headers=c2_headers)
    assert list_c2.status_code == 200
    assert list_c2.json()["total"] == 0
    assert list_c2.json()["items"] == []

    # Citizen 2 gets 403 on GET /applications/{id}
    detail_c2 = client.get(f"{API_PREFIX}/applications/{app_id}", headers=c2_headers)
    assert detail_c2.status_code == 403


def test_assign_officer_status_transitions_and_timeline(
    client: TestClient,
    sample_department: Department,
    admin_user: User,
    officer_user: User,
    citizen_user: User,
) -> None:
    """Admin assigns officer, officer updates status with remarks, invalid/terminal transitions fail, timeline is ordered."""
    citizen_headers = _auth_header(client, citizen_user.email, "Citizen@1234")
    admin_headers = _auth_header(client, admin_user.email, "Admin@1234")
    officer_headers = _auth_header(client, officer_user.email, "Officer@1234")

    # 1. Citizen files RTI
    create_resp = client.post(
        f"{API_PREFIX}/applications",
        headers=citizen_headers,
        json={
            "title": "Municipal Tender Audit Report",
            "description": "Provide certified copy of FY 2025-26 tender audit findings.",
            "department_id": sample_department.id,
        },
    )
    assert create_resp.status_code == 201
    app_id = create_resp.json()["id"]

    # 2. Assigning a citizen (non-officer) fails with 400
    bad_assign = client.patch(
        f"{API_PREFIX}/applications/{app_id}/assign",
        headers=admin_headers,
        json={"officer_id": citizen_user.id},
    )
    assert bad_assign.status_code == 400

    # 3. Admin assigns the PIO officer
    assign_resp = client.patch(
        f"{API_PREFIX}/applications/{app_id}/assign",
        headers=admin_headers,
        json={"officer_id": officer_user.id, "remarks": "Routed to Finance PIO."},
    )
    assert assign_resp.status_code == 200
    assert assign_resp.json()["status"] == "assigned"
    assert assign_resp.json()["assigned_officer"]["id"] == officer_user.id

    # 4. Officer transitions assigned -> under_review -> approved -> closed
    r1 = client.patch(
        f"{API_PREFIX}/applications/{app_id}/status",
        headers=officer_headers,
        json={"status": "under_review", "remarks": "Gathering ledger records."},
    )
    assert r1.status_code == 200
    assert r1.json()["status"] == "under_review"

    r2 = client.patch(
        f"{API_PREFIX}/applications/{app_id}/status",
        headers=officer_headers,
        json={"status": "approved", "response_text": "Audit report enclosed."},
    )
    assert r2.status_code == 200
    assert r2.json()["status"] == "approved"

    # Invalid transition: approved -> under_review is rejected with 400
    invalid_resp = client.patch(
        f"{API_PREFIX}/applications/{app_id}/status",
        headers=officer_headers,
        json={"status": "under_review", "remarks": "Cannot go back."},
    )
    assert invalid_resp.status_code == 400

    # Close application
    r3 = client.patch(
        f"{API_PREFIX}/applications/{app_id}/status",
        headers=officer_headers,
        json={"status": "closed", "remarks": "Information delivered and closed."},
    )
    assert r3.status_code == 200
    assert r3.json()["status"] == "closed"

    # Modifying a closed application fails with 400
    closed_edit = client.patch(
        f"{API_PREFIX}/applications/{app_id}/status",
        headers=admin_headers,
        json={"status": "rejected", "remarks": "Should fail."},
    )
    assert closed_edit.status_code == 400

    # 5. Verify chronological status_history timeline order
    detail = client.get(f"{API_PREFIX}/applications/{app_id}", headers=citizen_headers)
    assert detail.status_code == 200
    timeline = detail.json()["status_history"]
    statuses = [entry["to_status"] for entry in timeline]
    assert statuses == ["submitted", "assigned", "under_review", "approved", "closed"]
    assert timeline[0]["from_status"] is None
    assert timeline[1]["from_status"] == "submitted"
    assert timeline[4]["remarks"] == "Information delivered and closed."
