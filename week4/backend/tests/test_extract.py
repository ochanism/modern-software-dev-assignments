from backend.app.services.extract import extract_action_items, extract_tags


def test_extract_action_items():
    text = """
    This is a note
    - TODO: write tests
    - Ship it!
    Not actionable
    """.strip()
    items = extract_action_items(text)
    assert "TODO: write tests" in items
    assert "Ship it!" in items


def test_extract_action_items_empty():
    assert extract_action_items("") == []
    assert extract_action_items("   \n  \n  ") == []


def test_extract_action_items_no_match():
    text = "Just a regular note\nWith multiple lines\nBut no actions"
    assert extract_action_items(text) == []


# --- TestAgent: TASK #4 Tag extraction ---


def test_extract_tags_basic():
    text = "Fix the #bug in #authentication module"
    tags = extract_tags(text)
    assert "bug" in tags
    assert "authentication" in tags


def test_extract_tags_empty():
    assert extract_tags("") == []
    assert extract_tags("no tags here") == []


def test_extract_tags_duplicates():
    text = "#python is great #python rocks"
    tags = extract_tags(text)
    assert tags.count("python") == 1


def test_extract_tags_with_special_chars():
    text = "Check #my-tag and #tag_2 and #123"
    tags = extract_tags(text)
    assert "my-tag" in tags
    assert "tag_2" in tags
    assert "123" in tags
