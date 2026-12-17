from enum import Enum
from datetime import datetime
from decimal import Decimal

from sqlalchemy import String, Integer, Numeric, ForeignKey, DateTime
from sqlalchemy import Enum as SQLEnum
from sqlalchemy.orm import Mapped, mapped_column
from app.core.database import Base


class StatutColis(str, Enum):
    CREE = "CREE"
    COLLECTE = "COLLECTE"
    EN_STOCK = "EN_STOCK"
    EN_TRANSIT = "EN_TRANSIT"
    LIVRE = "LIVRE"


class PrioriteColis(str, Enum):
    BASSE = "BASSE"
    NORMALE = "NORMALE"
    HAUTE = "HAUTE"


class Colis(Base):
    __tablename__ = "colis"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)

    numerosuivi: Mapped[str] = mapped_column(String(50), unique=True)

    description: Mapped[str] = mapped_column(String(500))

    poids: Mapped[Decimal] = mapped_column(Numeric(10, 2))

    statut: Mapped[StatutColis] = mapped_column(
        SQLEnum(StatutColis), default=StatutColis.CREE
    )

    priorite: Mapped[PrioriteColis] = mapped_column(
        SQLEnum(PrioriteColis), default=PrioriteColis.NORMALE
    )

    villedestination: Mapped[str] = mapped_column(String(100))

    datecreation: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.now
    )

    cheminpreuvelivraison: Mapped[str | None] = mapped_column(
        String(255), nullable=True
    )

    idclientexpediteur: Mapped[int] = mapped_column(
        ForeignKey("clients_expediteurs.id")
    )

    iddestinataire: Mapped[int] = mapped_column(
        ForeignKey("destinataires.id")
    )

    idzone: Mapped[int] = mapped_column(
        ForeignKey("zones.id")
    )

    idlivreur: Mapped[int | None] = mapped_column(
        ForeignKey("livreurs.id"), nullable=True
    )


class HistoriqueLivraison(Base):
    __tablename__ = "historique_livraison"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)

    idcolis: Mapped[int] = mapped_column(
        ForeignKey("colis.id", ondelete="CASCADE")
    )

    statut: Mapped[StatutColis] = mapped_column(
        SQLEnum(StatutColis)
    )

    datechangement: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.now
    )

    commentaire: Mapped[str | None] = mapped_column(
        String(500), nullable=True
    )