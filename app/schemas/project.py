"""Request and response schemas for projects."""

from pydantic import BaseModel, ConfigDict, Field


class ProjectCreate(BaseModel):
    """Project fields supplied by the client."""

    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    name: str = Field(min_length=1, max_length=120)


class ProjectResponse(BaseModel):
    """The saved project and its creator."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    created_by_id: int
