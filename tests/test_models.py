from importlib import import_module

from app.db.base import Base

for module_name in (
    "admin",
    "ai",
    "bookings",
    "catalogue",
    "clients",
    "identity",
    "notifications",
    "payments",
):
    import_module(f"app.modules.{module_name}.models")


def test_all_planned_tables_are_registered() -> None:
    expected_tables = {
        "users",
        "coaches",
        "entitlements",
        "website_keys",
        "connections",
        "pages",
        "sessions",
        "availability_rules",
        "availability_exceptions",
        "clients",
        "bookings",
        "payments",
        "webhook_events",
        "outbox",
        "notifications",
        "ai_runs",
        "audit_log",
    }

    assert set(Base.metadata.tables) == expected_tables


def test_database_owns_booking_overlap_invariant() -> None:
    bookings = Base.metadata.tables["bookings"]

    assert "no_double_booking" in {
        constraint.name for constraint in bookings.constraints
    }
