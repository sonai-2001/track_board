"""Routes for Track Board projects."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Path, status
from sqlalchemy.dialects.postgresql import insert

from app.dependencies import DatabaseSession, require_manager
from app.models import Project, ProjectMember, User
from app.schemas.project import (
    ProjectCreate,
    ProjectMemberCreate,
    ProjectMemberResponse,
    ProjectResponse,
)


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


@router.post(
    "/{project_id}/members",
    response_model=ProjectMemberResponse,
    status_code=status.HTTP_201_CREATED,
)
async def add_project_member(
    project_id: Annotated[int, Path(gt=0, le=2_147_483_647)],
    payload: ProjectMemberCreate,
    manager: Annotated[User, Depends(require_manager)],
    session: DatabaseSession,
) -> ProjectMemberResponse:
    """Add an active Developer to a project owned by the signed-in Manager."""
    project = await session.get(Project, project_id)
    if project is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Project not found"
        )
    if project.created_by_id != manager.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only the project creator can add members",
        )

    developer = await session.get(User, payload.user_id)
    if developer is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="User not found"
        )
    if developer.role != "developer" or not developer.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Project members must be active Developers",
        )

    statement = (
        insert(ProjectMember)
        .values(project_id=project_id, user_id=developer.id)
        .on_conflict_do_nothing(
            index_elements=[ProjectMember.project_id, ProjectMember.user_id]
        )
        .returning(ProjectMember.project_id)
    )
    inserted_id = await session.scalar(statement)
    if inserted_id is None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Developer is already a project member",
        )

    await session.commit()
    return ProjectMemberResponse(project_id=project_id, user_id=developer.id)
