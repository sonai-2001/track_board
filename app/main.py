"""Small starting point for learning FastAPI and PostgreSQL."""

import os

import asyncpg
from fastapi import FastAPI, HTTPException, status


app = FastAPI(
    title="Track Board API",
    description="Phase 1 learning project: project and task management with AI.",
    version="0.1.0",
)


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
    """Open one PostgreSQL connection and run the smallest useful SQL query."""
    database_url = os.environ["DATABASE_URL"]
    connection: asyncpg.Connection | None = None

    try:
        connection = await asyncpg.connect(database_url)
        query_result = await connection.fetchval("SELECT 1")
    except (OSError, asyncpg.PostgresError) as error:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Database is unavailable",
        ) from error
    finally:
        if connection is not None:
            await connection.close()

    return {
        "status": "ok",
        "database": "connected",
        "query_result": query_result,
    }
