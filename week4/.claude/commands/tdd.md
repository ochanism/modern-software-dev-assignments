# TDD Workflow

Implement the following feature using strict Test-Driven Development: $ARGUMENTS

Follow these steps exactly:

## Step 1 — RED: Write Failing Tests
- Analyze the feature requirement
- Identify the appropriate test file in `backend/tests/`
- Write test cases covering: happy path, edge cases, error cases
- Use the `client` fixture from `conftest.py`
- Run `make test` from `week4/` and confirm the new tests FAIL

## Step 2 — GREEN: Minimal Implementation
- Read the failing test assertions to understand expected behavior
- Update files in this order:
  1. `backend/app/schemas.py` — add/update Pydantic models if needed
  2. `backend/app/models.py` — update SQLAlchemy models if needed
  3. `backend/app/routers/` — add/update route handlers
  4. `backend/app/services/` — add business logic if needed
- Write only enough code to make tests pass
- Run `make test` from `week4/` and confirm ALL tests PASS

## Step 3 — IMPROVE: Format and Lint
- Run `make format` from `week4/`
- Run `make lint` from `week4/`
- Fix any issues found
- Run `make test` from `week4/` one final time

## Step 4 — Report
Summarize:
- Files modified/created
- Test cases added (list each)
- Final test result (pass/fail count)
