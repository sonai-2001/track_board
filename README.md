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

## Lesson 3: user registration

Lesson 3 adds one endpoint:

```http
POST /auth/register
```

Example request:

```json
{
  "email": "developer@example.com",
  "password": "a-long-development-password"
}
```

The request passes through four layers:

```text
UserRegister schema
    -> auth router
    -> SQLAlchemy session and User model
    -> PostgreSQL users table
```

`app/schemas/user.py` defines what the client may send and what the API may return. `app/security.py` turns the plain password into a one-way Argon2 hash. `app/routers/auth.py` checks for an existing email, creates the user, and commits the transaction.

The successful HTTP 201 response intentionally excludes both `password` and `password_hash`:

```json
{
  "id": 1,
  "email": "developer@example.com",
  "role": "developer",
  "is_active": true,
  "created_at": "2026-12-04T00:00:00Z"
}
```

Current validation and error behavior:

- invalid email, password shorter than 8 characters, or unsupported role -> HTTP 422,
- existing email -> HTTP 409,
- valid registration -> HTTP 201.

Public registration assigns the `developer` role on the server. Older clients can still send `"role": "developer"`. A request for `"role": "manager"` returns HTTP 422.

Run the focused registration test with:

```bash
docker compose exec api pytest -q
```

The test registers a temporary user, checks the safe response, rejects a duplicate and an invalid role, verifies the stored Argon2 hash, and deletes the temporary row.

### Lesson 3 checkpoint

Make sure you can explain:

- why the SQLAlchemy model and Pydantic schemas have different responsibilities,
- why the request schema contains a password but the response schema does not,
- how `Depends(get_database_session)` keeps the session open for one request,
- why hashing is different from encryption,
- why both a pre-insert duplicate check and an `IntegrityError` handler exist.

Lesson 4 will add password verification, login, JWT creation, and Bearer-token validation. Projects and tickets remain out of scope until authentication works.

## Lesson 5: create a local Manager account

From the project terminal with Docker Compose running, use a new email address:

```bash
docker compose exec api python -m app.create_manager manager@example.com
```

The command prompts for the password twice with typing hidden. It creates a Manager using the same email validation and Argon2 hashing as public signup. If the email is already registered, the command rejects it and preserves that account.

Log in at `POST /auth/login` and use the resulting token on `GET /auth/manager-check` to verify the role.

# track_board
