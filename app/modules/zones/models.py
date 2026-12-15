from __future__ import annotations

from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class Zone(Base):
    __tablename__ = "zones"

    id: Mapped[int] = mapped_column(primary_key=True)
    nom: Mapped[str] = mapped_column(String(120), nullable=False)
    code_postal: Mapped[str] = mapped_column(String(20), nullable=False, unique=True)

    livreurs: Mapped[list["Livreur"]] = relationship(back_populates="zone")
    colis: Mapped[list["Colis"]] = relationship(back_populates="zone")
