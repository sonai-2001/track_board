"""Verify ownership, eligibility, and duplicate handling for project membership."""

from asyncio import gather
from uuid import uuid4

import httpx
import pytest
from sqlalchemy import delete, select, update

from app.create_manager import create_manager
from app.database import AsyncSessionFactory
from app.models import Project, ProjectMember, User
from app.schemas.user import NewAccountCredentials


@pytest.mark.asyncio(loop_scope="session")
async def test_project_creator_can_add_active_developer_once() -> None:
    suffix = uuid4().hex
    owner = f"member-owner-{suffix}@example.com"
    other_manager = f"member-manager-{suffix}@example.com"
    developer = f"member-developer-{suffix}@example.com"
    emails = [owner, other_manager, developer]
    password = "test-membership-password"
    user_ids = select(User.id).where(User.email.in_(emails))
    project_ids = select(Project.id).where(Project.created_by_id.in_(user_ids))

    try:
        for email in (owner, other_manager):
            assert await create_manager(
                NewAccountCredentials(email=email, password=password)
            )

        async with httpx.AsyncClient(base_url="http://127.0.0.1:8000") as client:
            signup = await client.post(
                "/auth/register", json={"email": developer, "password": password}
            )
            assert signup.status_code == 201
            developer_id = signup.json()["id"]
            auth = {}
            for email in emails:
                login = await client.post(
                    "/auth/login", json={"email": email, "password": password}
                )
                assert login.status_code == 200
                auth[email] = {"Authorization": f"Bearer {login.json()['access_token']}"}

            project = await client.post(
                "/projects", json={"name": "Membership demo"}, headers=auth[owner]
            )
            assert project.status_code == 201
            project_id = project.json()["id"]
            membership_url = f"/projects/{project_id}/members"
            payload = {"user_id": developer_id}

            assert (await client.post(membership_url, json=payload)).status_code == 401
            for email in (other_manager, developer):
                denied = await client.post(
                    membership_url, json=payload, headers=auth[email]
                )
                assert denied.status_code == 403

            wrong_role = await client.post(
                membership_url,
                json={"user_id": project.json()["created_by_id"]},
                headers=auth[owner],
            )
            assert wrong_role.status_code == 400

            replies = await gather(
                client.post(membership_url, json=payload, headers=auth[owner]),
                client.post(membership_url, json=payload, headers=auth[owner]),
            )
            assert sorted(reply.status_code for reply in replies) == [201, 409]
            created = next(reply for reply in replies if reply.status_code == 201)
            assert created.json() == {"project_id": project_id, "user_id": developer_id}

            async with AsyncSessionFactory.begin() as session:
                assert await session.get(ProjectMember, (project_id, developer_id)) is not None
                await session.execute(
                    update(User).where(User.id == developer_id).values(is_active=False)
                )

            ineligible = await client.post(
                membership_url, json=payload, headers=auth[owner]
            )
            assert ineligible.status_code == 400
    finally:
        async with AsyncSessionFactory.begin() as session:
            await session.execute(
                delete(ProjectMember).where(ProjectMember.project_id.in_(project_ids))
            )
            await session.execute(delete(Project).where(Project.id.in_(project_ids)))
            await session.execute(delete(User).where(User.email.in_(emails)))
