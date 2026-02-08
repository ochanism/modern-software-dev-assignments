import os
import pytest

from ..app.services.extract import extract_action_items, extract_action_items_llm


def test_extract_bullets_and_checkboxes():
    text = """
    Notes from meeting:
    - [ ] Set up database
    * implement API extract endpoint
    1. Write tests
    Some narrative sentence.
    """.strip()

    items = extract_action_items(text)
    assert "Set up database" in items
    assert "implement API extract endpoint" in items
    assert "Write tests" in items


# ── LLM-based extraction tests ──────────────────────────────────


def test_llm_extract_bullet_list():
    """글머리 기호 목록에서 액션 아이템을 추출한다."""
    text = """
    Meeting notes:
    - Set up the database schema
    - Implement user authentication
    - Write integration tests
    """.strip()

    items = extract_action_items_llm(text)
    assert isinstance(items, list)
    assert len(items) >= 3
    matched = {kw for kw in ["database", "authentication", "test"] if any(kw in i.lower() for i in items)}
    assert len(matched) == 3, f"Expected 3 keyword matches, got {matched} from {items}"


def test_llm_extract_keyword_prefixes():
    """todo: / action: / next: 접두사가 붙은 줄에서 액션 아이템을 추출한다."""
    text = """
    todo: Refactor the payment module
    action: Review pull request #42
    next: Deploy to staging environment
    """.strip()

    items = extract_action_items_llm(text)
    assert isinstance(items, list)
    assert len(items) >= 3
    matched = {kw for kw in ["refactor", "review", "deploy"] if any(kw in i.lower() for i in items)}
    assert len(matched) == 3, f"Expected 3 keyword matches, got {matched} from {items}"


def test_llm_extract_empty_input():
    """빈 입력에 대해 빈 리스트를 반환한다."""
    items = extract_action_items_llm("")
    assert isinstance(items, list)
    assert len(items) == 0


def test_llm_extract_natural_language():
    """자연어로 기술된 할일들을 추출한다."""
    text = """
    After the meeting, John agreed to prepare the quarterly report by Friday.
    Sarah needs to contact the client about the delayed shipment.
    We should also update the project timeline to reflect the new deadlines.
    """.strip()

    items = extract_action_items_llm(text)
    assert isinstance(items, list)
    assert len(items) >= 3
    matched = {kw for kw in ["report", "client", "timeline"] if any(kw in i.lower() for i in items)}
    assert len(matched) >= 2, f"Expected at least 2 keyword matches, got {matched} from {items}"
