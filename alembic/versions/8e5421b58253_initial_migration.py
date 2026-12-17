"""initial migration

Revision ID: 8e5421b58253
Revises:
Create Date: 2026-12-16 22:04:52.407803
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


revision: str = '8e5421b58253'
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:

    op.create_table(
        'clients_expediteurs',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('nom', sa.String(100), nullable=False),
        sa.Column('prenom', sa.String(100), nullable=False),
        sa.Column('email', sa.String(255), nullable=False),
        sa.Column('telephone', sa.String(20), nullable=False),
        sa.Column('adresse', sa.String(255), nullable=False),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('email')
    )

    op.create_table(
        'destinataires',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('nom', sa.String(100), nullable=False),
        sa.Column('prenom', sa.String(100), nullable=False),
        sa.Column('email', sa.String(255), nullable=False),
        sa.Column('telephone', sa.String(20), nullable=False),
        sa.Column('adresse', sa.String(255), nullable=False),
        sa.PrimaryKeyConstraint('id')
    )

    op.create_table(
        'zones',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('nom', sa.String(100), nullable=False),
        sa.Column('code_postal', sa.String(10), nullable=False),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('code_postal')
    )

    op.create_table(
        'livreurs',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('nom', sa.String(100), nullable=False),
        sa.Column('prenom', sa.String(100), nullable=False),
        sa.Column('telephone', sa.String(20), nullable=False),
        sa.Column('vehicule', sa.String(100), nullable=False),
        sa.Column('id_zone', sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(['id_zone'], ['zones.id']),
        sa.PrimaryKeyConstraint('id')
    )

    op.create_table(
        'colis',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('numerosuivi', sa.String(50), nullable=False),
        sa.Column('description', sa.String(500), nullable=False),
        sa.Column('poids', sa.Numeric(10, 2), nullable=False),

        sa.Column(
            'statut',
            sa.Enum(
                'CREE', 'COLLECTE', 'EN_STOCK',
                'EN_TRANSIT', 'LIVRE',
                name='statutcolis'
            ),
            nullable=False
        ),

        sa.Column(
            'priorite',
            sa.Enum(
                'BASSE', 'NORMALE', 'HAUTE',
                name='prioritecolis'
            ),
            nullable=False
        ),

        sa.Column('villedestination', sa.String(100), nullable=False),
        sa.Column('datecreation', sa.DateTime(), nullable=False),
        sa.Column('cheminpreuvelivraison', sa.String(255), nullable=True),
        sa.Column('idclientexpediteur', sa.Integer(), nullable=False),
        sa.Column('iddestinataire', sa.Integer(), nullable=False),
        sa.Column('idzone', sa.Integer(), nullable=False),
        sa.Column('idlivreur', sa.Integer(), nullable=True),

        sa.ForeignKeyConstraint(
            ['idclientexpediteur'], ['clients_expediteurs.id']
        ),
        sa.ForeignKeyConstraint(['iddestinataire'], ['destinataires.id']),
        sa.ForeignKeyConstraint(['idlivreur'], ['livreurs.id']),
        sa.ForeignKeyConstraint(['idzone'], ['zones.id']),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('numerosuivi')
    )

    op.create_table(
        'historique_livraison',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('idcolis', sa.Integer(), nullable=False),

        sa.Column(
            'statut',
            postgresql.ENUM(
                'CREE', 'COLLECTE', 'EN_STOCK',
                'EN_TRANSIT', 'LIVRE',
                name='statutcolis',
                create_type=False
            ),
            nullable=False
        ),

        sa.Column('datechangement', sa.DateTime(), nullable=False),
        sa.Column('commentaire', sa.String(500), nullable=True),
        sa.ForeignKeyConstraint(
            ['idcolis'], ['colis.id'], ondelete='CASCADE'
        ),
        sa.PrimaryKeyConstraint('id')
    )


def downgrade() -> None:

    op.drop_table('historique_livraison')
    op.drop_table('colis')
    op.drop_table('livreurs')
    op.drop_table('zones')
    op.drop_table('destinataires')
    op.drop_table('clients_expediteurs')

    postgresql.ENUM(name='statutcolis').drop(op.get_bind())
    postgresql.ENUM(name='prioritecolis').drop(op.get_bind())