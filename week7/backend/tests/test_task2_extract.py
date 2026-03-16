"""Task 2: Tests for enhanced extraction logic."""

from backend.app.services.extract import ExtractedItem, extract_action_items


class TestNewPrefixes:
    def test_fixme_prefix(self):
        items = extract_action_items("FIXME: broken auth flow")
        assert len(items) == 1
        assert items[0].source_prefix == "FIXME"

    def test_hack_prefix(self):
        items = extract_action_items("HACK: workaround for timeout")
        assert len(items) == 1
        assert items[0].source_prefix == "HACK"

    def test_note_prefix(self):
        items = extract_action_items("NOTE: remember to update docs")
        assert len(items) == 1
        assert items[0].source_prefix == "NOTE"

    def test_bug_prefix(self):
        items = extract_action_items("BUG: null pointer on empty input")
        assert len(items) == 1
        assert items[0].source_prefix == "BUG"

    def test_urgent_prefix(self):
        items = extract_action_items("URGENT: deploy hotfix now")
        assert len(items) == 1
        assert items[0].source_prefix == "URGENT"

    def test_case_insensitive(self):
        items = extract_action_items("fixme: this is broken")
        assert len(items) == 1
        assert items[0].source_prefix == "FIXME"


class TestBracketPatterns:
    def test_bracket_todo(self):
        items = extract_action_items("[TODO] implement caching")
        assert len(items) == 1
        assert items[0].source_prefix == "TODO"

    def test_bracket_fixme(self):
        items = extract_action_items("[FIXME] race condition here")
        assert len(items) == 1
        assert items[0].source_prefix == "FIXME"

    def test_bracket_case_insensitive(self):
        items = extract_action_items("[todo] lower case bracket")
        assert len(items) == 1
        assert items[0].source_prefix == "TODO"


class TestAtMentionPatterns:
    def test_at_todo(self):
        items = extract_action_items("@todo add error handling")
        assert len(items) == 1
        assert items[0].source_prefix == "TODO"

    def test_at_action(self):
        items = extract_action_items("@action schedule meeting")
        assert len(items) == 1
        assert items[0].source_prefix == "ACTION"


class TestPriorityExtraction:
    def test_p1_critical(self):
        items = extract_action_items("TODO: fix security hole (P1)")
        assert items[0].priority == "critical"

    def test_p2_high(self):
        items = extract_action_items("TODO: update dependencies (P2)")
        assert items[0].priority == "high"

    def test_p3_medium(self):
        items = extract_action_items("TODO: refactor later (P3)")
        assert items[0].priority == "medium"

    def test_single_exclamation_high(self):
        items = extract_action_items("Ship it!")
        assert items[0].priority == "high"

    def test_double_exclamation_critical(self):
        items = extract_action_items("Deploy now!!")
        assert items[0].priority == "critical"

    def test_no_priority_marker_low(self):
        items = extract_action_items("TODO: cleanup code")
        assert items[0].priority == "low"


class TestAssigneeExtraction:
    def test_assignee_in_todo(self):
        items = extract_action_items("TODO: @john fix auth module")
        assert items[0].assignee == "john"

    def test_assignee_not_confused_with_prefix(self):
        items = extract_action_items("@todo @alice implement feature")
        assert items[0].assignee == "alice"

    def test_no_assignee(self):
        items = extract_action_items("TODO: fix the bug")
        assert items[0].assignee is None


class TestDeadlineExtraction:
    def test_by_date(self):
        items = extract_action_items("TODO: finish report by 2025-03-18")
        assert items[0].deadline == "2025-03-18"

    def test_due_date(self):
        items = extract_action_items("TODO: submit PR due 2025-12-31")
        assert items[0].deadline == "2025-12-31"

    def test_no_deadline(self):
        items = extract_action_items("TODO: do something eventually")
        assert items[0].deadline is None


class TestCombinedPatterns:
    def test_full_metadata(self):
        text = "TODO: @john fix auth by 2025-04-01 (P1)"
        items = extract_action_items(text)
        assert len(items) == 1
        item = items[0]
        assert item.source_prefix == "TODO"
        assert item.assignee == "john"
        assert item.deadline == "2025-04-01"
        assert item.priority == "critical"

    def test_multiple_items(self):
        text = """
        TODO: write tests (P2)
        FIXME: @alice broken auth by 2025-06-01
        Just a regular line
        BUG: null pointer!!
        """.strip()
        items = extract_action_items(text)
        assert len(items) == 3

        assert items[0].source_prefix == "TODO"
        assert items[0].priority == "high"

        assert items[1].source_prefix == "FIXME"
        assert items[1].assignee == "alice"
        assert items[1].deadline == "2025-06-01"

        assert items[2].source_prefix == "BUG"
        assert items[2].priority == "critical"

    def test_non_actionable_lines_skipped(self):
        text = """
        This is a regular note
        No action items here
        Just some text
        """.strip()
        items = extract_action_items(text)
        assert len(items) == 0


class TestExtractedItemImmutability:
    def test_frozen_dataclass(self):
        item = ExtractedItem(
            text="TODO: test",
            priority="low",
            assignee=None,
            deadline=None,
            source_prefix="TODO",
        )
        try:
            item.text = "modified"  # type: ignore[misc]
            raise AssertionError("Should not allow mutation")
        except AttributeError:
            pass  # Expected — frozen dataclass


class TestExtractEndpoint:
    def test_extract_endpoint(self, client):
        r = client.post(
            "/notes/extract",
            json={"content": "TODO: @bob fix login by 2025-05-01 (P1)\nJust text"},
        )
        assert r.status_code == 200
        data = r.json()
        assert data["count"] == 1
        item = data["items"][0]
        assert item["source_prefix"] == "TODO"
        assert item["assignee"] == "bob"
        assert item["deadline"] == "2025-05-01"
        assert item["priority"] == "critical"

    def test_extract_endpoint_no_items(self, client):
        r = client.post("/notes/extract", json={"content": "Nothing here"})
        assert r.status_code == 200
        data = r.json()
        assert data["count"] == 0
        assert data["items"] == []

    def test_extract_endpoint_empty_content(self, client):
        r = client.post("/notes/extract", json={"content": ""})
        assert r.status_code == 200
        assert r.json()["count"] == 0
