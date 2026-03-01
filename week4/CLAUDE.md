# Developer Command Center (Week 4)

## Project Structure
- `backend/app/main.py` — FastAPI entry point (uvicorn)
- `backend/app/routers/` — API routes: `notes.py`, `action_items.py`
- `backend/app/models.py` — SQLAlchemy models: `Note`, `ActionItem`
- `backend/app/schemas.py` — Pydantic v2 request/response schemas
- `backend/app/services/` — Business logic (`extract.py`)
- `backend/app/db.py` — SQLite engine, session, seed logic
- `backend/tests/` — pytest tests with TestClient fixture
- `frontend/` — Static HTML/CSS/JS (served by FastAPI)
- `data/seed.sql` — Initial seed data

## Commands
- `make run` — Start dev server (localhost:8000)
- `make test` — Run pytest
- `make format` — black + ruff --fix
- `make lint` — ruff check
- All commands must be run from the `week4/` directory

## Workflow Rules
- IMPORTANT: Always write tests FIRST, then implement
- After any code change: `make format` → `make lint` → `make test`
- New endpoint: add schema → add route → add test → verify
- Never modify `conftest.py` unless adding new fixtures
- Never run `rm -rf` or manipulate the DB file directly

## Code Style
- SQLAlchemy 2.0: use `select()`, not `session.query()`
- Pydantic v2: use `model_validate()`, `model_config = ConfigDict(from_attributes=True)`
- Type hints on all function signatures
- Keep routers thin — business logic goes in `services/`
