def test_create_and_complete_action_item(client):
    payload = {"description": "Ship it"}
    r = client.post("/action-items/", json=payload)
    assert r.status_code == 201, r.text
    item = r.json()
    assert item["completed"] is False

    r = client.put(f"/action-items/{item['id']}/complete")
    assert r.status_code == 200
    done = r.json()
    assert done["completed"] is True

    r = client.get("/action-items/")
    assert r.status_code == 200
    items = r.json()
    assert len(items) == 1


# --- TestAgent: TASK #6 Validation ---


def test_create_action_item_empty_description(client):
    """POST /action-items/ with empty description should return 422."""
    r = client.post("/action-items/", json={"description": ""})
    assert r.status_code == 422


def test_create_action_item_missing_fields(client):
    """POST /action-items/ with missing fields should return 422."""
    r = client.post("/action-items/", json={})
    assert r.status_code == 422


def test_complete_action_item_not_found(client):
    """PUT /action-items/{id}/complete for nonexistent item should return 404."""
    r = client.put("/action-items/9999/complete")
    assert r.status_code == 404
