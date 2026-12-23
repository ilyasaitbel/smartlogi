"""Créer la table des comptes utilisateurs."""

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


revision = "b34c8d1f902a"
down_revision = "a24b7c0d319e"
branch_labels = None
depends_on = None


role_utilisateur = postgresql.ENUM(
    "GESTIONNAIRE", "LIVREUR", "CLIENT",
    name="role_utilisateur", create_type=False,
)


def upgrade():
    role_utilisateur.create(op.get_bind(), checkfirst=True)
    op.create_table(
        "utilisateurs",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("email", sa.String(255), nullable=False, unique=True),
        sa.Column("mot_de_passe_hash", sa.String(100), nullable=False),
        sa.Column("role", role_utilisateur, nullable=False),
        sa.Column("date_creation", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("id_livreur", sa.Integer(), sa.ForeignKey("livreurs.id", ondelete="RESTRICT"), unique=True),
        sa.Column("id_client_expediteur", sa.Integer(), sa.ForeignKey("clients_expediteurs.id", ondelete="RESTRICT"), unique=True),
        sa.CheckConstraint("email = lower(email)", name="ck_utilisateurs_email_minuscule"),
        sa.CheckConstraint(
            "(role = 'GESTIONNAIRE' AND id_livreur IS NULL AND id_client_expediteur IS NULL)"
            " OR (role = 'LIVREUR' AND id_livreur IS NOT NULL AND id_client_expediteur IS NULL)"
            " OR (role = 'CLIENT' AND id_livreur IS NULL AND id_client_expediteur IS NOT NULL)",
            name="ck_utilisateurs_role_fiche",
        ),
    )


def downgrade():
    op.drop_table("utilisateurs")
    # PostgreSQL conserve les types ENUM après la suppression d'une table.
    role_utilisateur.drop(op.get_bind(), checkfirst=True)
