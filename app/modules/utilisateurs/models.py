from datetime import datetime
from enum import Enum

from sqlalchemy import CheckConstraint, DateTime, Enum as SAEnum, ForeignKey, String, func
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class RoleUtilisateur(str, Enum):
    GESTIONNAIRE = "GESTIONNAIRE"
    LIVREUR = "LIVREUR"
    CLIENT = "CLIENT"


class Utilisateur(Base):
    __tablename__ = "utilisateurs"
    __table_args__ = (
        CheckConstraint("email = lower(email)", name="ck_utilisateurs_email_minuscule"),
        CheckConstraint(
            "(role = 'GESTIONNAIRE' AND id_livreur IS NULL AND id_client_expediteur IS NULL)"
            " OR (role = 'LIVREUR' AND id_livreur IS NOT NULL AND id_client_expediteur IS NULL)"
            " OR (role = 'CLIENT' AND id_livreur IS NULL AND id_client_expediteur IS NOT NULL)",
            name="ck_utilisateurs_role_fiche",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    mot_de_passe_hash: Mapped[str] = mapped_column(String(100), nullable=False)
    role: Mapped[RoleUtilisateur] = mapped_column(
        SAEnum(RoleUtilisateur, name="role_utilisateur"), nullable=False
    )
    date_creation: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    # Le compte et la fiche métier ont des cycles de vie séparés.
    id_livreur: Mapped[int | None] = mapped_column(
        ForeignKey("livreurs.id", ondelete="RESTRICT"), unique=True
    )
    id_client_expediteur: Mapped[int | None] = mapped_column(
        ForeignKey("clients_expediteurs.id", ondelete="RESTRICT"), unique=True
    )
