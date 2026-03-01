def test_create_and_list_notes(client):
    payload = {"title": "Test", "content": "Hello world"}
    r = client.post("/notes/", json=payload)
    assert r.status_code == 201, r.text
    data = r.json()
    assert data["title"] == "Test"

    r = client.get("/notes/")
    assert r.status_code == 200
    items = r.json()
    assert len(items) >= 1

    r = client.get("/notes/search/")
    assert r.status_code == 200

    r = client.get("/notes/search/", params={"q": "Hello"})
    assert r.status_code == 200
    items = r.json()
    assert len(items) >= 1


# --- TestAgent: TASK #5 Notes CRUD (PUT/DELETE) ---


def test_update_note(client):
    """PUT /notes/{id} should update title and content."""
    r = client.post("/notes/", json={"title": "Original", "content": "Old content"})
    assert r.status_code == 201
    note_id = r.json()["id"]

    r = client.put(f"/notes/{note_id}", json={"title": "Updated", "content": "New content"})
    assert r.status_code == 200
    data = r.json()
    assert data["title"] == "Updated"
    assert data["content"] == "New content"
    assert data["id"] == note_id


def test_update_note_partial(client):
    """PUT /notes/{id} with only title should keep existing content."""
    r = client.post("/notes/", json={"title": "Original", "content": "Keep me"})
    note_id = r.json()["id"]

    r = client.put(f"/notes/{note_id}", json={"title": "Changed"})
    assert r.status_code == 200
    data = r.json()
    assert data["title"] == "Changed"
    assert data["content"] == "Keep me"


def test_update_note_not_found(client):
    """PUT /notes/{id} for nonexistent note should return 404."""
    r = client.put("/notes/9999", json={"title": "Ghost"})
    assert r.status_code == 404


def test_delete_note(client):
    """DELETE /notes/{id} should remove the note."""
    r = client.post("/notes/", json={"title": "Doomed", "content": "Delete me"})
    note_id = r.json()["id"]

    r = client.delete(f"/notes/{note_id}")
    assert r.status_code == 204

    r = client.get(f"/notes/{note_id}")
    assert r.status_code == 404


def test_delete_note_not_found(client):
    """DELETE /notes/{id} for nonexistent note should return 404."""
    r = client.delete("/notes/9999")
    assert r.status_code == 404


# --- TestAgent: TASK #6 Validation ---


def test_create_note_empty_title(client):
    """POST /notes/ with empty title should return 422."""
    r = client.post("/notes/", json={"title": "", "content": "Some content"})
    assert r.status_code == 422


def test_create_note_missing_fields(client):
    """POST /notes/ with missing fields should return 422."""
    r = client.post("/notes/", json={})
    assert r.status_code == 422


def test_create_note_title_too_long(client):
    """POST /notes/ with title > 200 chars should return 422."""
    r = client.post("/notes/", json={"title": "x" * 201, "content": "ok"})
    assert r.status_code == 422
