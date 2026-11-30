# RTI Application Tracker

A full-stack **Right to Information (RTI)** tracking platform where citizens file information requests, Public Information Officers (PIOs) respond within statutory deadlines (30 days standard, 48 hours urgent/life-and-liberty), and administrators monitor SLA compliance across departments.

## Architecture & Tech Stack

- **Frontend (`/frontend`):** React 18 + Vite + TypeScript + Tailwind CSS + Lucide Icons + Axios (JWT auto-attach & 401 auto-logout).
- **Backend (`/backend`):** FastAPI + SQLAlchemy 2.0 + Pydantic v2 + Alembic migrations + `passlib[bcrypt]` & `PyJWT` auth.
- **Database (`mysql`):** MySQL 8.0 with persistent `mysql_data` volume.
- **Email (`mailpit`):** Mailpit local SMTP server (`:1025`) & web inbox (`:8025`) driven by non-blocking `aiosmtplib` FastAPI `BackgroundTasks`.
- **Storage:** Uploaded attachments (`PDF`, `PNG`, `JPG`, `JPEG`, `DOCX`, max 10 MB) persisted in the `uploads_data` Docker volume.
- **Orchestration:** Docker Compose (`mysql`, `mailpit`, `backend`, `frontend`).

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
│   ├── alembic/versions/  # 0001 initial, 0002 workflow fields, 0003 attachments
│   ├── app/
│   │   ├── main.py        # FastAPI app, CORS, global JSON exception handlers, /health
│   │   ├── core/          # Config, SQLAlchemy session, JWT/bcrypt, RBAC dependencies
│   │   ├── models/        # users, departments, applications, assignments, attachments, replies, appeals, status_history
│   │   ├── schemas/       # Pydantic v2 request/response schemas
│   │   ├── services/      # State machine, SLA calculations, access scoping, Mailpit async email
│   │   ├── routers/       # health, auth, users, departments, applications, attachments, stats
│   │   └── scripts/       # Idempotent database seed script
│   └── tests/             # Pytest suite (auth, workflow, attachments, SLA stats, health/errors)
└── frontend/
    ├── Dockerfile
    ├── package.json
    ├── tsconfig.json
    └── src/
        ├── api/           # Centralized Axios client & typed endpoints
        ├── components/    # AppShell, ProtectedRoute, Timeline, AttachmentsPanel, Skeleton, Badges
        ├── context/       # AuthContext & ToastContext
        ├── pages/         # Login, Register, Citizen/Staff Dashboards, Detail, Users, 404
        ├── types/         # TypeScript domain interfaces
        └── utils/         # Formatting & status transition helpers
```

## Quick-Start Setup

Ensure **Docker Desktop** is running, then run the following inside `rti-tracker/`:

### Windows PowerShell
```powershell
Copy-Item .env.example .env
docker compose up -d --build
docker compose ps
docker compose exec backend alembic upgrade head
docker compose exec backend python -m app.scripts.seed
```

### Linux / macOS (Bash)
```bash
cp .env.example .env
docker compose up -d --build
docker compose ps
docker compose exec backend alembic upgrade head
docker compose exec backend python -m app.scripts.seed
```

## Service URLs

| Service              | URL |
| -------------------- | --- |
| **Frontend Portal**  | http://localhost:5173 |
| **Swagger API Docs** | http://localhost:8000/docs |
| **Healthcheck**      | http://localhost:8000/health |
| **Mailpit Inbox**    | http://localhost:8025 |

## Seeded Demo Credentials

All accounts below are created automatically by `python -m app.scripts.seed` (along with 5 departments: `FIN`, `EDU`, `HLT`, `PWD`, `REV`), and can also be autofilled with one click on `/login`:

| Role    | Department | Email                           | Password       |
| ------- | ---------- | ------------------------------- | -------------- |
| admin   | —          | `admin@rti.example.com`         | `Admin@1234`   |
| officer | `FIN`      | `pio.finance@rti.example.com`   | `Officer@1234` |
| officer | `EDU`      | `pio.education@rti.example.com` | `Officer@1234` |
| officer | `HLT`      | `pio.health@rti.example.com`    | `Officer@1234` |
| citizen | —          | `aarav.sharma@example.com`      | `Citizen@1234` |
| citizen | —          | `priya.menon@example.com`       | `Citizen@1234` |
| citizen | —          | `rohan.verma@example.com`       | `Citizen@1234` |

## Testing & Verification

Run the full backend `pytest` suite and frontend TypeScript/Vite checks inside Docker:

```powershell
# Backend tests (auth, RBAC, RTI workflow, attachments, SLA stats, health & error handlers)
docker compose exec backend pytest -v

# Frontend TypeScript check and production bundle
docker compose exec frontend npm run typecheck
docker compose exec frontend npm run build
```

## Frontend Routes

| Route               | Access            | Description |
| ------------------- | ----------------- | ----------- |
| `/login`            | Public            | Split civic login page with demo credential badges |
| `/register`         | Public            | Citizen self-registration (`name`, `email`, `phone`, `password` >= 8 chars) |
| `/citizen`          | `citizen`         | Citizen KPI cards + searchable/filterable applications with SLA countdowns |
| `/citizen/new`      | `citizen`         | File new RTI form (departments, BPL & urgent 48h flags, optional initial upload) |
| `/staff`            | `officer`/`admin` | Department/system KPIs + filterable queue (`status`, `department`, `Overdue Only`) |
| `/staff/users`      | `admin` only      | User directory with role filter and officer/admin provisioning modal |
| `/applications/:id` | Role-scoped       | Details, SLA countdown, `status_history` timeline, attachments, and staff action panels |
| `*`                 | Public            | 404 Not Found page |

## API Endpoints

Base prefix: `/api/v1` (plus root `/health` for container probes)

| Method  | Path                                    | Access            | Description |
| ------- | --------------------------------------- | ----------------- | ----------- |
| `GET`   | `/health` & `/api/v1/health`            | Public            | Live API & MySQL connectivity check (`SELECT 1`) |
| `POST`  | `/api/v1/auth/register`                 | Public            | Register a `citizen` account |
| `POST`  | `/api/v1/auth/login`                    | Public            | Authenticate and issue JWT `access_token` |
| `GET`   | `/api/v1/auth/me`                       | Authenticated     | Return current user profile |
| `POST`  | `/api/v1/users`                         | `admin` only      | Create an `officer` or `admin` user |
| `GET`   | `/api/v1/users`                         | `admin` only      | List users (optional `?role=` filter) |
| `GET`   | `/api/v1/departments`                   | Public            | List active departments |
| `POST`  | `/api/v1/applications`                  | `citizen` only    | File new RTI (`RTI-YYYY-XXXXX`, 30d/48h SLA, audit log, email) |
| `GET`   | `/api/v1/applications`                  | Authenticated     | Role-scoped list (`skip`, `limit`, `status`, `department_id`, `search`, `overdue_only`) |
| `GET`   | `/api/v1/applications/{id}`             | Role-scoped       | Full details, attachments, and chronological `status_history` |
| `PATCH` | `/api/v1/applications/{id}/assign`      | `admin` only      | Assign department PIO, transition `submitted` -> `assigned`, email citizen |
| `PATCH` | `/api/v1/applications/{id}/status`      | `officer`/`admin` | Transition status with mandatory remarks, audit log, email citizen |
| `POST`  | `/api/v1/applications/{id}/attachments` | Role-scoped       | Upload attachment (`PDF`/`PNG`/`JPG`/`JPEG`/`DOCX`, max 10 MB) |
| `GET`   | `/api/v1/applications/{id}/attachments` | Role-scoped       | List attachments |
| `GET`   | `/api/v1/attachments/{id}/download`     | Role-scoped       | Download attachment with original filename |
| `GET`   | `/api/v1/stats/summary`                 | Authenticated     | Role-scoped status & overdue counts |
