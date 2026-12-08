"""Verify that projects are created by the authenticated Manager."""

from uuid import uuid4

import httpx
import pytest
from sqlalchemy import delete, select

from app.create_manager import create_manager
from app.database import AsyncSessionFactory
from app.models import Project, User
from app.schemas.user import NewAccountCredentials


@pytest.mark.asyncio(loop_scope="session")
async def test_create_project_requires_manager_and_uses_their_id() -> None:
    manager_email = f"project-manager-{uuid4().hex}@example.com"
    developer_email = f"project-developer-{uuid4().hex}@example.com"
    password = "test-project-password"
    user_ids = select(User.id).where(User.email.in_([manager_email, developer_email]))

    try:
        assert await create_manager(
            NewAccountCredentials(email=manager_email, password=password)
        )
        async with httpx.AsyncClient(base_url="http://127.0.0.1:8000") as client:
            unauthenticated = await client.post("/projects", json={"name": "Demo"})
            assert unauthenticated.status_code == 401

            developer = await client.post(
                "/auth/register", json={"email": developer_email, "password": password}
            )
            assert developer.status_code == 201

            auth = {}
            for email in (manager_email, developer_email):
                login = await client.post(
                    "/auth/login", json={"email": email, "password": password}
                )
                assert login.status_code == 200
                auth[email] = {"Authorization": f"Bearer {login.json()['access_token']}"}

            rejected = await client.post(
                "/projects", json={"name": "Demo"}, headers=auth[developer_email]
            )
            assert rejected.status_code == 403

            manager_headers = auth[manager_email]
            profile = await client.get("/auth/me", headers=manager_headers)
            assert profile.status_code == 200
            manager_id = profile.json()["id"]

            for payload in (
                {"name": "   "},
                {"name": "x" * 121},
                {"name": "Demo", "created_by_id": developer.json()["id"]},
            ):
                invalid = await client.post(
                    "/projects", json=payload, headers=manager_headers
                )
                assert invalid.status_code == 422

            created = await client.post(
                "/projects", json={"name": "  Demo project  "}, headers=manager_headers
            )
            assert created.status_code == 201
            project_id = created.json()["id"]
            assert created.json() == {
                "id": project_id,
                "name": "Demo project",
                "created_by_id": manager_id,
            }

        async with AsyncSessionFactory() as session:
            saved_projects = await session.scalars(
                select(Project).where(Project.created_by_id.in_(user_ids))
            )
            projects = saved_projects.all()
            assert len(projects) == 1
            assert projects[0].id == project_id
            assert projects[0].name == "Demo project"
            assert projects[0].created_by_id == manager_id
    finally:
        async with AsyncSessionFactory.begin() as session:
            await session.execute(
                delete(Project).where(Project.created_by_id.in_(user_ids))
            )
            await session.execute(
                delete(User).where(User.email.in_([manager_email, developer_email]))
            )
