# API Reference

Modern Software Dev Starter (Week 4) — OpenAPI 3.1.0

## Notes

### `GET /notes/`

List all notes.

- **Response:** `200` — `NoteRead[]`

### `POST /notes/`

Create a new note.

- **Request Body:** `NoteCreate`
  | Field | Type | Required |
  |-------|------|----------|
  | title | string (1-200 chars) | yes |
  | content | string | yes |
- **Response:** `201` — `NoteRead`
- **Errors:** `422` — Validation error (empty title, title > 200 chars, missing fields)

### `GET /notes/search/?q={query}`

Search notes by title or content.

- **Query Params:** `q` (string, optional)
- **Response:** `200` — `NoteRead[]`

### `GET /notes/{note_id}`

Get a single note by ID.

- **Path Params:** `note_id` (integer)
- **Response:** `200` — `NoteRead`
- **Errors:** `404` — Note not found

### `PUT /notes/{note_id}`

Update a note. Partial updates supported (only provided fields are changed).

- **Path Params:** `note_id` (integer)
- **Request Body:** `NoteUpdate`
  | Field | Type | Required |
  |-------|------|----------|
  | title | string (1-200 chars) | no |
  | content | string | no |
- **Response:** `200` — `NoteRead`
- **Errors:** `404` — Note not found, `422` — Validation error

### `DELETE /notes/{note_id}`

Delete a note.

- **Path Params:** `note_id` (integer)
- **Response:** `204` — No content
- **Errors:** `404` — Note not found

## Action Items

### `GET /action-items/`

List all action items.

- **Response:** `200` — `ActionItemRead[]`

### `POST /action-items/`

Create a new action item.

- **Request Body:** `ActionItemCreate`
  | Field | Type | Required |
  |-------|------|----------|
  | description | string (non-empty) | yes |
- **Response:** `201` — `ActionItemRead`
- **Errors:** `422` — Validation error (empty description, missing fields)

### `PUT /action-items/{item_id}/complete`

Mark an action item as completed.

- **Path Params:** `item_id` (integer)
- **Response:** `200` — `ActionItemRead`
- **Errors:** `404` — Action item not found

## Schemas

### NoteRead

| Field | Type |
|-------|------|
| id | integer |
| title | string |
| content | string |

### ActionItemRead

| Field | Type |
|-------|------|
| id | integer |
| description | string |
| completed | boolean |

---

*Generated from OpenAPI spec. 10 endpoints documented.*
