# RTI Application Tracker

A full-stack Right to Information (RTI) tracking system where **citizens** file information requests, **Public Information Officers (PIOs)** respond within statutory deadlines, and **admins** monitor SLA compliance.

## Tech Stack

- **Frontend:** React (Vite) + Tailwind CSS (`/frontend`)
- **Backend:** FastAPI + SQLAlchemy 2.0 + Pydantic v2 + Alembic (`/backend`)
- **Database:** MySQL 8.0
- **Mail (Dev):** Mailpit (SMTP `:1025`, Web UI `:8025`)
- **Auth:** JWT (`PyJWT` + `bcrypt`)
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
│   └── app/
│       ├── main.py
│       ├── core/          # Config (Pydantic Settings), DB engine/session, JWT & bcrypt
│       ├── models/        # users, departments, applications, assignments, replies, appeals, status_history
│       ├── schemas/       # Pydantic v2 request/response schemas
│       ├── services/      # Status transition audit logging & SMTP email helper
│       ├── routers/       # FastAPI route modules
│       └── scripts/       # Idempotent database seed script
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

6. **Verify running services:**
   - **Frontend:** http://localhost:5173
   - **Backend Swagger Docs:** http://localhost:8000/docs
   - **Health Check:** http://localhost:8000/api/v1/health
   - **Mailpit Web UI:** http://localhost:8025

7. **View logs or stop containers when finished:**

   ```powershell
   docker compose logs -f backend
   docker compose down
   ```

## Seeded Accounts

| Role    | Department | Email                             | Password       |
| ------- | ---------- | --------------------------------- | -------------- |
| admin   | —          | `admin@rti-tracker.local`         | `Admin@1234`   |
| officer | `FIN`      | `pio.finance@rti-tracker.local`   | `Officer@1234` |
| officer | `EDU`      | `pio.education@rti-tracker.local` | `Officer@1234` |
| officer | `HLT`      | `pio.health@rti-tracker.local`    | `Officer@1234` |
| citizen | —          | `aarav.sharma@example.com`        | `Citizen@1234` |
| citizen | —          | `priya.menon@example.com`         | `Citizen@1234` |
| citizen | —          | `rohan.verma@example.com`         | `Citizen@1234` |

> Also seeded: `PWD` (Public Works & Infrastructure Department) and `REV` (Department of Revenue & Land Records).
