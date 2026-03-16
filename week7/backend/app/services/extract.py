"""Action item extraction service with pattern recognition."""

import re
from dataclasses import dataclass

# Recognized action prefixes (case-insensitive)
_PREFIXES = ("todo", "action", "fixme", "hack", "note", "bug", "urgent")

# Regex for bracket-style markers: [TODO], [FIXME], etc.
_BRACKET_RE = re.compile(r"\[(" + "|".join(_PREFIXES) + r")\]", re.IGNORECASE)

# Regex for @-mention style: @todo, @action, etc.
_AT_MENTION_RE = re.compile(r"@(" + "|".join(_PREFIXES) + r")\b", re.IGNORECASE)

# Regex for priority markers: (P1), (P2), (P3)
_PRIORITY_RE = re.compile(r"\(P([1-3])\)")

# Regex for assignee: @username (but not @todo/@action/etc.)
_ASSIGNEE_RE = re.compile(r"@([a-zA-Z][a-zA-Z0-9_-]{0,38})\b")

# Regex for deadline: by YYYY-MM-DD or due YYYY-MM-DD
_DEADLINE_RE = re.compile(r"\b(?:by|due)\s+(\d{4}-\d{2}-\d{2})\b", re.IGNORECASE)

_PRIORITY_MAP = {"1": "critical", "2": "high", "3": "medium"}


@dataclass(frozen=True)
class ExtractedItem:
    """An extracted action item with metadata."""

    text: str
    priority: str  # "critical", "high", "medium", "low"
    assignee: str | None  # extracted @username or None
    deadline: str | None  # extracted date string or None
    source_prefix: str  # "TODO", "FIXME", "ACTION", etc.


def _detect_prefix(line: str) -> str | None:
    """Detect action prefix from a line. Returns uppercase prefix or None."""
    normalized = line.lower()

    # Check colon-style: TODO:, FIXME:, etc.
    for prefix in _PREFIXES:
        if normalized.startswith(f"{prefix}:"):
            return prefix.upper()

    # Check bracket-style: [TODO], [FIXME], etc.
    bracket_match = _BRACKET_RE.search(line)
    if bracket_match:
        return bracket_match.group(1).upper()

    # Check @-mention style: @todo, @action, etc.
    at_match = _AT_MENTION_RE.search(line)
    if at_match:
        return at_match.group(1).upper()

    return None


def _extract_priority(line: str) -> str:
    """Extract priority from a line."""
    priority_match = _PRIORITY_RE.search(line)
    if priority_match:
        return _PRIORITY_MAP.get(priority_match.group(1), "medium")

    # Count trailing exclamation marks for priority
    stripped = line.rstrip()
    if stripped.endswith("!!"):
        return "critical"
    if stripped.endswith("!"):
        return "high"

    return "low"


def _extract_assignee(line: str) -> str | None:
    """Extract @username assignee, excluding action prefixes."""
    prefix_names = set(_PREFIXES)
    for match in _ASSIGNEE_RE.finditer(line):
        username = match.group(1)
        if username.lower() not in prefix_names:
            return username
    return None


def _extract_deadline(line: str) -> str | None:
    """Extract deadline date from 'by YYYY-MM-DD' or 'due YYYY-MM-DD'."""
    match = _DEADLINE_RE.search(line)
    return match.group(1) if match else None


def extract_action_items(text: str) -> list[ExtractedItem]:
    """Extract action items with metadata from text.

    Recognizes:
    - Prefix patterns: TODO:, ACTION:, FIXME:, HACK:, NOTE:, BUG:, URGENT:
    - Bracket patterns: [TODO], [FIXME], etc.
    - @-mention patterns: @todo, @action, etc.
    - Lines ending with ! (high priority) or !! (critical)
    - Priority markers: (P1) = critical, (P2) = high, (P3) = medium
    - Assignee: @username
    - Deadline: by YYYY-MM-DD or due YYYY-MM-DD
    """
    lines = [line.strip("- ") for line in text.splitlines() if line.strip()]
    results: list[ExtractedItem] = []

    for line in lines:
        prefix = _detect_prefix(line)

        # Also match lines ending with ! (legacy behavior)
        if prefix is None and line.rstrip().endswith("!"):
            prefix = "URGENT"

        if prefix is None:
            continue

        results.append(
            ExtractedItem(
                text=line,
                priority=_extract_priority(line),
                assignee=_extract_assignee(line),
                deadline=_extract_deadline(line),
                source_prefix=prefix,
            )
        )

    return results


def extract_action_items_simple(text: str) -> list[str]:
    """Legacy simple extraction - returns just text strings.

    Maintains backward compatibility with the original API.
    """
    return [item.text for item in extract_action_items(text)]
