"""Stockage persistant des preuves pour les déploiements serverless."""
from alembic import op
import sqlalchemy as sa

revision = "c42a1e7f2d90"
down_revision = "b34c8d1f902a"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "preuves_livraison",
        sa.Column("nom", sa.String(255), primary_key=True),
        sa.Column("mime", sa.String(64), nullable=False),
        sa.Column("contenu", sa.LargeBinary(), nullable=False),
    )


def downgrade():
    op.drop_table("preuves_livraison")
