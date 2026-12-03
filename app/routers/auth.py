"""Registration routes for Track Board application users."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_database_session
from app.models import User
from app.schemas import UserRegister, UserResponse
from app.security import hash_password


router = APIRouter(prefix="/auth", tags=["authentication"])

DatabaseSession = Annotated[
    AsyncSession,
    Depends(get_database_session),
]


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
)
async def register_user(
    registration: UserRegister,
    session: DatabaseSession,
) -> User:
    """Validate, hash, and persist one new application user."""
    normalized_email = str(registration.email).lower()

    existing_user = await session.scalar(
        select(User).where(User.email == normalized_email)
    )
    if existing_user is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A user with this email already exists",
        )

    user = User(
        email=normalized_email,
        password_hash=hash_password(registration.password),
        role=registration.role,
    )
    session.add(user)

    try:
        await session.commit()
    except IntegrityError as error:
        await session.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A user with this email already exists",
        ) from error

    await session.refresh(user)
    return user
