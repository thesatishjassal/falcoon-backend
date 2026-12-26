"""Initialize migration history before domain tables are introduced.

Revision ID: 0001_backend_baseline
Revises:
Create Date: 2026-12-26
"""

from collections.abc import Sequence

revision: str = "0001_backend_baseline"
down_revision: str | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    pass


def downgrade() -> None:
    pass
