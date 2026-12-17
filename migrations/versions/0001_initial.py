"""initial schema

Revision ID: 0001
"""

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects.postgresql import ARRAY, JSONB

revision = "0001"
down_revision = None

Json = sa.JSON().with_variant(JSONB(), "postgresql")
StrList = sa.JSON().with_variant(ARRAY(sa.String()), "postgresql")


def upgrade() -> None:
    op.create_table(
        "users",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column("cognito_sub", sa.String(64), nullable=False, unique=True),
        sa.Column("birth_year", sa.Integer()),
        sa.Column("consent_rescore", sa.Boolean(), nullable=False),
        sa.Column("consent_training", sa.Boolean(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_table(
        "attempts",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column("user_id", sa.Uuid(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("station", sa.String(16), nullable=False),
        sa.Column("valid_reps", sa.Integer(), nullable=False),
        sa.Column("no_counts", sa.Integer(), nullable=False),
        sa.Column("unclear_reps", sa.Integer(), nullable=False),
        sa.Column("station_points", sa.Integer()),
        sa.Column("camera_angle", sa.String(16)),
        sa.Column("model_versions", Json, nullable=False),
        sa.Column("source", sa.String(16), nullable=False),
        sa.Column("started_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_attempts_user_started", "attempts", ["user_id", "started_at"])
    op.create_table(
        "reps",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column("attempt_id", sa.Uuid(), sa.ForeignKey("attempts.id", ondelete="CASCADE"), nullable=False),
        sa.Column("rep_no", sa.Integer(), nullable=False),
        sa.Column("result", sa.String(16), nullable=False),
        sa.Column("reasons", StrList, nullable=False),
        sa.Column("measurements", Json, nullable=False),
        sa.Column("judge", sa.String(16), nullable=False),
        sa.Column("shadow_result", Json),
        sa.Column("start_ms", sa.Integer(), nullable=False),
        sa.Column("end_ms", sa.Integer(), nullable=False),
    )
    op.create_table(
        "clips",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column(
            "attempt_id",
            sa.Uuid(),
            sa.ForeignKey("attempts.id", ondelete="CASCADE"),
            nullable=False,
            unique=True,
        ),
        sa.Column("s3_key", sa.String(256), nullable=False),
        sa.Column("status", sa.String(16), nullable=False),
        sa.Column("expires_at", sa.DateTime(timezone=True)),
    )


def downgrade() -> None:
    for table in ("clips", "reps", "attempts", "users"):
        op.drop_table(table)
