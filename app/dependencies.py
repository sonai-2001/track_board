"""FastAPI dependencies shared by routes."""

from typing import Annotated

import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_database_session
from app.models import User
from app.security import get_access_token_user_id


DatabaseSession = Annotated[AsyncSession, Depends(get_database_session)]
bearer_scheme = HTTPBearer(bearerFormat="JWT", auto_error=False)


async def get_current_user(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer_scheme)],
    session: DatabaseSession,
) -> User:
    """Authenticate the request and load its active user."""
    unauthorized = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid or missing access token",
        headers={"WWW-Authenticate": "Bearer"},
    )
    if credentials is None:
        raise unauthorized

    try:
        user_id = get_access_token_user_id(credentials.credentials)
    except (jwt.InvalidTokenError, ValueError, TypeError, OverflowError) as error:
        raise unauthorized from error

    user = await session.get(User, user_id)
    if user is None or not user.is_active:
        raise unauthorized

    return user


def require_manager(user: Annotated[User, Depends(get_current_user)]) -> User:
    """Allow the request only if the authenticated user is a Manager."""
    if user.role != "manager":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Manager role required",
        )

    return user
