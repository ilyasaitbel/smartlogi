from __future__ import annotations

from datetime import datetime
from decimal import Decimal

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, Numeric, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.modules.colis.enums import PRIORITE_ENUM, STATUT_ENUM, Priorite, Statut


class Colis(Base):
    __tablename__ = "colis"
    __table_args__ = (CheckConstraint("poids > 0", name="poids_positif"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    numero_suivi: Mapped[str] = mapped_column(String(40), nullable=False, unique=True)
    description: Mapped[str] = mapped_column(String(1000), nullable=False)
    poids: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    statut: Mapped[Statut] = mapped_column(STATUT_ENUM, nullable=False, default=Statut.CREE)
    priorite: Mapped[Priorite] = mapped_column(
        PRIORITE_ENUM, nullable=False, default=Priorite.NORMALE
    )
    ville_destination: Mapped[str] = mapped_column(String(120), nullable=False)
    date_creation: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    chemin_preuve_livraison: Mapped[str | None] = mapped_column(String(500))
    id_client_expediteur: Mapped[int] = mapped_column(ForeignKey("clients.id"), nullable=False)
    id_destinataire: Mapped[int] = mapped_column(ForeignKey("destinataires.id"), nullable=False)
    id_zone: Mapped[int] = mapped_column(ForeignKey("zones.id"), nullable=False)
    id_livreur: Mapped[int | None] = mapped_column(ForeignKey("livreurs.id"))

    client: Mapped["Client"] = relationship(back_populates="colis_expedies")
    destinataire: Mapped["Destinataire"] = relationship(back_populates="colis_recus")
    zone: Mapped["Zone"] = relationship(back_populates="colis")
    livreur: Mapped["Livreur | None"] = relationship(back_populates="colis_affectes")
    historique: Mapped[list["HistoriqueColis"]] = relationship(
        back_populates="colis",
        cascade="all, delete-orphan",
        order_by="HistoriqueColis.date_changement",
    )


class HistoriqueColis(Base):
    __tablename__ = "historique_colis"

    id: Mapped[int] = mapped_column(primary_key=True)
    id_colis: Mapped[int] = mapped_column(ForeignKey("colis.id", ondelete="CASCADE"), nullable=False)
    statut: Mapped[Statut] = mapped_column(STATUT_ENUM, nullable=False)
    date_changement: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    commentaire: Mapped[str | None] = mapped_column(String(1000))

    colis: Mapped[Colis] = relationship(back_populates="historique")
