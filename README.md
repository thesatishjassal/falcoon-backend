# Falcoon backend

Backend API for Falcoon, a platform for UK fitness and wellbeing coaches. The
project uses FastAPI, PostgreSQL and Redis. **You do not need to install Python,
PostgreSQL or Redis on your PC to run it with Docker.**

## Run it on a Windows home PC

### 1. Install Docker Desktop

1. Use a supported 64-bit Windows 10 or Windows 11 PC.
2. Install [Docker Desktop for Windows](https://www.docker.com/products/docker-desktop/).
   Accept its WSL 2 option if the installer offers it.
3. If asked, restart Windows.
4. Open Docker Desktop and wait until it says Docker is running.
5. Open **PowerShell** and check:

   ```powershell
   docker --version
   docker compose version
   ```

   If `docker` is not recognized or cannot connect, reopen Docker Desktop, wait
   for it to finish starting, then reopen PowerShell.

### 2. Get the project files

Install [Git for Windows](https://git-scm.com/download/win), then open PowerShell
and run:

```powershell
cd $HOME
git clone --branch be-01-project-bootstrap https://github.com/thesatishjassal/falcoon-backend.git
cd falcoon-backend
```

Alternatively, on the GitHub page choose **Code > Download ZIP**, extract the
folder, then use PowerShell's `cd` command to enter that folder.

### 3. Create local settings

```powershell
Copy-Item .env.example .env
```

The example values are for local development only. Do not reuse them for a
public server, production, or real customer data. If you change a database
password in `.env`, update the matching password inside `DATABASE_URL`,
`MIGRATION_DATABASE_URL`, or `WORKER_DATABASE_URL` too.

### 4. Start the API, database and background services

From the project folder run:

```powershell
docker compose up --build
```

The first start downloads the base images and builds the API image, so it may
take a few minutes. Keep this PowerShell window open while using the API.
Docker starts the API, PostgreSQL, Redis and worker containers; the API applies
database migrations during startup.

Open these links in your browser:

- API documentation: <http://localhost:8000/docs>
- API health check: <http://localhost:8000/health>

The health check should display `{"status":"ok"}`. Press **Ctrl+C** in the
PowerShell window to stop the stack.

### 5. Start and stop it later

After the first successful build, start the services in the background:

```powershell
docker compose up -d
docker compose ps
```

Stop the services but keep the local database:

```powershell
docker compose down
```

To see logs:

```powershell
docker compose logs -f api
docker compose logs -f worker
```

**Database warning:** `docker compose down -v` deletes the local PostgreSQL
database volume and all data stored in it. Do not add `-v` unless you intend to
erase that local database.

### 6. Optional: add sample coaches and run checks

Add two made-up local coaches, sessions, availability and bookings:

```powershell
docker compose run --rm api python -m app.seed
```

Tests and Ruff require the development dependencies. You can install Python
3.12+ from [python.org](https://www.python.org/downloads/windows/) and run these
commands in the project folder:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev]"
ruff check .
pytest
```

If PowerShell blocks virtual environment activation, either allow it for the
current terminal with
`Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass`, or run the tests
inside Docker after building the image:

```powershell
docker compose run --rm --entrypoint sh api -c "pip install -e '.[dev]' && ruff check . && pytest"
```

## Current implementation status

Authentication and website-key flows are implemented but need validation against
a live PostgreSQL database. The health endpoint and local API startup do not
require an external provider account.

Many later feature endpoints intentionally return HTTP `501 not_implemented`
until their ticket is built. See [docs/progress.md](docs/progress.md) for the
current endpoint status. Fake payment, email, storage, meeting and AI adapters
are for development only; no real provider payments or messages are sent.

## GitHub CI and deployment

GitHub Actions runs lint, tests, a fresh PostgreSQL migration, and builds the
Docker image. The Render deployment workflow is disabled until a Render service
is provisioned and the repository is configured with variable
`RENDER_DEPLOY_ENABLED=true` and secret `RENDER_DEPLOY_HOOK_URL`. Do not add
provider or production credentials to this repository.
