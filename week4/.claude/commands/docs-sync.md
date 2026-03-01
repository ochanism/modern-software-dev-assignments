# Docs Sync

Synchronize API documentation with the actual OpenAPI spec.

## Steps

1. Start the server in the background:
   ```
   cd week4 && PYTHONPATH=. uvicorn backend.app.main:app --host 127.0.0.1 --port 8111 &
   ```
   Wait briefly for startup, then verify with a health check.

2. Fetch the current OpenAPI spec:
   ```
   curl -s http://127.0.0.1:8111/openapi.json
   ```

3. Generate `docs/API.md` with the following format:
   - Title: "# API Reference"
   - For each endpoint, create a section with:
     - Method and path
     - Description
     - Request body schema (if any)
     - Response schema
     - Status codes
   - Add a "Generated at" timestamp at the bottom

4. If `docs/API.md` already exists, compare and list what changed (added/removed/modified endpoints).

5. Stop the background server.

6. Report:
   - Number of endpoints documented
   - Changes from previous version (if any)
   - Any drift detected between docs and actual API
