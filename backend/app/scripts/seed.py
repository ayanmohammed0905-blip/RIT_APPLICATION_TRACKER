"""Idempotent database seed script for RTI Application Tracker.

Seeds:
- 5 public departments
- 1 admin user
- 3 department PIO officers
- 3 citizen users

Prints login credentials to stdout after seeding.

Usage:
    python -m app.scripts.seed
"""

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import SessionLocal
from app.core.security import hash_password
from app.models.department import Department
from app.models.user import User, UserRole

SEED_DEPARTMENTS: list[dict[str, str]] = [
    {
        "code": "FIN",
        "name": "Department of Finance & Treasury",
        "description": "Public expenditure, budgets, audits, and procurement disclosures.",
        "pio_email": "pio.finance@rti-tracker.local",
    },
    {
        "code": "EDU",
        "name": "Department of School & Higher Education",
        "description": "Public schools, universities, scholarships, and examination boards.",
        "pio_email": "pio.education@rti-tracker.local",
    },
    {
        "code": "HLT",
        "name": "Department of Health & Family Welfare",
        "description": "Government hospitals, medical supplies, and public health programs.",
        "pio_email": "pio.health@rti-tracker.local",
    },
    {
        "code": "PWD",
        "name": "Public Works & Infrastructure Department",
        "description": "Roads, bridges, municipal construction tenders, and maintenance.",
        "pio_email": "pio.pwd@rti-tracker.local",
    },
    {
        "code": "REV",
        "name": "Department of Revenue & Land Records",
        "description": "Land registry, mutation records, tax assessments, and certificates.",
        "pio_email": "pio.revenue@rti-tracker.local",
    },
]


def seed_departments(db: Session) -> dict[str, Department]:
    """Ensure the 5 baseline departments exist and return a code -> Department map."""
    dept_map: dict[str, Department] = {}
    for entry in SEED_DEPARTMENTS:
        dept = db.scalar(select(Department).where(Department.code == entry["code"]))
        if dept is None:
            dept = Department(
                code=entry["code"],
                name=entry["name"],
                description=entry["description"],
                pio_email=entry["pio_email"],
                is_active=True,
            )
            db.add(dept)
            db.flush()
        dept_map[dept.code] = dept
    return dept_map


def build_seed_users(dept_map: dict[str, Department]) -> list[dict[str, object]]:
    """Return seed user definitions for 1 admin, 3 officers, and 3 citizens."""
    return [
        # 1 Admin
        {
            "full_name": "System Administrator",
            "email": "admin@rti-tracker.local",
            "phone": "+91-9000000001",
            "password": "Admin@1234",
            "role": UserRole.ADMIN,
            "department_code": None,
            "department_id": None,
        },
        # 3 Officers (PIOs)
        {
            "full_name": "Meera Kulkarni (PIO - Finance)",
            "email": "pio.finance@rti-tracker.local",
            "phone": "+91-9000000101",
            "password": "Officer@1234",
            "role": UserRole.OFFICER,
            "department_code": "FIN",
            "department_id": dept_map["FIN"].id,
        },
        {
            "full_name": "Rajeshwar Nair (PIO - Education)",
            "email": "pio.education@rti-tracker.local",
            "phone": "+91-9000000102",
            "password": "Officer@1234",
            "role": UserRole.OFFICER,
            "department_code": "EDU",
            "department_id": dept_map["EDU"].id,
        },
        {
            "full_name": "Dr. Ananya Sen (PIO - Health)",
            "email": "pio.health@rti-tracker.local",
            "phone": "+91-9000000103",
            "password": "Officer@1234",
            "role": UserRole.OFFICER,
            "department_code": "HLT",
            "department_id": dept_map["HLT"].id,
        },
        # 3 Citizens
        {
            "full_name": "Aarav Sharma",
            "email": "aarav.sharma@example.com",
            "phone": "+91-9800000001",
            "password": "Citizen@1234",
            "role": UserRole.CITIZEN,
            "department_code": None,
            "department_id": None,
        },
        {
            "full_name": "Priya Menon",
            "email": "priya.menon@example.com",
            "phone": "+91-9800000002",
            "password": "Citizen@1234",
            "role": UserRole.CITIZEN,
            "department_code": None,
            "department_id": None,
        },
        {
            "full_name": "Rohan Verma",
            "email": "rohan.verma@example.com",
            "phone": "+91-9800000003",
            "password": "Citizen@1234",
            "role": UserRole.CITIZEN,
            "department_code": None,
            "department_id": None,
        },
    ]


def seed_users(db: Session, users_to_seed: list[dict[str, object]]) -> None:
    """Insert seeded users if their email does not already exist."""
    for entry in users_to_seed:
        email = str(entry["email"])
        existing = db.scalar(select(User).where(User.email == email))
        if existing is None:
            user = User(
                full_name=str(entry["full_name"]),
                email=email,
                phone=str(entry["phone"]) if entry["phone"] else None,
                password_hash=hash_password(str(entry["password"])),
                role=entry["role"],  # type: ignore[arg-type]
                department_id=entry["department_id"],  # type: ignore[arg-type]
                is_active=True,
            )
            db.add(user)


def print_credentials(users_to_seed: list[dict[str, object]]) -> None:
    """Print seeded login credentials in a readable table."""
    print("\n=== RTI Application Tracker Seeded Credentials ===")
    print(f"{'ROLE':<10} {'DEPT':<6} {'EMAIL':<34} {'PASSWORD'}")
    print("-" * 70)
    for entry in users_to_seed:
        role = entry["role"].value  # type: ignore[attr-defined]
        dept = str(entry["department_code"] or "-")
        email = str(entry["email"])
        password = str(entry["password"])
        print(f"{role:<10} {dept:<6} {email:<34} {password}")
    print("=" * 70)


def run_seed() -> None:
    """Execute database seeding inside a transaction and print credentials."""
    with SessionLocal() as db:
        dept_map = seed_departments(db)
        users_to_seed = build_seed_users(dept_map)
        seed_users(db, users_to_seed)
        db.commit()
        print("Seed completed: 5 departments, 1 admin, 3 officers, 3 citizens verified.")
        print_credentials(users_to_seed)


if __name__ == "__main__":
    run_seed()
