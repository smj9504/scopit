"""describe what each packing line item includes

Every seeded packing line item carried the placeholder
"Xactimate VAAR8X_MAR26 - <Category>" in its includes field, which each
company sees in its line item library. seed.DEFAULT_MOVING_PRICES now holds
a written description for each code; this moves existing rows to it.

Only rows still holding the placeholder are changed, so a description a
company wrote itself is left alone. Running it again changes nothing.

Revision ID: 531999d5d6e7
Revises: f4c9a2e8b6d3
Create Date: 2026-11-26

"""
import sqlalchemy as sa

from alembic import op

# revision identifiers, used by Alembic.
revision = '531999d5d6e7'
down_revision = 'f4c9a2e8b6d3'
branch_labels = None
depends_on = None


def upgrade():
    from app.domains.tools.modules.packing.seed import DEFAULT_MOVING_PRICES

    bind = op.get_bind()
    stmt = sa.text("""
        UPDATE line_items
        SET includes = :includes
        WHERE tool_id = 'packing'
          AND code = :code
          AND includes LIKE 'Xactimate VAAR8X_MAR26%'
    """)
    updated = 0
    for row in DEFAULT_MOVING_PRICES:
        result = bind.execute(stmt, {"code": row["code"], "includes": row["includes"]})
        updated += result.rowcount or 0
    print(f"Described {updated} packing line items")


def downgrade():
    """Nothing to undo: only descriptive text changed, and no code reads it."""
