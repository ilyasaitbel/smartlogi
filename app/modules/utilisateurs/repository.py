from sqlalchemy import select
from sqlalchemy.orm import Session

from .models import Utilisateur


class UtilisateurRepository:
    def __init__(self, db: Session):
        self.db = db

    def add(self, utilisateur: Utilisateur) -> Utilisateur:
        self.db.add(utilisateur)
        return utilisateur

    def get_by_id(self, utilisateur_id: int) -> Utilisateur | None:
        return self.db.get(Utilisateur, utilisateur_id)

    def get_by_email(self, email: str) -> Utilisateur | None:
        # L'identifiant de connexion ne dépend pas des majuscules.
        query = select(Utilisateur).where(Utilisateur.email == email.strip().lower())
        return self.db.scalar(query)
