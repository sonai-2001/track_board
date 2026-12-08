"""End-to-end checks for the user-registration lesson."""

from uuid import uuid4

import httpx
import pytest
from pwdlib import PasswordHash
from sqlalchemy import delete, select

from app.database import AsyncSessionFactory
from app.models import User


API_BASE_URL = "http://127.0.0.1:8000"


@pytest.mark.asyncio(loop_scope="session")
async def test_registration_flow() -> None:
    """Register a Developer and reject duplicates and other roles."""
    email = f"lesson3-{uuid4().hex}@example.com"
    manager_email = f"manager-{email}"
    password = "correct-horse-battery-staple"
    registration = {
        "email": email,
        "password": password,
    }

    try:
        async with httpx.AsyncClient(base_url=API_BASE_URL) as client:
            created = await client.post("/auth/register", json=registration)

            assert created.status_code == 201
            body = created.json()
            assert body["email"] == email
            assert body["role"] == "developer"
            assert body["is_active"] is True
            assert "password" not in body
            assert "password_hash" not in body

            duplicate = await client.post("/auth/register", json=registration)
            assert duplicate.status_code == 409

            manager_signup = await client.post(
                "/auth/register",
                json={**registration, "email": manager_email, "role": "manager"},
            )
            assert manager_signup.status_code == 422

            invalid_role = await client.post(
                "/auth/register",
                json={
                    **registration,
                    "email": f"invalid-{email}",
                    "role": "admin",
                },
            )
            assert invalid_role.status_code == 422

        async with AsyncSessionFactory() as session:
            stored_user = await session.scalar(
                select(User).where(User.email == email)
            )
            requested_manager = await session.scalar(
                select(User).where(User.email == manager_email)
            )

            assert stored_user is not None
            assert stored_user.role == "developer"
            assert requested_manager is None
            assert stored_user.password_hash != password
            assert PasswordHash.recommended().verify(
                password,
                stored_user.password_hash,
            )
    finally:
        async with AsyncSessionFactory() as session:
            await session.execute(
                delete(User).where(User.email.in_([email, manager_email]))
            )
            await session.commit()
