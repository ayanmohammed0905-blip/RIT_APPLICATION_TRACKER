"""Tests for authentication (/auth) and admin user management (/users)."""

from fastapi.testclient import TestClient

from app.core.config import get_settings
from app.models.department import Department
from app.models.user import User

API_PREFIX = get_settings().API_V1_PREFIX


def _register_citizen(
    client: TestClient,
    *,
    name: str = "Aarav Sharma",
    email: str = "aarav@example.com",
    password: str = "Citizen@1234",
    phone: str | None = "+91-9800000001",
):
    return client.post(
        f"{API_PREFIX}/auth/register",
        json={
            "name": name,
            "email": email,
            "password": password,
            "phone": phone,
        },
    )


def _login(client: TestClient, *, email: str, password: str):
    return client.post(
        f"{API_PREFIX}/auth/login",
        json={"email": email, "password": password},
    )


def test_register_citizen_success(client: TestClient) -> None:
    """Public registration creates a citizen account and never returns password_hash."""
    response = _register_citizen(client)
    assert response.status_code == 201

    data = response.json()
    assert data["name"] == "Aarav Sharma"
    assert data["email"] == "aarav@example.com"
    assert data["phone"] == "+91-9800000001"
    assert data["role"] == "citizen"
    assert data["is_active"] is True
    assert "password_hash" not in data
    assert "password" not in data


def test_register_duplicate_email_rejected(client: TestClient) -> None:
    """Registering with an already-used email returns 409 Conflict."""
    first = _register_citizen(client, email="duplicate@example.com")
    assert first.status_code == 201

    second = _register_citizen(client, email="DUPLICATE@example.com")
    assert second.status_code == 409


def test_register_invalid_email_and_short_password(client: TestClient) -> None:
    """Registration rejects invalid email formats and passwords under 8 chars."""
    bad_email = _register_citizen(client, email="not-an-email")
    assert bad_email.status_code == 422

    short_pw = _register_citizen(client, email="valid@example.com", password="short")
    assert short_pw.status_code == 422


def test_login_success(client: TestClient) -> None:
    """Valid login returns a bearer JWT plus user id, name, and role."""
    _register_citizen(client, name="Priya Menon", email="priya@example.com", password="Password123")
    response = _login(client, email="priya@example.com", password="Password123")
    assert response.status_code == 200

    data = response.json()
    assert data["token_type"] == "bearer"
    assert isinstance(data["access_token"], str) and len(data["access_token"]) > 20
    assert data["user"]["name"] == "Priya Menon"
    assert data["user"]["role"] == "citizen"
    assert isinstance(data["user"]["id"], int)


def test_login_wrong_password(client: TestClient) -> None:
    """Login with an incorrect password returns 401 Unauthorized."""
    _register_citizen(client, email="rohan@example.com", password="CorrectPassword1")
    response = _login(client, email="rohan@example.com", password="WrongPassword9")
    assert response.status_code == 401


def test_me_with_valid_token(client: TestClient) -> None:
    """GET /auth/me returns the authenticated user profile."""
    _register_citizen(client, name="Meera Citizen", email="meera@example.com", password="Password123")
    login_resp = _login(client, email="meera@example.com", password="Password123")
    token = login_resp.json()["access_token"]

    me_resp = client.get(
        f"{API_PREFIX}/auth/me",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert me_resp.status_code == 200
    data = me_resp.json()
    assert data["email"] == "meera@example.com"
    assert data["name"] == "Meera Citizen"
    assert data["role"] == "citizen"
    assert "password_hash" not in data


def test_me_without_or_invalid_token(client: TestClient) -> None:
    """GET /auth/me returns 401 when missing or presenting an invalid token."""
    no_token = client.get(f"{API_PREFIX}/auth/me")
    assert no_token.status_code == 401

    bad_token = client.get(
        f"{API_PREFIX}/auth/me",
        headers={"Authorization": "Bearer invalid.jwt.token"},
    )
    assert bad_token.status_code == 401


def test_citizen_blocked_from_get_users(client: TestClient) -> None:
    """Citizens receive 403 Forbidden when calling admin-only GET /users."""
    _register_citizen(client, email="citizen@example.com", password="Password123")
    token = _login(client, email="citizen@example.com", password="Password123").json()["access_token"]

    resp = client.get(
        f"{API_PREFIX}/users",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 403


def test_admin_allowed_on_get_and_post_users(
    client: TestClient,
    admin_user: User,
    sample_department: Department,
) -> None:
    """Admins can create officers/admins via POST /users and list/filter via GET /users."""
    _register_citizen(client, email="citizen1@example.com", password="Password123")

    admin_token = _login(
        client,
        email=admin_user.email,
        password="Admin@1234",
    ).json()["access_token"]
    headers = {"Authorization": f"Bearer {admin_token}"}

    # Create an officer with a valid department_id
    create_resp = client.post(
        f"{API_PREFIX}/users",
        headers=headers,
        json={
            "name": "Officer Finance",
            "email": "pio.fin@rti.example.com",
            "password": "Officer@1234",
            "phone": "+91-9000000101",
            "role": "officer",
            "department_id": sample_department.id,
        },
    )
    assert create_resp.status_code == 201
    created = create_resp.json()
    assert created["role"] == "officer"
    assert created["department_id"] == sample_department.id
    assert "password_hash" not in created

    # List all users (admin + citizen + newly created officer)
    all_resp = client.get(f"{API_PREFIX}/users", headers=headers)
    assert all_resp.status_code == 200
    assert len(all_resp.json()) == 3
    assert all("password_hash" not in u for u in all_resp.json())

    # Filter by role=officer
    officers_resp = client.get(f"{API_PREFIX}/users?role=officer", headers=headers)
    assert officers_resp.status_code == 200
    officers = officers_resp.json()
    assert len(officers) == 1
    assert officers[0]["email"] == "pio.fin@rti.example.com"
