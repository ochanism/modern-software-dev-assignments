from backend.app.services.extract import extract_action_items, extract_action_items_simple


def test_extract_action_items():
    """Original test - updated to use structured return type."""
    text = """
    This is a note
    - TODO: write tests
    - ACTION: review PR
    - Ship it!
    Not actionable
    """.strip()
    items = extract_action_items(text)
    texts = [item.text for item in items]
    assert "TODO: write tests" in texts
    assert "ACTION: review PR" in texts
    assert "Ship it!" in texts


def test_extract_action_items_simple_backward_compat():
    """Legacy simple extraction returns list of strings."""
    text = """
    - TODO: write tests
    - ACTION: review PR
    - Ship it!
    Not actionable
    """.strip()
    items = extract_action_items_simple(text)
    assert isinstance(items, list)
    assert all(isinstance(i, str) for i in items)
    assert "TODO: write tests" in items
    assert "ACTION: review PR" in items
    assert "Ship it!" in items
