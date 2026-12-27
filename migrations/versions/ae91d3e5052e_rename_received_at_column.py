"""rename received_at column

Revision ID: ae91d3e5052e
Revises: d9e5bd930e9b
Create Date: 2026-12-27 18:51:09.136481

"""

from collections.abc import Sequence

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "ae91d3e5052e"
down_revision: str | Sequence[str] | None = "d9e5bd930e9b"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Upgrade schema."""
    op.alter_column("raw_emails", "receieved_at", new_column_name="received_at")


def downgrade() -> None:
    """Downgrade schema."""
    op.alter_column("raw_emails", "received_at", new_column_name="receieved_at")
