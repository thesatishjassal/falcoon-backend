# Falcoon backend

API for Falcoon, a platform where UK fitness and wellbeing coaches sell online consultations. Four Next.js apps use it: landing pages, coach dashboard, client app and admin dashboard.

- **Stack:** Python 3.12+, FastAPI, Pydantic, async SQLAlchemy, Alembic, PostgreSQL, Redis, pytest, Ruff, Docker Compose
- **Shape:** one application with separate modules, plus one background worker
- **First product:** consultations only. Programmes and digital products come later.
- **Plan and tables:** `docs/backend-plan.md`
- **Rules, API contract and tickets:** `docs/backend-guide.md`
- **Current status:** `docs/progress.md`
- **Frontend sample data:** `docs/frontend-json/`

## Commands

1. Copy `.env.example` to `.env` and set local-only passwords and a random `JWT_SECRET`.
2. Start the stack: `docker-compose up --build`
3. API docs: `http://localhost:8000/docs`

Run local checks after `python -m pip install -e ".[dev]"`:

- Tests: `pytest`
- Lint: `ruff check .`
- Offline migration SQL check: `alembic upgrade head --sql`
- Migration against the Compose database: `docker-compose run --rm api alembic upgrade head`
- Seed two development coaches: `docker-compose run --rm api python -m app.seed`

The API uses the `falcoon_app` NOBYPASSRLS role, migrations use `falcoon_migrator`,
and the worker uses a separate restricted `falcoon_worker` role. Do not use production
credentials in local development.
