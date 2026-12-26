#!/bin/sh
set -eu

psql -v ON_ERROR_STOP=1 \
  --username "$POSTGRES_USER" \
  --dbname "$POSTGRES_DB" \
  --set=database_name="$POSTGRES_DB" \
  --set=app_password="$APP_DB_PASSWORD" \
  --set=migrator_password="$MIGRATOR_DB_PASSWORD" \
  --set=worker_password="$WORKER_DB_PASSWORD" <<'SQL'
SELECT format('CREATE ROLE falcoon_app LOGIN NOBYPASSRLS PASSWORD %L', :'app_password') \gexec
SELECT format('CREATE ROLE falcoon_migrator LOGIN NOBYPASSRLS PASSWORD %L', :'migrator_password') \gexec
SELECT format('CREATE ROLE falcoon_worker LOGIN NOBYPASSRLS PASSWORD %L', :'worker_password') \gexec
GRANT CONNECT ON DATABASE :"database_name" TO falcoon_app, falcoon_migrator, falcoon_worker;
GRANT CREATE ON DATABASE :"database_name" TO falcoon_migrator;
REVOKE CREATE ON SCHEMA public FROM PUBLIC;
GRANT CREATE ON SCHEMA public TO falcoon_migrator;
GRANT USAGE ON SCHEMA public TO falcoon_app;
ALTER DEFAULT PRIVILEGES FOR ROLE falcoon_migrator IN SCHEMA public
  GRANT SELECT, INSERT, UPDATE, DELETE ON TABLES TO falcoon_app;
SQL
