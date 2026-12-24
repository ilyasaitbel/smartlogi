from sqlalchemy import func, select
from sqlalchemy.orm import Session

from .models import RoleUtilisateur, Utilisateur


class UtilisateurRepository:
    def __init__(self, db: Session):
        self.db = db

    def add(self, utilisateur: Utilisateur) -> Utilisateur:
        self.db.add(utilisateur)
        return utilisateur

    def get_by_id(self, utilisateur_id: int) -> Utilisateur | None:
        return self.db.get(Utilisateur, utilisateur_id)

    def get_by_email(self, email: str) -> Utilisateur | None:
        query = select(Utilisateur).where(Utilisateur.email == email.strip().lower())
        return self.db.scalar(query)

    def get_by_livreur(self, livreur_id: int) -> Utilisateur | None:
        return self.db.scalar(select(Utilisateur).where(Utilisateur.id_livreur == livreur_id))

    def get_by_client(self, client_id: int) -> Utilisateur | None:
        return self.db.scalar(select(Utilisateur).where(Utilisateur.id_client_expediteur == client_id))

    def list(self, page: int, size: int, role: RoleUtilisateur | None = None):
        query = select(Utilisateur)
        if role is not None:
            query = query.where(Utilisateur.role == role)
        total = self.db.scalar(select(func.count()).select_from(query.subquery()))
        items = self.db.scalars(
            query.order_by(Utilisateur.id).offset((page - 1) * size).limit(size)
        ).all()
        return items, total

    def delete(self, utilisateur: Utilisateur) -> None:
        self.db.delete(utilisateur)
