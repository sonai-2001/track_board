"""End-to-end checks for the Manager role guard."""

from uuid import uuid4

import httpx
import pytest
from sqlalchemy import delete, update

from app.database import AsyncSessionFactory
from app.models import User


@pytest.mark.asyncio(loop_scope="session")
async def test_manager_check_requires_current_manager_role() -> None:
    email = f"lesson5-{uuid4().hex}@example.com"
    credentials = {"email": email, "password": "test-role-guard-password"}
    route = "/auth/manager-check"

    try:
        async with httpx.AsyncClient(base_url="http://127.0.0.1:8000") as client:
            assert (await client.get(route)).status_code == 401

            created = await client.post(
                "/auth/register", json={**credentials, "role": "developer"}
            )
            assert created.status_code == 201
            login = await client.post("/auth/login", json=credentials)
            assert login.status_code == 200
            auth = {"Authorization": f"Bearer {login.json()['access_token']}"}

            developer_request = await client.get(route, headers=auth)
            assert developer_request.status_code == 403

            # Change only the test user's role to check that the guard uses PostgreSQL.
            async with AsyncSessionFactory() as session:
                await session.execute(
                    update(User).where(User.email == email).values(role="manager")
                )
                await session.commit()

            manager_request = await client.get(route, headers=auth)
            assert manager_request.status_code == 200
            assert manager_request.json() == {"role": "manager"}
    finally:
        async with AsyncSessionFactory() as session:
            await session.execute(delete(User).where(User.email == email))
            await session.commit()
