"""Esquema Inicial: Tablas Producers y Farms (Relación 1:1)

Revision ID: 001_initial_schema
Revises: 
Create Date: 2026-11-27

"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision: str = '001_initial_schema'
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # 1. Creación de la tabla producers
    op.create_table(
        'producers',
        sa.Column('id', sa.BigInteger(), sa.Identity(always=False), nullable=False),
        sa.Column('document_number', sa.String(length=20), nullable=False),
        sa.Column('full_name', sa.String(length=100), nullable=False),
        sa.Column('municipality', sa.String(length=50), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('NOW()'), nullable=False),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_producers_id'), 'producers', ['id'], unique=False)
    op.create_index(op.f('ix_producers_document_number'), 'producers', ['document_number'], unique=True)

    # 2. Creación de la tabla farms (FK UNIQUE para la relación 1:1 estricta)
    op.create_table(
        'farms',
        sa.Column('id', sa.BigInteger(), sa.Identity(always=False), nullable=False),
        sa.Column('producer_id', sa.BigInteger(), nullable=False),
        sa.Column('name', sa.String(length=100), nullable=False),
        sa.Column('geometry', postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column('area_ha', sa.Numeric(precision=10, scale=4), nullable=False),
        sa.CheckConstraint('area_ha > 0', name='chk_farms_area_ha_positive'),
        sa.CheckConstraint("jsonb_typeof(geometry) = 'object'", name='chk_farms_geometry_json_object'),
        sa.ForeignKeyConstraint(['producer_id'], ['producers.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_farms_id'), 'farms', ['id'], unique=False)
    op.create_index(op.f('ix_farms_producer_id'), 'farms', ['producer_id'], unique=True)


def downgrade() -> None:
    op.drop_index(op.f('ix_farms_producer_id'), table_name='farms')
    op.drop_index(op.f('ix_farms_id'), table_name='farms')
    op.drop_table('farms')
    op.drop_index(op.f('ix_producers_document_number'), table_name='producers')
    op.drop_index(op.f('ix_producers_id'), table_name='producers')
    op.drop_table('producers')