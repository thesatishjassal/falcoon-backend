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

BE-01 creates these. Update this list with the exact commands once they work.

- Start everything: `docker compose up`
- Tests: `docker compose run --rm api pytest`
- Lint: `docker compose run --rm api ruff check .`
- Migrate: `docker compose run --rm api alembic upgrade head`
