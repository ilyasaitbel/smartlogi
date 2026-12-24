from sqlalchemy import Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.core.database import Base


class ClientExpediteur(Base):
    __tablename__ = "clients_expediteurs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    nom: Mapped[str] = mapped_column(String(100), nullable=False)
    prenom: Mapped[str] = mapped_column(String(100), nullable=False)
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    telephone: Mapped[str] = mapped_column(String(20), nullable=False)
    adresse: Mapped[str] = mapped_column(String(255), nullable=False)
    # Relation ORM uniquement : aucune migration supplementaire.
    compte = relationship("Utilisateur", uselist=False, passive_deletes="all")