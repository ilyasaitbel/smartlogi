"""Fonctions de sécurité partagées par l'API."""
from datetime import datetime, timedelta, timezone

import bcrypt
import jwt

from app.core.config import settings


def hash_password(password: str) -> str:
    # bcrypt accepte au maximum 72 octets, pas 72 caractères.
    encoded = password.encode("utf-8")
    if len(password) < 8 or len(encoded) > 72:
        raise ValueError("Le mot de passe doit contenir au moins 8 caractères et au plus 72 octets.")
    return bcrypt.hashpw(encoded, bcrypt.gensalt()).decode("utf-8")


def verify_password(password: str, password_hash: str) -> bool:
    try:
        encoded = password.encode("utf-8")
        if len(encoded) > 72:
            return False
        return bcrypt.checkpw(encoded, password_hash.encode("utf-8"))
    except (ValueError, TypeError):
        return False


def create_access_token(utilisateur_id: int, role: str) -> str:
    now = datetime.now(timezone.utc)
    # Aucun mot de passe ni donnée personnelle dans le jeton.
    payload = {
        "sub": str(utilisateur_id),
        "role": role,
        "iat": now,
        "exp": now + timedelta(minutes=settings.JWT_EXPIRE_MINUTES),
    }
    return jwt.encode(payload, settings.JWT_SECRET_KEY, algorithm="HS256")


def decode_access_token(token: str) -> dict:
    # L'algorithme est imposé par le serveur, jamais choisi par le jeton.
    return jwt.decode(
        token,
        settings.JWT_SECRET_KEY,
        algorithms=["HS256"],
        options={"require": ["sub", "exp"]},
    )
