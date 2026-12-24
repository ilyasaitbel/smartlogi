from sqlalchemy import Integer, String, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.core.database import Base


class Livreur(Base):
    __tablename__ = "livreurs"

    compte = relationship("Utilisateur", uselist=False, passive_deletes="all")

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    nom: Mapped[str] = mapped_column(String(100), nullable=False)
    prenom: Mapped[str] = mapped_column(String(100), nullable=False)
    telephone: Mapped[str] = mapped_column(String(20), nullable=False)
    vehicule: Mapped[str] = mapped_column(String(100), nullable=False)
    id_zone: Mapped[int] = mapped_column(
        ForeignKey("zones.id"), nullable=False, index=True
    )
