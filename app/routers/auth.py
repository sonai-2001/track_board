"""Authentication routes for Track Board application users."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Response, status
from fastapi.concurrency import run_in_threadpool
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from app.dependencies import DatabaseSession, get_current_user, require_manager
from app.models import User
from app.schemas.user import (
    MAX_PASSWORD_LENGTH,
    TokenResponse,
    UserLogin,
    UserRegister,
    UserResponse,
)
from app.security import create_access_token, hash_password, verify_password


router = APIRouter(prefix="/auth", tags=["authentication"])

# Check a fallback hash for unknown emails so they also incur a password check.
DUMMY_PASSWORD_HASH = hash_password("unused-login-placeholder")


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


@router.post("/login", response_model=TokenResponse)
async def login_user(
    credentials: UserLogin,
    session: DatabaseSession,
    response: Response,
) -> TokenResponse:
    """Verify an active user's credentials and issue an access token."""
    normalized_email = str(credentials.email).lower()
    user = await session.scalar(select(User).where(User.email == normalized_email))

    password = credentials.password.get_secret_value()
    stored_hash = DUMMY_PASSWORD_HASH if user is None else user.password_hash
    password_matches = (
        len(password) <= MAX_PASSWORD_LENGTH
        and await run_in_threadpool(verify_password, password, stored_hash)
    )

    if user is None or not password_matches or not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    response.headers["Cache-Control"] = "no-store"
    return TokenResponse(access_token=create_access_token(user.id))


@router.get("/me", response_model=UserResponse)
async def read_current_user(user: Annotated[User, Depends(get_current_user)]) -> User:
    """Return the public profile of the signed-in user."""
    return user


@router.get("/manager-check")
async def check_manager(
    manager: Annotated[User, Depends(require_manager)],
) -> dict[str, str]:
    """Demonstrate a route that requires the Manager role."""
    return {"role": manager.role}
