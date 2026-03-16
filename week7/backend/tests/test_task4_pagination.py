"""Task 4: Comprehensive pagination and sorting tests for notes and action items."""


def _create_notes(client, count: int) -> list[dict]:
    """Create multiple notes with sequential titles for deterministic sorting."""
    results = []
    for i in range(count):
        r = client.post("/notes/", json={"title": f"Note {i:03d}", "content": f"Content {i}"})
        assert r.status_code == 201
        results.append(r.json())
    return results


def _create_action_items(client, count: int) -> list[dict]:
    """Create multiple action items with sequential descriptions."""
    results = []
    for i in range(count):
        r = client.post("/action-items/", json={"description": f"Item {i:03d}"})
        assert r.status_code == 201
        results.append(r.json())
    return results


# ── Notes Pagination ──────────────────────────────────────────────


class TestNotesPagination:
    def test_default_pagination(self, client):
        """No params returns items sorted by -created_at (default limit 50)."""
        _create_notes(client, 3)
        r = client.get("/notes/")
        assert r.status_code == 200
        items = r.json()
        assert len(items) == 3

    def test_custom_limit(self, client):
        _create_notes(client, 10)
        r = client.get("/notes/", params={"limit": 5})
        assert r.status_code == 200
        assert len(r.json()) == 5

    def test_skip_offset(self, client):
        notes = _create_notes(client, 5)
        r = client.get("/notes/", params={"skip": 2, "sort": "id"})
        assert r.status_code == 200
        items = r.json()
        assert len(items) == 3
        assert items[0]["id"] == notes[2]["id"]

    def test_pagination_combined(self, client):
        """skip + limit work together correctly."""
        notes = _create_notes(client, 10)
        r = client.get("/notes/", params={"skip": 3, "limit": 4, "sort": "id"})
        assert r.status_code == 200
        items = r.json()
        assert len(items) == 4
        assert items[0]["id"] == notes[3]["id"]
        assert items[3]["id"] == notes[6]["id"]

    def test_skip_beyond_total_returns_empty(self, client):
        _create_notes(client, 3)
        r = client.get("/notes/", params={"skip": 100})
        assert r.status_code == 200
        assert r.json() == []

    def test_limit_one(self, client):
        _create_notes(client, 5)
        r = client.get("/notes/", params={"limit": 1})
        assert r.status_code == 200
        assert len(r.json()) == 1

    def test_limit_max_boundary(self, client):
        """limit=200 is the maximum allowed (le=200)."""
        r = client.get("/notes/", params={"limit": 200})
        assert r.status_code == 200

    def test_limit_exceeds_max_returns_422(self, client):
        """limit=201 exceeds le=200 and returns validation error."""
        r = client.get("/notes/", params={"limit": 201})
        assert r.status_code == 422


# ── Notes Sorting ─────────────────────────────────────────────────


class TestNotesSorting:
    def test_sort_by_title_asc(self, client):
        _create_notes(client, 5)
        r = client.get("/notes/", params={"sort": "title"})
        assert r.status_code == 200
        items = r.json()
        titles = [i["title"] for i in items]
        assert titles == sorted(titles)

    def test_sort_by_title_desc(self, client):
        _create_notes(client, 5)
        r = client.get("/notes/", params={"sort": "-title"})
        assert r.status_code == 200
        items = r.json()
        titles = [i["title"] for i in items]
        assert titles == sorted(titles, reverse=True)

    def test_sort_by_id_asc(self, client):
        _create_notes(client, 5)
        r = client.get("/notes/", params={"sort": "id"})
        assert r.status_code == 200
        items = r.json()
        ids = [i["id"] for i in items]
        assert ids == sorted(ids)

    def test_sort_by_id_desc(self, client):
        _create_notes(client, 5)
        r = client.get("/notes/", params={"sort": "-id"})
        assert r.status_code == 200
        items = r.json()
        ids = [i["id"] for i in items]
        assert ids == sorted(ids, reverse=True)

    def test_sort_by_created_at_asc(self, client):
        notes = _create_notes(client, 3)
        r = client.get("/notes/", params={"sort": "created_at"})
        assert r.status_code == 200
        items = r.json()
        # First created should be first
        assert items[0]["id"] == notes[0]["id"]

    def test_sort_by_updated_at_desc(self, client):
        r = client.get("/notes/", params={"sort": "-updated_at"})
        assert r.status_code == 200

    def test_sort_by_invalid_field_falls_back(self, client):
        """Invalid sort field falls back to -created_at."""
        _create_notes(client, 3)
        r = client.get("/notes/", params={"sort": "nonexistent"})
        assert r.status_code == 200
        # Should still return results (falls back to -created_at)
        assert len(r.json()) == 3


# ── Notes Search + Pagination ─────────────────────────────────────


class TestNotesSearchPagination:
    def test_search_with_pagination(self, client):
        for i in range(5):
            client.post("/notes/", json={"title": f"Alpha {i}", "content": "alpha content"})
        for i in range(5):
            client.post("/notes/", json={"title": f"Beta {i}", "content": "beta content"})

        r = client.get("/notes/", params={"q": "Alpha", "limit": 3})
        assert r.status_code == 200
        items = r.json()
        assert len(items) == 3
        assert all("Alpha" in i["title"] for i in items)

    def test_search_no_results(self, client):
        _create_notes(client, 3)
        r = client.get("/notes/", params={"q": "zzz_no_match_zzz"})
        assert r.status_code == 200
        assert r.json() == []

    def test_search_matches_content(self, client):
        client.post("/notes/", json={"title": "Generic", "content": "UniqueSearchTerm123"})
        r = client.get("/notes/", params={"q": "UniqueSearchTerm123"})
        assert r.status_code == 200
        assert len(r.json()) == 1


# ── ActionItems Pagination ────────────────────────────────────────


class TestActionItemsPagination:
    def test_default_pagination(self, client):
        _create_action_items(client, 3)
        r = client.get("/action-items/")
        assert r.status_code == 200
        assert len(r.json()) == 3

    def test_custom_limit(self, client):
        _create_action_items(client, 10)
        r = client.get("/action-items/", params={"limit": 3})
        assert r.status_code == 200
        assert len(r.json()) == 3

    def test_skip_offset(self, client):
        items = _create_action_items(client, 5)
        r = client.get("/action-items/", params={"skip": 1, "sort": "id"})
        assert r.status_code == 200
        result = r.json()
        assert len(result) == 4
        assert result[0]["id"] == items[1]["id"]

    def test_limit_exceeds_max_returns_422(self, client):
        r = client.get("/action-items/", params={"limit": 201})
        assert r.status_code == 422


# ── ActionItems Sorting ───────────────────────────────────────────


class TestActionItemsSorting:
    def test_sort_by_description_asc(self, client):
        _create_action_items(client, 5)
        r = client.get("/action-items/", params={"sort": "description"})
        assert r.status_code == 200
        items = r.json()
        descs = [i["description"] for i in items]
        assert descs == sorted(descs)

    def test_sort_by_description_desc(self, client):
        _create_action_items(client, 5)
        r = client.get("/action-items/", params={"sort": "-description"})
        assert r.status_code == 200
        items = r.json()
        descs = [i["description"] for i in items]
        assert descs == sorted(descs, reverse=True)

    def test_sort_by_created_at_asc(self, client):
        items = _create_action_items(client, 3)
        r = client.get("/action-items/", params={"sort": "created_at"})
        assert r.status_code == 200
        result = r.json()
        assert result[0]["id"] == items[0]["id"]

    def test_sort_by_invalid_field_falls_back(self, client):
        _create_action_items(client, 3)
        r = client.get("/action-items/", params={"sort": "bogus"})
        assert r.status_code == 200
        assert len(r.json()) == 3


# ── ActionItems Filter + Pagination ──────────────────────────────


class TestActionItemsFilterPagination:
    def test_filter_completed_with_limit(self, client):
        items = _create_action_items(client, 5)
        # Complete first 3
        for item in items[:3]:
            client.put(f"/action-items/{item['id']}/complete")

        r = client.get("/action-items/", params={"completed": True, "limit": 2})
        assert r.status_code == 200
        result = r.json()
        assert len(result) == 2
        assert all(i["completed"] is True for i in result)

    def test_filter_not_completed_with_sort(self, client):
        items = _create_action_items(client, 5)
        # Complete first 2
        for item in items[:2]:
            client.put(f"/action-items/{item['id']}/complete")

        r = client.get("/action-items/", params={"completed": False, "sort": "description"})
        assert r.status_code == 200
        result = r.json()
        assert len(result) == 3
        assert all(i["completed"] is False for i in result)
        descs = [i["description"] for i in result]
        assert descs == sorted(descs)

    def test_combined_filter_sort_pagination(self, client):
        """All params together: completed + sort + skip + limit."""
        items = _create_action_items(client, 8)
        # Complete items 0-4
        for item in items[:5]:
            client.put(f"/action-items/{item['id']}/complete")

        r = client.get(
            "/action-items/",
            params={"completed": True, "sort": "description", "skip": 1, "limit": 3},
        )
        assert r.status_code == 200
        result = r.json()
        assert len(result) == 3
        assert all(i["completed"] is True for i in result)

    def test_filter_completed_returns_none_when_empty(self, client):
        _create_action_items(client, 3)
        r = client.get("/action-items/", params={"completed": True})
        assert r.status_code == 200
        assert r.json() == []
