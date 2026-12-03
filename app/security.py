"""Password-security helpers."""

from pwdlib import PasswordHash


password_hasher = PasswordHash.recommended()


def hash_password(plain_password: str) -> str:
    """Create a one-way Argon2 hash for a plain-text password."""
    return password_hasher.hash(plain_password)
