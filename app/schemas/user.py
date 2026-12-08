"""API schemas for Track Board application users."""

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, EmailStr, Field, SecretStr


UserRole = Literal["manager", "developer"]
MAX_PASSWORD_LENGTH = 128


class UserRegister(BaseModel):
    """Data a client can send to create a Developer account."""

    email: EmailStr
    password: str = Field(min_length=8, max_length=MAX_PASSWORD_LENGTH)
    role: Literal["developer"] = "developer"


class UserLogin(BaseModel):
    """Credentials submitted by an existing user."""

    email: EmailStr
    password: SecretStr


class TokenResponse(BaseModel):
    """Access token returned after a successful login."""

    access_token: str
    token_type: Literal["bearer"] = "bearer"


class UserResponse(BaseModel):
    """Safe public user data returned by the API."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    email: EmailStr
    role: UserRole
    is_active: bool
    created_at: datetime
