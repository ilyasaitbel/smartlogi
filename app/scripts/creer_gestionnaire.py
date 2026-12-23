"""Créer un gestionnaire sans écrire le mot de passe dans le terminal."""
import argparse
from getpass import getpass

from email_validator import EmailNotValidError, validate_email
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.database import SessionLocal
from app.core.security import hash_password
# Charger les tables référencées par les clés étrangères du compte.
from app.modules.clients.models import ClientExpediteur
from app.modules.livreurs.models import Livreur
from app.modules.zones.models import Zone
from app.modules.utilisateurs.exceptions import UtilisateurAlreadyExistsException
from app.modules.utilisateurs.models import RoleUtilisateur, Utilisateur
from app.modules.utilisateurs.repository import UtilisateurRepository


def create_gestionnaire(db: Session, email: str, password: str) -> Utilisateur:
    email = validate_email(email.strip(), check_deliverability=False).normalized.lower()
    repository = UtilisateurRepository(db)
    if repository.get_by_email(email):
        raise UtilisateurAlreadyExistsException("Cet email est déjà utilisé.")

    utilisateur = Utilisateur(
        email=email,
        mot_de_passe_hash=hash_password(password),
        role=RoleUtilisateur.GESTIONNAIRE,
    )
    repository.add(utilisateur)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise UtilisateurAlreadyExistsException("Cet email est déjà utilisé.") from exc
    return utilisateur


def main():
    parser = argparse.ArgumentParser(description="Créer un compte gestionnaire")
    parser.add_argument("--email", required=True)
    args = parser.parse_args()

    password = getpass("Mot de passe : ")
    confirmation = getpass("Confirmer le mot de passe : ")
    if password != confirmation:
        parser.exit(1, "Les mots de passe ne correspondent pas.\n")

    try:
        with SessionLocal() as db:
            create_gestionnaire(db, args.email, password)
    except (ValueError, EmailNotValidError, UtilisateurAlreadyExistsException) as exc:
        parser.exit(1, f"Erreur : {exc}\n")

    print("Gestionnaire créé avec succès.")


if __name__ == "__main__":
    main()
