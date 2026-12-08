"""Routes for Track Board projects."""

from typing import Annotated

from fastapi import APIRouter, Depends, status

from app.dependencies import DatabaseSession, require_manager
from app.models import Project, User
from app.schemas.project import ProjectCreate, ProjectResponse


router = APIRouter(prefix="/projects", tags=["projects"])


@router.post("", response_model=ProjectResponse, status_code=status.HTTP_201_CREATED)
async def create_project(
    payload: ProjectCreate,
    manager: Annotated[User, Depends(require_manager)],
    session: DatabaseSession,
) -> Project:
    """Create a project owned by the signed-in Manager."""
    project = Project(name=payload.name, created_by_id=manager.id)
    session.add(project)
    await session.commit()
    return project
