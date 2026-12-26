from pathlib import Path

from app.db.models import Base

ROOT = Path(__file__).parents[1]


def test_initial_migration_declares_all_planned_tables() -> None:
    migration_sql = (
        ROOT / "alembic" / "versions" / "0001_backend_baseline.sql"
    ).read_text(encoding="utf-8")

    for table_name in Base.metadata.tables:
        assert f"CREATE TABLE {table_name} (" in migration_sql


def test_initial_migration_enforces_postgres_tenant_and_overlap_rules() -> None:
    migration_sql = (
        ROOT / "alembic" / "versions" / "0001_backend_baseline.sql"
    ).read_text(encoding="utf-8")

    assert "CREATE EXTENSION IF NOT EXISTS btree_gist;" in migration_sql
    assert "CONSTRAINT no_double_booking EXCLUDE USING gist" in migration_sql
    assert "FORCE ROW LEVEL SECURITY" in migration_sql
    assert "website_keys_scope" in migration_sql
    assert "audit_log_append_only" in migration_sql

    role_script = (ROOT / "docker" / "postgres" / "001_roles.sh").read_text(
        encoding="utf-8"
    )
    assert "NOBYPASSRLS" in role_script


def test_auth_version_migration_follows_baseline() -> None:
    migration = (
        ROOT / "alembic" / "versions" / "0002_auth_version.py"
    ).read_text(encoding="utf-8")

    assert 'down_revision: str | None = "0001_backend_baseline"' in migration
    assert "ADD COLUMN auth_version INTEGER NOT NULL DEFAULT 0" in migration
