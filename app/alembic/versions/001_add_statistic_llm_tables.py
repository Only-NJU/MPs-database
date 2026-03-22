"""add site_statistic_row and llm_evaluation

Revision ID: 001
Revises:
Create Date: 2025-03-20

"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from sqlalchemy import inspect

revision: str = "001"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    bind = op.get_bind()
    insp = inspect(bind)
    names = insp.get_table_names()

    if "site_statistic_row" not in names:
        op.create_table(
            "site_statistic_row",
            sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
            sa.Column("dataset_id", sa.Integer(), sa.ForeignKey("dataset.id"), nullable=False),
            sa.Column("metric_group", sa.String(), nullable=False),
            sa.Column("category", sa.String(), nullable=False),
            sa.Column("value", sa.Float(), nullable=False),
            sa.Column("unit", sa.String(), nullable=False, server_default="ratio"),
            sa.Column("source", sa.String(), nullable=False),
            sa.Column("created_at", sa.DateTime(), server_default=sa.text("(CURRENT_TIMESTAMP)"), nullable=False),
        )
        op.create_index("ix_site_statistic_row_dataset_id", "site_statistic_row", ["dataset_id"])
        op.create_index("ix_site_statistic_row_metric_group", "site_statistic_row", ["metric_group"])
        op.create_index("ix_site_statistic_row_source", "site_statistic_row", ["source"])

    if "llm_evaluation" not in names:
        op.create_table(
            "llm_evaluation",
            sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
            sa.Column("dataset_id", sa.Integer(), sa.ForeignKey("dataset.id"), nullable=False),
            sa.Column("model", sa.String(), nullable=False),
            sa.Column("prompt_version", sa.String(), nullable=False, server_default="1"),
            sa.Column("input_summary", sa.Text(), nullable=False),
            sa.Column("result_json", sa.Text(), nullable=False),
            sa.Column("created_at", sa.DateTime(), server_default=sa.text("(CURRENT_TIMESTAMP)"), nullable=False),
        )
        op.create_index("ix_llm_evaluation_dataset_id", "llm_evaluation", ["dataset_id"])


def downgrade() -> None:
    op.drop_index("ix_llm_evaluation_dataset_id", table_name="llm_evaluation")
    op.drop_table("llm_evaluation")
    op.drop_index("ix_site_statistic_row_source", table_name="site_statistic_row")
    op.drop_index("ix_site_statistic_row_metric_group", table_name="site_statistic_row")
    op.drop_index("ix_site_statistic_row_dataset_id", table_name="site_statistic_row")
    op.drop_table("site_statistic_row")
