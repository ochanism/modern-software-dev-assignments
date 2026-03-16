"""Task 3: Tests for Tag model with many-to-many Note relationship."""


def _create_tag(client, name="work", color="#3b82f6"):
    r = client.post("/tags/", json={"name": name, "color": color})
    assert r.status_code == 201, r.text
    return r.json()


def _create_note(client, title="Test Note", content="Some content"):
    r = client.post("/notes/", json={"title": title, "content": content})
    assert r.status_code == 201, r.text
    return r.json()


class TestTagCRUD:
    def test_create_tag(self, client):
        tag = _create_tag(client)
        assert tag["name"] == "work"
        assert tag["color"] == "#3b82f6"
        assert "id" in tag
        assert "created_at" in tag

    def test_create_tag_without_color(self, client):
        r = client.post("/tags/", json={"name": "minimal"})
        assert r.status_code == 201
        assert r.json()["color"] is None

    def test_list_tags(self, client):
        _create_tag(client, "tag-a")
        _create_tag(client, "tag-b")
        r = client.get("/tags/")
        assert r.status_code == 200
        assert len(r.json()) >= 2

    def test_get_tag(self, client):
        tag = _create_tag(client)
        r = client.get(f"/tags/{tag['id']}")
        assert r.status_code == 200
        assert r.json()["name"] == "work"

    def test_get_tag_not_found(self, client):
        r = client.get("/tags/9999")
        assert r.status_code == 404

    def test_patch_tag(self, client):
        tag = _create_tag(client)
        r = client.patch(f"/tags/{tag['id']}", json={"name": "updated", "color": "#000000"})
        assert r.status_code == 200
        assert r.json()["name"] == "updated"
        assert r.json()["color"] == "#000000"

    def test_patch_tag_not_found(self, client):
        r = client.patch("/tags/9999", json={"name": "nope"})
        assert r.status_code == 404

    def test_delete_tag(self, client):
        tag = _create_tag(client)
        r = client.delete(f"/tags/{tag['id']}")
        assert r.status_code == 204

        r = client.get(f"/tags/{tag['id']}")
        assert r.status_code == 404

    def test_delete_tag_not_found(self, client):
        r = client.delete("/tags/9999")
        assert r.status_code == 404


class TestTagUniqueness:
    def test_duplicate_name_returns_409(self, client):
        _create_tag(client, "unique-tag")
        r = client.post("/tags/", json={"name": "unique-tag"})
        assert r.status_code == 409
        assert "already exists" in r.json()["detail"]

    def test_patch_to_duplicate_name_returns_409(self, client):
        _create_tag(client, "tag-one")
        tag2 = _create_tag(client, "tag-two")
        r = client.patch(f"/tags/{tag2['id']}", json={"name": "tag-one"})
        assert r.status_code == 409


class TestNoteTagAssociation:
    def test_add_tag_to_note(self, client):
        note = _create_note(client)
        tag = _create_tag(client)

        r = client.post(f"/notes/{note['id']}/tags", json={"tag_id": tag["id"]})
        assert r.status_code == 201

        # Verify note now has the tag
        r = client.get(f"/notes/{note['id']}")
        assert r.status_code == 200
        tags = r.json()["tags"]
        assert len(tags) == 1
        assert tags[0]["name"] == "work"

    def test_add_duplicate_tag_returns_409(self, client):
        note = _create_note(client)
        tag = _create_tag(client)

        client.post(f"/notes/{note['id']}/tags", json={"tag_id": tag["id"]})
        r = client.post(f"/notes/{note['id']}/tags", json={"tag_id": tag["id"]})
        assert r.status_code == 409

    def test_add_tag_note_not_found(self, client):
        tag = _create_tag(client)
        r = client.post("/notes/9999/tags", json={"tag_id": tag["id"]})
        assert r.status_code == 404

    def test_add_tag_not_found(self, client):
        note = _create_note(client)
        r = client.post(f"/notes/{note['id']}/tags", json={"tag_id": 9999})
        assert r.status_code == 404

    def test_remove_tag_from_note(self, client):
        note = _create_note(client)
        tag = _create_tag(client)
        client.post(f"/notes/{note['id']}/tags", json={"tag_id": tag["id"]})

        r = client.delete(f"/notes/{note['id']}/tags/{tag['id']}")
        assert r.status_code == 204

        # Verify tag removed
        r = client.get(f"/notes/{note['id']}")
        assert r.json()["tags"] == []

    def test_remove_unassigned_tag_returns_404(self, client):
        note = _create_note(client)
        tag = _create_tag(client)
        r = client.delete(f"/notes/{note['id']}/tags/{tag['id']}")
        assert r.status_code == 404

    def test_multiple_tags_on_note(self, client):
        note = _create_note(client)
        tag1 = _create_tag(client, "work")
        tag2 = _create_tag(client, "urgent")

        client.post(f"/notes/{note['id']}/tags", json={"tag_id": tag1["id"]})
        client.post(f"/notes/{note['id']}/tags", json={"tag_id": tag2["id"]})

        r = client.get(f"/notes/{note['id']}")
        tags = r.json()["tags"]
        assert len(tags) == 2
        tag_names = {t["name"] for t in tags}
        assert tag_names == {"work", "urgent"}


class TestGetNotesByTag:
    def test_get_notes_by_tag(self, client):
        note1 = _create_note(client, "Note A", "content A")
        note2 = _create_note(client, "Note B", "content B")
        tag = _create_tag(client)

        client.post(f"/notes/{note1['id']}/tags", json={"tag_id": tag["id"]})
        client.post(f"/notes/{note2['id']}/tags", json={"tag_id": tag["id"]})

        r = client.get(f"/tags/{tag['id']}/notes")
        assert r.status_code == 200
        notes = r.json()
        assert len(notes) == 2
        titles = {n["title"] for n in notes}
        assert titles == {"Note A", "Note B"}

    def test_get_notes_by_tag_empty(self, client):
        tag = _create_tag(client)
        r = client.get(f"/tags/{tag['id']}/notes")
        assert r.status_code == 200
        assert r.json() == []

    def test_get_notes_by_tag_not_found(self, client):
        r = client.get("/tags/9999/notes")
        assert r.status_code == 404


class TestNoteReadIncludesTags:
    def test_note_list_includes_tags(self, client):
        note = _create_note(client)
        tag = _create_tag(client)
        client.post(f"/notes/{note['id']}/tags", json={"tag_id": tag["id"]})

        r = client.get("/notes/")
        assert r.status_code == 200
        notes = r.json()
        tagged_note = next(n for n in notes if n["id"] == note["id"])
        assert len(tagged_note["tags"]) == 1

    def test_note_without_tags_has_empty_list(self, client):
        note = _create_note(client)
        r = client.get(f"/notes/{note['id']}")
        assert r.json()["tags"] == []
