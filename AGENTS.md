# Track Board: Project Goal and Learning Guide

## Why this file exists

This repository is both a real application and a guided learning project. Treat the learner's understanding as part of the deliverable, not just working code.

Use this file as durable project context in every Codex chat opened from this repository. Keep the progress section current after a milestone is completed.

Before planning a new product milestone, read `docs/PHASE1_PROJECT_PLAN.md`. It is the detailed source of truth for the core MVP, the three sequential Phase 1 AI learning features, and the Phase 2/3 ideas that remain parked.

## Ultimate product goal

Build a role-based AI Project and Task Management application for two application roles:

- **Manager:** creates projects, adds developers, creates and assigns tickets, reviews submitted work, and marks work `Done` or `Review Failed` with feedback.
- **Developer:** views assigned work and moves tickets through `Todo -> In Progress -> Review`.

The Phase 1 product should provide:

1. Authentication with registration, JWT login, and role-based access control.
2. Project creation and project membership management.
3. Ticket creation, assignment, status transitions, and manager review.
4. Three AI features, added only after the non-AI backend works:
   - Generate a task description, acceptance criteria, story points, and priority from project context using a direct LLM SDK and strict Pydantic output.
   - Recommend a developer using task skills, project membership, developer skills, and current workload with LangChain LCEL.
   - Check developer submission notes against acceptance criteria and turn manager rejection notes into an actionable fix checklist.
5. A React or Next.js frontend after the backend contracts are stable enough to support it.

Phase 2 ideas such as `pgvector` RAG and Phase 3 autonomous agents or LangGraph workflows are intentionally parked until Phase 1 is complete.

## Learning goal

The learner is an experienced MERN developer who is new to Python, FastAPI, PostgreSQL, SQLAlchemy, Docker, and AI application development.

Use the project to teach these subjects gradually:

1. Python syntax, modules, packages, type annotations, async/await, exceptions, and testing.
2. Docker images, containers, Compose services, networks, ports, bind mounts, volumes, environment variables, logs, and lifecycle commands.
3. FastAPI routing, request and response models, dependency injection, validation, status codes, error handling, and generated OpenAPI documentation.
4. PostgreSQL terminology, SQL, roles, databases, tables, relationships, constraints, indexes, transactions, and the difference between database users and application users.
5. Async SQLAlchemy sessions, models, queries, relationships, and connection pooling.
6. Alembic migrations and safe schema evolution.
7. Password hashing, JWT authentication, authorization, and Manager/Developer RBAC.
8. Pydantic structured data and settings management.
9. Direct LLM SDK calls, structured AI output, prompt design, evaluation, failure handling, and cost awareness.
10. LangChain LCEL only when a multi-step AI workflow genuinely needs it.

## Teaching and implementation rules

- Work in small, runnable lessons. Do not jump to later milestones merely because they appear in the roadmap.
- At the beginning of a lesson, explain the outcome and the smallest mental model needed for it.
- Relate unfamiliar concepts to MERN, Express, Node.js, MongoDB, Mongoose, Zod, or npm when that comparison helps. Also explain where the analogy stops being accurate.
- Explain new Python syntax, Docker configuration, SQL, and commands when they first appear.
- Walk through Docker Compose migration commands one step at a time. Before running each command, show it and explain why it runs now, which container runs it, and whether it generates a file, changes the database schema, or checks the state. Afterward, explain what the result shows.
- Prefer clear, explicit code over abstractions that hide the concept currently being learned.
- After implementing a lesson, verify it, summarize the request flow, give one small hands-on exercise, and provide a short understanding checklist.
- Answer the learner's questions before advancing. Continue to the next lesson only when the learner asks to proceed.
- Keep each change scoped to the current lesson. Avoid speculative architecture and premature AI integration.
- Use Docker Compose for local services so PostgreSQL and future dependencies do not require repeated host installation.
- Update this file's progress section only after a milestone is implemented and verified.

## Technical direction

- Python 3.12
- FastAPI with async endpoints
- PostgreSQL
- Async SQLAlchemy for database access
- Alembic for migrations
- Pydantic V2 for validation, settings, and AI schemas
- Docker Compose for local development
- React or Next.js for the later frontend
- Direct LLM SDK for the first AI feature; LangChain LCEL for later multi-step AI features

Keep production and local-development concerns distinct. Start with a simple local implementation, but do not teach unsafe practices as production-ready patterns.

## Environment conventions

- `.env.example` documents variable names and safe example values.
- `.env` contains personal local values and secrets and must remain ignored by Git.
- Docker Compose must explicitly pass required variables into each container.
- Use `database:5432` when the API runs inside Compose.
- Use `localhost:<published-port>` when a process on the host connects to PostgreSQL.
- `POSTGRES_USER` is a PostgreSQL service account used by the backend. It is not a Manager or Developer application user.
- Never commit API keys, JWT secrets, or real passwords.
- Changing source code should use Uvicorn reload. Changing dependencies or the Dockerfile requires an image rebuild. Changing container environment values requires container recreation.

## Current project checkpoint

### Completed: Lesson 1 - Dockerized API and database

- Created a Python 3.12 FastAPI container and PostgreSQL 17 container.
- Added Docker networking, port publishing, source bind mount, PostgreSQL health check, and persistent database volume.
- Added `/`, `/health`, and `/health/db` endpoints.
- Verified that `/health/db` executes `SELECT 1` against PostgreSQL and returns HTTP 200.
- Added a learning-oriented `README.md` with commands and MERN comparisons.

### Completed: Lesson 2 - First relational model

- Added SQLAlchemy's async engine and session factory.
- Changed `DATABASE_URL` to the `postgresql+asyncpg://` SQLAlchemy driver form.
- Refactored `/health/db` to borrow a pooled SQLAlchemy connection.
- Added the first Track Board application model: `users`.
- Added Alembic and a reversible migration for `users`.
- Verified upgrade, downgrade, re-upgrade, constraints, migration head, and zero model/schema drift.

### Completed: Lesson 3 - User registration

- Added separate Pydantic schemas for registration input and safe user output.
- Added Argon2 password hashing with `pwdlib`; plain-text passwords are never stored.
- Used FastAPI dependency injection to provide one `AsyncSession` to the request.
- Added `POST /auth/register` with HTTP 201 success behavior.
- Added normalized email lookup, HTTP 409 duplicate handling, and database-race handling.
- Verified safe output, stored hash validity, duplicate rejection, invalid-role validation, and test-data cleanup.

### Completed: Lesson 4 - Login and JWT authentication

- Added password verification against the stored Argon2 hash.
- Supplied the JWT signing key to the API through the local environment.
- Added `POST /auth/login`, which issues a signed 30-minute token for an active user.
- Added `get_current_user` to validate Bearer tokens and check the user's current account state in PostgreSQL.
- Added `GET /auth/me` to return the signed-in user's public profile.
- Verified registration, valid and invalid login, and valid, missing, invalid, expired, and inactive-account token cases in Docker.

### Completed: Lesson 5 - Manager and Developer role guards

- Added `require_manager`, which uses `get_current_user` and checks the current database role.
- Verified the guard through `GET /auth/manager-check`: missing token returns `401`, a Developer returns `403`, and a Manager returns `200`.
- Public registration now assigns `developer` on the server. Verified that it accepts signup with the role omitted and rejects requests for `manager`.
- Added the trusted local `python -m app.create_manager` command with a hidden password prompt. Verified that a provisioned Manager can log in and pass the role guard, and that duplicate attempts preserve existing account roles and credentials.

### Completed: Lesson 6 - Project creation

- Added and applied the `projects` migration with a required `created_by_id` foreign key to `users.id`.
- Verified that the database accepts an existing creator and rejects a missing one.
- Added `POST /projects`. It validates the project name, requires a Manager, and stores the signed-in Manager's ID as the creator.
- Verified successful project creation, rejected access and invalid input, and confirmed the saved creator in PostgreSQL. All five Docker tests pass.

### Completed: Lesson 7 - Project membership

- Added and applied the `project_members` migration with foreign keys to `projects.id` and `users.id` and a composite primary key on `(project_id, user_id)`.
- Verified many-to-many links, duplicate and missing-reference rejection, and the existing Docker tests.
- Added `POST /projects/{project_id}/members`. It checks project ownership and adds active Developers.
- Verified permission and eligibility checks, saved membership, and concurrent duplicate handling. All six Docker tests pass.

### Next: Lesson 8 - Ticket creation and assignment

Start with the ticket model and migration. Then let a Manager create and assign a ticket to a Developer in the Manager's project. Ticket status changes and review are later steps.

## Current development commands

```bash
# Build and start the development stack
docker compose up --build --detach

# Check service state
docker compose ps

# Follow API logs
docker compose logs --follow api

# Open PostgreSQL's command-line client
docker compose exec database psql -U trackboard -d trackboard

# Apply all pending database migrations
docker compose exec api alembic upgrade head

# Show the current database migration
docker compose exec api alembic current

# Run focused tests
docker compose exec api pytest -q

# Stop containers while preserving database data
docker compose down

# Delete containers and database data only when a fresh reset is intentional
docker compose down --volumes
```

Interactive API documentation is available at `http://localhost:8000/docs` while the stack is running.

## Definition of done for each lesson

A lesson is complete only when:

- the new behavior works end to end,
- the narrow relevant verification passes,
- Docker development remains runnable,
- unfamiliar concepts and important syntax have been explained,
- the learner receives a small exercise or understanding check,
- this progress section is updated when the milestone changes.
