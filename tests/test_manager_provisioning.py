"""Verify that trusted Manager provisioning supports login."""

from uuid import uuid4

import httpx
import pytest
from sqlalchemy import delete

from app.create_manager import create_manager
from app.database import AsyncSessionFactory
from app.models import User
from app.schemas.user import NewAccountCredentials


@pytest.mark.asyncio(loop_scope="session")
async def test_create_manager_can_sign_in_and_preserves_existing_accounts() -> None:
    manager_email = f"manager-{uuid4().hex}@example.com"
    developer_email = f"developer-{uuid4().hex}@example.com"
    password = "test-provisioning-password"
    duplicate_password = "different-test-password"

    try:
        async with httpx.AsyncClient(base_url="http://127.0.0.1:8000") as client:
            developer = await client.post(
                "/auth/register", json={"email": developer_email, "password": password}
            )
            assert developer.status_code == 201
            assert not await create_manager(
                NewAccountCredentials(
                    email=developer_email.upper(), password=duplicate_password
                )
            )

            manager = NewAccountCredentials(email=manager_email, password=password)
            assert await create_manager(manager)
            assert not await create_manager(
                NewAccountCredentials(email=manager_email, password=duplicate_password)
            )

            for email, expected_status in ((manager_email, 200), (developer_email, 403)):
                login = await client.post(
                    "/auth/login", json={"email": email, "password": password}
                )
                assert login.status_code == 200
                auth = {"Authorization": f"Bearer {login.json()['access_token']}"}
                result = await client.get("/auth/manager-check", headers=auth)
                assert result.status_code == expected_status
    finally:
        async with AsyncSessionFactory.begin() as session:
            await session.execute(
                delete(User).where(User.email.in_([manager_email, developer_email]))
            )
