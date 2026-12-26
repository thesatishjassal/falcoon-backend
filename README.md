# Falcoon backend developer agent

## Start the local stack

1. Copy `.env.example` to `.env`.
2. Replace all local passwords and `JWT_SECRET` with random local-only values.
3. Start the API, worker, PostgreSQL, and Redis:

       docker compose up --build

   Older Docker Toolbox installs can use `docker-compose up --build`.

The API listens at `http://localhost:8000`; health is at `/health` and the OpenAPI
docs are at `/docs`. Postgres and Redis are available on localhost ports 5432 and
6379. The API connects as a non-owner, `NOBYPASSRLS` database role; migrations use
the separate migrator role.

GitHub Actions runs tests, Ruff, a fresh PostgreSQL migration, and a Docker image
build. The production deploy workflow is gated on the repository variable
`RENDER_DEPLOY_ENABLED=true` and the secret `RENDER_DEPLOY_HOOK_URL`; provision and
configure the Render API and worker services before enabling it.

Use `docker compose down` to stop services; `docker compose down -v` also deletes
the local database volume.

## Test and lint

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev]"
ruff check .
pytest
```

On macOS or Linux, activate the environment with `source .venv/bin/activate`.

## Give the backend developer agent work

The backend developer agent starts by default. You can also run `claude --agent backend-developer`.

## Give it work

- "Start BE-01."
- "Do the next ticket."
- "The booking API returns a 500 error. Find the cause and fix it."
- "Show me progress and what you need from me."

Do one ticket, check the report, then ask for the next. Keep live Stripe, PayPal and production keys out of this folder.
