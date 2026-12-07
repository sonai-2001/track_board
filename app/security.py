"""Helpers for password verification and JWTs."""

import os
from datetime import UTC, datetime, timedelta

import jwt
from pwdlib import PasswordHash


JWT_ALGORITHM = "HS256"
ACCESS_TOKEN_LIFETIME = timedelta(minutes=30)
password_hasher = PasswordHash.recommended()


def hash_password(plain_password: str) -> str:
    """Create a one-way Argon2 hash for a plain-text password."""
    return password_hasher.hash(plain_password)


def verify_password(plain_password: str, stored_hash: str) -> bool:
    """Check whether an entered password matches the stored Argon2 hash."""
    return password_hasher.verify(plain_password, stored_hash)


def get_jwt_secret_key() -> str:
    """Read the signing key from the API process environment."""
    secret_key = os.getenv("JWT_SECRET_KEY", "")
    if len(secret_key.strip().encode("utf-8")) < 32:
        raise RuntimeError("Set JWT_SECRET_KEY to a random key of at least 32 bytes.")
    return secret_key


def create_access_token(user_id: int) -> str:
    """Sign an access token for a Track Board user."""
    claims = {
        "sub": str(user_id),
        "exp": datetime.now(UTC) + ACCESS_TOKEN_LIFETIME,
    }
    return jwt.encode(claims, get_jwt_secret_key(), algorithm=JWT_ALGORITHM)


def get_access_token_user_id(token: str) -> int:
    """Verify the signature and expiry, then read the user ID."""
    claims = jwt.decode(
        token,
        get_jwt_secret_key(),
        algorithms=[JWT_ALGORITHM],
        options={"require": ["sub", "exp"]},
    )
    user_id = int(claims["sub"])
    # The users.id column is a PostgreSQL INTEGER.
    if not 1 <= user_id <= 2_147_483_647:
        raise jwt.InvalidTokenError("Invalid user ID")
    return user_id
