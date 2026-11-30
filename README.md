# Track Board

A learning-first implementation of the Phase 1 AI Project & Task Management app.

## Lesson 1: run FastAPI and PostgreSQL with Docker

This first slice intentionally does only three things:

1. starts a Python/FastAPI API,
2. starts PostgreSQL,
3. proves that the API can query PostgreSQL.

Authentication, SQLAlchemy models, migrations, projects, tickets, and AI are **not** part of this lesson. We will add them in small, working steps.

### MERN-to-Python mental map

| MERN concept | This project |
| --- | --- |
| Express | FastAPI |
| Node.js process | Python process served by Uvicorn |
| npm package list | `requirements.txt` |
| MongoDB | PostgreSQL (relational tables instead of documents) |
| Mongoose | SQLAlchemy, which we will add in the next lesson |
| Joi/Zod validation | Pydantic, built into FastAPI |
| `nodemon` | Uvicorn development server with `--reload` |

### What Docker is doing

```text
your browser / curl
        |
        | localhost:8000
        v
  FastAPI container  ---- private Docker network ---->  PostgreSQL container
                                                       localhost:5432 (optional tools)
```

The source folder is mounted into the API container, so editing a Python file reloads the server. PostgreSQL data is stored in the named `postgres_data` volume, so it survives ordinary container restarts.

### Start the development environment

Docker Desktop (or another Docker engine) must be running. From this directory:

```bash
docker compose up --build
```

The first run downloads the images and Python packages. When both services are ready, try:

```bash
curl http://localhost:8000/
curl http://localhost:8000/health
curl http://localhost:8000/health/db
```

Expected database response:

```json
{"status":"ok","database":"connected","query_result":1}
```

Open <http://localhost:8000/docs> to see FastAPI's interactive API documentation.

### Look inside PostgreSQL

Open a second terminal while the containers are running:

```bash
docker compose exec database psql -U trackboard -d trackboard
```

At the `psql` prompt, run:

```sql
SELECT 1;
SELECT current_database();
\q
```

`SELECT 1` does not read a table. It is a tiny round-trip test: FastAPI sends SQL, PostgreSQL executes it, and PostgreSQL returns a value.

### Stop or reset

Stop the containers while keeping database data:

```bash
docker compose down
```

Only when you intentionally want a completely fresh database, delete the volume too:

```bash
docker compose down --volumes
```

### Optional local configuration

The defaults work without a `.env` file. To change ports or credentials:

```bash
cp .env.example .env
```

Never commit `.env`; it can contain secrets.

## Learning checkpoint

Before Lesson 2, make sure you can explain:

- why `async def` lets FastAPI wait for database I/O without blocking other requests,
- why the API uses the hostname `database` instead of `localhost` inside Docker,
- why a Docker volume is needed for PostgreSQL data,
- the difference between `/health` and `/health/db`.

Lesson 2 will add SQLAlchemy, Alembic migrations, and the first `users` table. That is the point where we will learn how relational schemas differ from MongoDB documents.
# track_board
