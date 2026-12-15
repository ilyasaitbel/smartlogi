from __future__ import annotations

from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class Livreur(Base):
    __tablename__ = "livreurs"

    id: Mapped[int] = mapped_column(primary_key=True)
    nom: Mapped[str] = mapped_column(String(120), nullable=False)
    prenom: Mapped[str] = mapped_column(String(120), nullable=False)
    telephone: Mapped[str] = mapped_column(String(30), nullable=False)
    vehicule: Mapped[str] = mapped_column(String(100), nullable=False)
    id_zone: Mapped[int] = mapped_column(ForeignKey("zones.id"), nullable=False)

    zone: Mapped["Zone"] = relationship(back_populates="livreurs")
    colis_affectes: Mapped[list["Colis"]] = relationship(back_populates="livreur")
