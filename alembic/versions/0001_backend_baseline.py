"""Create the Falcoon schema and enforce tenant isolation."""

from collections.abc import Sequence
from pathlib import Path

from alembic import op

revision: str = "0001_backend_baseline"
down_revision: str | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def _statements(filename: str) -> list[str]:
    sql = Path(__file__).with_name(filename).read_text(encoding="utf-8")
    return [
        statement.strip().rstrip(";")
        for statement in sql.split(";\n\n")
        if statement.strip()
    ]


def upgrade() -> None:
    for statement in _statements("0001_backend_baseline.sql"):
        op.execute(statement)


def downgrade() -> None:
    for statement in _statements("0001_backend_baseline.down.sql"):
        op.execute(statement)
