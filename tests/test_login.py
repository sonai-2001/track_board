"""End-to-end checks for login and JWT issuance."""

from datetime import UTC, datetime
from uuid import uuid4

import httpx
import jwt
import pytest
from sqlalchemy import delete, update

from app.database import AsyncSessionFactory
from app.models import User
from app.security import get_jwt_secret_key


@pytest.mark.asyncio(loop_scope="session")
async def test_login_issues_token_only_for_valid_active_user() -> None:
    email = f"lesson4-{uuid4().hex}@example.com"
    password = "correct-horse-battery-staple"
    login = {"email": email, "password": password}

    try:
        async with httpx.AsyncClient(base_url="http://127.0.0.1:8000") as client:
            created = await client.post(
                "/auth/register", json={**login, "role": "developer"}
            )
            assert created.status_code == 201

            logged_in = await client.post(
                "/auth/login", json={**login, "email": email.upper()}
            )
            assert logged_in.status_code == 200
            assert logged_in.headers["cache-control"] == "no-store"
            body = logged_in.json()
            assert set(body) == {"access_token", "token_type"}
            assert body["token_type"] == "bearer"
            claims = jwt.decode(
                body["access_token"],
                get_jwt_secret_key(),
                algorithms=["HS256"],
                options={"require": ["sub", "exp"]},
            )
            assert claims["sub"] == str(created.json()["id"])
            assert 28 * 60 < claims["exp"] - datetime.now(UTC).timestamp() <= 30 * 60

            wrong_password = await client.post(
                "/auth/login", json={**login, "password": "wrong-password"}
            )
            unknown_email = await client.post(
                "/auth/login", json={**login, "email": f"unknown-{email}"}
            )

            async with AsyncSessionFactory() as session:
                await session.execute(
                    update(User).where(User.email == email).values(is_active=False)
                )
                await session.commit()

            inactive_user = await client.post("/auth/login", json=login)
            for rejected in (wrong_password, unknown_email, inactive_user):
                assert rejected.status_code == 401
                assert rejected.json() == {"detail": "Invalid email or password"}
    finally:
        async with AsyncSessionFactory() as session:
            await session.execute(delete(User).where(User.email == email))
            await session.commit()
