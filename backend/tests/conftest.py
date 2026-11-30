"""Pytest fixtures providing an isolated in-memory SQLite database and TestClient."""

from collections.abc import Generator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.core.database import get_db
from app.core.security import hash_password
from app.main import app
from app.models import Base
from app.models.department import Department
from app.models.user import User, UserRole

TEST_DATABASE_URL = "sqlite+pysqlite:///:memory:"

test_engine = create_engine(
    TEST_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)

TestingSessionLocal = sessionmaker(
    bind=test_engine,
    autocommit=False,
    autoflush=False,
    expire_on_commit=False,
    class_=Session,
)


@pytest.fixture()
def db_session() -> Generator[Session, None, None]:
    """Create a fresh schema for each test and yield a SQLAlchemy session."""
    Base.metadata.create_all(bind=test_engine)
    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(bind=test_engine)


@pytest.fixture()
def client(db_session: Session) -> Generator[TestClient, None, None]:
    """Return a FastAPI TestClient wired to the isolated test DB session."""

    def override_get_db() -> Generator[Session, None, None]:
        yield db_session

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


@pytest.fixture()
def sample_department(db_session: Session) -> Department:
    """Insert and return a sample Department for officer creation tests."""
    dept = Department(
        code="FIN",
        name="Department of Finance & Treasury",
        description="Finance public records",
        pio_email="pio.finance@rti.example.com",
        is_active=True,
    )
    db_session.add(dept)
    db_session.commit()
    db_session.refresh(dept)
    return dept


@pytest.fixture()
def admin_user(db_session: Session) -> User:
    """Insert and return an active admin user (password: Admin@1234)."""
    admin = User(
        full_name="System Admin",
        email="admin@rti.example.com",
        phone="+91-9000000001",
        password_hash=hash_password("Admin@1234"),
        role=UserRole.ADMIN,
        department_id=None,
        is_active=True,
    )
    db_session.add(admin)
    db_session.commit()
    db_session.refresh(admin)
    return admin
