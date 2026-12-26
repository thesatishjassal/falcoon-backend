#!/bin/sh
set -eu

psql -v ON_ERROR_STOP=1 \
  --username "$POSTGRES_USER" \
  --dbname "$POSTGRES_DB" \
  --set=app_password="$APP_DB_PASSWORD" \
  --set=migrator_password="$MIGRATOR_DB_PASSWORD" <<'SQL'
SELECT format('CREATE ROLE falcoon_app LOGIN NOBYPASSRLS PASSWORD %L', :'app_password') \gexec
SELECT format('CREATE ROLE falcoon_migrator LOGIN NOBYPASSRLS PASSWORD %L', :'migrator_password') \gexec
GRANT CONNECT ON DATABASE falcoon TO falcoon_app, falcoon_migrator;
GRANT CREATE ON DATABASE falcoon TO falcoon_migrator;
GRANT USAGE ON SCHEMA public TO falcoon_app;
SQL
