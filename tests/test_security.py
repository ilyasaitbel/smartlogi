from datetime import datetime, timedelta, timezone

import jwt
import pytest

from app.core.config import settings
from app.core.security import (
    create_access_token,
    decode_access_token,
    hash_password,
    verify_password,
)


def test_password_hash_and_validation():
    password = "MotDePasse2026"
    password_hash = hash_password(password)
    assert password_hash != password
    assert verify_password(password, password_hash)
    assert not verify_password("mauvais", password_hash)
    assert not verify_password("é" * 37, password_hash)
    with pytest.raises(ValueError):
        hash_password("court")
    with pytest.raises(ValueError):
        hash_password("é" * 37)


def test_jwt_claims_and_expiration():
    payload = decode_access_token(create_access_token(1, "GESTIONNAIRE"))
    assert set(payload) == {"sub", "role", "iat", "exp"}
    assert payload["sub"] == "1"
    assert payload["role"] == "GESTIONNAIRE"
    assert payload["exp"] - payload["iat"] == 60 * 60
    expired = jwt.encode(
        {"sub": "1", "exp": datetime.now(timezone.utc) - timedelta(seconds=1)},
        settings.JWT_SECRET_KEY,
        algorithm="HS256",
    )
    with pytest.raises(jwt.ExpiredSignatureError):
        decode_access_token(expired)


def test_jwt_signature_and_required_claims():
    invalid = jwt.encode(
        {"sub": "1", "exp": datetime.now(timezone.utc) + timedelta(minutes=1)},
        "different-key-for-isolated-testing-only",
        algorithm="HS256",
    )
    with pytest.raises(jwt.InvalidSignatureError):
        decode_access_token(invalid)
    missing = jwt.encode({"sub": "1"}, settings.JWT_SECRET_KEY, algorithm="HS256")
    with pytest.raises(jwt.MissingRequiredClaimError):
        decode_access_token(missing)
