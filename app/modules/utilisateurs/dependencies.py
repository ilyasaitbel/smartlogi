import jwt

from fastapi import Depends, Path
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.exceptions import ForbiddenException, UnauthorizedException
from app.core.security import decode_access_token
from app.modules.clients.dependencies import get_client_service
from app.modules.clients.service import ClientService
from app.modules.livreurs.dependencies import get_livreur_service
from app.modules.livreurs.service import LivreurService

from .models import RoleUtilisateur, Utilisateur
from .repository import UtilisateurRepository
from .service import AuthService, UtilisateurService


oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login", auto_error=False)


def get_auth_service(db: Session = Depends(get_db)) -> AuthService:
    return AuthService(UtilisateurRepository(db))


def get_utilisateur_service(
    db: Session = Depends(get_db),
    clients: ClientService = Depends(get_client_service),
    livreurs: LivreurService = Depends(get_livreur_service),
) -> UtilisateurService:
    return UtilisateurService(UtilisateurRepository(db), clients, livreurs)


def get_utilisateur_connecte(
    token: str | None = Depends(oauth2_scheme),
    db: Session = Depends(get_db),
) -> Utilisateur:
    if not token:
        raise UnauthorizedException("Authentification requise.")

    try:
        payload = decode_access_token(token)
        utilisateur_id = int(payload["sub"])
        if utilisateur_id <= 0:
            raise ValueError
    except (jwt.InvalidTokenError, ValueError, KeyError, TypeError):
        raise UnauthorizedException("Jeton invalide ou expire.") from None

    # On relit le compte en base : un compte supprime perd son acces immediatement.
    utilisateur = UtilisateurRepository(db).get_by_id(utilisateur_id)
    if utilisateur is None:
        raise UnauthorizedException("Compte introuvable.")
    return utilisateur


def get_gestionnaire(
    utilisateur: Utilisateur = Depends(get_utilisateur_connecte),
) -> Utilisateur:
    if utilisateur.role != RoleUtilisateur.GESTIONNAIRE:
        raise ForbiddenException("Acces reserve au gestionnaire.")
    return utilisateur


def get_gestionnaire_ou_client(
    utilisateur: Utilisateur = Depends(get_utilisateur_connecte),
) -> Utilisateur:
    if utilisateur.role not in (RoleUtilisateur.GESTIONNAIRE, RoleUtilisateur.CLIENT):
        raise ForbiddenException("Acces reserve au gestionnaire ou au client.")
    return utilisateur


def get_livreur_proprietaire(
    livreur_id: int = Path(gt=0),
    utilisateur: Utilisateur = Depends(get_utilisateur_connecte),
) -> Utilisateur:
    # Le role et la fiche liee proviennent du compte, jamais de l'URL seule.
    if utilisateur.role != RoleUtilisateur.LIVREUR:
        raise ForbiddenException("Acces reserve au livreur.")
    if utilisateur.id_livreur != livreur_id:
        raise ForbiddenException("Vous ne pouvez acceder qu'a votre propre fiche.")
    return utilisateur


def get_client_proprietaire(
    client_id: int = Path(gt=0),
    utilisateur: Utilisateur = Depends(get_utilisateur_connecte),
) -> Utilisateur:
    if utilisateur.role != RoleUtilisateur.CLIENT:
        raise ForbiddenException("Acces reserve au client.")
    if utilisateur.id_client_expediteur != client_id:
        raise ForbiddenException("Vous ne pouvez acceder qu'a votre propre fiche.")
    return utilisateur
