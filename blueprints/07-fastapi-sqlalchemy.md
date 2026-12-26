# CLAUDE.md — Python FastAPI + SQLAlchemy 2 + Pydantic v2

> Copy this file to your repository root as `CLAUDE.md` (or `AGENTS.md`). Edit the command names and folder paths to match your exact repo before committing.

## Project Scope
Typed asynchronous REST APIs built with FastAPI, Pydantic v2, SQLAlchemy 2.0 async sessions, Alembic migrations, and pytest.

## Core Commands
```bash
uvicorn app.main:app --reload
pytest -q
ruff check .
mypy app
alembic upgrade head
```

## Directory Layout
```text
app/main.py              # App factory, middleware, router mounting
app/api/v1/              # Route handlers (thin controllers)
app/schemas/             # Pydantic v2 request/response models
app/services/            # Business logic & transaction boundaries
app/models/              # SQLAlchemy 2.0 ORM models
alembic/versions/        # Reversible schema migrations
```

## Engineering Rules
- Keep route handlers thin: validate via Pydantic v2 schemas, delegate business logic to `app/services/`, return explicit response models.
- Never return raw ORM model instances directly — serialize through `response_model=...` to avoid exposing internal columns (`password_hash`, flags).
- Use `select(...)` SQLAlchemy 2.0 style and avoid N+1 queries with `selectinload` / `joinedload`.
- Add explicit indexes for foreign keys, `WHERE` filters, and `ORDER BY` sort columns inside Alembic migrations.
- Configure timeouts and connection pool sizes (`pool_pre_ping=True`, `pool_recycle=1800`).

## Common Mistakes to Avoid
- Running synchronous blocking I/O (`requests.get`, heavy CPU loops) directly inside `async def` routes stalls the entire event loop.
- Using mutable defaults (`list`, `dict`) in Pydantic models or function signatures causes cross-request data contamination.
- Catching broad `Exception` without logging stack context hides real outages behind misleading 200/400 responses.

## Security & Data Safety
- Validate JWT/session signatures, issuer, expiration, and scope claims inside FastAPI dependencies (`Depends(...)`).
- Pass explicit user/tenant ownership filters into every `UPDATE`/`DELETE` SQL statement (prevent IDOR).
- Disable `/docs` and `/redoc` or restrict them behind auth on sensitive internal admin APIs.

## Definition of Done
Run `ruff check . && mypy app && pytest -q`, test migration upgrade/downgrade against a scratch DB, and verify OpenAPI JSON validates cleanly.
- Keep diffs tightly scoped to the user's request; do not refactor unrelated files.
- Never invent test results, fake metrics, or mock data presented as live production output.
- Do not modify existing secrets, `.env` files, or unrelated lockfiles unless requested.
