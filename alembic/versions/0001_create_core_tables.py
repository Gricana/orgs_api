"""create core tables

Revision ID: 0001
Revises:
Create Date: 2026-03-25
"""

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = "0001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute("CREATE EXTENSION IF NOT EXISTS pgcrypto;")

    op.create_table(
        "buildings",
        sa.Column(
            "id",
            sa.dialects.postgresql.UUID(as_uuid=True),
            server_default=sa.text("gen_random_uuid()"),
            nullable=False,
        ),
        sa.Column("address", sa.String(length=512), nullable=False),
        sa.Column("latitude", sa.Numeric(precision=9, scale=6), nullable=False),
        sa.Column("longitude", sa.Numeric(precision=9, scale=6), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("now()")),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_buildings_lat", "buildings", ["latitude"])
    op.create_index("ix_buildings_lon", "buildings", ["longitude"])

    op.create_table(
        "organizations",
        sa.Column(
            "id",
            sa.dialects.postgresql.UUID(as_uuid=True),
            server_default=sa.text("gen_random_uuid()"),
            nullable=False,
        ),
        sa.Column("name", sa.String(length=256), nullable=False),
        sa.Column(
            "building_id",
            sa.dialects.postgresql.UUID(as_uuid=True),
            nullable=False,
        ),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("now()")),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
        ),
        sa.ForeignKeyConstraint(
            ["building_id"],
            ["buildings.id"],
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_organizations_building_id", "organizations", ["building_id"])
    op.create_index("ix_organizations_name", "organizations", ["name"])

    op.create_table(
        "organization_phones",
        sa.Column(
            "id",
            sa.dialects.postgresql.UUID(as_uuid=True),
            server_default=sa.text("gen_random_uuid()"),
            nullable=False,
        ),
        sa.Column(
            "organization_id",
            sa.dialects.postgresql.UUID(as_uuid=True),
            nullable=False,
        ),
        sa.Column("phone", sa.String(length=64), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.ForeignKeyConstraint(
            ["organization_id"],
            ["organizations.id"],
            ondelete="CASCADE",
        ),
    )
    op.create_index("ix_organization_phones_org_id", "organization_phones", ["organization_id"])

    op.create_table(
        "activities",
        sa.Column(
            "id",
            sa.dialects.postgresql.UUID(as_uuid=True),
            server_default=sa.text("gen_random_uuid()"),
            nullable=False,
        ),
        sa.Column("name", sa.String(length=256), nullable=False),
        sa.Column(
            "parent_id",
            sa.dialects.postgresql.UUID(as_uuid=True),
            nullable=True,
        ),
        sa.Column("depth", sa.Integer(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("now()")),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
        ),
        sa.ForeignKeyConstraint(
            ["parent_id"],
            ["activities.id"],
            ondelete="SET NULL",
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.CheckConstraint("depth >= 1 AND depth <= 3", name="ck_activities_depth_1_3"),
    )
    op.create_index("ix_activities_parent_id", "activities", ["parent_id"])
    # Case-insensitive lookup by name
    op.execute(
        "CREATE INDEX IF NOT EXISTS ix_activities_lower_name ON activities ((lower(name)));"
    )
    op.create_index("ix_activities_depth", "activities", ["depth"])

    op.create_table(
        "organization_activities",
        sa.Column(
            "organization_id",
            sa.dialects.postgresql.UUID(as_uuid=True),
            nullable=False,
        ),
        sa.Column(
            "activity_id",
            sa.dialects.postgresql.UUID(as_uuid=True),
            nullable=False,
        ),
        sa.PrimaryKeyConstraint("organization_id", "activity_id"),
        sa.ForeignKeyConstraint(
            ["organization_id"],
            ["organizations.id"],
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["activity_id"],
            ["activities.id"],
            ondelete="CASCADE",
        ),
    )
    op.create_index(
        "ix_organization_activities_activity_id",
        "organization_activities",
        ["activity_id"],
    )
    op.create_index(
        "ix_organization_activities_org_id",
        "organization_activities",
        ["organization_id"],
    )


def downgrade() -> None:
    op.drop_index("ix_organization_activities_org_id", table_name="organization_activities")
    op.drop_index("ix_organization_activities_activity_id", table_name="organization_activities")
    op.drop_table("organization_activities")
    op.drop_index("ix_activities_depth", table_name="activities")
    op.execute("DROP INDEX IF EXISTS ix_activities_lower_name;")
    op.drop_index("ix_activities_parent_id", table_name="activities")
    op.drop_table("activities")
    op.drop_index("ix_organization_phones_org_id", table_name="organization_phones")
    op.drop_table("organization_phones")
    op.drop_index("ix_organizations_name", table_name="organizations")
    op.drop_index("ix_organizations_building_id", table_name="organizations")
    op.drop_table("organizations")
    op.drop_index("ix_buildings_lon", table_name="buildings")
    op.drop_index("ix_buildings_lat", table_name="buildings")
    op.drop_table("buildings")

