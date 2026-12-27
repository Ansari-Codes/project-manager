"""enforce account-state and approval audit constraints

Revision ID: d0314e9a6f52
Revises: 7988f9470427
Create Date: 2026-12-26 08:00:00.000000

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "d0314e9a6f52"
down_revision: Union[str, Sequence[str], None] = "7988f9470427"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    bind = op.get_bind()
    invalid_users = bind.execute(
        sa.text(
            "SELECT id FROM users WHERE NOT ("
            "(status = 'pending' AND is_approved = false) OR "
            "(status IN ('active', 'suspended') AND is_approved = true)"
            ")"
        )
    ).scalars().all()

    if invalid_users:
        raise RuntimeError(
            "Cannot add account-state constraint; users have inconsistent "
            f"status/approval values: {', '.join(map(str, invalid_users))}. "
            "Repair these records explicitly before retrying the migration."
        )

    op.create_check_constraint(
        "ck_users_status_approval",
        "users",
        "(status = 'pending' AND is_approved = false) OR "
        "(status IN ('active', 'suspended') AND is_approved = true)",
    )
    op.drop_constraint(
        "users_approved_by_fkey",
        "users",
        type_="foreignkey",
    )
    op.create_foreign_key(
        "fk_users_approved_by_users",
        "users",
        "users",
        ["approved_by"],
        ["id"],
        ondelete="RESTRICT",
    )


def downgrade() -> None:
    op.drop_constraint(
        "fk_users_approved_by_users",
        "users",
        type_="foreignkey",
    )
    op.create_foreign_key(
        "users_approved_by_fkey",
        "users",
        "users",
        ["approved_by"],
        ["id"],
    )
    op.drop_constraint(
        "ck_users_status_approval",
        "users",
        type_="check",
    )
