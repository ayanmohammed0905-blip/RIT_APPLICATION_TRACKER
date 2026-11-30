# RTI Application Tracker

A full-stack Right to Information (RTI) tracking system where **citizens** file information requests, **Public Information Officers (PIOs)** respond within statutory deadlines, and **admins** monitor SLA compliance.

## Tech Stack

- **Frontend:** React (Vite) + Tailwind CSS (`/frontend`)
- **Backend:** FastAPI + SQLAlchemy 2.0 + Pydantic v2 + Alembic (`/backend`)
- **Database:** MySQL 8.0
- **Mail (Dev):** Mailpit (SMTP `:1025`, Web UI `:8025`)
- **Auth:** JWT (`PyJWT` + `passlib[bcrypt]`)
- **Containerization:** Docker Compose

## Monorepo Structure

```text
rti-tracker/
├── .env.example
├── .gitignore
├── docker-compose.yml
├── README.md
├── backend/
│   ├── Dockerfile
│   ├── requirements.txt
│   ├── alembic.ini
│   ├── alembic/
│   │   ├── env.py
│   │   ├── script.py.mako
│   │   └── versions/
│   │       └── 20261130_0001_initial_schema.py
│   ├── app/
│   │   ├── main.py
│   │   ├── core/          # Config (Pydantic Settings), DB engine/session, JWT, RBAC deps
│   │   ├── models/        # users, departments, applications, assignments, replies, appeals, status_history
│   │   ├── schemas/       # Pydantic v2 request/response schemas
│   │   ├── services/      # Status transition audit logging & SMTP email helper
│   │   ├── routers/       # FastAPI route modules (health, auth, users)
│   │   └── scripts/       # Idempotent database seed script
│   └── tests/             # Pytest suite for auth & RBAC
└── frontend/
    ├── Dockerfile
    ├── package.json
    ├── tailwind.config.js
    └── src/
        └── App.jsx        # "RTI Tracker" placeholder
```

## Setup Commands (Windows PowerShell)

Make sure **Docker Desktop** is running, then open PowerShell inside the `rti-tracker` folder:

1. **Create your local `.env` file from `.env.example`:**

   ```powershell
   Copy-Item .env.example .env
   ```

2. **Build and start all containers (`mysql`, `mailpit`, `backend`, `frontend`):**

   ```powershell
   docker compose up --build -d
   ```

3. **Check container status (wait until `mysql` reports `healthy`):**

   ```powershell
   docker compose ps
   ```

4. **Run Alembic database migrations:**

   ```powershell
   docker compose exec backend alembic upgrade head
   ```

5. **Seed the database (5 departments, 1 admin, 3 officers, 3 citizens) and print login credentials:**

   ```powershell
   docker compose exec backend python -m app.scripts.seed
   ```

6. **Run backend tests inside Docker:**

   ```powershell
   docker compose exec backend pytest -v
   ```

7. **Verify running services:**
   - **Frontend:** http://localhost:5173
   - **Backend Swagger Docs:** http://localhost:8000/docs
   - **Health Check:** http://localhost:8000/api/v1/health
   - **Mailpit Web UI:** http://localhost:8025

8. **View logs or stop containers when finished:**

   ```powershell
   docker compose logs -f backend
   docker compose down
   ```

## API Endpoints (Implemented)

Base prefix: `/api/v1`

| Method | Path                 | Access       | Description |
| ------ | -------------------- | ------------ | ----------- |
| `GET`  | `/api/v1/health`     | Public       | Service and MySQL connectivity check |
| `POST` | `/api/v1/auth/register` | Public    | Register a new `citizen` account (`name`, `email`, `password` >= 8 chars, `phone`) |
| `POST` | `/api/v1/auth/login` | Public       | Authenticate and receive JWT `access_token` + user summary (`id`, `name`, `role`) |
| `GET`  | `/api/v1/auth/me`    | Authenticated | Return current authenticated user profile |
| `POST` | `/api/v1/users`      | `admin` only | Create an `officer` or `admin` user (with `department_id`) |
| `GET`  | `/api/v1/users`      | `admin` only | List users with optional `?role=` query filter |

## Seeded Accounts

| Role    | Department | Email                           | Password       |
| ------- | ---------- | ------------------------------- | -------------- |
| admin   | —          | `admin@rti.example.com`         | `Admin@1234`   |
| officer | `FIN`      | `pio.finance@rti.example.com`   | `Officer@1234` |
| officer | `EDU`      | `pio.education@rti.example.com` | `Officer@1234` |
| officer | `HLT`      | `pio.health@rti.example.com`    | `Officer@1234` |
| citizen | —          | `aarav.sharma@example.com`      | `Citizen@1234` |
| citizen | —          | `priya.menon@example.com`       | `Citizen@1234` |
| citizen | —          | `rohan.verma@example.com`       | `Citizen@1234` |

> Also seeded: `PWD` (Public Works & Infrastructure Department) and `REV` (Department of Revenue & Land Records).
