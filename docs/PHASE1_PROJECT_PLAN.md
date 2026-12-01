# Track Board Phase 1 Project and Learning Plan

## Purpose

This is the repository source of truth for the planned Phase 1 MVP, the three Phase 1 AI features, and the future ideas intentionally parked until Phase 1 is complete.

The project has two equally important outcomes:

1. Build a working role-based Project and Task Management application.
2. Learn Python, FastAPI, PostgreSQL, SQLAlchemy, Pydantic, Docker, direct LLM SDK usage, and LangChain LCEL by implementing the application gradually.

`AGENTS.md` records the current lesson, progress, and teaching rules. This document records the complete product roadmap and must be consulted before planning later features.

## 1. Product overview and core workflow

Build a role-based Project and Task Management web application for collaboration between Managers and Developers, enhanced with structured Generative AI capabilities.

### Application roles

- **Manager:** creates projects, manages project membership, creates and assigns tickets, reviews submitted work, and decides whether work is complete or needs correction.
- **Developer:** works on assigned tickets, updates their status, submits work for review, and responds to review feedback.

These are application users stored in the Track Board `users` table. They are different from the PostgreSQL service account used by the backend to connect to the database.

### Core ticket lifecycle

```text
Manager creates a project and assigns a ticket
    -> Todo
    -> Developer moves it to In Progress
    -> Developer submits it for Review
    -> Manager chooses one outcome:
         - Done
         - Review Failed, with feedback returned to the Developer
```

### Planned Phase 1 technology stack

- **Backend:** FastAPI with asynchronous Python
- **Database:** PostgreSQL
- **ORM:** asynchronous SQLAlchemy
- **Validation and structured schemas:** Pydantic V2
- **Frontend:** React or Next.js
- **Local development:** Docker Compose
- **First AI integration:** direct LLM SDK calls
- **Later Phase 1 AI orchestration:** LangChain Expression Language (LCEL)

## 2. Step 1 - Core backend and API MVP

Build and verify the foundational REST API and authentication workflow before adding any AI dependency. Database schema and core entities can be designed incrementally during implementation.

### 2.1 Authentication and role-based access control

Required behavior:

- Register a Track Board application user.
- Log in and receive a JWT.
- Distinguish Manager and Developer permissions with role guards.

Planned endpoints:

```http
POST /auth/register
POST /auth/login
```

Learning focus:

- Pydantic request and response schemas
- Password hashing
- SQLAlchemy sessions and queries
- JWT creation and validation
- FastAPI dependency injection
- Authentication versus authorization
- Manager and Developer role guards

### 2.2 Project management

Required behavior:

- A Manager creates a project.
- A Manager adds Developers to a project team.

Planned endpoints:

```http
POST /projects
POST /projects/{id}/members
```

Learning focus:

- Relational modeling and foreign keys
- One-to-many and many-to-many relationships
- Ownership and membership checks
- PostgreSQL constraints and indexes
- Authorization at the resource level

### 2.3 Ticket lifecycle

Required behavior and endpoints:

```http
# Manager creates and assigns a ticket
POST /tickets

# Developer moves a ticket through Todo -> In Progress -> Review
PATCH /tickets/{id}/status

# Manager chooses Done or Review Failed and can provide feedback
POST /tickets/{id}/review
```

Learning focus:

- State-transition rules
- Validating allowed status changes
- Database transactions
- Preventing unauthorized or invalid transitions
- Review feedback and ticket history

### Step 1 completion gate

Do not begin the Phase 1 AI features until the non-AI endpoints and workflow are functional and verified.

The basic MVP is complete when:

- registration and login work,
- role restrictions are enforced,
- projects and memberships work,
- tickets can be created and assigned,
- Developers can move tickets to Review,
- Managers can mark tickets Done or Review Failed with feedback,
- the workflow has focused tests or equivalent repeatable verification.

## 3. Step 2 - Phase 1 AI features

Implement these features sequentially. The sequence is intentional: begin with a direct SDK call and strict structured output, then progress to workflows that combine AI, Python functions, and live PostgreSQL data.

## 3.1 Feature A - AI Task and Acceptance Criteria Generator

### Endpoint

```http
POST /ai/generate-task-specs
```

### Engineering and learning goal

Learn raw LLM SDK calls using a provider such as `google-genai` or `openai`, together with strict JSON schema enforcement through Pydantic.

This feature should teach:

- how an application calls an LLM directly,
- prompt inputs and model outputs,
- structured output instead of unvalidated free-form text,
- Pydantic validation for LLM responses,
- handling malformed or incomplete AI output,
- keeping provider credentials in environment variables,
- basic latency, error, and cost awareness.

### Workflow

1. A Manager supplies a brief task title and project context.
2. The LLM returns a validated object containing:
   - `description`
   - `acceptance_criteria` as a list of strings
   - `story_points` as an integer
   - `priority`
3. The frontend uses the validated response to populate the ticket-creation form.
4. The Manager reviews and edits the generated values before creating the ticket.

### Completion gate

- The response always passes the declared Pydantic schema or returns a controlled error.
- The feature does not silently accept malformed model output.
- The generated fields can be used by the ticket-creation workflow.

## 3.2 Feature B - Smart Developer Auto-Assigner

### Endpoint

```http
POST /ai/recommend-assignee
```

### Engineering and learning goal

Learn LangChain Expression Language, including:

- LCEL `|` pipe syntax
- `RunnableLambda` for combining Python and SQL work with an AI chain
- `RunnablePassthrough` for carrying values through the workflow
- multi-step orchestration using live application data

### Workflow

1. **AI analysis:** extract required technical skills and estimated complexity from the task description.
2. **Database lookup:** a Python function queries PostgreSQL for Developers who belong to the project, their skills, and their current active-ticket counts.
3. **AI recommendation:** evaluate skill fit together with live workload and return:
   - `recommended_developer_id`
   - `reason`
4. A Manager reviews the recommendation before assigning the ticket.

### Completion gate

- Only eligible project Developers are considered.
- The recommendation uses current database workload rather than prompt-only assumptions.
- The response follows a structured schema.
- The reason explains the skill and workload basis for the recommendation.

## 3.3 Feature C - Review Loop and Failure Assistant

### Endpoint

```http
POST /ai/review-assistant
```

### Engineering and learning goal

Reinforce dynamic `ChatPromptTemplate` usage and structured checklist generation with LangChain LCEL.

### Workflow A - Developer pre-review check

1. A Developer provides submission notes before moving a ticket to Review.
2. The assistant compares those notes with the ticket's original `acceptance_criteria`.
3. It identifies missing or insufficiently addressed requirements.
4. The Developer can improve the submission before requesting Manager review.

### Workflow B - Manager rejection fix list

1. A Manager chooses `Review Failed` and provides a brief rejection note.
2. The assistant converts that note into a structured, actionable `fix_checklist`.
3. The checklist is saved on the ticket and returned to the Developer.

### Completion gate

- The pre-review result is grounded in the ticket's stored acceptance criteria.
- The rejection assistant returns a structured checklist rather than general prose.
- The Manager remains responsible for the final review decision.
- The generated `fix_checklist` is saved with the ticket for the next work cycle.

## 4. Phase 1 sequence and stop conditions

Follow this order:

```text
Docker and Python/FastAPI foundation
    -> PostgreSQL, SQLAlchemy, and migrations
    -> Authentication and RBAC
    -> Projects and project membership
    -> Ticket lifecycle and Manager review
    -> Feature A: direct SDK + Pydantic
    -> Feature B: LCEL + database lookup + recommendation
    -> Feature C: LCEL + review and failure assistance
    -> Phase 1 verification and cleanup
```

Do not introduce RAG, vector search, autonomous agents, or LangGraph into Phase 1. Do not use LangChain for Feature A merely for consistency; the learning goal is to understand the direct SDK first.

## 5. Parked context for future phases

These are deliberate future learning directions, not current Phase 1 requirements.

## 5.1 Phase 2 - Retrieval-Augmented Generation

Enable `pgvector` in PostgreSQL and learn embeddings, retrieval, grounding, and citations through:

- **Project Docs / PRD Q&A:** answer questions from project documents and PRDs with citations.
- **Similar Solved Tickets Finder:** retrieve related completed (`Done`) tickets to help solve new work.

Phase 2 should begin only after Phase 1 data models and workflows produce reliable project, ticket, acceptance-criteria, review, and completion data.

## 5.2 Phase 3 - AI agents and autonomous workflows

Introduce tool-calling agents, potentially with LangGraph, to learn controlled agent workflows through:

- automated daily executive standup reports,
- detection of bottleneck tickets,
- automatic generation of subtasks.

Phase 3 should begin only after the underlying non-agent tools and workflows are reliable, testable, and permission-aware.

## 6. How this roadmap should be maintained

- `AGENTS.md` should record which lesson is complete and which lesson comes next.
- This document should retain the overall roadmap even while individual implementation details evolve.
- If an endpoint or feature scope changes intentionally, update this document and explain the reason.
- Do not mark a learning milestone complete only because code exists; verify the behavior and make sure the learner understands the core concepts.
