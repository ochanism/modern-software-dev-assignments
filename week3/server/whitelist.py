"""Default-deny endpoint allowlist for NELO MCP Server.

Only explicitly listed (method, path_pattern) pairs are permitted.
All other requests are blocked, including data query endpoints
(Search, Log, Download, Alaska, LLM, etc.).
"""

import re
from typing import NamedTuple


class AllowedEndpoint(NamedTuple):
    method: str
    pattern: re.Pattern[str]


# Blocked path prefixes — these are never allowed regardless of allowlist.
BLOCKED_PREFIXES: list[str] = [
    "/api/v2/search",
    "/api/v2/logs",
    "/api/v2/download",
    "/api/v2/alaska",
    "/api/v2/aida",
    "/api/v2/login",
    "/api/v2/logout",
    "/api/v2/auth/oauth2",
    "/api/v2/llm",
    "/api/v2/sign",
    "/api/v2/statistics/metering",
    "/api/v2/savedsearch",
]

# Positive allowlist: only these (method, path) combinations are permitted.
_ALLOWED_PATTERNS: list[tuple[str, str]] = [
    # Projects
    ("GET", r"/api/v2/projects$"),
    ("POST", r"/api/v2/projects$"),
    ("GET", r"/api/v2/projects/\d+$"),
    ("PUT", r"/api/v2/projects/\d+$"),
    ("GET", r"/api/v2/projects/\d+/history$"),
    ("GET", r"/api/v2/projects/\d+/users$"),
    ("GET", r"/api/v2/projects/\d+/schema$"),

    # Log stats (metadata only — no log content)
    ("GET", r"/api/v2/logSize$"),
    ("GET", r"/api/v2/logStat$"),

    # Health
    ("GET", r"/api/v2/health/clusters$"),
]

ALLOWED_ENDPOINTS: list[AllowedEndpoint] = [
    AllowedEndpoint(method, re.compile(pattern))
    for method, pattern in _ALLOWED_PATTERNS
]


def is_allowed(method: str, path: str) -> bool:
    """Check if a request is permitted by the allowlist.

    Returns True only if the (method, path) matches an allowed pattern
    AND the path does not start with any blocked prefix.
    """
    method = method.upper()

    # Reject paths with traversal or encoding tricks
    if ".." in path or "%" in path or "\x00" in path:
        return False

    # Normalize trailing slash
    path = path.rstrip("/")

    # Blocked prefixes take priority
    for prefix in BLOCKED_PREFIXES:
        if path.startswith(prefix):
            return False

    # Must match at least one allowed pattern (fullmatch for safety)
    for endpoint in ALLOWED_ENDPOINTS:
        if endpoint.method == method and endpoint.pattern.fullmatch(path):
            return True

    return False
