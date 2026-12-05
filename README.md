# College Grievance & Support System

V1 provides public grievance submission and tracking, a global grievance QR,
admin ticket management, department management, secure attachment downloads,
and Playwright end-to-end coverage.

## Stack

- Frontend: Next.js, TypeScript, Tailwind CSS, shadcn/ui
- Backend: Python, FastAPI, SQLAlchemy
- Database: PostgreSQL
- Authentication: bcrypt passwords and JWT bearer tokens
- Testing: pytest and Playwright

## Local setup

### Backend

```bash
cd backend
python -m venv .venv
. .venv/bin/activate
pip install -r requirements-dev.txt
cp .env.example .env
alembic upgrade head
uvicorn app.main:app --reload --port 8000
```

Configure a PostgreSQL database before starting the backend. Use
`backend/.env` only for local secrets and never commit it.

### Frontend

```bash
cd frontend
npm install
cp .env.example .env.local
npm run dev
```

Open `http://localhost:3000`. The default API URL is
`http://localhost:8000`.

## Database migrations

Run migrations from `backend/`:

```bash
alembic upgrade head
alembic check
alembic downgrade -1
```

The initial admin account is not created automatically. For local development,
run the one-time bootstrap command from `backend/`:

```bash
./.venv/bin/python -m app.cli create-admin
```

It prompts for the admin name and email and securely prompts for a password
(12 or more characters). It only runs when `ENVIRONMENT=development` and the
admin table is empty; it stores a bcrypt hash and does not add an API endpoint.
This bootstrap command is not available in production.

## Tests

```bash
cd backend
.venv/bin/python -m pytest -q

cd ../frontend
npm run lint
npm run build
npx playwright install chromium
npm run test:e2e

cd ../backend
.venv/bin/alembic check
```

## Production

- Set `ENVIRONMENT=production`.
- Generate a unique JWT secret:
  `python -c "import secrets; print(secrets.token_hex(32))"`
- Set `JWT_SECRET_KEY` to at least 32 characters.
- Set `DATABASE_URL` to the production PostgreSQL connection.
- Set `PUBLIC_BASE_URL` to the public frontend HTTPS origin.
- Set `CORS_ORIGINS` to the exact frontend HTTPS origins.
- Set `ATTACHMENT_STORAGE_DIR` to a persistent path outside the application
  source tree and grant the backend process write access.
- Set `ATTACHMENT_MAX_BYTES` as appropriate; the default is 5 MB.
- Deploy FastAPI and Next.js behind HTTPS.
- Run `alembic upgrade head` during backend deployment.
- Keep `.env`, private keys, password hashes, JWT secrets, and database
  credentials out of source control.

## API entry points

- Public department discovery: `/public/departments`
- Public grievance submission: `POST /grievance`
- Global grievance URL: `/grievance` (based on `PUBLIC_BASE_URL`)
- Public ticket tracking: `/public/tickets/track`
- Admin authentication: `/auth/login`, `/auth/me`
- Admin departments: `/admin/departments`
- Admin tickets: `/admin/tickets`
