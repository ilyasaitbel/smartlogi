from app.core.crud import commit
from app.core.exceptions import ConflictException
from app.core.security import create_access_token, hash_password, verify_password
from app.modules.clients.service import ClientService
from app.modules.livreurs.service import LivreurService

from .exceptions import InvalidCredentialsException, UtilisateurAlreadyExistsException, UtilisateurNotFoundException
from .mapper import to_response
from .models import RoleUtilisateur, Utilisateur
from .repository import UtilisateurRepository
from .schemas import TokenResponse, UtilisateurCreate

# Meme travail de verification lorsque l'adresse n'existe pas.
DUMMY_HASH = hash_password("identifiant-inexistant")


class AuthService:
    def __init__(self, repository: UtilisateurRepository):
        self.repository = repository

    def login(self, email: str, password: str) -> TokenResponse:
        utilisateur = self.repository.get_by_email(email)
        password_hash = utilisateur.mot_de_passe_hash if utilisateur else DUMMY_HASH

        if not verify_password(password, password_hash) or utilisateur is None:
            raise InvalidCredentialsException("Email ou mot de passe incorrect")

        token = create_access_token(utilisateur.id, utilisateur.role.value)
        return TokenResponse(access_token=token)


class UtilisateurService:
    def __init__(
        self, repository: UtilisateurRepository, clients: ClientService, livreurs: LivreurService
    ):
        self.repository = repository
        self.clients = clients
        self.livreurs = livreurs

    def create(self, data: UtilisateurCreate):
        if self.repository.get_by_email(data.email):
            raise UtilisateurAlreadyExistsException("Cet email est deja utilise.")

        # On verifie la fiche metier avant de creer un compte.
        if data.role == RoleUtilisateur.LIVREUR:
            self.livreurs.get(data.id_livreur, lock=True)
            if self.repository.get_by_livreur(data.id_livreur):
                raise UtilisateurAlreadyExistsException("Ce livreur a deja un compte.")
        elif data.role == RoleUtilisateur.CLIENT:
            self.clients.get(data.id_client_expediteur, lock=True)
            if self.repository.get_by_client(data.id_client_expediteur):
                raise UtilisateurAlreadyExistsException("Ce client a deja un compte.")

        utilisateur = self.repository.add(Utilisateur(
            email=data.email,
            mot_de_passe_hash=hash_password(data.mot_de_passe),
            role=data.role,
            id_livreur=data.id_livreur,
            id_client_expediteur=data.id_client_expediteur,
        ))
        # La contrainte SQL couvre aussi une creation concurrente.
        commit(self.repository.db, lambda: UtilisateurAlreadyExistsException("Email ou fiche deja utilise."))
        return to_response(utilisateur)

    def list(self, page: int, size: int, role: RoleUtilisateur | None = None):
        items, total = self.repository.list(page, size, role)
        return {"items": [to_response(item) for item in items], "total": total, "page": page, "size": size}

    def get(self, utilisateur_id: int) -> Utilisateur:
        utilisateur = self.repository.get_by_id(utilisateur_id)
        if utilisateur is None:
            raise UtilisateurNotFoundException("Compte introuvable.")
        return utilisateur

    def delete(self, utilisateur_id: int, gestionnaire_id: int) -> None:
        utilisateur = self.get(utilisateur_id)
        if utilisateur.id == gestionnaire_id:
            raise ConflictException("Vous ne pouvez pas supprimer votre propre compte.")

        if utilisateur.role == RoleUtilisateur.LIVREUR:
            self.livreurs.get(utilisateur.id_livreur, lock=True)
            if self.livreurs.count_colis_non_livres(utilisateur.id_livreur) > 0:
                raise ConflictException("Ce livreur a encore des colis non livres.")

        # On supprime le compte uniquement, et non la fiche du livreur ou du client.
        self.repository.delete(utilisateur)
        commit(self.repository.db, lambda: ConflictException("Suppression du compte impossible."))
