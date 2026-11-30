# RTI Application Tracker

A full-stack Right to Information (RTI) tracking system where **citizens** file information requests, **Public Information Officers (PIOs)** respond within statutory deadlines, and **admins** monitor SLA compliance.

## Tech Stack

- **Frontend:** React 18 + Vite + TypeScript + Tailwind CSS + Lucide Icons (`/frontend`)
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
│   │       ├── 20261130_0001_initial_schema.py
│   │       ├── 20261130_0002_step3_application_fields.py
│   │       └── 20261130_0003_step4_attachments.py
│   ├── app/
│   │   ├── main.py
│   │   ├── core/          # Config, DB engine/session, JWT, RBAC deps
│   │   ├── models/        # users, departments, applications, assignments, attachments, replies, appeals, status_history
│   │   ├── schemas/       # Pydantic v2 request/response schemas
│   │   ├── services/      # Workflow/SLA logic, access scoping, Mailpit async email
│   │   ├── routers/       # health, auth, users, departments, applications, attachments, stats
│   │   └── scripts/       # Idempotent database seed script
│   └── tests/             # Pytest suite (auth, workflow, attachments, SLA stats)
└── frontend/
    ├── Dockerfile
    ├── package.json
    ├── tsconfig.json
    ├── tailwind.config.js
    └── src/
        ├── api/           # Axios client (JWT + 401 auto-logout) & typed API helpers
        ├── components/    # AppShell, ProtectedRoute, Timeline, AttachmentsPanel, Badges
        ├── context/       # AuthContext (user, login, register, logout)
        ├── pages/         # Login, Register, Citizen/Staff Dashboards, Detail, Users
        ├── types/         # TypeScript domain interfaces
        └── utils/         # Formatting & status transition helpers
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

6. **Run backend tests and frontend typecheck/build inside Docker:**

   ```powershell
   docker compose exec backend pytest -v
   docker compose exec frontend npm run typecheck
   docker compose exec frontend npm run build
   ```

7. **Verify running services:**
   - **Frontend App:** http://localhost:5173
   - **Backend Swagger Docs:** http://localhost:8000/docs
   - **Health Check:** http://localhost:8000/api/v1/health
   - **Mailpit Web UI (inspect outgoing notification emails):** http://localhost:8025

8. **View logs or stop containers when finished:**

   ```powershell
   docker compose logs -f backend frontend
   docker compose down
   ```

## Frontend Routes & Demo Walkthrough

The frontend connects to `VITE_API_URL` (default `http://localhost:8000`, normalized to `/api/v1`):

| Route              | Access            | Description |
| ------------------ | ----------------- | ----------- |
| `/login`           | Public            | Dark-mode civic login page with one-click demo credential badges |
| `/register`        | Public            | Citizen self-registration (`name`, `email`, `phone`, `password` >= 8 chars) |
| `/citizen`         | `citizen`         | Citizen KPI summary cards + searchable/filterable applications with SLA badges |
| `/citizen/new`     | `citizen`         | File new RTI form (departments, BPL & urgent 48h flags, optional initial upload) |
| `/staff`           | `officer`/`admin` | Department/system KPIs + filterable queue (`status`, `department`, `Overdue Only`) |
| `/staff/users`     | `admin` only      | User directory with role filter and modal to provision officers/admins |
| `/applications/:id`| Role-scoped       | Details, SLA countdown, `status_history` timeline, attachments, and staff action panels |

### Demo Instructions
1. Open http://localhost:5173/login.
2. Click **Citizen (Aarav)** to autofill credentials and sign in, then submit a new RTI via **File New RTI**.
3. Sign out and click **System Admin** (`admin@rti.example.com`) to inspect `/staff`, open the new RTI, and assign a department PIO (e.g., Finance PIO).
4. Sign in as **PIO Officer (Finance)** to transition the application status with official remarks and attach a response document; inspect Mailpit at http://localhost:8025 to view the automated notification emails.

## API Endpoints (Implemented)

Base prefix: `/api/v1`

### Health, Auth & Users
| Method | Path                    | Access        | Description |
| ------ | ----------------------- | ------------- | ----------- |
| `GET`  | `/api/v1/health`        | Public        | Service and MySQL connectivity check |
| `POST` | `/api/v1/auth/register` | Public        | Register a `citizen` account (`name`, `email`, `password` >= 8 chars, `phone`) |
| `POST` | `/api/v1/auth/login`    | Public        | Authenticate and receive JWT `access_token` + user summary (`id`, `name`, `role`) |
| `GET`  | `/api/v1/auth/me`       | Authenticated | Return current authenticated user profile |
| `POST` | `/api/v1/users`         | `admin` only  | Create an `officer` or `admin` user (with `department_id`) |
| `GET`  | `/api/v1/users`         | `admin` only  | List users with optional `?role=` query filter |

### Departments & RTI Application Workflow
| Method  | Path                                | Access           | Description |
| ------- | ----------------------------------- | ---------------- | ----------- |
| `GET`   | `/api/v1/departments`               | Public           | List active departments (`id`, `name`, `code`, `description`) |
| `POST`  | `/api/v1/applications`              | `citizen` only   | File a new RTI (`RTI-YYYY-XXXXX`, 30-day or 48h `is_urgent` due date, initial `status_history`, Mailpit email) |
| `GET`   | `/api/v1/applications`              | Authenticated    | Role-scoped paginated list (`skip`, `limit`, `status`, `department_id`, `search`, `overdue_only`) |
| `GET`   | `/api/v1/applications/{id}`         | Role-scoped      | Full details with `department`, `assigned_officer`, `attachments`, SLA flags, and chronological `status_history` |
| `PATCH` | `/api/v1/applications/{id}/assign`  | `admin` only     | Assign a PIO officer, transition `submitted` -> `assigned`, log `status_history`, notify citizen |
| `PATCH` | `/api/v1/applications/{id}/status`  | `officer`/`admin`| Transition status with mandatory `remarks`/`response_text`, block invalid/terminal transitions, log `status_history`, notify citizen |

### Attachments & SLA Dashboard Stats
| Method | Path                                      | Access        | Description |
| ------ | ----------------------------------------- | ------------- | ----------- |
| `POST` | `/api/v1/applications/{id}/attachments`   | Role-scoped   | Multipart upload (`PDF`, `PNG`, `JPG`, `JPEG`, `DOCX`, max 10 MB) |
| `GET`  | `/api/v1/applications/{id}/attachments`   | Role-scoped   | List attachments for an application |
| `GET`  | `/api/v1/attachments/{id}/download`       | Role-scoped   | Authorized `FileResponse` download with original filename |
| `GET`  | `/api/v1/stats/summary`                   | Authenticated | Role-scoped counts (`total`, `submitted`, `assigned`, `under_review`, `info_requested`, `approved`, `rejected`, `closed`, `overdue`) |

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
