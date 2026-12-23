from app.core.security import create_access_token, hash_password, verify_password

from .exceptions import InvalidCredentialsException
from .repository import UtilisateurRepository
from .schemas import TokenResponse

# Même travail de vérification lorsque l'adresse n'existe pas.
DUMMY_HASH = hash_password("identifiant-inexistant")


class AuthService:
    def __init__(self, repository: UtilisateurRepository):
        self.repository = repository

    def login(self, email: str, password: str) -> TokenResponse:
        utilisateur = self.repository.get_by_email(email)
        password_hash = utilisateur.mot_de_passe_hash if utilisateur else DUMMY_HASH

        # Le même message empêche de découvrir les emails enregistrés.
        if not verify_password(password, password_hash) or utilisateur is None:
            raise InvalidCredentialsException("Email ou mot de passe incorrect")

        token = create_access_token(utilisateur.id, utilisateur.role.value)
        return TokenResponse(access_token=token)
