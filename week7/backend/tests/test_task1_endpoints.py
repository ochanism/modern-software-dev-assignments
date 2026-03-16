"""Task 1: Tests for DELETE endpoints and input validation."""


class TestDeleteNote:
    def test_delete_note_success(self, client):
        r = client.post("/notes/", json={"title": "To Delete", "content": "bye"})
        assert r.status_code == 201
        note_id = r.json()["id"]

        r = client.delete(f"/notes/{note_id}")
        assert r.status_code == 204

        r = client.get(f"/notes/{note_id}")
        assert r.status_code == 404

    def test_delete_note_not_found(self, client):
        r = client.delete("/notes/9999")
        assert r.status_code == 404
        assert r.json()["detail"] == "Note not found"


class TestDeleteActionItem:
    def test_delete_action_item_success(self, client):
        r = client.post("/action-items/", json={"description": "To Delete"})
        assert r.status_code == 201
        item_id = r.json()["id"]

        r = client.delete(f"/action-items/{item_id}")
        assert r.status_code == 204

        r = client.get("/action-items/")
        items = r.json()
        assert all(i["id"] != item_id for i in items)

    def test_delete_action_item_not_found(self, client):
        r = client.delete("/action-items/9999")
        assert r.status_code == 404
        assert r.json()["detail"] == "Action item not found"


class TestNoteValidation:
    def test_create_note_empty_title(self, client):
        r = client.post("/notes/", json={"title": "", "content": "valid"})
        assert r.status_code == 422

    def test_create_note_whitespace_title(self, client):
        r = client.post("/notes/", json={"title": "   ", "content": "valid"})
        assert r.status_code == 422

    def test_create_note_title_too_long(self, client):
        r = client.post("/notes/", json={"title": "x" * 201, "content": "valid"})
        assert r.status_code == 422

    def test_create_note_title_at_max_length(self, client):
        r = client.post("/notes/", json={"title": "x" * 200, "content": "valid"})
        assert r.status_code == 201

    def test_create_note_empty_content(self, client):
        r = client.post("/notes/", json={"title": "valid", "content": ""})
        assert r.status_code == 422

    def test_create_note_whitespace_content(self, client):
        r = client.post("/notes/", json={"title": "valid", "content": "   "})
        assert r.status_code == 422

    def test_create_note_strips_whitespace(self, client):
        r = client.post("/notes/", json={"title": "  hello  ", "content": "  world  "})
        assert r.status_code == 201
        data = r.json()
        assert data["title"] == "hello"
        assert data["content"] == "world"

    def test_patch_note_empty_title(self, client):
        r = client.post("/notes/", json={"title": "Original", "content": "content"})
        note_id = r.json()["id"]

        r = client.patch(f"/notes/{note_id}", json={"title": ""})
        assert r.status_code == 422

    def test_patch_note_title_too_long(self, client):
        r = client.post("/notes/", json={"title": "Original", "content": "content"})
        note_id = r.json()["id"]

        r = client.patch(f"/notes/{note_id}", json={"title": "x" * 201})
        assert r.status_code == 422


class TestActionItemValidation:
    def test_create_action_item_empty_description(self, client):
        r = client.post("/action-items/", json={"description": ""})
        assert r.status_code == 422

    def test_create_action_item_whitespace_description(self, client):
        r = client.post("/action-items/", json={"description": "   "})
        assert r.status_code == 422

    def test_create_action_item_description_too_long(self, client):
        r = client.post("/action-items/", json={"description": "x" * 501})
        assert r.status_code == 422

    def test_create_action_item_description_at_max(self, client):
        r = client.post("/action-items/", json={"description": "x" * 500})
        assert r.status_code == 201

    def test_patch_action_item_empty_description(self, client):
        r = client.post("/action-items/", json={"description": "Original"})
        item_id = r.json()["id"]

        r = client.patch(f"/action-items/{item_id}", json={"description": ""})
        assert r.status_code == 422


class TestNoteActionItemsExtraction:
    def test_extract_from_note(self, client):
        r = client.post(
            "/notes/",
            json={
                "title": "Tasks",
                "content": "TODO: write tests\nACTION: review PR\nJust a note",
            },
        )
        note_id = r.json()["id"]

        r = client.get(f"/notes/{note_id}/action-items")
        assert r.status_code == 200
        items = r.json()
        assert "TODO: write tests" in items
        assert "ACTION: review PR" in items
        assert "Just a note" not in items

    def test_extract_from_note_no_items(self, client):
        r = client.post(
            "/notes/",
            json={"title": "Plain", "content": "Nothing actionable here"},
        )
        note_id = r.json()["id"]

        r = client.get(f"/notes/{note_id}/action-items")
        assert r.status_code == 200
        assert r.json() == []

    def test_extract_from_nonexistent_note(self, client):
        r = client.get("/notes/9999/action-items")
        assert r.status_code == 404
