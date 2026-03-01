import re


def extract_action_items(text: str) -> list[str]:
    lines = [line.strip("- ") for line in text.splitlines() if line.strip()]
    return [line for line in lines if line.endswith("!") or line.lower().startswith("todo:")]


def extract_tags(text: str) -> list[str]:
    """Extract unique #tags from text. Returns deduplicated list preserving order."""
    if not text:
        return []
    matches = re.findall(r"#([\w-]+)", text)
    seen: set[str] = set()
    result: list[str] = []
    for tag in matches:
        if tag not in seen:
            seen.add(tag)
            result.append(tag)
    return result
