# Track Board

A learning-first implementation of the Phase 1 AI Project & Task Management app.

The complete MVP, AI-feature, and future-phase roadmap is documented in [`docs/PHASE1_PROJECT_PLAN.md`](docs/PHASE1_PROJECT_PLAN.md). Current learning progress and instructions for future Codex chats are maintained in [`AGENTS.md`](AGENTS.md).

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

## Lesson 2: SQLAlchemy, Alembic, and the first table

Lesson 2 adds the first relational schema without adding an API for creating users yet.

### The three responsibilities

| Component | Responsibility | MERN comparison |
| --- | --- | --- |
| SQLAlchemy model | Python representation of a database table | A Mongoose model, but for relational tables |
| SQLAlchemy session | Unit of database work used for queries and transactions | Roughly the database context used around Mongoose operations |
| Alembic migration | Versioned instructions that change the real schema | A committed, repeatable schema-change script |

The model in `app/models/user.py` describes how Python understands an application user. The migration in `alembic/versions/` is what actually creates or removes the table in PostgreSQL.

### Application user versus database user

`POSTGRES_USER=trackboard` is the service account FastAPI uses to connect to PostgreSQL. Rows in the new `users` table will represent Managers and Developers who sign in to Track Board. They are different identities.

### Apply and inspect migrations

```bash
docker compose exec api alembic upgrade head
docker compose exec api alembic current
docker compose exec database psql -U trackboard -d trackboard
```

Inside `psql`:

```sql
\d users
SELECT * FROM alembic_version;
\q
```

Alembic stores the applied revision in `alembic_version`. It uses that revision to decide which migrations still need to run.

### Reverse the migration

The first migration has both directions:

```text
upgrade   -> create users
downgrade -> drop users
```

This command returns to the empty schema:

```bash
docker compose exec api alembic downgrade base
```

That deletes the `users` table and its rows, so use it only when rollback is intentional. Reapply the migration with:

```bash
docker compose exec api alembic upgrade head
```

### Lesson 2 checkpoint

Make sure you can explain:

- why the SQLAlchemy model alone does not create a PostgreSQL table,
- why Alembic keeps versioned upgrade and downgrade functions,
- why the API URL now starts with `postgresql+asyncpg://`,
- why a SQLAlchemy session is different from a PostgreSQL database account,
- why the `users.role` constraint permits only `manager` or `developer`.

Lesson 3 will use the session factory and model to implement user registration with Pydantic schemas and password hashing. Login and JWTs will remain a later lesson.
# track_board
