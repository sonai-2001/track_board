"""Small starting point for learning FastAPI and PostgreSQL."""

from fastapi import FastAPI, HTTPException, status
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from app.database import engine
from app.routers.auth import router as auth_router
from app.routers.projects import router as projects_router


app = FastAPI(
    title="Track Board API",
    description="Phase 1 learning project: project and task management with AI.",
    version="0.1.0",
)

app.include_router(auth_router)
app.include_router(projects_router)


@app.get("/")
async def read_root() -> dict[str, str]:
    """Return a simple response so we know the API process is running."""
    return {"message": "Track Board API is running"}


@app.get("/health")
async def read_health() -> dict[str, str]:
    """Check FastAPI without depending on any other service."""
    return {"status": "ok"}


@app.get("/health/db")
async def read_database_health() -> dict[str, str | int]:
    """Borrow one pooled connection and run the smallest useful SQL query."""
    try:
        async with engine.connect() as connection:
            query_result = await connection.scalar(text("SELECT 1"))
    except (OSError, SQLAlchemyError) as error:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Database is unavailable",
        ) from error

    return {
        "status": "ok",
        "database": "connected",
        "query_result": query_result,
    }
