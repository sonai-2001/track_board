"""Password-security helpers."""

from pwdlib import PasswordHash


password_hasher = PasswordHash.recommended()


def hash_password(plain_password: str) -> str:
    """Create a one-way Argon2 hash for a plain-text password."""
    return password_hasher.hash(plain_password)


def verify_password(plain_password: str, stored_hash: str) -> bool:
    """Check whether an entered password matches the stored Argon2 hash."""
    return password_hasher.verify(plain_password, stored_hash)
